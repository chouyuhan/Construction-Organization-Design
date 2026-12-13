import pymupdf, os


import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# 仓库根：默认从本文件位置推导（tools/verify/ 上两级），可用环境变量 COD_ROOT 覆盖
root = os.environ.get('COD_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
doc = pymupdf.open(os.path.join(root,'deliverables','施工组织设计.pdf'))
for i in range(doc.page_count):
    pg = doc[i]
    imgs = pg.get_images(full=True)
    txt = pg.get_text().strip().replace(chr(10),' ')[:40]
    if imgs or '附件' in txt or '附图' in txt:
        print(i+1, 'imgs=%d' % len(imgs), txt)
