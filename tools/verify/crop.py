from PIL import Image
import os


import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# 仓库根：默认从本文件位置推导（tools/verify/ 上两级），可用环境变量 COD_ROOT 覆盖
root = os.environ.get('COD_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
im = Image.open(os.path.join(root,'attachments','annex1','fig6-1.png'))
w,h = im.size
im.crop((0, 0, w, int(h*0.30))).save(os.path.join(root,'_tmp','sheets','TOP.png'))
print(im.size)
