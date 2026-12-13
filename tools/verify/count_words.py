import io, os, re, glob, json


import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# 仓库根：默认从本文件位置推导（tools/verify/ 上两级），可用环境变量 COD_ROOT 覆盖
root = os.environ.get('COD_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
han = re.compile(r'[\u4e00-\u9fff]')
tot_full = 0; tot_body = 0
rows=[]
for p in sorted(glob.glob(os.path.join(root,'chapters','*.md'))):
    t = io.open(p,encoding='utf-8').read()
    body = re.sub(r'^---\n.*?\n---\n', '', t, count=1, flags=re.S)
    a=len(han.findall(t)); b=len(han.findall(body))
    tot_full+=a; tot_body+=b
    rows.append((os.path.basename(p), a, b))
for r in rows: print('%-28s %6d %6d' % r)
print('TOTAL full=%d body=%d diff=%d' % (tot_full, tot_body, tot_full-tot_body))
