# -*- coding: utf-8 -*-
"""图 6-5 外脚手架平面布置图；图 6-6 外脚手架剖面图（落地式 + 悬挑式）。"""
import os


import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import numpy as np

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['svg.fonttype'] = 'none'
plt.rcParams['svg.hashsalt'] = 'cod-2026'

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'attachments', 'annex3')
os.makedirs(OUT, exist_ok=True)
BLUE = '#1f4e79'
GREY = '#555555'
RED = '#c00000'


def save(fig, name, title):
    # 图名由图注给出（Word 图注），图内不再重复标题
    p = os.path.join(OUT, name)
    fig.savefig(p + '.png', dpi=200, bbox_inches='tight', facecolor='white')
    fig.savefig(p + '.svg', bbox_inches='tight', facecolor='white', metadata={'Date': None})
    plt.close(fig)
    print('saved', p)


def dim_h(ax, x1, x2, y, text, off=0.0, fs=8):
    ax.annotate('', xy=(x1, y), xytext=(x2, y),
                arrowprops=dict(arrowstyle='<->', lw=0.6, color='k', shrinkA=0, shrinkB=0))
    ax.text((x1 + x2) / 2.0, y + off, text, ha='center', va='bottom', fontsize=fs)


def dim_v(ax, y1, y2, x, text, off=0.0, fs=8, ha='left'):
    ax.annotate('', xy=(x, y1), xytext=(x, y2),
                arrowprops=dict(arrowstyle='<->', lw=0.6, color='k', shrinkA=0, shrinkB=0))
    ax.text(x + off, (y1 + y2) / 2.0, text, ha=ha, va='center', fontsize=fs)


def north(ax, x, y, r=2.4):
    ax.add_patch(Circle((x, y), r, fill=False, lw=0.8))
    ax.annotate('', xy=(x, y + r * 0.78), xytext=(x, y - r * 0.78),
                arrowprops=dict(arrowstyle='-|>', lw=1.0, color='k'))
    ax.text(x, y + r * 1.10, 'N', ha='center', va='bottom', fontsize=9, fontweight='bold')


# ==================== 图 6-5 ====================
def fig6_5():
    W, H = 40.0, 12.0
    o1, o2 = 0.3, 1.1
    fig, ax = plt.subplots(figsize=(16.5, 9.2))
    ax.set_aspect('equal')
    ax.axis('off')
    ax.add_patch(Rectangle((0, 0), W, H, fc='#f7f7f7', ec='k', lw=1.6, zorder=1))
    xs = [i * W / 6.0 for i in range(7)]
    ys = [0.0, 6.0, 12.0]
    for x0 in xs:
        ax.plot([x0, x0], [0, H], lw=0.4, ls=(0, (8, 3, 2, 3)), color=GREY, zorder=2)
    for y0 in ys:
        ax.plot([0, W], [y0, y0], lw=0.4, ls=(0, (8, 3, 2, 3)), color=GREY, zorder=2)
    for x0 in xs:
        for y0 in ys:
            ax.add_patch(Rectangle((x0 - 0.25, y0 - 0.25), 0.5, 0.5, fc='#a6a6a6', ec='k', lw=0.5, zorder=3))
    ax.add_patch(Rectangle((-o1, -o1), W + 2 * o1, H + 2 * o1, fill=False, lw=1.1, ec=BLUE, zorder=4))
    ax.add_patch(Rectangle((-o2, -o2), W + 2 * o2, H + 2 * o2, fill=False, lw=1.1, ec=BLUE, zorder=4))
    for off in (o1, o2):
        for t in np.linspace(0, W, int(W / 1.5) + 1):
            ax.add_patch(Circle((t, -off), 0.10, fc=BLUE, ec='none', zorder=6))
            ax.add_patch(Circle((t, H + off), 0.10, fc=BLUE, ec='none', zorder=6))
        for t in np.linspace(0, H, int(H / 1.5) + 1):
            ax.add_patch(Circle((-off, t), 0.10, fc=BLUE, ec='none', zorder=6))
            ax.add_patch(Circle((W + off, t), 0.10, fc=BLUE, ec='none', zorder=6))
    for x0 in (0.0, 9.0, 18.0, 27.0, 36.0):
        for yy in (-o2, H + o1):
            ax.plot([x0, x0 + 1.5], [yy, yy + 0.8], lw=0.9, color=BLUE, zorder=5)
            ax.plot([x0, x0 + 1.5], [yy + 0.8, yy], lw=0.9, color=BLUE, zorder=5)
    for y0 in (0.0, 4.5, 9.0):
        for xx in (-o2, W + o1):
            ax.plot([xx, xx + 0.8], [y0, y0 + 1.5], lw=0.9, color=BLUE, zorder=5)
            ax.plot([xx + 0.8, xx], [y0, y0 + 1.5], lw=0.9, color=BLUE, zorder=5)
    for t in np.arange(0.0, W + 0.01, 4.5):
        ax.add_patch(Rectangle((t - 0.22, -0.22), 0.44, 0.44, fc='k', ec='none', zorder=8))
        ax.add_patch(Rectangle((t - 0.22, H - 0.22), 0.44, 0.44, fc='k', ec='none', zorder=8))
    for t in np.arange(0.0, H + 0.01, 4.5):
        ax.add_patch(Rectangle((-0.22, t - 0.22), 0.44, 0.44, fc='k', ec='none', zorder=8))
        ax.add_patch(Rectangle((W - 0.22, t - 0.22), 0.44, 0.44, fc='k', ec='none', zorder=8))
    ax.add_patch(Rectangle((16.5, -o2 - 2.5), 4.5, 2.2, fill=False, lw=1.0, ec=RED, ls='--', zorder=7))
    ax.annotate('', xy=(20.6, -o2 - 1.4), xytext=(16.9, -o2 - 1.4),
                arrowprops=dict(arrowstyle='-|>', lw=0.9, color=RED), zorder=9)
    ax.text(18.75, -o2 - 2.85, '人行斜道 宽 1.2  i=1:3', ha='center', va='top', fontsize=8, color=RED)
    for xx in (-4.6, W + 1.6):
        ax.add_patch(Rectangle((xx, 4.6), 3.0, 2.0, fc='#ffe699', ec='k', lw=0.9, zorder=7))
    ax.text(-3.1, 5.6, '卸料\n平台', ha='center', va='center', fontsize=7.5)
    ax.text(W + 3.1, 5.6, '卸料\n平台', ha='center', va='center', fontsize=7.5)
    ax.annotate('立杆纵距 1 500', xy=(7.5, -o2), xytext=(9.0, -8.6), fontsize=8,
                arrowprops=dict(arrowstyle='-', lw=0.5), ha='center', va='center')
    ax.annotate('横距 800\n离墙 300', xy=(-o2, -2.4), xytext=(-8.0, -3.6), fontsize=8,
                arrowprops=dict(arrowstyle='-', lw=0.5), ha='center', va='center')
    ax.text(W / 2, H / 2, '标准层平面  40 000×12 000\n（1# 楼，2#/5#/6# 同；3#/4# 为 50 000×12 000）',
            ha='center', va='center', fontsize=9.5, color='#333333')
    dim_h(ax, 0, W, -5.9, '40 000', off=-0.95, fs=9)
    dim_v(ax, 0, H, W + 7.0, '12 000', off=0.3, fs=9)
    dim_h(ax, 0, 1.5, H + 3.6, '1 500', off=0.3)
    dim_h(ax, 0, 4.5, H + 2.2, '4 500（连墙件水平间距）', off=0.3)
    north(ax, -14.0, H + 3.4)
    ax.text(-14.0, -8.3, '比例 1:150', ha='center', fontsize=9)
    lx, ly = -21.5, 1.6
    ax.add_patch(Rectangle((lx, ly), 13.5, 8.4, fill=False, lw=0.8, ec='k'))
    ax.text(lx + 6.75, ly + 7.5, '图  例', ha='center', fontsize=9, fontweight='bold')
    items = [('建筑外墙', 'wall'), ('脚手架内外立杆', 'pole'), ('连墙件', 'tie'),
             ('剪刀撑', 'brace'), ('人行斜道', 'ramp'), ('卸料平台', 'plat')]
    for i, (nm, k) in enumerate(items):
        yy = ly + 6.2 - i * 1.15
        if k == 'wall':
            ax.plot([lx + 0.8, lx + 3.2], [yy, yy], lw=1.6, color='k')
        elif k == 'pole':
            ax.add_patch(Circle((lx + 2.0, yy), 0.13, fc=BLUE, ec='none'))
        elif k == 'tie':
            ax.add_patch(Rectangle((lx + 1.75, yy - 0.25), 0.5, 0.5, fc='k', ec='none'))
        elif k == 'brace':
            ax.plot([lx + 0.8, lx + 2.0], [yy - 0.3, yy + 0.3], lw=0.9, color=BLUE)
            ax.plot([lx + 2.0, lx + 0.8], [yy - 0.3, yy + 0.3], lw=0.9, color=BLUE)
        elif k == 'ramp':
            ax.add_patch(Rectangle((lx + 1.0, yy - 0.3), 1.6, 0.6, fill=False, lw=0.9, ec=RED, ls='--'))
        else:
            ax.add_patch(Rectangle((lx + 1.2, yy - 0.3), 1.2, 0.6, fc='#ffe699', ec='k', lw=0.8))
        ax.text(lx + 3.8, yy, nm, va='center', fontsize=8)
    ax.set_xlim(-23.0, W + 9.0)
    ax.set_ylim(-9.0, H + 7.0)
    save(fig, 'fig6-5', '图 6-5  外脚手架平面布置图')


# ==================== 图 6-6 ====================
def fig6_6():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.0, 10.6), gridspec_kw={'width_ratios': [1, 1]})
    for ax in (ax1, ax2):
        ax.set_aspect('equal')
        ax.axis('off')
    step = 1.8
    xi, xo = 0.3, 1.1
    # ---- (a) 落地式 ----
    H1 = 38.0
    ax1.add_patch(Rectangle((-3.2, 0), 3.2, H1, fc='#f2f2f2', ec='k', lw=1.4))
    ax1.plot([0, 0], [0, H1], lw=1.6, color='k')
    ax1.plot([xi, xi], [0, H1], lw=1.0, color='k')
    ax1.plot([xo, xo], [0, H1], lw=1.0, color='k')
    y = 0.2
    while y < H1:
        ax1.plot([xi - 0.05, xo + 0.05], [y, y], lw=0.7, color='k')
        ax1.plot([xo, xo + 0.22], [y, y], lw=1.6, color='#7f7f7f')
        y += step
    for y0 in np.arange(2.0, H1 - 3.0, 10.8):
        ax1.plot([xi, xo], [y0, y0 + 5.4], lw=0.8, ls=(0, (7, 3)), color=BLUE)
        ax1.plot([xo, xi], [y0, y0 + 5.4], lw=0.8, ls=(0, (7, 3)), color=BLUE)
    for y0 in np.arange(1.8, H1, 3.6):
        ax1.add_patch(Rectangle((-0.14, y0 - 0.09), 0.28, 0.18, fc='k', ec='none'))
    ax1.add_patch(Rectangle((-0.5, -0.24), 2.0, 0.24, fc='#c8a165', ec='k', lw=0.9))
    for xp in (xi, xo):
        ax1.add_patch(Rectangle((xp - 0.09, -0.09), 0.18, 0.09, fc='#e0c090', ec='k', lw=0.6))
    ax1.text(0.75, -0.68, 'C20 混凝土条基 200 厚\n+ 木垫板 200×200×50', ha='center', va='top', fontsize=7.5)
    ax1.text(1.2, H1 + 1.4, '落地式外脚手架  H = 38.0', ha='center', fontsize=10, color=BLUE)
    for y0, txt in [(0.0, '±0.000'), (36.0, '+36.000'), (H1, '+37.550')]:
        ax1.plot([-3.4, -4.2], [y0, y0], lw=0.5, color='k')
        ax1.text(-4.35, y0, txt, va='center', ha='right', fontsize=7.5)
    ax1.annotate('-0.450（室外地坪）', xy=(-3.3, -0.45), xytext=(-4.35, -2.4), fontsize=7.5,
                 ha='right', va='center', arrowprops=dict(arrowstyle='-', lw=0.5))
    ax1.plot([-3.8, -3.8], [-0.8, H1 + 0.5], lw=0.5, color='k')
    dim_v(ax1, 0, 3.6, 3.3, '步距\n1 800', off=0.15, fs=7.5)
    dim_h(ax1, 0, xi, H1 + 3.4, '300', off=0.25, fs=7.5)
    dim_h(ax1, xi, xo, H1 + 4.6, '800', off=0.25, fs=7.5)
    notes1 = [(0.7, 34.5, '密目安全网 + 挡脚板 180 高', 5.0, 34.5),
              (xi, 25.0, '连墙件 两步三跨（3 600×4 500）', 5.0, 27.5),
              (0.7, 17.0, '剪刀撑 每 6 跨一道', 5.0, 19.5),
              (xo, 8.0, '立杆 Φ48.3×3.6  纵距 1 500', 5.0, 10.5)]
    for (x1, y1, t, x2, y2) in notes1:
        ax1.annotate(t, xy=(x1, y1), xytext=(x2, y2), fontsize=7.5,
                     arrowprops=dict(arrowstyle='-', lw=0.5, color=GREY), va='center')
    ax1.set_xlim(-7.0, 13.0)
    ax1.set_ylim(-5.0, H1 + 4.0)
    ax1.text(0.0, -4.6, '(a) 落地式（1~7 层）', ha='center', fontsize=10, fontweight='bold')
    # ---- (b) 悬挑式 ----
    B0, B1 = 36.0, 54.0
    ax2.add_patch(Rectangle((-3.2, 0), 3.2, B1, fc='#f2f2f2', ec='k', lw=1.4))
    ax2.plot([0, 0], [0, B1], lw=1.6, color='k')
    for k in range(1, 12):
        ax2.plot([-3.2, 0], [k * 4.5, k * 4.5], lw=0.4, color=GREY, ls=(0, (6, 3)))
    ax2.add_patch(Rectangle((-1.5, B0 - 0.09), 3.6, 0.18, fc='#8faadc', ec='k', lw=0.9))
    ax2.add_patch(Rectangle((-1.5, B0 + 0.09), 0.45, 0.11, fc='#8faadc', ec='k', lw=0.6))
    ax2.plot([-1.5, -1.5], [B0 - 0.4, B0 + 0.4], lw=1.0, color='k')
    for xr in (-1.15, -0.65):
        ax2.plot([xr - 0.10, xr - 0.10, xr + 0.10, xr + 0.10],
                 [B0 - 0.32, B0 - 0.60, B0 - 0.60, B0 - 0.32], lw=0.9, color=RED)
    ax2.annotate('', xy=(1.30, B1 - 2.0), xytext=(2.05, B0 + 0.30),
                 arrowprops=dict(arrowstyle='-|>', lw=1.0, color=RED))
    ax2.plot([xi, xi], [B0, B1], lw=1.0, color='k')
    ax2.plot([xo, xo], [B0, B1], lw=1.0, color='k')
    y = B0 + 0.2
    while y < B1:
        ax2.plot([xi - 0.05, xo + 0.05], [y, y], lw=0.7, color='k')
        ax2.plot([xo, xo + 0.22], [y, y], lw=1.6, color='#7f7f7f')
        y += step
    for y0 in (B0 + 2.0, B0 + 8.6):
        ax2.plot([xi, xo], [y0, y0 + 5.4], lw=0.8, ls=(0, (7, 3)), color=BLUE)
        ax2.plot([xo, xi], [y0, y0 + 5.4], lw=0.8, ls=(0, (7, 3)), color=BLUE)
    for y0 in np.arange(B0 + 1.8, B1, 3.6):
        ax2.add_patch(Rectangle((-0.14, y0 - 0.09), 0.28, 0.18, fc='k', ec='none'))
    ax2.text(1.2, B1 + 1.4, '悬挑式外脚手架  H = 18.0', ha='center', fontsize=10, color=BLUE)
    for y0, txt in [(B0, '+36.000（8 层楼面）'), (40.5, '+40.500（9 层）'), (B1, '+54.000（屋面）')]:
        ax2.plot([-3.4, -4.2], [y0, y0], lw=0.5, color='k')
        ax2.text(-4.35, y0, txt, va='center', ha='right', fontsize=7.5)
    ax2.plot([-3.8, -3.8], [B0 - 1.2, B1 + 0.5], lw=0.5, color='k')
    dim_v(ax2, B0, B0 + 1.8, 3.3, '步距 1 800', off=0.15, fs=7.5)
    dim_h(ax2, -1.5, 0, B0 - 3.2, '1 500（锚固）', off=-0.80, fs=7.5)
    dim_h(ax2, 0, 2.1, B0 - 5.0, '2 100（悬挑）', off=-0.80, fs=7.5)
    dim_h(ax2, xi, xo, B1 + 3.4, '800', off=0.25, fs=7.5)
    notes2 = [(1.0, B0 + 0.30, '16# 工字钢 @1 800', 5.0, B0 + 1.6),
              (-0.9, B0 - 0.55, 'U 形环锚固', 5.0, B0 - 3.0),
              (2.05, B0 + 9.0, 'Φ14 钢丝绳斜拉', 5.0, B0 + 10.6),
              (xo, B0 + 4.5, '连墙件 两步三跨', 5.0, B0 + 5.5),
              (0.7, B1 - 2.0, '密目安全网 + 挡脚板', 5.0, B1 - 1.0)]
    for (x1, y1, t, x2, y2) in notes2:
        ax2.annotate(t, xy=(x1, y1), xytext=(x2, y2), fontsize=7.5,
                     arrowprops=dict(arrowstyle='-', lw=0.5, color=GREY), va='center')
    ax2.set_xlim(-7.0, 13.0)
    ax2.set_ylim(B0 - 11.0, B1 + 3.4)
    ax2.text(0.0, B0 - 10.5, '(b) 悬挑式（8~12 层）', ha='center', fontsize=10, fontweight='bold')
    save(fig, 'fig6-6', '图 6-6  外脚手架剖面图（落地式 + 悬挑式）')


if __name__ == '__main__':
    fig6_5()
    fig6_6()
    print('ALL DONE')
