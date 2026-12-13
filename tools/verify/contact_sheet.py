import os, glob


import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

from PIL import Image
# 仓库根：默认从本文件位置推导（tools/verify/ 上两级），可用环境变量 COD_ROOT 覆盖
root = os.environ.get('COD_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = os.path.join(root,'_tmp','pdfpages')
out = os.path.join(root,'_tmp','sheets')
os.makedirs(out, exist_ok=True)
for tag in ('A','B'):
    files = sorted(glob.glob(os.path.join(src, tag+'*.png')))
    cols, rows = 5, 4
    per = cols*rows
    for k in range(0, len(files), per):
        chunk = files[k:k+per]
        ims = [Image.open(f) for f in chunk]
        w = 460
        scaled = []
        for im in ims:
            h = int(im.height * w / im.width)
            scaled.append(im.resize((w,h), Image.LANCZOS))
        hmax = max(i.height for i in scaled)
        sheet = Image.new('RGB', (cols*w, rows*hmax), 'white')
        for idx, im in enumerate(scaled):
            r_, c_ = divmod(idx, cols)
            sheet.paste(im, (c_*w, r_*hmax))
        p = os.path.join(out, '%s_%02d.png' % (tag, k//per+1))
        sheet.save(p)
        print(p, sheet.size)
print('ok')
