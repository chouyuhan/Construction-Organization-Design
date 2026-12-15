# -*- coding: utf-8 -*-
"""Construction Harness 本地工作台 —— 后端服务。

设计要点：
  1. 纯 Python 3 标准库（http.server / json / socket / webbrowser / threading），
     零第三方依赖，便于 PyInstaller 打成体积很小的单文件 exe；
     PDF 解析用可选的 PyMuPDF，缺失时降级为「仅登记不解析」。
  2. 本地单用户：只监听 127.0.0.1，不连数据库、不打包密钥；
     仓库数据只读——写入仅限 %APPDATA%\\ConstructionHarness\\（模型配置、上传件、
     运行留痕）与仓库的 runs/ 留痕层。
  3. model + harness：/api/chat 把仓库的工程数据以工具的形式暴露给模型，
     用 SSE 实时回传「状态 / 思考 / 步骤 / 工具调用 / 答案」，并在每次调用后
     落盘 RunRecord（runs/<run_id>.json）。
  4. 双击 exe 即：选端口 -> 起服务 -> 打开默认浏览器；端口被占用自动顺延；
  5. 已运行实例通过 %TEMP% 下的实例文件 + HTTP 探活识别，避免重复开服务。

命令行：
  python server.py [--port 8765] [--no-browser] [--data-dir PATH]
                   [--host 127.0.0.1] [--new-instance]
"""
import argparse
import base64
import io
import json
import mimetypes
import os
import re
import socket
import sys
import tempfile
import threading
import time
import webbrowser
import zipfile
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse

import agent
import config_store

# 可选的 PDF 解析器：缺失时 PDF 仅登记不解析，不影响服务启动
try:
    import pymupdf as fitz
except Exception:  # pragma: no cover - 取决于运行环境
    fitz = None

# --------------------------------------------------------------------------
# 全局常量
# --------------------------------------------------------------------------
APP_NAME = 'ConstructionHarness'
APP_VERSION = '1.1.0'
PROJECT_NAME = '同济大学新建综合楼区工程'

PORT_TRIES = 20              # 端口被占用时最多顺延多少个
LOG_MAX_BYTES = 1024 * 1024  # 日志单文件上限 1 MB
LOG_KEEP_CHARS = 200000      # 截断时保留的尾部字符数

IMAGE_EXT = ('.png', '.jpg', '.jpeg', '.svg', '.webp', '.gif')

# 上传件分类
UPLOAD_IMAGE_EXT = ('.png', '.jpg', '.jpeg', '.webp', '.gif')
UPLOAD_PDF_EXT = ('.pdf',)
UPLOAD_DWG_EXT = ('.dwg',)
UPLOAD_TEXT_EXT = ('.txt', '.md', '.csv', '.json')
MAX_UPLOAD_BYTES = 40 * 1024 * 1024   # 单文件上限 40 MB

# 交付物白名单（导出 ZIP 只能打这些文件）
DELIVERABLE_FILES = (
    ('施工组织设计.docx', '施工组织设计.docx'),
    ('施工组织设计.pdf', '施工组织设计.pdf'),
    ('Agent工作流使用报告.docx', 'Agent工作流使用报告.docx'),
    ('Agent工作流使用报告.pdf', 'Agent工作流使用报告.pdf'),
)

# 附件目录白名单
ANNEX_GROUPS = ('annex1', 'annex2', 'annex3', 'annex4', 'annex5')

# 附件目录 -> 中文标题
ATTACHMENT_TITLES = {
    'annex1': '附件1 基坑支护结构设计方案图',
    'annex2': '附件2 楼面模板支架设计计算书',
    'annex3': '附件3 外脚手架布置图',
    'annex4': '附件4 施工进度计划表（横道图）',
    'annex5': '附件5 施工现场平面布置图',
}

# 状态机阶段（INTAKE -> ... -> EXPORTED）
STAGES = [
    ('INTAKE', '任务接收'),
    ('FACTBASE', '事实基线'),
    ('CONFLICT', '冲突裁定'),
    ('STANDARDS', '规范清单'),
    ('OUTLINE', '章节大纲'),
    ('DRAFT', '章节撰写'),
    ('QA', '质量校验'),
    ('ASSEMBLE', '合稿'),
    ('EXPORTED', '导出交付'),
]

# runs/state.json 缺失时使用的内置记录（与 RUN-20261213-003 的工作流一致）
BUILTIN_STATE = {
    'project': PROJECT_NAME,
    'run_id': 'RUN-20261213-003',
    'updated_at': '2026-12-13 16:40:00',
    'current': 'DRAFT',
    'source': 'builtin',
    'note': '未找到 runs/state.json，显示内置基线状态（章节仍在撰写中）',
    'stages': [
        {'id': 'INTAKE', 'name': '任务接收', 'status': 'done', 'at': '2026-12-13 08:10'},
        {'id': 'FACTBASE', 'name': '事实基线', 'status': 'done', 'at': '2026-12-13 08:42'},
        {'id': 'CONFLICT', 'name': '冲突裁定', 'status': 'done', 'at': '2026-12-13 09:15'},
        {'id': 'STANDARDS', 'name': '规范清单', 'status': 'done', 'at': '2026-12-13 09:51'},
        {'id': 'OUTLINE', 'name': '章节大纲', 'status': 'done', 'at': '2026-12-13 10:20'},
        {'id': 'DRAFT', 'name': '章节撰写', 'status': 'active', 'at': '2026-12-13 14:05'},
        {'id': 'QA', 'name': '质量校验', 'status': 'pending', 'at': ''},
        {'id': 'ASSEMBLE', 'name': '合稿', 'status': 'pending', 'at': ''},
        {'id': 'EXPORTED', 'name': '导出交付', 'status': 'pending', 'at': ''},
    ],
}

# --------------------------------------------------------------------------
# 日志（无控制台运行，全部落盘到 %APPDATA%\ConstructionHarness\server.log）
# --------------------------------------------------------------------------
_LOG_LOCK = threading.Lock()


def appdata_dir():
    """返回可写的应用数据目录；优先 %APPDATA%，失败退到系统临时目录。"""
    base = os.environ.get('APPDATA') or os.environ.get('LOCALAPPDATA')
    if not base:
        base = tempfile.gettempdir()
    path = os.path.join(base, APP_NAME)
    try:
        os.makedirs(path, exist_ok=True)
        return path
    except Exception:
        fallback = os.path.join(tempfile.gettempdir(), APP_NAME)
        try:
            os.makedirs(fallback, exist_ok=True)
        except Exception:
            pass
        return fallback


def log_path():
    return os.path.join(appdata_dir(), 'server.log')


def log(msg):
    """滚动追加日志：超过 1 MB 就截断，只保留尾部。"""
    line = time.strftime('%Y-%m-%d %H:%M:%S') + '  ' + str(msg) + '\n'
    with _LOG_LOCK:
        try:
            path = log_path()
            if os.path.exists(path) and os.path.getsize(path) > LOG_MAX_BYTES:
                tail = ''
                try:
                    with io.open(path, 'r', encoding='utf-8', errors='replace') as f:
                        tail = f.read()[-LOG_KEEP_CHARS:]
                except Exception:
                    tail = ''
                with io.open(path, 'w', encoding='utf-8') as f:
                    f.write('--- 日志超过 1 MB，已截断重写 ---\n' + tail)
            with io.open(path, 'a', encoding='utf-8') as f:
                f.write(line)
        except Exception:
            # 日志失败不能影响服务
            pass


# --------------------------------------------------------------------------
# 路径与数据目录解析
# --------------------------------------------------------------------------
def resource_base():
    """打包后的资源根（sys._MEIPASS），开发态为 apps/harness 目录。"""
    meipass = getattr(sys, '_MEIPASS', None)
    if meipass:
        return meipass
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.dirname(here)


def is_frozen():
    return bool(getattr(sys, 'frozen', False))


def looks_like_data_root(path):
    """判断一个目录是否是本项目的数据根（含 data/ 或 chapters/ 等）。"""
    if not path or not os.path.isdir(path):
        return False
    for name in ('data', 'chapters', 'qa', 'attachments', 'runs', 'deliverables'):
        if os.path.isdir(os.path.join(path, name)):
            return True
    return False


def resolve_root(cli_dir):
    """数据目录解析顺序：--data-dir -> CODHOME -> exe 同目录 -> 打包资源 -> 开发态仓库根。"""
    candidates = []
    if cli_dir:
        candidates.append(('cli', os.path.abspath(cli_dir)))
    env = os.environ.get('CODHOME')
    if env:
        candidates.append(('env:CODHOME', os.path.abspath(env)))
    if is_frozen():
        candidates.append(('exe', os.path.dirname(os.path.abspath(sys.executable))))
    meipass = getattr(sys, '_MEIPASS', None)
    if meipass:
        candidates.append(('bundle', meipass))
    if not is_frozen():
        # 开发态：apps/harness/backend/server.py -> 仓库根
        here = os.path.dirname(os.path.abspath(__file__))
        repo = os.path.abspath(os.path.join(here, '..', '..', '..'))
        candidates.append(('repo', repo))

    for source, path in candidates:
        if looks_like_data_root(path):
            return path, source
    # 都没找到：仍返回第一个候选（若存在），前端会提示未找到数据
    if candidates:
        return candidates[0][1], 'missing'
    return None, 'missing'


def safe_join(root, rel):
    """把相对路径拼到 root 下，并做路径穿越校验；越界返回 None。"""
    if not root:
        return None
    rel = (rel or '').replace('\\', '/')
    while rel.startswith('/'):
        rel = rel[1:]
    target = os.path.realpath(os.path.join(root, rel))
    root_real = os.path.realpath(root)
    if target == root_real:
        return target
    if not target.startswith(root_real + os.sep):
        return None
    return target


# --------------------------------------------------------------------------
# Markdown / front-matter 小工具
# --------------------------------------------------------------------------
FRONT_RE = re.compile(r'^---\s*\n(.*?)\n---\s*\n', re.S)
HAN_RE = re.compile(r'[\u4e00-\u9fff]')
SEC_RE = re.compile(r'^(#{1,3})\s+(.+)$', re.M)
TAG_RE = re.compile(r'^##\s+(.+)$', re.M)
DETAIL_LINE_RE = re.compile(r'第\s*(\d+)\s*行')

# 与 tools/qa_check.py 的 FORBIDDEN 完全等价（顺序、正则、级别都保持一致），
# 保证工作台与命令行校验脚本给出同一套结论。
FORBIDDEN_RULES = [
    (r'TODO|TBD|待补|此处略|略$', '占位符', 'error'),
    (r'^####', '使用了 #### 及更深标题', 'error'),
    (r'<(div|span|p|br|table|font)\b', '正文含 HTML 标签', 'warn'),
    (r'GB\s*50204[-—]2002|JGJ\s*130[-—]2001|GB\s*50202[-—]2002|GB\s*50007[-—]2002',
     '引用已废止规范', 'error'),
    (r'φ\s*51\s*[×x]\s*3\.5', '脚手架钢管仍用 Φ51×3.5（应为 Φ48.3×3.6）', 'error'),
    (r'5\.45\s*m\s*深|基坑深\s*5\.45', '基坑深度误写 5.45 m（应为 5.00 m）', 'error'),
    (r'外脚手架[^。]{0,20}仅[^。]{0,10}落地式', '外脚手架形式与 C-003 裁定冲突', 'warn'),
    (r'现场宿舍|布置宿舍|生活区设在现场', '与 C-004（场内不设宿舍）冲突', 'error'),
]

# 否定语境白名单：命中规则后若整行原文声明了「已废止 / 由 XX 替代」，
# 属于合规表述，不算违规引用（与 qa_check.py 的写法一致）。
NEGATION_WHITELIST = {
    '引用已废止规范': r'废止|替代|作废|不再执行',
}


def han_count(text):
    """统计汉字数（与 tools/qa_check.py 口径一致）。"""
    return len(HAN_RE.findall(text or ''))


def parse_front(text):
    """解析 Markdown 的 YAML front-matter。

    返回 (dict|None, 正文, front 行数)。front 行数是 front-matter 占用的物理
    行数，正文行号加上它才是文件里的真实行号——否则 ch01 会报「第 95 行」
    而实际在文件第 104 行（差 9 行恰好等于 front-matter 行数）。
    """
    text = text or ''
    m = FRONT_RE.match(text)
    if not m:
        return None, text, 0
    fm = {}
    for line in m.group(1).splitlines():
        if ':' not in line:
            continue
        key, value = line.split(':', 1)
        fm[key.strip()] = value.strip()
    return fm, text[m.end():], text[:m.end()].count('\n')


def parse_list_field(value):
    """把 "[A05, A06]" 解析成 ['A05', 'A06']。"""
    if not value:
        return []
    value = value.strip()
    if value.startswith('[') and value.endswith(']'):
        value = value[1:-1]
    return [x.strip() for x in value.split(',') if x.strip()]


def chapter_sort_key(cid, fm):
    """章节排序：优先用 front-matter 的 chapter 数字，否则用文件名。"""
    raw = (fm or {}).get('chapter', '')
    try:
        return (0, float(str(raw).strip()))
    except Exception:
        pass
    m = re.match(r'ch(\d+)', cid)
    if m:
        return (1, float(m.group(1)))
    return (2, 999.0)


# --------------------------------------------------------------------------
# 数据访问层（只读）
# --------------------------------------------------------------------------
class DataStore(object):
    def __init__(self, root, source):
        self.root = root
        self.source = source
        self.project = PROJECT_NAME

    # ---- 基础 ----
    def path(self, *parts):
        if not self.root:
            return None
        return os.path.join(self.root, *parts)

    def read_json(self, rel, default=None):
        p = self.path(*rel.split('/'))
        if not p or not os.path.isfile(p):
            return default
        try:
            with io.open(p, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as exc:
            log('读取 JSON 失败 %s: %r' % (rel, exc))
            return default

    # ---- 各数据端点 ----
    def facts(self):
        return self.read_json('data/project/project_facts.json', {'facts': []})

    def conflicts(self):
        return self.read_json('data/project/conflicts.json', {'conflicts': []})

    def standards(self):
        return self.read_json('data/standards/standards.json', {'standards': []})

    def schedule(self):
        return self.read_json('data/project/schedule.json', {})

    def qa_report(self):
        return self.read_json('qa/qa_report.json', {})

    def runs(self):
        rdir = self.path('runs')
        items = []
        if not rdir or not os.path.isdir(rdir):
            return items
        for name in sorted(os.listdir(rdir)):
            if not name.lower().endswith('.json'):
                continue
            if name == 'state.json':
                continue
            data = self.read_json('runs/' + name)
            if data is None:
                continue
            if isinstance(data, list):
                items.extend(data)
            else:
                items.append(data)
        return items

    def run_records(self, limit=50):
        """运行留痕：仓库 runs/ 里的记录 + %APPDATA% 里的本地记录。"""
        items = list(self.runs())
        for rec in config_store.list_run_records(limit):
            items.append(rec)
        items.sort(key=lambda r: str(r.get('started_at') or ''), reverse=True)
        return items[:limit]

    def state(self):
        data = self.read_json('runs/state.json')
        if isinstance(data, dict) and data.get('stages'):
            data.setdefault('project', PROJECT_NAME)
            data.setdefault('source', 'runs/state.json')
            return data
        return BUILTIN_STATE

    def attachments(self):
        out = []
        base = self.path('attachments')
        if not base or not os.path.isdir(base):
            return out
        for group in sorted(os.listdir(base)):
            sub = os.path.join(base, group)
            if not os.path.isdir(sub):
                continue
            for name in sorted(os.listdir(sub)):
                if name.startswith('_'):
                    continue
                if not name.lower().endswith(IMAGE_EXT):
                    continue
                full = os.path.join(sub, name)
                try:
                    size = os.path.getsize(full)
                except Exception:
                    size = 0
                stem = os.path.splitext(name)[0]
                title = stem
                m = re.match(r'^(?:fig|figure)[-_]?([0-9]+)[-_]([0-9]+)$', stem, re.I)
                if m:
                    title = '图 %s-%s' % (m.group(1), m.group(2))
                out.append({
                    'name': name,
                    'path': 'attachments/' + group + '/' + name,
                    'title': title,
                    'group': group,
                    'group_title': ATTACHMENT_TITLES.get(group, group),
                    'size': size,
                })
        return out

    # ---- 章节 ----
    @staticmethod
    def _rebase_issues(issues, line_offset):
        """把「按正文计」的行号加回 front-matter 行数，得到文件里的真实行号。

        qa/qa_report.json 由 tools/qa_check.py 生成，它剥离 front-matter 后
        再从 1 开始数行；工作台展示时必须换算回文件行号，否则会像 ch01 那样
        把第 104 行报成第 95 行。
        """
        if not line_offset:
            return list(issues or [])
        out = []
        for item in (issues or []):
            if not isinstance(item, dict):
                continue
            item = dict(item)
            detail = str(item.get('detail') or '')
            item['detail'] = DETAIL_LINE_RE.sub(
                lambda m: '第 %d 行' % (int(m.group(1)) + line_offset), detail)
            out.append(item)
        return out

    def _local_issues(self, body, words, min_words, line_offset=0):
        """qa_report 缺该章节时，按 tools/qa_check.py 的同一套规则就地计算。

        规则表 FORBIDDEN_RULES 与 qa_check.py 的 FORBIDDEN 逐条等价，
        并复用同样的否定语境白名单，避免工作台与脚本给出两套结论。
        """
        issues = []
        if min_words and words < min_words:
            issues.append({'level': 'warn', 'rule': 'word-count',
                           'detail': '汉字数 %d < 要求 %d' % (words, min_words)})
        missing = 0
        for m in TAG_RE.finditer(body):
            seg = body[m.end():m.end() + 400]
            if '贡献标注' not in seg:
                missing += 1
                if missing <= 5:
                    issues.append({'level': 'warn', 'rule': 'contribution-tag',
                                   'detail': '节「%s」缺少贡献标注' % m.group(1).strip()})
        body_lines = body.split('\n')
        for pattern, name, level in FORBIDDEN_RULES:
            for m in re.finditer(pattern, body, re.M):
                line = body[:m.start()].count('\n') + 1
                ctx = body_lines[line - 1] if 0 <= line - 1 < len(body_lines) else ''
                whitelist = NEGATION_WHITELIST.get(name)
                if whitelist and re.search(whitelist, ctx):
                    continue
                issues.append({'level': level, 'rule': name,
                               'detail': '第 %d 行：%s' % (line + line_offset, m.group(0)[:40])})
        return issues


    def chapters(self):
        out = []
        cdir = self.path('chapters')
        if not cdir or not os.path.isdir(cdir):
            return out

        qa = self.qa_report()
        qa_map = {}
        for entry in (qa.get('chapters') or []):
            if isinstance(entry, dict) and entry.get('id'):
                qa_map[entry['id']] = entry

        for name in sorted(os.listdir(cdir)):
            if not name.lower().endswith('.md'):
                continue
            full = os.path.join(cdir, name)
            try:
                with io.open(full, 'r', encoding='utf-8', errors='replace') as f:
                    raw = f.read()
            except Exception as exc:
                log('读取章节失败 %s: %r' % (name, exc))
                continue
            cid = os.path.splitext(name)[0]
            fm, body, line_offset = parse_front(raw)
            fm = fm or {}
            words = han_count(body)
            sections = []
            for m in SEC_RE.finditer(body):
                sections.append({'level': len(m.group(1)), 'title': m.group(2).strip()})

            qa_entry = qa_map.get(cid)
            if qa_entry and qa_entry.get('exists'):
                issues = self._rebase_issues(qa_entry.get('issues'), line_offset)
            else:
                min_words = (qa_entry or {}).get('min_words') or 0
                issues = self._local_issues(body, words, min_words, line_offset)

            out.append({
                'id': cid,
                'title': fm.get('title') or cid,
                'number': fm.get('chapter') or '',
                'words': words,
                'sections': sections,
                'section_count': len([s for s in sections if s['level'] == 2]),
                'contribution': fm.get('contribution') or '',
                'agents': parse_list_field(fm.get('agents')),
                'skills': parse_list_field(fm.get('skills')),
                'run_id': fm.get('run_id') or '',
                'issues': issues,
                'issue_count': len(issues),
            })
        out.sort(key=lambda c: chapter_sort_key(c['id'], {'chapter': c.get('number')}))
        return out

    def chapter_detail(self, cid):
        cdir = self.path('chapters')
        if not cdir:
            return None
        target = safe_join(cdir, cid + '.md')
        if not target or not os.path.isfile(target):
            return None
        try:
            with io.open(target, 'r', encoding='utf-8', errors='replace') as f:
                raw = f.read()
        except Exception as exc:
            log('读取章节详情失败 %s: %r' % (cid, exc))
            return None
        fm, body, _line_offset = parse_front(raw)
        fm = fm or {}
        return {
            'id': cid,
            'title': fm.get('title') or cid,
            'number': fm.get('chapter') or '',
            'contribution': fm.get('contribution') or '',
            'agents': parse_list_field(fm.get('agents')),
            'skills': parse_list_field(fm.get('skills')),
            'run_id': fm.get('run_id') or '',
            'words': han_count(body),
            'frontmatter': fm,
            'markdown': body,
            'assets_base': 'chapters',
        }

    # ---- 汇总 ----
    def summary(self):
        chs = self.chapters()
        facts = (self.facts() or {}).get('facts') or []
        conflicts = (self.conflicts() or {}).get('conflicts') or []
        standards = (self.standards() or {}).get('standards') or []
        qa = self.qa_report() or {}
        errors = 0
        warnings = 0
        for c in chs:
            for it in (c.get('issues') or []):
                if it.get('level') == 'error':
                    errors += 1
                else:
                    warnings += 1
        for it in (qa.get('global_issues') or []):
            if it.get('level') == 'error':
                errors += 1
            else:
                warnings += 1
        return {
            'chapters': len(chs),
            'words': sum(c.get('words') or 0 for c in chs),
            'facts': len(facts),
            'conflicts': len(conflicts),
            'standards': len(standards),
            'errors': errors,
            'warnings': warnings,
            'attachments': len(self.attachments()),
        }


# --------------------------------------------------------------------------
# 上传解析（图片多模态 / PDF 本地解析 / DWG 仅登记）
# --------------------------------------------------------------------------

def classify_upload(name):
    """按扩展名判定上传件类型。"""
    ext = os.path.splitext(name or '')[1].lower()
    if ext in UPLOAD_IMAGE_EXT:
        return 'image'
    if ext in UPLOAD_PDF_EXT:
        return 'pdf'
    if ext in UPLOAD_DWG_EXT:
        return 'dwg'
    if ext in UPLOAD_TEXT_EXT:
        return 'text'
    return 'unknown'


def parse_upload(name, raw):
    """解析上传件，返回 (描述 dict, 落盘路径)。

    - 图片：转 base64 data URL，随消息作为多模态输入；
    - PDF：上游不收 PDF 原文件（实测 HTTP 400），故本地提取文字；
    - DWG：专有二进制，无解析器，仅登记；
    - 文本：直接读入。
    """
    kind = classify_upload(name)
    safe = re.sub(r'[^A-Za-z0-9_.\-一-鿿]', '_', name or 'upload')
    size = len(raw or b'')
    info = {'name': name, 'kind': kind, 'size': size}

    if kind == 'image':
        mime = 'image/png' if name.lower().endswith('.png') else 'image/jpeg'
        if name.lower().endswith('.webp'):
            mime = 'image/webp'
        elif name.lower().endswith('.gif'):
            mime = 'image/gif'
        info['data_url'] = 'data:%s;base64,%s' % (mime, base64.b64encode(raw).decode('ascii'))
        info['note'] = '将以多模态图片输入发送给模型'
        return info, None

    if kind == 'pdf':
        path = os.path.join(config_store.upload_dir(), safe)
        try:
            with io.open(path, 'wb') as f:
                f.write(raw)
        except Exception as exc:
            log('保存上传 PDF 失败: %r' % exc)
            info['note'] = '保存失败'
            return info, None
        if fitz is None:
            info['note'] = '已保存，但当前环境无 PyMuPDF，未解析文字'
            return info, path
        try:
            doc = fitz.open(stream=raw, filetype='pdf')
            pages = []
            for i in range(min(doc.page_count, 60)):
                text = doc.load_page(i).get_text('text') or ''
                if text.strip():
                    pages.append('【第 %d 页】\n%s' % (i + 1, text.strip()))
            doc.close()
            info['pages'] = len(pages)
            info['text'] = '\n\n'.join(pages)[:40000]
            info['note'] = '已提取 %d 页文字' % len(pages) if pages else '未提取到文字（可能是扫描件）'
        except Exception as exc:
            info['note'] = '解析失败：%s' % exc
        return info, path

    if kind == 'dwg':
        path = os.path.join(config_store.upload_dir(), safe)
        try:
            with io.open(path, 'wb') as f:
                f.write(raw)
        except Exception:
            pass
        info['note'] = '已登记，未解析（DWG 为专有二进制格式）'
        return info, path

    if kind == 'text':
        try:
            info['text'] = raw.decode('utf-8', 'replace')[:20000]
            info['note'] = '已读取文本 %d 字' % len(info['text'])
        except Exception as exc:
            info['note'] = '读取失败：%s' % exc
        return info, None

    info['note'] = '不支持的类型，仅登记'
    return info, None


def build_zip(entries):
    """把 (归档名, 源文件路径) 列表打成 ZIP 字节流。"""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        for arcname, src in entries:
            try:
                zf.write(src, arcname)
            except Exception as exc:
                log('打包失败 %s: %r' % (arcname, exc))
    return buf.getvalue()


# --------------------------------------------------------------------------
# HTTP 处理
# --------------------------------------------------------------------------
class HarnessHandler(BaseHTTPRequestHandler):
    server_version = APP_NAME + '/' + APP_VERSION
    protocol_version = 'HTTP/1.1'
    store = None  # 由 main() 注入

    # 关掉默认的 stderr 日志（--noconsole 下没有 stderr）
    def log_message(self, fmt, *args):
        pass

    def log_error(self, fmt, *args):
        pass

    # ---- 统一响应 ----
    def _send_bytes(self, body, ctype, code=200, cache='no-store'):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', cache)
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        if self.command != 'HEAD':
            try:
                self.wfile.write(body)
            except Exception:
                pass

    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self._send_bytes(body, 'application/json; charset=utf-8', code)

    def send_error_json(self, code, message, **extra):
        payload = {'error': message, 'status': code}
        payload.update(extra)
        self.send_json(payload, code)

    # ---- 入口 ----
    def do_GET(self):
        self._handle(head=False)

    def do_HEAD(self):
        self._handle(head=True)

    def do_POST(self):
        try:
            parsed = urlparse(self.path)
            path = unquote(parsed.path or '/')
            if path.startswith('/api/'):
                return self.serve_post_api(path[len('/api/'):].strip('/'))
            return self.send_error_json(404, 'not found', path=path)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as exc:
            log('POST 处理异常 %s: %r' % (self.path, exc))
            try:
                self.send_error_json(500, 'internal error', detail=str(exc))
            except Exception:
                pass

    def _handle(self, head=False):
        parsed = urlparse(self.path)
        path = unquote(parsed.path or '/')
        try:
            if path in ('/', '/index.html'):
                return self.serve_index()
            if path == '/favicon.ico':
                return self._send_bytes(b'', 'image/x-icon', 204)
            if path.startswith('/api/'):
                return self.serve_api(path[len('/api/'):].strip('/'))
            if path.startswith('/files/'):
                return self.serve_file(path[len('/files/'):])
            return self.send_error_json(404, 'not found', path=path)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as exc:
            log('请求处理异常 %s: %r' % (path, exc))
            try:
                self.send_error_json(500, 'internal error', detail=str(exc))
            except Exception:
                pass

    # ---- 单页应用 ----
    def serve_index(self):
        index = os.path.join(resource_base(), 'web', 'index.html')
        try:
            with io.open(index, 'rb') as f:
                body = f.read()
        except Exception as exc:
            log('读取 index.html 失败: %r' % exc)
            body = ('<!doctype html><meta charset="utf-8">'
                    '<h1>ConstructionHarness</h1>'
                    '<p>未找到前端资源 web/index.html。</p>').encode('utf-8')
        self._send_bytes(body, 'text/html; charset=utf-8')

    # ---- API 路由 ----
    def serve_api(self, route):
        store = self.store
        if route == 'meta':
            return self.api_meta()
        if route == 'facts':
            return self.send_json(store.facts())
        if route == 'conflicts':
            return self.send_json(store.conflicts())
        if route == 'standards':
            return self.send_json(store.standards())
        if route == 'schedule':
            return self.send_json(store.schedule())
        if route == 'chapters':
            return self.send_json({'chapters': store.chapters()})
        if route.startswith('chapter/'):
            cid = route[len('chapter/'):].strip('/')
            if not cid or '/' in cid or '\\' in cid or '..' in cid:
                return self.send_error_json(400, 'bad chapter id', id=cid)
            detail = store.chapter_detail(cid)
            if detail is None:
                return self.send_error_json(404, 'chapter not found', id=cid)
            return self.send_json(detail)
        if route == 'qa':
            report = store.qa_report() or {}
            live = store.summary()
            stale = False
            for entry in (report.get('chapters') or []):
                cid = entry.get('id')
                exists_now = os.path.isfile(store.path('chapters', str(cid) + '.md'))
                if bool(entry.get('exists')) != bool(exists_now):
                    stale = True
                    break
            return self.send_json({'report': report, 'live': live, 'stale': stale})
        if route == 'runs':
            return self.send_json({'runs': store.run_records()})
        if route == 'attachments':
            return self.send_json({'attachments': store.attachments()})
        if route == 'state':
            return self.send_json(store.state())
        if route == 'summary':
            return self.send_json(store.summary())
        if route == 'model':
            return self.send_json(config_store.public_model())
        if route == 'layers':
            return self.send_json({'layers': [{'id': c, 'index': i, 'code': c, 'name': n, 'desc': d}
                                              for i, (c, n, d) in enumerate(agent.LAYERS, 1)],
                                   'domains': list(agent.CONTEXT_DOMAINS),
                                   'tools': [{'name': t['function']['name'],
                                              'description': t['function']['description']}
                                             for t in agent.TOOLS]})
        if route == 'run_records':
            return self.send_json({'runs': store.run_records(limit=100)})
        if route == 'export/design':
            return self.serve_export_design()
        if route.startswith('export/annex/'):
            group = route[len('export/annex/'):].strip('/')
            return self.serve_export_annex(group)
        return self.send_error_json(404, 'unknown api', route=route)

    # ---- POST 路由 ----
    def serve_post_api(self, route):
        if route == 'model':
            return self.api_model_save()
        if route == 'chat':
            return self.api_chat()
        if route == 'upload':
            return self.api_upload()
        return self.send_error_json(404, 'unknown api', route=route)

    def read_json_body(self, limit=64 * 1024 * 1024):
        """读取请求体并解析 JSON。"""
        try:
            length = int(self.headers.get('Content-Length') or 0)
        except (TypeError, ValueError):
            length = 0
        if length <= 0:
            return {}
        if length > limit:
            raise ValueError('请求体过大')
        raw = self.rfile.read(length)
        if not raw:
            return {}
        try:
            return json.loads(raw.decode('utf-8', 'replace'))
        except Exception:
            return {}

    # ---- 模型配置 ----
    def api_model_save(self):
        body = self.read_json_body(1024 * 1024)
        cfg = body.get('model') if isinstance(body.get('model'), dict) else body
        current = config_store.load_model()
        # 前端只在用户真的重新输入时才带 key；打码值与空值都应保留原有 key，
        # 否则「保存」一次就会把已配置的 Key 抹掉。
        incoming_key = str(cfg.get('key') or '').strip()
        masked = incoming_key.count('*') >= 4
        if not incoming_key or masked:
            cfg = dict(cfg)
            cfg['key'] = current.get('key') or ''
        saved = config_store.save_model(cfg)
        return self.send_json(config_store.public_model(saved))

    # ---- 对话（model + harness，SSE 事件流）----
    def api_chat(self):
        body = self.read_json_body()
        question = str(body.get('text') or body.get('question') or '').strip()
        history = body.get('history') if isinstance(body.get('history'), list) else []
        selection = body.get('selection') if isinstance(body.get('selection'), list) else []
        uploads = body.get('uploads') if isinstance(body.get('uploads'), list) else []
        run_id = str(body.get('run_id') or '').strip() or None

        cfg = config_store.load_model()
        cfg['selection'] = selection

        if not cfg.get('key'):
            return self.send_error_json(400, '未配置模型 API Key，请在「模型」面板中设置')
        if not question and not uploads:
            return self.send_error_json(400, '缺少输入内容')

        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Accel-Buffering', 'no')
        # SSE 没有 Content-Length，必须显式声明连接结束，否则客户端会一直等
        self.send_header('Connection', 'close')
        self.end_headers()
        self.close_connection = True

        def emit(obj):
            try:
                data = json.dumps(obj, ensure_ascii=False)
                self.wfile.write(('data: ' + data + '\n\n').encode('utf-8'))
                self.wfile.flush()
            except Exception:
                pass

        try:
            for event in agent.agent_loop(question, history, cfg, uploads, self.store, run_id):
                emit(event)
        except Exception as exc:
            log('Agent 循环异常: %r' % exc)
            emit({'type': 'error', 'message': '执行异常：%s' % exc})
        finally:
            try:
                self.wfile.write(b'data: [DONE]\n\n')
                self.wfile.flush()
            except Exception:
                pass

    # ---- 上传 ----
    def api_upload(self):
        body = self.read_json_body()
        name = str(body.get('name') or 'upload.bin')
        raw_b64 = body.get('data') or body.get('data_url') or ''
        if isinstance(raw_b64, str) and ',' in raw_b64 and raw_b64.startswith('data:'):
            raw_b64 = raw_b64.split(',', 1)[1]
        try:
            raw = base64.b64decode(raw_b64) if raw_b64 else b''
        except Exception:
            return self.send_error_json(400, '文件数据不是合法 base64')
        if not raw:
            return self.send_error_json(400, '文件内容为空')
        if len(raw) > MAX_UPLOAD_BYTES:
            return self.send_error_json(400, '文件超过 %d MB 上限' % (MAX_UPLOAD_BYTES // 1048576))

        info, path = parse_upload(name, raw)
        if path:
            info['stored'] = os.path.basename(path)
        return self.send_json({'upload': info})

    # ---- 导出 ----
    def serve_export_design(self):
        root = self.store.root
        if not root:
            return self.send_error_json(404, 'no data dir')
        entries = []
        for stored, arcname in DELIVERABLE_FILES:
            src = safe_join(root, 'deliverables/' + stored)
            if src and os.path.isfile(src):
                entries.append((arcname, src))
        if not entries:
            return self.send_error_json(404, '未找到交付物文件')
        body = build_zip(entries)
        self._send_attachment(body, 'construction-design-deliverables.zip')
        return None

    def serve_export_annex(self, group):
        root = self.store.root
        if not root:
            return self.send_error_json(404, 'no data dir')
        if group not in ANNEX_GROUPS:
            return self.send_error_json(400, 'bad annex group', group=group)
        ddir = safe_join(root, 'attachments/' + group)
        if not ddir or not os.path.isdir(ddir):
            return self.send_error_json(404, '附件目录不存在', group=group)
        entries = []
        for fname in sorted(os.listdir(ddir)):
            src = os.path.join(ddir, fname)
            if os.path.isfile(src):
                entries.append(('%s/%s' % (group, fname), src))
        if not entries:
            return self.send_error_json(404, '附件目录为空', group=group)
        body = build_zip(entries)
        self._send_attachment(body, '%s.zip' % group)
        return None

    def _send_attachment(self, body, filename):
        """以附件形式发送 ZIP（带 Content-Disposition）。

        中文文件名按 RFC 5987 用 filename*=UTF-8'' 给出，并同时给一个 ASCII 兜底名。
        """
        try:
            ascii_name = filename.encode('ascii', 'ignore').decode('ascii') or 'download.zip'
            quoted = urllib.parse.quote(filename, safe='')
            self.send_response(200)
            self.send_header('Content-Type', 'application/zip')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Disposition',
                             'attachment; filename="%s"; filename*=UTF-8\'\'%s' % (ascii_name, quoted))
            self.end_headers()
            if self.command != 'HEAD':
                self.wfile.write(body)
        except Exception:
            pass
        return True

    def api_meta(self):
        store = self.store
        return self.send_json({
            'app': APP_NAME,
            'project': PROJECT_NAME,
            'generated_at': time.strftime('%Y-%m-%d %H:%M:%S'),
            'python': sys.version.split()[0],
            'version': APP_VERSION,
            'data_dir': store.root,
            'data_source': store.source,
            'has_data': bool(store.root and looks_like_data_root(store.root)),
            'counts': store.summary(),
        })

    # ---- 静态文件（含路径穿越校验）----
    def serve_file(self, rel):
        root = self.store.root
        if not root:
            return self.send_error_json(404, 'no data dir')
        target = safe_join(root, rel)
        if target is None:
            log('拒绝路径穿越: %r' % rel)
            return self.send_error_json(403, 'forbidden', path=rel)
        if not os.path.isfile(target):
            return self.send_error_json(404, 'file not found', path=rel)
        ctype = mimetypes.guess_type(target)[0] or 'application/octet-stream'
        if ctype.startswith('text/') or ctype in ('application/json', 'image/svg+xml'):
            ctype = ctype + '; charset=utf-8'
        try:
            with io.open(target, 'rb') as f:
                body = f.read()
        except Exception as exc:
            log('读取静态文件失败 %s: %r' % (target, exc))
            return self.send_error_json(500, 'read failed')
        self._send_bytes(body, ctype, 200, cache='public, max-age=120')


# --------------------------------------------------------------------------
# 单实例：%TEMP%\ConstructionHarness\instance.json + HTTP 探活
# --------------------------------------------------------------------------
def instance_path():
    path = os.path.join(tempfile.gettempdir(), APP_NAME)
    try:
        os.makedirs(path, exist_ok=True)
    except Exception:
        pass
    return os.path.join(path, 'instance.json')


def read_instance():
    try:
        with io.open(instance_path(), 'r', encoding='utf-8') as f:
            data = json.load(f)
        if isinstance(data, dict) and data.get('port'):
            return data
    except Exception:
        pass
    return None


def write_instance(port, host):
    try:
        with io.open(instance_path(), 'w', encoding='utf-8') as f:
            json.dump({'app': APP_NAME, 'port': port, 'host': host,
                       'pid': os.getpid(), 'started': time.strftime('%Y-%m-%d %H:%M:%S')},
                      f, ensure_ascii=False)
    except Exception as exc:
        log('写入实例文件失败: %r' % exc)


def clear_instance():
    try:
        info = read_instance()
        if info and info.get('pid') == os.getpid():
            os.remove(instance_path())
    except Exception:
        pass


def probe_instance(port, host='127.0.0.1'):
    """连接已有实例并请求 /api/meta，确认是本程序。"""
    if not port:
        return False
    try:
        sock = socket.create_connection((host, int(port)), timeout=0.8)
        sock.sendall(('GET /api/meta HTTP/1.0\r\nHost: %s\r\n\r\n' % host).encode('ascii'))
        chunks = []
        total = 0
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
            if total > 65536:
                break
        sock.close()
        text = b''.join(chunks).decode('utf-8', 'replace')
    except Exception:
        return False
    head = text.split('\r\n', 1)[0]
    return '200' in head and APP_NAME in text


# --------------------------------------------------------------------------
# 服务启动
# --------------------------------------------------------------------------
class HarnessServer(ThreadingHTTPServer):
    """本地单实例服务。

    注意：Windows 上 SO_REUSEADDR 允许两个进程绑定同一端口（会静默抢占），
    因此必须显式关闭 allow_reuse_address，端口占用时 bind 才会正常失败，
    从而触发端口顺延逻辑。
    """
    allow_reuse_address = False
    allow_reuse_port = False
    daemon_threads = True


def create_server(host, port):
    """绑定端口；被占用时顺延，最多试 PORT_TRIES 个。"""
    last_error = None
    ports = [port] if port == 0 else list(range(port, port + PORT_TRIES))
    for candidate in ports:
        try:
            httpd = HarnessServer((host, candidate), HarnessHandler)
            httpd.daemon_threads = True
            return httpd, candidate
        except OSError as exc:
            last_error = exc
            log('端口 %s 绑定失败：%r' % (candidate, exc))
            continue
    raise last_error or OSError('没有可用端口')


def open_browser_later(url, delay=0.8):
    def worker():
        time.sleep(delay)
        try:
            webbrowser.open(url)
            log('已打开浏览器: ' + url)
        except Exception as exc:
            log('打开浏览器失败: %r' % exc)
    t = threading.Thread(target=worker)
    t.daemon = True
    t.start()


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog='ConstructionHarness',
        description='施工组织设计文本生成DSHA —— model+harness 工作台（本地服务）')
    parser.add_argument('--port', type=int, default=8765, help='起始端口，默认 8765')
    parser.add_argument('--host', default='127.0.0.1', help='监听地址，默认仅本机')
    parser.add_argument('--no-browser', action='store_true', help='不自动打开浏览器')
    parser.add_argument('--data-dir', default=None, help='项目数据目录（含 data/chapters/qa）')
    parser.add_argument('--new-instance', action='store_true', help='忽略已运行实例，强制新开')
    args = parser.parse_args(argv)

    root, source = resolve_root(args.data_dir)
    log('==== 启动 %s %s ====' % (APP_NAME, APP_VERSION))
    log('数据目录: %s (%s)' % (root, source))

    # 单实例检查
    if not args.new_instance:
        info = read_instance()
        if info and probe_instance(info.get('port'), info.get('host', '127.0.0.1')):
            url = 'http://%s:%s/' % (info.get('host', '127.0.0.1'), info.get('port'))
            log('检测到已运行实例: ' + url)
            print('already running: ' + url)
            if not args.no_browser:
                try:
                    webbrowser.open(url)
                except Exception:
                    pass
            return 0

    HarnessHandler.store = DataStore(root, source)

    try:
        httpd, port = create_server(args.host, args.port)
    except Exception as exc:
        log('服务启动失败: %r' % exc)
        print('failed to bind port: %r' % exc)
        return 2

    write_instance(port, args.host)
    url = 'http://%s:%s/' % (args.host, port)
    log('监听 %s（端口 %d）' % (url, port))
    print('serving on ' + url)
    print('data dir: %s (%s)' % (root, source))

    if not args.no_browser:
        open_browser_later(url)

    try:
        httpd.serve_forever(poll_interval=0.3)
    except KeyboardInterrupt:
        log('收到中断信号，退出')
    finally:
        try:
            httpd.server_close()
        except Exception:
            pass
        clear_instance()
        log('服务已停止')
    return 0


if __name__ == '__main__':
    sys.exit(main())
