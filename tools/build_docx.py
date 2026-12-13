# -*- coding: utf-8 -*-
"""将 chapters/*.md 组装为《施工组织设计》Word 文档（含封面、目录域、正文、附件）。

用法：python tools/build_docx.py [--root ROOT] [--out PATH]
"""
import argparse, io, os, re, sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

CHAPTER_FILES = [
    ("ch01", "第1章 编制依据"),
    ("ch02", "第2章 工程概况"),
    ("ch03", "第3章 施工部署"),
    ("ch04", "第4章 施工进度计划"),
    ("ch05", "第5章 施工准备与资源配置计划"),
    ("ch06_1_基坑支护", None),
    ("ch06_2_主体框架", None),
    ("ch06_3_砌体", None),
    ("ch06_4_垂直运输与脚手架", None),
    ("ch07", "第7章 施工现场平面布置"),
    ("ch08", "第8章 主要施工管理计划"),
]

def set_cn_font(run, name='宋体', size=12, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rpr.append(rf)
    rf.set(qn('w:eastAsia'), name)
    rf.set(qn('w:ascii'), 'Times New Roman')
    rf.set(qn('w:hAnsi'), 'Times New Roman')

def para(doc, text='', size=12, bold=False, align=None, first_indent=True,
         space_before=0, space_after=0, line=1.5, font='宋体', color=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = line
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if first_indent:
        pf.first_line_indent = Pt(size * 2)
    if align is not None:
        p.alignment = align
    if text:
        r = p.add_run(text)
        set_cn_font(r, font, size, bold, color)
    return p

def shade(p, hexcolor='F2F2F2'):
    pPr = p._p.get_or_add_pPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear')
    sh.set(qn('w:color'), 'auto')
    sh.set(qn('w:fill'), hexcolor)
    pPr.append(sh)

INLINE = re.compile(r'\*\*(.+?)\*\*|`([^`]+)`')

def add_rich(p, text, size=12, font='宋体', base_bold=False):
    pos = 0
    for m in INLINE.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()])
            set_cn_font(r, font, size, base_bold)
        if m.group(1) is not None:
            r = p.add_run(m.group(1))
            set_cn_font(r, font, size, True)
        else:
            r = p.add_run(m.group(2))
            r.font.name = 'Consolas'
            r.font.size = Pt(size - 1)
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:])
        set_cn_font(r, font, size, base_bold)

def add_heading(doc, text, level):
    sizes = {1: 18, 2: 15, 3: 13}
    aligns = {1: WD_ALIGN_PARAGRAPH.CENTER, 2: WD_ALIGN_PARAGRAPH.LEFT, 3: WD_ALIGN_PARAGRAPH.LEFT}
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(12 if level <= 2 else 6)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.5
    pf.keep_with_next = True
    p.alignment = aligns.get(level, WD_ALIGN_PARAGRAPH.LEFT)
    r = p.add_run(text)
    set_cn_font(r, '黑体', sizes.get(level, 12), True)
    if level == 1:
        p.style = doc.styles['Heading 1']
    elif level == 2:
        p.style = doc.styles['Heading 2']
    else:
        p.style = doc.styles['Heading 3']
    return p

def add_table(doc, rows):
    ncol = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=ncol)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j in range(ncol):
            cell = t.cell(i, j)
            cell.text = ''
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (i == 0 or j > 0) else WD_ALIGN_PARAGRAPH.LEFT
            txt = row[j] if j < len(row) else ''
            add_rich(p, txt, size=9, base_bold=(i == 0))
    return t

def add_figure(doc, root, alt, src):
    cand = [os.path.normpath(os.path.join(root, 'chapters', src)),
            os.path.normpath(os.path.join(root, src))]
    path = next((p for p in cand if os.path.exists(p)), None)
    if path is None:
        para(doc, '[缺图：%s]' % src, size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Cm(15.5))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    r = cap.add_run(alt or '')
    set_cn_font(r, '宋体', 10.5, True)

def split_table(lines, i):
    rows = []
    while i < len(lines) and lines[i].strip().startswith('|'):
        raw = lines[i].strip().strip('|')
        cells = [c.strip() for c in raw.split('|')]
        if not re.fullmatch(r'[-: ]+', ''.join(cells)):
            rows.append(cells)
        i += 1
    return rows, i

def render_md(doc, root, body):
    lines = body.split(chr(10))
    i = 0
    pending_table_title = None
    while i < len(lines):
        line = lines[i].rstrip()
        s = line.strip()
        if not s:
            i += 1
            continue
        m = re.match(r'^(#{1,4})\s+(.+)$', s)
        if m:
            lvl = len(m.group(1))
            add_heading(doc, m.group(2).strip(), min(lvl, 3))
            i += 1
            continue
        if s.startswith('!['):
            mm = re.match(r'!\[([^\]]*)\]\(([^)]+)\)', s)
            if mm:
                add_figure(doc, root, mm.group(1), mm.group(2))
            i += 1
            continue
        if s.startswith('|'):
            rows, i = split_table(lines, i)
            if pending_table_title:
                tp = doc.add_paragraph()
                tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                tp.paragraph_format.space_before = Pt(8)
                tp.paragraph_format.space_after = Pt(2)
                tr = tp.add_run(pending_table_title)
                set_cn_font(tr, '宋体', 10.5, True)
                pending_table_title = None
            add_table(doc, rows)
            para(doc, '', size=6, first_indent=False)
            continue
        if re.match(r'^表\s*[0-9]+[-–][0-9]+', s):
            pending_table_title = s
            i += 1
            continue
        if s.startswith('>'):
            txt = s.lstrip('> ').strip()
            if txt:
                p = para(doc, '', size=9, first_indent=False, line=1.15)
                add_rich(p, txt, size=9, font='楷体')
                shade(p, 'F2F2F2')
            i += 1
            continue
        if re.match(r'^[-*]\s+', s):
            p = para(doc, '', size=12, first_indent=False)
            p.paragraph_format.left_indent = Pt(24)
            p.paragraph_format.first_line_indent = Pt(-12)
            add_rich(p, '· ' + re.sub(r'^[-*]\s+', '', s))
            i += 1
            continue
        if re.match(r'^\d+[.、]\s*', s):
            p = para(doc, '', size=12, first_indent=False)
            p.paragraph_format.left_indent = Pt(24)
            p.paragraph_format.first_line_indent = Pt(-24)
            add_rich(p, s)
            i += 1
            continue
        if s.startswith('---'):
            i += 1
            continue
        p = para(doc, '', size=12)
        add_rich(p, s)
        i += 1

def read_chapter(root, key):
    p = os.path.join(root, 'chapters', key + '.md')
    if not os.path.exists(p):
        return None
    with io.open(p, encoding='utf-8') as f:
        t = f.read()
    m = re.match(r'^---\n.*?\n---\n', t, re.S)
    return t[m.end():] if m else t

def add_toc(doc):
    p = doc.add_paragraph()
    r = p.add_run()
    fld = OxmlElement('w:fldChar'); fld.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText'); instr.set(qn('xml:space'), 'preserve')
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'
    sep = OxmlElement('w:fldChar'); sep.set(qn('w:fldCharType'), 'separate')
    txt = OxmlElement('w:t'); txt.text = '（在 Word 中按 F9 更新目录）'
    end = OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'), 'end')
    r._r.append(fld); r._r.append(instr); r._r.append(sep); r._r.append(txt); r._r.append(end)

def build(root, out):
    doc = Document()
    st = doc.styles['Normal']
    st.font.name = '宋体'
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    for s in doc.sections:
        s.page_width = Cm(21.0); s.page_height = Cm(29.7)
        s.left_margin = Cm(3.0); s.right_margin = Cm(2.5)
        s.top_margin = Cm(2.5); s.bottom_margin = Cm(2.5)
    # 封面
    for _ in range(4):
        para(doc, '', first_indent=False)
    p = para(doc, '同济大学新建综合楼区工程', size=26, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False, font='黑体')
    p = para(doc, '施工组织设计', size=36, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False, font='黑体')
    para(doc, '', first_indent=False)
    para(doc, '（依据 GB/T 50502-2009《建筑施工组织设计规范》编制）', size=14,
         align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False)
    for _ in range(6):
        para(doc, '', first_indent=False)
    for line in ['编制单位：同济大学 智能建造解决方案Ⅰ 课程组',
                 '编制方式：Agent 工作流辅助编制（Harness 架构）',
                 '版    本：V1.0',
                 '编制日期：2026 年 12 月']:
        para(doc, line, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False)
    doc.add_page_break()
    # 目录
    p = para(doc, '目　　录', size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
             first_indent=False, font='黑体')
    add_toc(doc)
    doc.add_page_break()
    # 正文
    n = 0
    for key, _title in CHAPTER_FILES:
        body = read_chapter(root, key)
        if body is None:
            print('  [警告] 缺少 %s' % key)
            continue
        n += 1
        render_md(doc, root, body)
        if key in ('ch05', 'ch06_4_垂直运输与脚手架'):
            doc.add_page_break()
    # 附件
    doc.add_page_break()
    para(doc, '附　　件', size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
         first_indent=False, font='黑体')
    annex = [
        ('附件 1  基坑支护结构设计方案图', [('attachments/annex1/fig6-1.png', '附图 1-1  基坑支护结构平面布置图'),
                                            ('attachments/annex1/fig6-2.png', '附图 1-2  基坑支护结构剖面图（1-1 剖面）')]),
        ('附件 2  楼面模板支架设计计算书及剖面图', [('attachments/annex2/fig6-3.png', '附图 2-1  楼面模板支架剖面图'),
                                                    ('attachments/annex2/fig6-4.png', '附图 2-2  梁柱节点模板构造图')]),
        ('附件 3  外脚手架布置图', [('attachments/annex3/fig6-5.png', '附图 3-1  外脚手架平面布置图'),
                                     ('attachments/annex3/fig6-6.png', '附图 3-2  外脚手架剖面图')]),
        ('附件 4  施工进度计划表', [('attachments/annex4/fig4-1.png', '附图 4-1  施工总进度计划横道图'),
                                     ('attachments/annex4/fig4-2.png', '附图 4-2  劳动力动态曲线')]),
        ('附件 5  施工现场平面布置图', [('attachments/annex5/fig7-1.png', '附图 5-1  施工现场平面布置图')]),
    ]
    for title, figs in annex:
        para(doc, title, size=15, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
             first_indent=False, font='黑体', space_before=12)
        if title.startswith('附件 2'):
            calc = os.path.join(root, 'docs', '模板支架计算书.md')
            if os.path.exists(calc):
                with io.open(calc, encoding='utf-8') as f:
                    body = f.read()
                # 附件标题已由 build_docx 给出，去掉计算书自身的同名一级标题
                body = re.sub(r'^#\s+[^\n]+\n', '', body, count=1)
                render_md(doc, root, body)
                doc.add_page_break()
        for src, cap in figs:
            add_figure(doc, root, cap, src)
        doc.add_page_break()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    doc.save(out)
    return n, out

def build_report(root, out):
    """把 chapters/report_agent.md 组装为《Agent 工作流使用报告》。"""
    doc = Document()
    st = doc.styles['Normal']
    st.font.name = '宋体'
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    for s in doc.sections:
        s.page_width = Cm(21.0); s.page_height = Cm(29.7)
        s.left_margin = Cm(3.0); s.right_margin = Cm(2.5)
        s.top_margin = Cm(2.5); s.bottom_margin = Cm(2.5)
    for _ in range(4):
        para(doc, '', first_indent=False)
    para(doc, 'Agent 工作流使用报告', size=26, bold=True,
         align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False, font='黑体')
    para(doc, '', first_indent=False)
    para(doc, '—— 施工组织设计编制中的 Harness 架构实践', size=14,
         align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False)
    for _ in range(6):
        para(doc, '', first_indent=False)
    for line in ['课程：智能建造解决方案Ⅰ',
                 '交付物：作业一 材料二（Agent 工作流使用报告）',
                 '开发环境：DeepSeek Harness + DeepSeek-V4.1-Flash',
                 '版    本：V1.0',
                 '编制日期：2026 年 12 月']:
        para(doc, line, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False)
    doc.add_page_break()
    para(doc, '目　　录', size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
         first_indent=False, font='黑体')
    add_toc(doc)
    doc.add_page_break()
    body = read_chapter(root, 'report_agent')
    if body is None:
        raise SystemExit('缺少 chapters/report_agent.md')
    # 去掉正文首个一级标题（封面已给出题目）
    body = re.sub(r'^#\s+[^\n]+\n', '', body, count=1)
    render_md(doc, root, body)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    doc.save(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument('--out', default=None)
    ap.add_argument('--report', action='store_true', help='生成 Agent 工作流使用报告')
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    if a.report:
        out = a.out or os.path.join(root, 'deliverables', 'Agent工作流使用报告.docx')
        path = build_report(root, out)
        print('已生成：%s' % path)
        return 0
    out = a.out or os.path.join(root, 'deliverables', '施工组织设计.docx')
    n, path = build(root, out)
    print('已生成：%s（合并 %d 个章节文件）' % (path, n))
    return 0

if __name__ == '__main__':
    sys.exit(main())
