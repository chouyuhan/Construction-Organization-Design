# -*- coding: utf-8 -*-
"""施工组织设计文本质量校验（L1 结构校验 + L2 一致性校验）。

用法：python tools/qa_check.py [--root ROOT] [--json OUT]
输出：qa/qa_report.json + 控制台摘要
"""
import argparse, io, json, os, re, sys, glob

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


CHAPTERS = [
    ("ch01", "第1章 编制依据", 1500),
    ("ch02", "第2章 工程概况", 2500),
    ("ch03", "第3章 施工部署", 4000),
    ("ch04", "第4章 施工进度计划", 2500),
    ("ch05", "第5章 施工准备与资源配置计划", 2500),
    ("ch06_1_基坑支护", "6.1 基坑支护施工", 3500),
    ("ch06_2_主体框架", "6.2 主体结构框架施工", 4000),
    ("ch06_3_砌体", "6.3 砌体框架分隔墙施工", 2000),
    ("ch06_4_垂直运输与脚手架", "6.4 垂直运输机械与脚手架", 3000),
    ("ch07", "第7章 施工现场平面布置", 2000),
    ("ch08", "第8章 主要施工管理计划", 3000),
]

FORBIDDEN = [
    (r"TODO|TBD|待补|此处略|略$", "占位符", "error"),
    (r"^####", "使用了 #### 及更深标题", "error"),
    (r"<(div|span|p|br|table|font)\b", "正文含 HTML 标签", "warn"),
    (r"GB\s*50204[-—]2002|JGJ\s*130[-—]2001|GB\s*50202[-—]2002|GB\s*50007[-—]2002", "引用已废止规范", "error"),
    (r"φ\s*51\s*[×x]\s*3\.5", "脚手架钢管仍用 Φ51×3.5（应为 Φ48.3×3.6）", "error"),
    (r"5\.45\s*m\s*深|基坑深\s*5\.45", "基坑深度误写 5.45 m（应为 5.00 m）", "error"),
    (r"外脚手架[^。]{0,20}仅[^。]{0,10}落地式", "外脚手架形式与 C-003 裁定冲突", "warn"),
    (r"现场宿舍|布置宿舍|生活区设在现场", "与 C-004（场内不设宿舍）冲突", "error"),
]

def han_count(t):
    return len(re.findall(r"[\u4e00-\u9fff]", t))

def load(p):
    with io.open(p, encoding='utf-8') as f:
        return f.read()

def parse_front(t):
    m = re.match(r'^---\n(.*?)\n---\n', t, re.S)
    if not m:
        return None, t
    fm = {}
    for line in m.group(1).splitlines():
        if ':' in line:
            k, v = line.split(':', 1)
            fm[k.strip()] = v.strip()
    return fm, t[m.end():]

def check_chapter(root, key, title, min_words):
    path = os.path.join(root, 'chapters', key + '.md')
    r = dict(id=key, title=title, path=os.path.relpath(path, root), exists=False,
             words=0, min_words=min_words, sections=[], issues=[], figures=[], tables=[])
    if not os.path.exists(path):
        r['issues'].append(dict(level='error', rule='missing-file', detail='章节文件不存在'))
        return r
    r['exists'] = True
    t = load(path)
    fm, body = parse_front(t)
    r['frontmatter'] = fm
    if fm is None:
        r['issues'].append(dict(level='error', rule='front-matter', detail='缺少 front-matter'))
    else:
        for k in ('chapter', 'title', 'contribution', 'agents', 'skills', 'run_id'):
            if k not in fm:
                r['issues'].append(dict(level='error', rule='front-matter', detail='缺少字段 ' + k))
    r['words'] = han_count(body)
    if r['words'] < min_words:
        r['issues'].append(dict(level='warn', rule='word-count',
                                detail='汉字数 %d < 要求 %d' % (r['words'], min_words)))
    secs = re.findall(r'^(#{1,3})\s+(.+)$', body, re.M)
    r['sections'] = [dict(level=len(h), title=s.strip()) for h, s in secs]
    # 贡献标注：每个 ## 节后应有一行 > 贡献标注
    for m in re.finditer(r'^(##\s+.+)$', body, re.M):
        seg = body[m.end():m.end() + 400]
        if '贡献标注' not in seg:
            r['issues'].append(dict(level='warn', rule='contribution-tag',
                                    detail='节「%s」缺少贡献标注' % m.group(1).strip()))
    body_lines = body.split(chr(10))
    for pat, name, lvl in FORBIDDEN:
        for m in re.finditer(pat, body, re.M):
            line = body[:m.start()].count(chr(10)) + 1
            ctx = body_lines[line - 1] if 0 <= line - 1 < len(body_lines) else ''
            # 白名单：明确声明「已废止 / 由 XX 替代」的句子属合规表述，不算违规引用
            if name == '引用已废止规范' and re.search(r'废止|替代|作废|不再执行', ctx):
                continue
            r['issues'].append(dict(level=lvl, rule=name, detail='第 %d 行：%s' % (line, m.group(0)[:40])))
    r['figures'] = re.findall(r'!\[([^\]]*)\]\(([^)]+)\)', body)
    for alt, src in r['figures']:
        if src.startswith('http'):
            continue
        fp = os.path.normpath(os.path.join(os.path.dirname(path), src.split('#')[0]))
        if not os.path.exists(fp):
            r['issues'].append(dict(level='error', rule='figure-missing', detail='图不存在：%s' % src))
    r['tables'] = re.findall(r'^表\s*[0-9]+-[0-9]+\s+.+$', body, re.M)
    return r

def check_globals(root, chs):
    issues = []
    text = ''
    for c in chs:
        p = os.path.join(root, c['path'])
        if os.path.exists(p):
            text += load(p) + chr(10)
    # 全局口径一致性
    checks = [
        (r'430\s*日历天|430\s*d', '总工期 430 日历天', 'warn'),
        (r'90\.7', '基坑外包尺寸 90.7 m', 'warn'),
        (r'48\.3\s*[×x]\s*3\.6', '脚手架钢管 Φ48.3×3.6', 'warn'),
        (r'ST70/27', '塔吊型号 ST70/27', 'warn'),
    ]
    for pat, name, lvl in checks:
        if not re.search(pat, text):
            issues.append(dict(level=lvl, rule='global-consistency', detail='全篇未出现：' + name))
    return issues

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument('--json', default=None)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    chs = [check_chapter(root, k, t, w) for k, t, w in CHAPTERS]
    glob_issues = check_globals(root, chs)
    total_words = sum(c['words'] for c in chs)
    n_err = sum(1 for c in chs for i in c['issues'] if i['level'] == 'error') + \
            sum(1 for i in glob_issues if i['level'] == 'error')
    n_warn = sum(1 for c in chs for i in c['issues'] if i['level'] == 'warn') + \
             sum(1 for i in glob_issues if i['level'] == 'warn')
    report = dict(
        generated_by='tools/qa_check.py',
        chapter_count=len(chs),
        chapters_present=sum(1 for c in chs if c['exists']),
        total_words=total_words,
        errors=n_err,
        warnings=n_warn,
        passed=(n_err == 0),
        chapters=chs,
        global_issues=glob_issues,
    )
    out = a.json or os.path.join(root, 'qa', 'qa_report.json')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with io.open(out, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print('章节 %d/%d  汉字 %d  错误 %d  警告 %d  结论：%s' % (
        report['chapters_present'], report['chapter_count'], total_words, n_err, n_warn,
        'PASS' if report['passed'] else 'FAIL'))
    for c in chs:
        if not c['exists']:
            print('  [缺失] %s' % c['path'])
            continue
        print('  %-32s %6d 字  %d 节  %d 图  %d 表  %d 问题' % (
            c['id'], c['words'], len(c['sections']), len(c['figures']), len(c['tables']), len(c['issues'])))
        for i in c['issues'][:6]:
            print('      - [%s] %s：%s' % (i['level'], i['rule'], i['detail']))
    for i in glob_issues:
        print('  [全局][%s] %s：%s' % (i['level'], i['rule'], i['detail']))
    return 0 if report['passed'] else 1

if __name__ == '__main__':
    sys.exit(main())
