import fitz, os, sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


# 仓库根：默认从本文件位置推导（tools/verify/ 上两级），可用环境变量 COD_ROOT 覆盖
root = os.environ.get('COD_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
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
