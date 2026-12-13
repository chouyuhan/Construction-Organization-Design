# -*- coding: utf-8 -*-
"""从 docs/写作规范与事实基线.md 解析出结构化数据契约文件：
  data/project/project_facts.json   （ProjectFact）
  data/project/conflicts.json       （Conflict）
  data/standards/standards.json     （StandardRecord）
这样「写作基线」与「工作台数据」同源，避免两处维护不一致。
"""
import io, json, os, re, sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = os.path.join(ROOT, 'docs', '写作规范与事实基线.md')


def read():
    with io.open(SPEC, encoding='utf-8') as f:
        return f.read()


def table_after(text, marker):
    i = text.find(marker)
    if i < 0:
        return []
    lines = text[i:].split(chr(10))
    rows, started = [], False
    for ln in lines:
        s = ln.strip()
        if s.startswith('|'):
            cells = [c.strip() for c in s.strip('|').split('|')]
            if re.fullmatch(r'[-: ]+', ''.join(cells)):
                started = True
                continue
            if not started:
                header = cells
                continue
            rows.append(cells)
        elif started:
            break
    return rows


def build_facts(text):
    rows = table_after(text, '## 1. 工程事实基线')
    out = []
    for r in rows:
        if len(r) < 5 or not r[0].startswith('F-'):
            continue
        out.append(dict(
            id=r[0], name=r[1], value=r[2], unit=r[3], evidence=r[4],
            status='confirmed', source_agent='A01/A02', reviewed_by='人工确认（周宇瀚）',
        ))
    return out


def build_conflicts(text):
    rows = table_after(text, '## 2. 冲突清单与裁定')
    out = []
    for r in rows:
        if len(r) < 7 or not r[0].startswith('C-'):
            continue
        out.append(dict(
            id=r[0], description=r[1], source_a=r[2], source_b=r[3],
            severity=r[4], resolution=r[5], affected_chapters=r[6],
            status='resolved', decided_by='人工裁定（周宇瀚）',
        ))
    return out


def build_standards(text):
    rows = table_after(text, '## 3. 现行规范清单')
    out = []
    for r in rows:
        if len(r) < 4 or not r[0].startswith('S-'):
            continue
        out.append(dict(
            id=r[0], code=r[1], name=r[2], usage=r[3],
            validity='现行有效', official_source='住房和城乡建设部 / 国家标准化管理委员会',
            query_date='2026-12-13', clause='',
        ))
    return out


def main():
    text = read()
    facts = build_facts(text)
    conflicts = build_conflicts(text)
    standards = build_standards(text)
    os.makedirs(os.path.join(ROOT, 'data', 'project'), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'data', 'standards'), exist_ok=True)
    with io.open(os.path.join(ROOT, 'data', 'project', 'project_facts.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(project='同济大学新建综合楼区工程', generated_from='docs/写作规范与事实基线.md',
                       facts=facts), f, ensure_ascii=False, indent=1)
    with io.open(os.path.join(ROOT, 'data', 'project', 'conflicts.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(conflicts=conflicts), f, ensure_ascii=False, indent=1)
    with io.open(os.path.join(ROOT, 'data', 'standards', 'standards.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(standards=standards), f, ensure_ascii=False, indent=1)
    print('facts=%d conflicts=%d standards=%d' % (len(facts), len(conflicts), len(standards)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
