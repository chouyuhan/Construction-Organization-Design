from PIL import Image
import os


import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

root = r'E:\1_softwafe body\7_AI and LLM Agent\DataBank\workspace\Construction-Organization-Design'
im = Image.open(os.path.join(root,'attachments','annex1','fig6-1.png'))
w,h = im.size
im.crop((0, 0, w, int(h*0.30))).save(os.path.join(root,'_tmp','sheets','TOP.png'))
print(im.size)
