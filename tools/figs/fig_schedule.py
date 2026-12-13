# -*- coding: utf-8 -*-
"""第 4 章图件生成：图 4-1 施工总进度计划横道图、图 4-2 劳动力动态曲线。

数据源：data/project/schedule.json（61 项工作包，5 大分部，不得改动）
输出：attachments/annex4/fig4-1.png / .svg、fig4-2.png / .svg（dpi=200）
用法：python tools/figs/fig_schedule.py
"""
import os


import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import json
import datetime as dt

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["savefig.dpi"] = 200
plt.rcParams["svg.hashsalt"] = "cod-2026"

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(ROOT, "data", "project", "schedule.json")
OUT = os.path.join(ROOT, "attachments", "annex4")

C_CRIT = "#c00000"
C_NORM = "#1f4e79"
C_BAND = ["#f7f7f7", "#ffffff", "#f7f7f7", "#ffffff", "#f7f7f7"]
C_HEAD = "#e6e6e6"

MILESTONES = [("M1", 4, "施工准备完成"), ("M2", 14, "基坑开挖到底"),
               ("M3", 23, "车库顶板完成"), ("M4", 38, "1#2#3# 主体封顶"),
               ("M5", 42, "4#5#6# 主体封顶"), ("M6", 61, "竣工验收")]


def load_schedule():
    with open(DATA, "r", encoding="utf-8") as f:
        return json.load(f)


def month_segments(start, finish):
    """[(月份标签, 起始周坐标, 结束周坐标, 年份)]，坐标以周为单位，0 = 开工日"""
    def xf(d):
        return (d - start).days / 7.0
    segs = []
    y, m = start.year, start.month
    while True:
        first = dt.date(y, m, 1)
        if first > finish:
            break
        ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
        nxt = dt.date(ny, nm, 1)
        segs.append(("%d月" % m, xf(max(first, start)),
                     xf(min(nxt, finish + dt.timedelta(days=1))), y))
        y, m = ny, nm
    return segs


def fig41():
    sched = load_schedule()
    items = sched["items"]
    start = dt.date.fromisoformat(sched["start"])
    finish = dt.date.fromisoformat(sched["finish"])

    blocks = []
    for it in items:
        if not blocks or blocks[-1][0] != it["part"]:
            blocks.append([it["part"], [it]])
        else:
            blocks[-1][1].append(it)

    H_HEAD, H_ITEM = 1.25, 1.00
    rows = []
    for part, sub in blocks:
        rows.append(("head", part, sub, H_HEAD))
        for it in sub:
            rows.append(("item", it, sub, H_ITEM))
    total_h = sum(r[3] for r in rows)

    ypos = []
    y = total_h
    for kind, payload, sub, h in rows:
        ypos.append((kind, payload, sub, h, y - h / 2.0))
        y -= h

    fig = plt.figure(figsize=(16.5, 11.7))
    ax = fig.add_axes([0.300, 0.128, 0.615, 0.760])

    # 分部底色带与分隔线
    yband = total_h
    for k, (part, sub) in enumerate(blocks):
        hband = H_HEAD + H_ITEM * len(sub)
        if k % 2 == 0:
            ax.axhspan(yband - hband, yband, facecolor=C_BAND[0],
                       edgecolor="none", zorder=0)
        ax.axhspan(yband - H_HEAD, yband, facecolor=C_HEAD, edgecolor="none",
                   zorder=1)
        ax.plot([0, 61.5], [yband, yband], color="#8c8c8c", lw=0.75, zorder=3)
        yband -= hband
    ax.plot([0, 61.5], [0, 0], color="#8c8c8c", lw=0.75, zorder=3)

    # 周网格与月界线
    for w in range(1, 62):
        ax.plot([w, w], [0, total_h], color="#e2e2e2", lw=0.3, zorder=0)
    for lab, l, r, yy in month_segments(start, finish):
        ax.plot([l, l], [0, total_h], color="#a6a6a6", lw=0.55, zorder=2)

    # 工作条与行标签
    ytick_pos, ytick_lab = [], []
    for kind, payload, sub, h, yc in ypos:
        if kind == "head":
            span = max(it["end_week"] for it in sub) - min(it["start_week"] for it in sub) + 1
            ax.text(-0.55, yc, "%s　%d 项　%d 周" % (payload, len(sub), span),
                    ha="right", va="center", fontsize=6.8, color="#1a1a1a",
                    fontweight="bold", zorder=6, clip_on=False)
        else:
            x0 = payload["start_week"] - 1
            w = payload["end_week"] - payload["start_week"] + 1
            color = C_CRIT if payload["critical"] else C_NORM
            ax.broken_barh([(x0, w)], (yc - 0.34, 0.68), facecolors=color,
                           edgecolors=color, linewidth=0.35, zorder=4)
            ytick_pos.append(yc)
            ytick_lab.append("%s-%d　%s" % (payload["part"].split("、")[0],
                                            payload["no"], payload["name"]))

    ax.set_ylim(-0.35, total_h + 3.55)
    ax.set_xlim(0, 61.5)
    ax.set_yticks(ytick_pos)
    ax.set_yticklabels(ytick_lab, fontsize=5.5)
    ax.tick_params(axis="y", length=2.2, pad=2.5)

    # 周次刻度
    wk = list(range(1, 62, 4))
    ax.set_xticks([w - 0.5 for w in wk])
    ax.set_xticklabels([str(w) for w in wk], fontsize=6.2)
    ax.tick_params(axis="x", length=2.2, pad=3.0)

    # 月份与年份表头
    y_mon = total_h + 2.62
    y_year = y_mon + 0.40
    for lab, l, r, yy in month_segments(start, finish):
        ax.text((l + r) / 2.0, y_mon, lab, ha="center", va="center",
                fontsize=7.4, color="#262626")
        ax.plot([l, l], [y_mon - 0.30, y_mon + 0.26], color="#8c8c8c", lw=0.5,
                zorder=3)
    ax.plot([0, 61.5], [y_mon - 0.34, y_mon - 0.34], color="#8c8c8c", lw=0.6)
    ax.text(-0.55, y_mon, "月份", ha="right", va="center", fontsize=7.2,
            color="#262626")

    years = []
    for lab, l, r, yy in month_segments(start, finish):
        if not years or years[-1][0] != yy:
            years.append([yy, l, r])
        else:
            years[-1][2] = r
    for yy, l, r in years:
        ax.plot([l, r], [y_year, y_year], color="#595959", lw=0.8)
        ax.plot([l, l], [y_year - 0.10, y_year + 0.10], color="#595959", lw=0.8)
        ax.plot([r, r], [y_year - 0.10, y_year + 0.10], color="#595959", lw=0.8)
        ax.text((l + r) / 2.0, y_year + 0.14, "%d 年" % yy, ha="center",
                va="bottom", fontsize=8.0, color="#1a1a1a", fontweight="bold")

    # 里程碑行
    y_ms = total_h + 1.42
    ax.plot([0, 61.5], [total_h + 0.10, total_h + 0.10], color="#8c8c8c",
            lw=0.7, zorder=3)
    ax.text(-0.55, y_ms, "里程碑", ha="right", va="center", fontsize=7.2,
            color="#1a1a1a", fontweight="bold")
    for tag, wk_, desc in MILESTONES:
        ax.plot([wk_, wk_], [0, total_h + 0.10], ls=(0, (1.2, 2.4)), lw=0.65,
                color=C_CRIT, alpha=0.5, zorder=2)
        ax.plot([wk_], [y_ms], marker="D", markersize=6.2, color=C_CRIT,
                markeredgecolor="#7f0000", markeredgewidth=0.5, zorder=7,
                clip_on=False)
        ha = "right" if tag == "M6" else "left"
        dx = -0.95 if tag == "M6" else 0.85
        ax.text(wk_ + dx, y_ms, tag, ha=ha, va="center", fontsize=7.2,
                color=C_CRIT, fontweight="bold", zorder=7, clip_on=False)

    # 右侧分部工期列
    yband = total_h
    ax.text(62.10, y_ms, "工期", ha="left", va="center",
            fontsize=6.4, color="#1a1a1a", fontweight="bold", clip_on=False)
    for part, sub in blocks:
        hband = H_HEAD + H_ITEM * len(sub)
        span = max(it["end_week"] for it in sub) - min(it["start_week"] for it in sub) + 1
        ax.text(62.10, yband - H_HEAD / 2.0, "%d" % span, ha="left",
                va="center", fontsize=7.2, color="#1a1a1a", clip_on=False)
        yband -= hband

    ax.set_ylabel("工作包（按分部排列，共 61 项）", fontsize=8.5, labelpad=8)
    ax.set_xlabel("日历周次（第 1 周为 2026-03-01—03-07，每 4 周标注一个刻度）",
                  fontsize=8.5, labelpad=6)

    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.spines["left"].set_linewidth(0.8)
    ax.spines["bottom"].set_linewidth(0.8)

    handles = [Line2D([0], [0], color=C_CRIT, lw=6, label="关键工作"),
               Line2D([0], [0], color=C_NORM, lw=6, label="非关键工作"),
               Line2D([0], [0], marker="D", color="w", markerfacecolor=C_CRIT,
                      markersize=7, label="里程碑 M1~M6")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False,
               fontsize=8.5, bbox_to_anchor=(0.55, 0.055))

    ms_note = "　".join("%s %s（第 %d 周）" % (t, d, w) for t, w, d in MILESTONES)
    fig.text(0.5, 0.032, "里程碑：" + ms_note, ha="center", va="bottom",
             fontsize=7.2, color="#7f0000")
    fig.text(0.300, 0.947,
             "工程：同济大学新建综合楼区工程　　开工 2026-03-01　竣工 2027-05-04　总工期 430 日历天（61 周）",
             ha="left", va="center", fontsize=8.2)

    p1 = os.path.join(OUT, "fig4-1.png")
    fig.savefig(p1, dpi=200, facecolor="white")
    fig.savefig(p1.replace(".png", ".svg"), facecolor="white", metadata={"Date": None})
    plt.close(fig)
    print("saved", p1)

# ----------------------------------------------------------------
# 劳动力动态曲线：5 个阶段、8 个工种，峰值 386 人（第 24 周），与表 5-2 一致
# 各阶段合计 = 该阶段 8 个工种之和，亦为该阶段曲线峰值
# ----------------------------------------------------------------
STAGE_TOTAL = [178, 348, 386, 286, 148]

LABOR = (
    [42, 68, 92, 108, 128, 146, 160, 170, 176, 178]          # 1-10  Ⅰ
    + [190, 204, 218, 232, 248, 264, 278, 292, 306, 320, 332, 342, 348]  # 11-23 Ⅱ
    + [386, 368, 352, 340, 328, 316, 304, 292, 282, 272, 262, 252,
       244, 238, 232, 230, 234, 240, 246]                    # 24-42 Ⅲ
    + [254, 266, 276, 282, 286, 282, 274, 264, 252, 240, 228, 216,
       204, 192, 180, 168]                                   # 43-58 Ⅳ
    + [148, 110, 72]                                         # 59-61 Ⅴ
)

STAGES = [(1, 10, "Ⅰ 施工准备与基坑围护"),
          (11, 23, "Ⅱ 土方开挖与地下结构"),
          (24, 42, "Ⅲ 主体结构"),
          (43, 58, "Ⅳ 砌体装饰与机电安装"),
          (59, 61, "Ⅴ 室外总体")]


def fig42():
    assert len(LABOR) == 61, len(LABOR)
    for (a, b, _), tot in zip(STAGES, STAGE_TOTAL):
        assert max(LABOR[a - 1:b]) == tot, (a, b, max(LABOR[a - 1:b]), tot)

    sched = load_schedule()
    start = dt.date.fromisoformat(sched["start"])
    finish = dt.date.fromisoformat(sched["finish"])
    wk = list(range(1, 62))
    mean = sum(LABOR) / 61.0
    peak = max(LABOR)
    ipk = LABOR.index(peak) + 1

    fig = plt.figure(figsize=(11.7, 8.27))
    ax = fig.add_axes([0.088, 0.180, 0.888, 0.640])

    for k, (a, b, name) in enumerate(STAGES):
        if k % 2 == 0:
            ax.axvspan(a - 0.5, b + 0.5, facecolor="#f2f2f2", edgecolor="none",
                       zorder=0)
        ax.plot([b + 0.5, b + 0.5], [0, 460], color="#9a9a9a", lw=0.7,
                ls=(0, (4, 2)), zorder=1)
        if b - a >= 8:
            ax.text((a + b) / 2.0, 442, name, ha="center", va="center",
                    fontsize=8.0, color="#262626")
        else:
            ax.text((a + b) / 2.0, 442, name.replace(" ", "\n"), ha="center",
                    va="center", fontsize=7.2, color="#262626", linespacing=1.4)

    ax.bar(wk, LABOR, width=0.70, color=C_NORM, alpha=0.88,
           edgecolor="#12314d", linewidth=0.3, zorder=3, label="各周现场作业人数")

    trend = []
    for i in range(61):
        lo, hi = max(0, i - 1), min(60, i + 1)
        trend.append(sum(LABOR[lo:hi + 1]) / (hi - lo + 1))
    ax.plot(wk, trend, color=C_CRIT, lw=1.5, zorder=4, label="3 周移动平均")

    ax.axhline(mean, color="#7f7f7f", lw=1.0, ls="--", zorder=2,
               label="平均人数 %.0f 人" % mean)
    ax.text(1.0, mean + 8, "平均 %.0f 人" % mean, ha="left", va="bottom",
            fontsize=7.5, color="#595959")

    ax.annotate("峰值 %d 人（第 %d 周）" % (peak, ipk),
                xy=(ipk + 0.32, peak - 4), xytext=(ipk + 4.0, peak + 20),
                fontsize=8.5, color=C_CRIT, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=C_CRIT, lw=1.0,
                                shrinkA=2, shrinkB=2))

    ax.set_xlim(0.3, 61.7)
    ax.set_ylim(0, 462)
    ax.set_xticks(wk)
    ax.set_xticklabels([str(w) for w in wk], fontsize=5.6)
    ax.set_yticks(range(0, 401, 50))
    ax.tick_params(axis="y", labelsize=7.5)
    ax.set_xlabel("施工周次（第 1 周为 2026-03-01—03-07，第 61 周为 2027-05-01—05-04）",
                  fontsize=8.5, labelpad=5)
    ax.set_ylabel("现场作业人数（人）", fontsize=9)
    ax.grid(axis="y", color="#d9d9d9", lw=0.5, zorder=0)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)

    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.072), ncol=3,
              fontsize=7.8, frameon=False)

    fig.text(0.5, 0.014,
             "注：柱为各周现场作业人数合计，5 个阶段峰值与表 5-2 各阶段配置一致；"
             "峰值 386 人出现在第 24 周。",
             ha="center", va="bottom", fontsize=7.2, color="#404040")

    p2 = os.path.join(OUT, "fig4-2.png")
    fig.savefig(p2, dpi=200, facecolor="white")
    fig.savefig(p2.replace(".png", ".svg"), facecolor="white", metadata={"Date": None})
    plt.close(fig)
    print("saved", p2)
    print("mean=%.1f peak=%d@wk%d K=%.3f" % (mean, peak, ipk, peak / mean))


if __name__ == "__main__":
    fig41()
    fig42()
