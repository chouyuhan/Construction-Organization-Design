# -*- coding: utf-8 -*-
"""图 3-1 施工总体流程图；图 3-2 施工段划分图；图 3-3 项目管理组织机构图。"""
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
from matplotlib.patches import Rectangle, FancyBboxPatch, Polygon, Circle, FancyArrowPatch
import numpy as np

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['svg.fonttype'] = 'none'
plt.rcParams['svg.hashsalt'] = 'cod-2026'

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'attachments', 'annex4')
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


def box(ax, x, y, w, h, text, fc='#dae6f2', ec=BLUE, fs=8.2, bold=False, r=0.10):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=%f' % r,
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2.0, y + h / 2.0, text, ha='center', va='center', fontsize=fs,
            fontweight='bold' if bold else 'normal')


def arrow(ax, p1, p2, color='k', lw=1.0, style='-|>', ls='-'):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=11,
                                 lw=lw, color=color, ls=ls, shrinkA=0, shrinkB=0))


# ==================== 图 3-1 ====================
def fig3_1():
    fig, ax = plt.subplots(figsize=(15.0, 11.0))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    lanes = [(72.0, 24.0, '施工准备', '#eef4fa'),
             (42.0, 26.0, '地下车库（Ⅲ 段）', '#f4f7ec'),
             (8.0, 30.0, '综合楼与室外总体（Ⅰ/Ⅱ 段）', '#fdf4ec')]
    for (y0, h, nm, c) in lanes:
        ax.add_patch(Rectangle((9.0, y0), 74.0, h, fc=c, ec='#b0b0b0', lw=0.8, zorder=0))
        ax.add_patch(Rectangle((9.0, y0), 7.0, h, fc='#d9d9d9', ec='#b0b0b0', lw=0.8, zorder=1))
        ax.text(12.5, y0 + h / 2.0, nm, ha='center', va='center', fontsize=9.5,
                rotation=90, fontweight='bold')
    y1 = 80.0
    xs1 = [(17.0, 11.0, '场地平整\n与围挡'), (31.0, 11.0, '临建与\n临水临电'),
           (45.0, 11.0, '施工测量\n与桩位放线'), (59.0, 11.0, '图纸会审\n与方案报批')]
    for (x, w, t) in xs1:
        box(ax, x, y1 - 4.0, w, 8.0, t)
    for i in range(len(xs1) - 1):
        arrow(ax, (xs1[i][0] + xs1[i][1], y1), (xs1[i + 1][0], y1))
    y2 = 55.0
    xs2 = [(17.0, 11.0, '围护桩与\n搅拌桩'), (31.0, 11.0, '降水井\n施工'),
           (45.0, 11.0, '土方开挖\n（分两层）'), (59.0, 11.0, '抗拔桩与\n底板'),
           (73.0, 9.0, '车库墙板\n顶板')]
    for (x, w, t) in xs2:
        box(ax, x, y2 - 4.0, w, 8.0, t, fc='#eaf1dc', ec='#4f7a28')
    for i in range(len(xs2) - 1):
        arrow(ax, (xs2[i][0] + xs2[i][1], y2), (xs2[i + 1][0], y2))
    y3 = 23.0
    xs3 = [(17.0, 10.0, '工程桩\n施工'), (29.5, 10.0, '基础与\n地下室'),
           (42.0, 10.0, '主体结构\n1~12 层'), (54.5, 10.0, '砌体与\n二次结构'),
           (67.0, 10.0, '装饰装修\n与机电')]
    for (x, w, t) in xs3:
        box(ax, x, y3 - 4.0, w, 8.0, t, fc='#fbe6d4', ec='#b35c1e')
    for i in range(len(xs3) - 1):
        arrow(ax, (xs3[i][0] + xs3[i][1], y3), (xs3[i + 1][0], y3))
    box(ax, 67.0, 12.0, 10.0, 6.0, '室外总体', fc='#fbe6d4', ec='#b35c1e')
    arrow(ax, (72.0, y3 - 4.0), (72.0, 18.0))
    arrow(ax, (64.5, y1 - 4.0), (64.5, y2 + 4.0), color=BLUE)
    ax.text(65.5, 69.5, '准备完成\n方可开工', fontsize=7.5, color=BLUE, va='center')
    arrow(ax, (50.0, y1 - 4.0), (50.0, y3 + 4.0), color=BLUE)
    ax.text(51.0, 40.0, '桩基先行\n（与车库平行）', fontsize=7.5, color=BLUE, va='center')
    arrow(ax, (77.5, y2 - 4.0), (77.5, 18.0), color=BLUE)
    ax.text(78.6, 30.0, '车库封顶\n后回填', fontsize=7.5, color=BLUE, va='center')
    ax.add_patch(Rectangle((85.0, 4.0), 14.0, 92.0, fc='#f7f7f7', ec='#b0b0b0', lw=0.8))
    ax.text(92.0, 94.0, '里程碑', ha='center', fontsize=9.5, fontweight='bold')
    ms = [(80.0, 'M1  2026-03\n开工'), (68.0, 'M2  2026-06\n车库底板完'),
          (56.0, 'M3  2026-09\n车库结构完'), (44.0, 'M4  2026-12\n主体封顶'),
          (32.0, 'M5  2027-03\n装饰完'), (20.0, 'M6  2027-05\n竣工验收')]
    for (yy, t) in ms:
        ax.add_patch(Polygon([[88.5, yy + 1.6], [90.5, yy], [88.5, yy - 1.6], [86.5, yy]],
                             closed=True, fc=RED, ec='none'))
        ax.text(92.4, yy, t, fontsize=7.5, va='center')
    ax.plot([86.5, 86.5], [8.0, 92.0], lw=0.6, ls=(0, (5, 3)), color=GREY)
    ax.text(48.0, 98.0, '施工总体流程（竖向泳道）', ha='center', fontsize=11, fontweight='bold')
    save(fig, 'fig3-1', '图 3-1  施工总体流程图')


# ==================== 图 3-2 ====================
def fig3_2():
    fig, ax = plt.subplots(figsize=(16.5, 9.8))
    ax.set_aspect('equal')
    ax.axis('off')
    X0, X1, Y0, Y1 = 0.0, 170.0, 0.0, 100.0
    ax.add_patch(Rectangle((X0, Y0), X1 - X0, Y1 - Y0, fill=False, lw=1.6, ec=RED,
                           ls=(0, (12, 4, 3, 4))))
    ax.text(X0 + 2.0, Y1 + 1.5, '用地红线', fontsize=8.5, color=RED)
    # 道路
    ax.plot([8.0, 8.0], [6.0, 94.0], lw=5.0, color='#e8e8e8', zorder=0)
    ax.plot([162.0, 162.0], [6.0, 94.0], lw=5.0, color='#e8e8e8', zorder=0)
    ax.plot([8.0, 162.0], [31.0, 31.0], lw=5.0, color='#e8e8e8', zorder=0)
    ax.plot([8.0, 162.0], [69.0, 69.0], lw=5.0, color='#e8e8e8', zorder=0)
    ax.text(85.0, 29.2, '环形临时道路 宽 6.0（双车道）', ha='center', fontsize=7.5, color=GREY)
    # 车库
    ax.add_patch(Rectangle((39.6, 35.6), 90.7, 28.7, fc='#fff2cc', ec='#bf9000', lw=1.4, alpha=0.95, zorder=2))
    ax.text(84.95, 52.0, '地下车库  90 700×28 700\nⅢ 施工段', ha='center', va='center',
            fontsize=9.5, zorder=3)
    # 楼栋
    def bldg(cx, cy, w, h, ang, label, color):
        th = np.deg2rad(ang)
        pts = np.array([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]])
        R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        pts = pts @ R.T + np.array([cx, cy])
        ax.add_patch(Polygon(pts, closed=True, fc=color, ec='k', lw=1.2, alpha=0.95, zorder=2))
        ax.text(cx, cy, label, ha='center', va='center', fontsize=8.8, fontweight='bold', zorder=4)
    bldg(42.0, 82.0, 40.0, 12.0, 0, '1#   40×12', '#bdd7ee')
    bldg(92.0, 82.0, 40.0, 12.0, 0, '2#   40×12', '#bdd7ee')
    bldg(140.0, 80.0, 50.0, 12.0, -20, '3#   50×12', '#bdd7ee')
    bldg(40.0, 20.0, 50.0, 12.0, 20, '4#   50×12', '#c6e0b4')
    bldg(95.0, 20.0, 40.0, 12.0, 0, '5#   40×12', '#c6e0b4')
    bldg(140.0, 20.0, 40.0, 12.0, 0, '6#   40×12', '#c6e0b4')
    # 塔吊
    cranes = [(42.0, 71.0), (92.0, 71.0), (145.0, 63.0), (26.0, 50.0), (85.0, 34.0), (152.0, 30.0)]
    for (cx, cy) in cranes:
        ax.add_patch(Circle((cx, cy), 70.0, fill=False, ls=(0, (5, 5)), lw=0.55,
                            ec='#9e9e9e', alpha=0.55, zorder=1))
    for (cx, cy) in cranes:
        ax.add_patch(Polygon([[cx, cy + 2.4], [cx - 2.1, cy - 1.7], [cx + 2.1, cy - 1.7]],
                             closed=True, fc='k', ec='none', zorder=6))
    # 大门
    for gx, ha, tx in [(X0, 'right', -3.0), (X1, 'left', 3.0)]:
        ax.plot([gx, gx], [46.0, 56.0], lw=7, color='white', zorder=7)
        ax.plot([gx, gx], [46.0, 56.0], lw=1.2, color='k', zorder=8)
        ax.text(gx + tx, 51.0, '施工大门\n宽 8.0', ha=ha, va='center', fontsize=8.5)
    # 图例
    lx, ly = 2.0, -30.0
    ax.add_patch(Rectangle((lx, ly), 166.0, 22.0, fill=False, lw=0.8, ec='k'))
    ax.text(lx + 83.0, ly + 19.0, '图  例', ha='center', fontsize=9.5, fontweight='bold')
    items = [('#bdd7ee', 'Ⅰ 施工段（1#、2#、3#）'), ('#c6e0b4', 'Ⅱ 施工段（4#、5#、6#）'),
             ('#fff2cc', 'Ⅲ 施工段（地下车库）')]
    for i, (c, t) in enumerate(items):
        ax.add_patch(Rectangle((lx + 8.0, ly + 12.0 - i * 4.6), 9.0, 3.2, fc=c, ec='k', lw=0.8))
        ax.text(lx + 19.0, ly + 13.6 - i * 4.6, t, va='center', fontsize=8.5)
    ax.add_patch(Polygon([[lx + 70.0, ly + 15.0], [lx + 68.0, ly + 11.4], [lx + 72.0, ly + 11.4]],
                         closed=True, fc='k', ec='none'))
    ax.text(lx + 74.0, ly + 13.2, '塔吊 ST70/27（6 台）', va='center', fontsize=8.5)
    ax.add_patch(Circle((lx + 71.0, ly + 5.5), 3.2, fill=False, ls=(0, (5, 5)), lw=0.7, ec='#9e9e9e'))
    ax.text(lx + 76.0, ly + 5.5, '塔吊覆盖半径 70 m', va='center', fontsize=8.5)
    ax.add_patch(Rectangle((lx + 112.0, ly + 12.0), 6.0, 1.0, fc='#e8e8e8', ec='#e8e8e8'))
    ax.text(lx + 120.0, ly + 13.6, '临时道路（宽 6.0）', va='center', fontsize=8.5)
    ax.plot([lx + 112.0, lx + 118.0], [ly + 6.0, ly + 6.0], lw=1.6, color=RED, ls=(0, (6, 2, 2, 2)))
    ax.text(lx + 120.0, ly + 6.0, '用地红线', va='center', fontsize=8.5)
    # 指北针
    ax.add_patch(Circle((-18.0, 92.0), 5.2, fill=False, lw=0.8))
    ax.annotate('', xy=(-18.0, 95.8), xytext=(-18.0, 88.2),
                arrowprops=dict(arrowstyle='-|>', lw=1.0, color='k'))
    ax.text(-18.0, 96.8, 'N', ha='center', va='bottom', fontsize=9, fontweight='bold')
    ax.text(-18.0, 83.4, '比例 1:500', ha='center', fontsize=9)
    ax.set_xlim(-26, 186)
    ax.set_ylim(-34, 106)
    save(fig, 'fig3-2', '图 3-2  施工段划分图')


# ==================== 图 3-3 ====================
def fig3_3():
    fig, ax = plt.subplots(figsize=(15.5, 9.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    DARK, MID, LIGHT = '#1f4e79', '#2e75b6', '#dae6f2'
    box(ax, 39.0, 87.0, 22.0, 7.5, '项目经理\n（1 人）', fc=DARK, ec=DARK, fs=10, bold=True)
    ax.text(62.5, 90.8, '决策层', fontsize=9, color=DARK, va='center')
    for x, t in [(12.0, '技术负责人\n（1 人）'), (39.0, '生产经理\n（1 人）'), (66.0, '商务经理\n（1 人）')]:
        box(ax, x, 73.0, 22.0, 7.5, t, fc=MID, ec=MID, fs=9)
    ax.text(89.5, 76.8, '管理层', fontsize=9, color=MID, va='center')
    ax.plot([50.0, 50.0], [87.0, 84.0], lw=1.0, color='k')
    ax.plot([23.0, 77.0], [84.0, 84.0], lw=1.0, color='k')
    for x in (23.0, 50.0, 77.0):
        ax.plot([x, x], [84.0, 80.5], lw=1.0, color='k')
    depts = ['工程部\n（6 人）', '技术部\n（4 人）', '质量部\n（3 人）', '安全部\n（3 人）',
             '物资部\n（3 人）', '商务部\n（3 人）', '综合办\n（3 人）']
    xs = [2.0 + i * 14.0 for i in range(7)]
    for (x, t) in zip(xs, depts):
        box(ax, x, 55.0, 12.0, 8.0, t, fc=LIGHT, ec=MID, fs=8.2)
    ax.plot([50.0, 50.0], [73.0, 67.0], lw=1.0, color='k')
    ax.plot([8.0, 92.0], [67.0, 67.0], lw=1.0, color='k')
    for x in xs:
        ax.plot([x + 6.0, x + 6.0], [67.0, 63.0], lw=1.0, color='k')
    crews = [('土建施工队\n（180 人）', 3.0, 36.0), ('机电安装队\n（90 人）', 35.0, 36.0),
             ('装饰装修队\n（80 人）', 67.0, 36.0)]
    for (t, x, y) in crews:
        box(ax, x, y, 30.0, 9.0, t, fc='#fbe6d4', ec='#b35c1e', fs=8.5)
    box(ax, 35.0, 20.0, 30.0, 9.0,
        '专业分包（桩基 / 支护 / 降水 / 幕墙）\n（按需进场，峰值 36 人）',
        fc='#fbe6d4', ec='#b35c1e', fs=8.2)
    ax.text(0.6, 40.5, '作业层', fontsize=9, color='#b35c1e', va='center')
    ax.plot([50.0, 50.0], [55.0, 49.0], lw=1.0, color='k')
    ax.plot([18.0, 82.0], [49.0, 49.0], lw=1.0, color='k')
    for x in (18.0, 50.0, 82.0):
        ax.plot([x, x], [49.0, 45.0], lw=1.0, color='k')
    ax.plot([50.0, 50.0], [45.0, 29.0], lw=1.0, ls=(0, (5, 3)), color=GREY)
    ax.text(50.0, 10.0, '管理班子合计 38 人；劳动力峰值 386 人（第 24 周）',
            ha='center', fontsize=9.5, color=BLUE)
    ax.text(50.0, 97.5, '项目管理组织机构', ha='center', fontsize=11, fontweight='bold')
    save(fig, 'fig3-3', '图 3-3  项目管理组织机构图')


if __name__ == '__main__':
    fig3_1()
    fig3_2()
    fig3_3()
    print('ALL DONE')
