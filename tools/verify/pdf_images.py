import pymupdf, os


import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

root = r'E:\1_softwafe body\7_AI and LLM Agent\DataBank\workspace\Construction-Organization-Design'
doc = pymupdf.open(os.path.join(root,'deliverables','施工组织设计.pdf'))
for i in range(doc.page_count):
    pg = doc[i]
    imgs = pg.get_images(full=True)
    txt = pg.get_text().strip().replace(chr(10),' ')[:40]
    if imgs or '附件' in txt or '附图' in txt:
        print(i+1, 'imgs=%d' % len(imgs), txt)
