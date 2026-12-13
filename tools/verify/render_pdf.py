import fitz, os, sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


root = r'E:\1_softwafe body\7_AI and LLM Agent\DataBank\workspace\Construction-Organization-Design'
out = os.path.join(root, '_tmp', 'pdfpages')
os.makedirs(out, exist_ok=True)
for name, tag in [('施工组织设计.pdf','A'), ('Agent工作流使用报告.pdf','B')]:
    p = os.path.join(root,'deliverables',name)
    doc = fitz.open(p)
    print(name, doc.page_count)
    for i in range(doc.page_count):
        pg = doc[i]
        pix = pg.get_pixmap(dpi=90)
        pix.save(os.path.join(out, '%s%03d.png' % (tag, i+1)))
    doc.close()
print('done')
