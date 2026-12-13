# -*- coding: utf-8 -*-
"""生成 GitHub 社交预览图（1280x640）。"""
import os, sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib import font_manager

for cand in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\simsun.ttc"]:
    if os.path.exists(cand):
        font_manager.fontManager.addfont(cand)
plt.rcParams["font.family"] = "Microsoft YaHei"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.hashsalt"] = "cod-2026"

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs", "assets", "social-preview.png")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

BG = "#0d1117"; FG = "#e6edf3"; MUTED = "#8b949e"; ACC = "#58a6ff"; ACC2 = "#3fb950"; LINE = "#30363d"

fig = plt.figure(figsize=(12.8, 6.4), dpi=100)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1280); ax.set_ylim(0, 640)
ax.axis("off"); ax.set_facecolor(BG)
fig.patch.set_facecolor(BG)
ax.add_patch(plt.Rectangle((0, 0), 1280, 640, color=BG, zorder=0))

# 左侧竖条
ax.add_patch(plt.Rectangle((0, 0), 8, 640, color=ACC, zorder=1))

# 标题
ax.text(72, 520, "施工组织设计 · Agent 工作流", color=FG, fontsize=40, fontweight="bold", va="center")
ax.text(72, 462, "Construction Organization Design Harness", color=ACC, fontsize=17, va="center")
ax.text(72, 415, "8 章正文 + 5 个附件 + 12 张工程图 + 本地工作台单文件 exe", color=MUTED, fontsize=15, va="center")

# 数据条
stats = [("76,770", "汉字正文"), ("12 + 20", "图 / 表"), ("0", "QA 错误"), ("11.6 MB", "单文件 exe")]
x0 = 72
for i, (v, k) in enumerate(stats):
    x = x0 + i * 268
    ax.add_patch(FancyBboxPatch((x, 250), 240, 96, boxstyle="round,pad=0,rounding_size=10",
                                linewidth=1, edgecolor=LINE, facecolor="#161b22", zorder=2))
    ax.text(x + 20, 312, v, color=ACC2, fontsize=26, fontweight="bold", va="center", zorder=3)
    ax.text(x + 20, 275, k, color=MUTED, fontsize=13, va="center", zorder=3)

# 底部流水线
steps = ["资料解析", "事实基线", "冲突裁定", "章节编制", "质量校验", "组装导出"]
bx = 72
for i, s in enumerate(steps):
    w = 148
    ax.add_patch(FancyBboxPatch((bx, 130), w, 52, boxstyle="round,pad=0,rounding_size=8",
                                linewidth=1, edgecolor=LINE, facecolor="#1f6feb" if i == 3 else "#21262d", zorder=2))
    ax.text(bx + w / 2, 156, s, color=FG, fontsize=13, ha="center", va="center", zorder=3)
    if i < len(steps) - 1:
        ax.add_patch(FancyArrowPatch((bx + w + 6, 156), (bx + w + 40, 156),
                                     arrowstyle="-|>", mutation_scale=13, color=MUTED, linewidth=1.2, zorder=2))
    bx += w + 46

ax.text(72, 74, "github.com/chouyuhan/Construction-Organization-Design", color=MUTED, fontsize=13, va="center")
ax.text(1208, 74, "MIT", color=MUTED, fontsize=13, va="center", ha="right")

fig.savefig(OUT, facecolor=BG, dpi=100)
print("OK", OUT, os.path.getsize(OUT))
