# -*- coding: utf-8 -*-
"""model + harness 的 Agent 运行时。

对应用户给的分层图（LAYER 1-6）：
  L1 上下文管理  build_context()      —— 按勾选 + 预算打包工程数据
  L2 工具系统    TOOLS / run_tool()   —— 事实 / 规范 / 冲突 / 章节 / 附件 五个真工具
  L3 执行编排    agent_loop()         —— 模型 → 工具 → 回填 → 再模型
  L4 状态与记忆  run record           —— 留痕写在 config_store.run_dir()
  L5 评估与观测  usage / elapsed_ms   —— 汇总成指标卡
  L6 约束与恢复  轮次 / 时长 / 降级     —— 上限与异常兜底

上游是 OpenAI 兼容接口（实测 https://agi.tongji.edu.cn/v1）：
  - 流式 SSE，delta.reasoning 是思考增量，delta.tool_calls 是工具调用增量
  - 思考开关只能用 reasoning_effort（none / low / medium / high）
  - 只接受图片，不接受 PDF 原文件（PDF 必须本地提取文字）
"""
import hashlib
import json
import re
import time
import urllib.error
import urllib.request

import config_store

# 执行上限（L6 约束与恢复）
MAX_ROUNDS = 6            # 模型↔工具循环轮数上限
MAX_ELAPSED_MS = 180000   # 单次请求总时长上限（3 分钟）
UPSTREAM_TIMEOUT = 90     # 单次上游连接/读取超时（秒）

# 上下文域（与前端左栏「输入工程」勾选项一一对应）
CONTEXT_DOMAINS = ('facts', 'conflicts', 'standards', 'schedule', 'chapters', 'attachments')

# LAYER 1-6 的中文名，供前端「工作流」视图展示
LAYERS = [
    ('L1', '上下文管理', '按勾选与预算打包工程事实、冲突裁定、规范清单、进度计划、章节与附件'),
    ('L2', '工具系统', '五个确定性工具：lookup_fact / lookup_standard / lookup_conflict / read_chapter / list_attachments'),
    ('L3', '执行编排', '模型请求 → 执行工具 → 回填结果 → 再请求，直到产出答案'),
    ('L4', '状态与记忆', '对话历史与 RunRecord 留痕落在 %APPDATA%\\ConstructionHarness\\runs\\'),
    ('L5', '评估与观测', '汇总 Token 用量、轮次与耗时，回传为评估指标卡'),
    ('L6', '约束与恢复', '轮次、时长、Token 上限与异常降级，避免无限循环'),
]

# --------------------------------------------------------------------------
# L2 工具系统
# --------------------------------------------------------------------------

TOOLS = [
    {
        'type': 'function',
        'function': {
            'name': 'lookup_fact',
            'description': '按编号查询工程事实基线（F-xxx）。返回参数、取值、单位与证据来源。',
            'parameters': {
                'type': 'object',
                'properties': {
                    'id': {'type': 'string', 'description': '事实编号，如 F-004'},
                },
                'required': ['id'],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'lookup_standard',
            'description': '按编号或标准号查询现行规范清单（S-xx）。返回名称、用途与有效性。',
            'parameters': {
                'type': 'object',
                'properties': {
                    'id': {'type': 'string', 'description': '规范编号如 S-01，或标准号如 GB/T 50502-2009'},
                },
                'required': ['id'],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'lookup_conflict',
            'description': '按编号查询冲突裁定记录（C-xxx）。返回来源 A/B、严重度与裁定结论。',
            'parameters': {
                'type': 'object',
                'properties': {
                    'id': {'type': 'string', 'description': '冲突编号，如 C-001'},
                },
                'required': ['id'],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'read_chapter',
            'description': '读取已写章节的正文（ch01..ch08 及其 6.x 小节）。返回标题与正文。',
            'parameters': {
                'type': 'object',
                'properties': {
                    'id': {'type': 'string', 'description': '章节标识，如 ch01 或 ch06_1'},
                },
                'required': ['id'],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'list_attachments',
            'description': '列出工程附件图件（附件1~5）。返回附件编号、名称与文件。',
            'parameters': {'type': 'object', 'properties': {}},
        },
    },
]

TOOL_NAMES = tuple(t['function']['name'] for t in TOOLS)


def _json_text(obj):
    return json.dumps(obj, ensure_ascii=False)


def run_tool(name, args, store):
    """执行一个工具，返回 (结果文本, 摘要)。结果文本回填给模型。"""
    args = args if isinstance(args, dict) else {}
    try:
        if name == 'lookup_fact':
            fid = str(args.get('id') or '').strip().upper()
            for f in (store.facts() or {}).get('facts', []):
                if str(f.get('id', '')).upper() == fid:
                    row = {
                        'id': f.get('id'), 'name': f.get('name'), 'value': f.get('value'),
                        'unit': f.get('unit'), 'evidence': f.get('evidence'),
                        'status': f.get('status'),
                    }
                    return _json_text(row), '%s %s' % (fid, f.get('name') or '')
            return _json_text({'error': '未找到事实 %s' % fid}), '未找到 %s' % fid

        if name == 'lookup_standard':
            sid = str(args.get('id') or '').strip()
            for s in (store.standards() or {}).get('standards', []):
                if str(s.get('id', '')).upper() == sid.upper() or \
                        sid.lower() in str(s.get('code', '')).lower():
                    row = {
                        'id': s.get('id'), 'code': s.get('code'), 'name': s.get('name'),
                        'usage': s.get('usage'), 'validity': s.get('validity'),
                    }
                    return _json_text(row), '%s %s' % (s.get('id'), s.get('name') or '')
            return _json_text({'error': '未找到规范 %s' % sid}), '未找到 %s' % sid

        if name == 'lookup_conflict':
            cid = str(args.get('id') or '').strip().upper()
            for c in (store.conflicts() or {}).get('conflicts', []):
                if str(c.get('id', '')).upper() == cid:
                    row = {
                        'id': c.get('id'), 'description': c.get('description'),
                        'source_a': c.get('source_a'), 'source_b': c.get('source_b'),
                        'severity': c.get('severity'), 'resolution': c.get('resolution'),
                        'affected_chapters': c.get('affected_chapters'),
                    }
                    return _json_text(row), '%s %s' % (cid, c.get('description') or '')
            return _json_text({'error': '未找到冲突 %s' % cid}), '未找到 %s' % cid

        if name == 'read_chapter':
            cid = str(args.get('id') or '').strip()
            detail = store.chapter_detail(cid)
            if not detail:
                return _json_text({'error': '未找到章节 %s' % cid}), '未找到 %s' % cid
            body = detail.get('markdown') or ''
            return _json_text({
                'id': detail.get('id'), 'title': detail.get('title'),
                'contribution': detail.get('contribution'),
                'agents': detail.get('agents'), 'words': detail.get('words'),
                'markdown': body[:6000],
            }), '%s《%s》' % (detail.get('id'), detail.get('title') or '')

        if name == 'list_attachments':
            items = store.attachments() or []
            rows = [{'group': a.get('group'), 'group_title': a.get('group_title'),
                     'title': a.get('title'), 'file': a.get('name')} for a in items]
            groups = []
            for a in items:
                g = a.get('group')
                if g and g not in groups:
                    groups.append(g)
            return _json_text({'groups': groups, 'files': rows[:60]}), '%d 个附件文件' % len(rows)

        return _json_text({'error': '未知工具 %s' % name}), '未知工具'
    except Exception as exc:
        return _json_text({'error': '工具执行异常：%s' % exc}), '工具异常'


# --------------------------------------------------------------------------
# L1 上下文管理
# --------------------------------------------------------------------------

def _fact_lines(store):
    out = []
    for f in (store.facts() or {}).get('facts', []):
        out.append('[%s] %s = %s %s（证据：%s）' % (
            f.get('id'), f.get('name'), f.get('value'), f.get('unit') or '', f.get('evidence') or ''))
    return out


def _conflict_lines(store):
    out = []
    for c in (store.conflicts() or {}).get('conflicts', []):
        out.append('[%s] %s｜A:%s｜B:%s｜严重度:%s｜裁定:%s' % (
            c.get('id'), c.get('description'), c.get('source_a'), c.get('source_b'),
            c.get('severity'), c.get('resolution')))
    return out


def _standard_lines(store):
    out = []
    for s in (store.standards() or {}).get('standards', []):
        out.append('[%s] %s《%s》｜用途:%s｜%s' % (
            s.get('id'), s.get('code'), s.get('name'), s.get('usage'), s.get('validity')))
    return out


def _schedule_lines(store):
    sched = store.schedule() or {}
    items = sched.get('items') or []
    out = ['总工期 %s 日历天（%s 至 %s，共 %s 周）' % (
        sched.get('total_days'), sched.get('start'), sched.get('finish'), sched.get('total_weeks'))]
    for it in items[:80]:
        out.append('第%s周-%s周 %s（%s）%s' % (
            it.get('start_week'), it.get('end_week'), it.get('name'),
            it.get('part'), '【关键线路】' if it.get('critical') else ''))
    return out


def _chapter_lines(store):
    out = []
    for ch in store.chapters() or []:
        detail = store.chapter_detail(ch.get('id')) or {}
        body = (detail.get('markdown') or '').replace('\n', ' ')
        out.append('[%s] %s（%s 字，贡献 %s）%s' % (
            ch.get('id'), ch.get('title'), ch.get('words'),
            ch.get('contribution') or '—', body[:900]))
    return out


def _attachment_lines(store):
    out = []
    for a in store.attachments() or []:
        out.append('%s：%s（%s）' % (a.get('group_title'), a.get('title'), a.get('path')))
    return out


_BUILDERS = {
    'facts': ('工程事实基线', _fact_lines),
    'conflicts': ('冲突裁定记录', _conflict_lines),
    'standards': ('现行规范清单', _standard_lines),
    'schedule': ('施工进度计划', _schedule_lines),
    'chapters': ('已有章节正文', _chapter_lines),
    'attachments': ('附件图件清单', _attachment_lines),
}


def build_context(selection, uploads, budget, store):
    """按勾选的域打包上下文，返回 (文本, 实际来源列表)。

    优先级：事实 → 冲突 → 规范 → 进度 → 附件 → 章节（正文最长，最后放）。
    超出预算时从末尾裁剪，并在末尾明确告知模型已截断。
    """
    selection = [d for d in (selection or []) if d in CONTEXT_DOMAINS]
    if not selection:
        selection = ['facts', 'conflicts', 'standards']
    budget = int(budget or 120000)
    if budget < 2000:
        budget = 2000

    blocks = []
    used = []
    for domain in ('facts', 'conflicts', 'standards', 'schedule', 'attachments', 'chapters'):
        if domain not in selection:
            continue
        title, builder = _BUILDERS[domain]
        try:
            lines = builder(store)
        except Exception:
            lines = []
        if not lines:
            continue
        blocks.append('## %s\n%s' % (title, '\n'.join(lines)))
        used.append(domain)

    for up in (uploads or []):
        kind = up.get('kind')
        name = up.get('name') or '上传件'
        if kind == 'image':
            blocks.append('## 上传图片：%s\n（图片已作为多模态输入随本消息发送，见下方 image 部件）' % name)
        elif kind == 'pdf':
            blocks.append('## 上传 PDF：%s\n%s' % (name, up.get('text') or '（未提取到文字）'))
        elif kind == 'dwg':
            blocks.append('## 上传 DWG：%s\n（已登记，未解析，不含可用内容）' % name)
        elif kind == 'text':
            blocks.append('## 上传文本：%s\n%s' % (name, up.get('text') or ''))
        used.append('upload:' + kind)

    text = '\n\n'.join(blocks)
    truncated = False
    if len(text) > budget:
        text = text[:budget]
        truncated = True
    if truncated:
        text += '\n\n（上下文已按预算截断，后续内容未提供。）'
    return text, used


def system_prompt():
    """系统提示词：取自 docs/写作规范与事实基线.md 的硬约束。"""
    return (
        '你是「施工组织设计文本生成 DSHA」的专业编制助手，服务于同济大学新建综合楼区工程的《施工组织设计》。\n'
        '\n'
        '硬约束（违反即为错误）：\n'
        '1. 只能使用上下文中的已确认工程事实（编号 F-xxx）、冲突裁定结论（C-xxx）与现行规范（S-xx）；'
        '不得自行编造或改动数值，缺少依据时明确写「待补」并说明缺什么。\n'
        '2. 引用工程参数时必须带编号，如「基坑开挖深度 5.00 m（F-009）」。\n'
        '3. 冲突一律采用裁定结论（C-001 ~ C-009），不得同时出现两种口径。\n'
        '4. 规范只引用现行版本；已废止版本仅可在「编制依据」中说明其已被替代、不再执行。\n'
        '5. 标题层级最多三级；每节开头写贡献标注「> 贡献标注：[H+A] 人机协同 —— …」。\n'
        '6. 不得输出 TODO、待补占位段落、#### 及更深标题、HTML 标签。\n'
        '7. 需要工程事实或规范细节时，先调用工具查询，不要凭记忆作答。\n'
        '\n'
        '输出要求：\n'
        '- 用简体中文；结构化正文，可用 Markdown 标题与表格。\n'
        '- 先给结论，再给依据与计算过程。\n'
        '- 涉及计算时写明公式与取值来源。'
    )


# --------------------------------------------------------------------------
# L3 执行编排（含上游 SSE 解析）
# --------------------------------------------------------------------------

def _endpoint(cfg):
    url = (cfg.get('url') or '').strip().rstrip('/')
    if not url:
        return ''
    if url.endswith('/chat/completions'):
        return url
    return url + '/chat/completions'


def _upstream_request(cfg, payload):
    """发起一次上游请求，返回 urllib 的 HTTPResponse。"""
    req = urllib.request.Request(
        _endpoint(cfg),
        data=json.dumps(payload, ensure_ascii=False).encode('utf-8'),
        headers={
            'Content-Type': 'application/json; charset=utf-8',
            'Authorization': 'Bearer %s' % (cfg.get('key') or ''),
            'Accept': 'text/event-stream',
        },
        method='POST',
    )
    return urllib.request.urlopen(req, timeout=UPSTREAM_TIMEOUT)


def _iter_sse(resp):
    """逐行解析上游 SSE，返回 (事件类型, 数据对象)。"""
    for raw in resp:
        line = raw.decode('utf-8', 'replace').strip()
        if not line or not line.startswith('data:'):
            continue
        data = line[5:].strip()
        if not data or data == '[DONE]':
            continue
        try:
            yield json.loads(data)
        except Exception:
            continue


def _accumulate_tool_calls(chunks):
    """把流式 tool_calls 分片拼成完整调用列表。

    chunks 是扁平的分片列表，每片形如
    {'id':..., 'index':0, 'function': {'name':..., 'arguments':...}}。
    """
    calls = {}
    for tc in (chunks or []):
        if not isinstance(tc, dict):
            continue
        idx = tc.get('index', 0)
        slot = calls.setdefault(idx, {'id': '', 'type': 'function', 'function': {'name': '', 'arguments': ''}})
        if tc.get('id'):
            slot['id'] = tc['id']
        if tc.get('type'):
            slot['type'] = tc['type']
        fn = tc.get('function') or {}
        if fn.get('name'):
            slot['function']['name'] = fn['name']
        if fn.get('arguments'):
            slot['function']['arguments'] += fn['arguments']
    return [calls[k] for k in sorted(calls)]


def _parse_args(raw):
    try:
        obj = json.loads(raw or '{}')
        return obj if isinstance(obj, dict) else {}
    except Exception:
        return {}


def _build_messages(question, history, context_text, uploads, cfg):
    """组装首轮消息：历史 + 上下文 + 用户问题（含图片部件）。"""
    msgs = [{'role': 'system', 'content': system_prompt()}]
    for h in (history or [])[-6:]:
        role = h.get('role')
        if role in ('user', 'assistant') and h.get('content'):
            msgs.append({'role': role, 'content': h['content']})

    parts = []
    if context_text:
        parts.append('以下是本工程的工程数据上下文：\n\n' + context_text)

    user_text = question or ''
    images = []
    if cfg.get('image_recognition', True):
        for up in (uploads or []):
            if up.get('kind') == 'image' and up.get('data_url'):
                images.append(up['data_url'])
    if images:
        content = [{'type': 'text', 'text': user_text or '请识别并说明这些图片。'}]
        for url in images:
            content.append({'type': 'image_url', 'image_url': {'url': url}})
        msgs.append({'role': 'user', 'content': content})
    else:
        msgs.append({'role': 'user', 'content': (parts and (parts[0] + '\n\n' + user_text)) or user_text})
    return msgs


def agent_loop(question, history, cfg, uploads, store, run_id=None):
    """Agent 主循环，逐条 yield 归一化事件。

    事件类型：status / thinking / tool_call / tool_result / delta / done / error
    """
    started = time.time()
    deadline = started + MAX_ELAPSED_MS / 1000.0
    run_id = run_id or config_store.new_run_id()
    steps = []
    tool_calls_log = []
    usage = {'prompt_tokens': 0, 'completion_tokens': 0, 'reasoning_tokens': 0, 'total_tokens': 0}
    total_content = []

    def stamp():
        return time.strftime('%Y-%m-%d %H:%M:%S')

    try:
        context_text, used_sources = build_context(
            [d for d in (cfg.get('selection') or [])] if isinstance(cfg.get('selection'), list) else [],
            uploads, cfg.get('context_budget'), store)
    except Exception as exc:
        context_text, used_sources = '', []
        yield {'type': 'error', 'message': '上下文打包失败：%s' % exc}

    yield {'type': 'status', 'stage': 'L1', 'message': '上下文管理：已打包 %s（%d 字）' % (
        '、'.join(used_sources) or '无', len(context_text))}

    msgs = _build_messages(question, history, context_text, uploads, cfg)

    yield {'type': 'status', 'stage': 'L2', 'message': '工具系统：%d 个工具就绪（%s）' % (
        len(TOOLS), '、'.join(TOOL_NAMES))}

    sys_hash = hashlib.sha256(system_prompt().encode('utf-8')).hexdigest()
    record = {
        'run_id': run_id,
        'project': getattr(store, 'project', '') or '',
        'started_at': stamp(),
        'finished_at': '',
        'model': {
            'name': cfg.get('name'), 'url': cfg.get('url'),
            'reasoning_effort': cfg.get('reasoning_effort'),
            'max_output': cfg.get('max_output'),
        },
        'prompt': {
            'system_sha256': sys_hash,
            'user': config_store.scrub(question, 4000),
            'context_sources': used_sources,
            'context_chars': len(context_text),
        },
        'steps': steps,
        'tool_calls': tool_calls_log,
        'usage': usage,
        'elapsed_ms': 0,
        'error': None,
    }

    round_no = 0
    try:
        while round_no < MAX_ROUNDS:
            round_no += 1
            if time.time() > deadline:
                yield {'type': 'status', 'stage': 'L6', 'message': '约束与恢复：已达总时长上限，提前收敛'}
                break

            yield {'type': 'status', 'stage': 'L3', 'message': '执行编排：第 %d 轮请求模型（%s）' % (
                round_no, cfg.get('name'))}

            payload = {
                'model': cfg.get('name'),
                'messages': msgs,
                'stream': True,
                'max_tokens': int(cfg.get('max_output') or 8192),
                'reasoning_effort': cfg.get('reasoning_effort') or 'medium',
            }
            if cfg.get('text_recognition', True):
                payload['tools'] = TOOLS
                payload['tool_choice'] = 'auto'

            reasoning_parts = []
            content_parts = []
            tool_chunks = []
            round_usage = {}

            try:
                resp = _upstream_request(cfg, payload)
            except urllib.error.HTTPError as exc:
                detail = ''
                try:
                    detail = exc.read().decode('utf-8', 'replace')[:400]
                except Exception:
                    pass
                record['error'] = '上游 HTTP %s %s' % (exc.code, detail)
                yield {'type': 'error', 'message': '上游返回 HTTP %s：%s' % (exc.code, detail[:200])}
                break
            except Exception as exc:
                record['error'] = '上游连接失败：%s' % exc
                yield {'type': 'error', 'message': '无法连接模型端点：%s' % exc}
                break

            try:
                for evt in _iter_sse(resp):
                    choices = evt.get('choices') or []
                    if not choices:
                        u = evt.get('usage')
                        if isinstance(u, dict):
                            round_usage = u
                        continue
                    delta = choices[0].get('delta') or {}
                    if delta.get('reasoning'):
                        text = delta['reasoning']
                        reasoning_parts.append(text)
                        yield {'type': 'thinking', 'text': text}
                    if delta.get('content'):
                        text = delta['content']
                        content_parts.append(text)
                        total_content.append(text)
                        yield {'type': 'delta', 'text': text}
                    if delta.get('tool_calls'):
                        tool_chunks.extend(delta['tool_calls'])
                    u = evt.get('usage')
                    if isinstance(u, dict):
                        round_usage = u
            except Exception as exc:
                record['error'] = '流式读取中断：%s' % exc
                yield {'type': 'error', 'message': '流式读取中断：%s' % exc}
            finally:
                try:
                    resp.close()
                except Exception:
                    pass

            for key in ('prompt_tokens', 'completion_tokens', 'total_tokens'):
                try:
                    usage[key] = max(usage.get(key, 0), int(round_usage.get(key, 0) or 0))
                except Exception:
                    pass
            try:
                usage['reasoning_tokens'] = max(
                    usage.get('reasoning_tokens', 0),
                    int((round_usage.get('completion_tokens_details') or {}).get('reasoning_tokens', 0) or 0))
            except Exception:
                pass

            calls = _accumulate_tool_calls(tool_chunks)
            content = ''.join(content_parts)

            if not calls:
                if content:
                    msgs.append({'role': 'assistant', 'content': content})
                break

            msgs.append({
                'role': 'assistant',
                'content': content or '（正在调用工具）',
                'tool_calls': calls,
            })

            for call in calls:
                fname = (call.get('function') or {}).get('name') or ''
                fargs = _parse_args((call.get('function') or {}).get('arguments'))
                step_started = time.time()
                yield {'type': 'tool_call', 'name': fname, 'args': fargs}

                if fname not in TOOL_NAMES:
                    result_text = _json_text({'error': '未注册的工具 %s' % fname})
                    summary = '未知工具'
                else:
                    result_text, summary = run_tool(fname, fargs, store)

                duration = int((time.time() - step_started) * 1000)
                steps.append({
                    'i': len(steps) + 1,
                    'kind': 'tool',
                    'name': fname,
                    'args': config_store.scrub(_json_text(fargs), 300),
                    'result_preview': config_store.scrub(result_text, 600),
                    'duration_ms': duration,
                    'at': stamp(),
                })
                tool_calls_log.append({
                    'name': fname, 'args': fargs,
                    'summary': summary, 'duration_ms': duration, 'at': stamp(),
                })
                yield {'type': 'tool_result', 'name': fname, 'summary': summary,
                       'duration_ms': duration}
                msgs.append({
                    'role': 'tool',
                    'tool_call_id': call.get('id') or '',
                    'content': result_text,
                })

    finally:
        elapsed = int((time.time() - started) * 1000)
        record['finished_at'] = stamp()
        record['elapsed_ms'] = elapsed
        record['usage'] = usage
        record['rounds'] = round_no
        try:
            config_store.write_run_record(record)
        except Exception:
            pass

    yield {
        'type': 'done',
        'run_id': run_id,
        'usage': usage,
        'elapsed_ms': elapsed,
        'rounds': round_no,
        'steps': len(steps),
        'tools': len(tool_calls_log),
        'content': ''.join(total_content),
    }
