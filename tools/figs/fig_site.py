# -*- coding: utf-8 -*-
"""图 7-1 施工现场平面布置图（附件 5）。"""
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
from matplotlib.patches import Rectangle, Polygon, Circle
import numpy as np

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['svg.fonttype'] = 'none'
plt.rcParams['svg.hashsalt'] = 'cod-2026'

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'attachments', 'annex5')
os.makedirs(OUT, exist_ok=True)
RED = '#c00000'
BLUE = '#2e75b6'
GOLD = '#bf8f00'


def save(fig, name, title):
    # 图名由图注给出（Word 图注），图内不再重复标题
    p = os.path.join(OUT, name)
    fig.savefig(p + '.png', dpi=200, bbox_inches='tight', facecolor='white')
    fig.savefig(p + '.svg', bbox_inches='tight', facecolor='white', metadata={'Date': None})
    plt.close(fig)
    print('saved', p)


def rect(ax, x, y, w, h, label, fc, fs=7.0, z=6, ec='k', lw=0.8, ls='-'):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))
    if label:
        ax.text(x + w / 2.0, y + h / 2.0, label, ha='center', va='center',
                fontsize=fs, zorder=z + 1, linespacing=1.3)


def fig7_1():
    fig, ax = plt.subplots(figsize=(17.4, 11.2))
    ax.set_aspect('equal')
    ax.axis('off')
    # 用地红线
    red = [(8, 8), (192, 8), (196, 40), (194, 118), (150, 126), (60, 126), (12, 118), (6, 44)]
    ax.add_patch(Polygon(red, closed=True, fill=False, lw=1.8, ec=RED, ls=(0, (14, 5, 4, 5)), zorder=1))
    ax.text(10.0, 127.5, '用地红线', fontsize=8.5, color=RED)
    # 校园道路
    ax.plot([-10, 210], [-4, -4], lw=10, color='#e8e8e8', zorder=0)
    ax.plot([-10, 210], [-4, -4], lw=0.8, color='#b0b0b0', zorder=0)
    ax.text(100, -8.5, '南侧赤峰路', ha='center', fontsize=8.5)
    ax.plot([-8, -8], [-4, 132], lw=8, color='#e8e8e8', zorder=0)
    ax.text(-12, 62, '校园道路 1', rotation=90, ha='center', va='center', fontsize=8)
    ax.plot([204, 204], [-4, 132], lw=8, color='#e8e8e8', zorder=0)
    ax.text(208, 62, '校园道路 2', rotation=90, ha='center', va='center', fontsize=8)
    # 环形临时道路
    ax.plot([18, 182, 182, 18, 18], [18, 18, 112, 112, 18], lw=8.0,
            color='#dedede', zorder=2, solid_joinstyle='miter')
    ax.plot([18, 182, 182, 18, 18], [18, 18, 112, 112, 18], lw=1.0,
            color='#909090', zorder=2, solid_joinstyle='miter')
    ax.plot([18, 182], [62, 62], lw=4.2, color='#dedede', zorder=2)
    ax.plot([18, 182], [62, 62], lw=0.8, color='#909090', zorder=2)
    ax.annotate('环形临时道路 宽 6.0（双车道）', xy=(140.0, 18.0), xytext=(140.0, 9.5),
                fontsize=7.5, ha='center', arrowprops=dict(arrowstyle='-', lw=0.5))
    # 拟建建筑
    def bldg(cx, cy, w, h, ang, label, fs=8.2):
        th = np.deg2rad(ang)
        pts = np.array([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]])
        R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        pts = pts @ R.T + np.array([cx, cy])
        ax.add_patch(Polygon(pts, closed=True, fc='#dbe5f1', ec='k', lw=1.3, zorder=4))
        ax.text(cx, cy, label, ha='center', va='center', fontsize=fs, zorder=5,
                fontweight='bold', linespacing=1.3)
    bldg(50, 96, 40, 12, 0, '1#   12F\n40×12  H=54.0')
    bldg(104, 96, 40, 12, 0, '2#   12F\n40×12  H=54.0')
    bldg(166, 86, 50, 12, -16, '3#   12F\n50×12')
    bldg(46, 46, 50, 12, 14, '4#   12F\n50×12')
    bldg(104, 42, 40, 12, 0, '5#   12F\n40×12  H=54.0')
    bldg(157, 42, 40, 12, 0, '6#   12F\n40×12')
    ax.add_patch(Rectangle((48.0, 68.0), 90.7, 24.0, fc='#f2f2f2', ec='k', lw=1.0,
                           ls=(0, (6, 3)), zorder=3))
    ax.text(93.35, 80.0, '地下车库（地下一层，埋深 -1.100~-4.700）\n90 700×28 700',
            ha='center', va='center', fontsize=8.0, zorder=5)
    # 塔吊
    cranes = [(48, 78), (100, 78), (150, 76), (42, 60), (100, 60), (152, 60)]
    for (cx, cy) in cranes:
        ax.add_patch(Circle((cx, cy), 70.0, fill=False, ls=(0, (4, 6)), lw=0.5,
                            ec='#a6a6a6', alpha=0.50, zorder=1))
    for (cx, cy) in cranes:
        ax.add_patch(Rectangle((cx - 1.8, cy - 1.8), 3.6, 3.6, fc='#404040', ec='k', lw=0.7, zorder=7))
        ax.plot([cx - 6.5, cx + 6.5], [cy, cy], lw=1.1, color='#404040', zorder=6)
    ax.annotate('塔吊 ST70/27 ×6（R=70 m，端部 2.7 t）', xy=(150, 76), xytext=(112, 124.0),
                fontsize=8, ha='center', arrowprops=dict(arrowstyle='-', lw=0.5))
    # 大门与洗车槽、门卫
    for gx, ha, tx, lbl in [(18.0, 'right', -3.0, '西施工大门\n宽 8.0'),
                            (182.0, 'left', 3.0, '东施工大门\n宽 8.0')]:
        ax.plot([gx, gx], [55.0, 69.0], lw=9, color='white', zorder=8)
        ax.plot([gx, gx], [55.0, 69.0], lw=1.4, color='k', zorder=9)
        ax.text(gx + tx, 62.0, lbl, ha=ha, va='center', fontsize=8)
    rect(ax, 19.5, 47.0, 5.2, 2.6, '洗车槽', '#ffe699', fs=6.2, z=9)
    rect(ax, 19.5, 70.0, 3.4, 2.4, '门卫', '#ffe699', fs=6.2, z=9)
    rect(ax, 175.3, 47.0, 5.2, 2.6, '洗车槽', '#ffe699', fs=6.2, z=9)
    rect(ax, 177.1, 70.0, 3.4, 2.4, '门卫', '#ffe699', fs=6.2, z=9)
    # 顶部加工棚与堆场带（y 104~112）
    rect(ax, 22.0, 104.0, 14.0, 7.0, '钢筋加工棚①\n14×7', '#fce4d6', fs=7.0)
    rect(ax, 40.0, 104.0, 11.0, 7.0, '钢筋堆场', '#f2f2f2', fs=6.8)
    rect(ax, 104.0, 104.0, 11.0, 7.0, '模板堆场', '#f2f2f2', fs=6.8)
    rect(ax, 118.0, 104.0, 11.0, 7.0, '砌块堆场', '#f2f2f2', fs=6.8)
    rect(ax, 160.0, 104.0, 14.0, 7.0, '木工加工棚\n14×7', '#e2efda', fs=7.0)
    # 底部辅助区带（y 22~36）
    rect(ax, 22.0, 22.0, 11.0, 8.0, '钢筋加工棚②\n11×8', '#fce4d6', fs=6.8)
    rect(ax, 36.0, 22.0, 10.0, 8.0, '砂石堆场', '#f2f2f2', fs=6.8)
    rect(ax, 62.0, 22.0, 40.0, 10.0,
         '临时办公区（2 层活动板房 6 间 3.6×6.0）\n办公室 / 会议室 / 资料室 / 监理',
         '#ddebf7', fs=7.0)
    rect(ax, 105.0, 22.0, 10.0, 10.0, '临时厕所\n淋浴', '#ddebf7', fs=6.6)
    rect(ax, 118.0, 22.0, 10.0, 10.0, '标准养护室', '#ddebf7', fs=6.6)
    rect(ax, 150.0, 22.0, 13.0, 8.0, '周转材料堆场', '#f2f2f2', fs=6.8)
    rect(ax, 166.0, 22.0, 12.0, 8.0, '砌体与砂浆\n搅拌区', '#e2efda', fs=6.6)
    # 南侧临时出土门与出土马道（基础阶段专用，回填后封闭）
    ax.plot([88.0, 88.0], [8.0, 68.0], lw=1.2, color='#7030a0', ls=(0, (7, 3)), zorder=7)
    ax.plot([96.0, 96.0], [8.0, 68.0], lw=1.2, color='#7030a0', ls=(0, (7, 3)), zorder=7)
    ax.annotate('', xy=(92.0, 12.0), xytext=(92.0, 64.0),
                arrowprops=dict(arrowstyle='-|>', lw=1.4, color='#7030a0'), zorder=7)
    ax.plot([86.0, 98.0], [8.0, 8.0], lw=9, color='white', zorder=8)
    ax.plot([86.0, 98.0], [8.0, 8.0], lw=1.4, color='#7030a0', zorder=9)
    ax.text(92.0, 3.4, '南侧临时出土门  宽 8.0（基础阶段，回填后封闭）',
            ha='center', va='top', fontsize=7.4, color='#7030a0')
    ax.text(97.6, 40.0, '出土马道 宽 8.0  i=1:8', fontsize=7.2, color='#7030a0', rotation=90,
            ha='left', va='center')
    # 混凝土泵位
    for (px, py, lb) in [(66.0, 66.0, '泵①'), (132.0, 66.0, '泵②')]:
        ax.add_patch(Circle((px, py), 1.6, fc=RED, ec='k', lw=0.7, zorder=9))
        ax.text(px, py - 3.2, lb + ' HBT40E-1407', fontsize=6.6, ha='center', zorder=9)
    # 临水临电
    ax.plot([22, 178], [15.0, 15.0], lw=1.7, color=BLUE, ls=(0, (10, 3)), zorder=5)
    ax.text(100.0, 12.2, '临时给水 Φ100 主管（环网，埋深 0.8）', ha='center', fontsize=7.4, color=BLUE)
    ax.plot([22, 178], [115.0, 115.0], lw=1.7, color=GOLD, ls=(0, (2, 2)), zorder=5)
    ax.text(100.0, 116.6, '临时用电 380/220 V 架空（TN-S 三级配电两级保护）', ha='center', fontsize=7.4, color=GOLD)
    for (tx, ty, lb) in [(24.0, 15.0, '总配电箱'), (176.0, 115.0, '分配电箱')]:
        ax.add_patch(Rectangle((tx - 1.3, ty - 1.3), 2.6, 2.6, fc=GOLD, ec='k', lw=0.7, zorder=9))
        ax.text(tx, ty - 3.0, lb, fontsize=6.4, ha='center', zorder=9)
    for (fx, fy) in [(19.0, 38.0), (19.0, 88.0), (181.0, 38.0), (181.0, 88.0)]:
        ax.add_patch(Rectangle((fx - 1.0, fy - 1.0), 2.0, 2.0, fc=RED, ec='none', zorder=9))
    # 生活区场外
    ax.annotate('', xy=(16.0, 13.0), xytext=(-4.0, 13.0),
                arrowprops=dict(arrowstyle='-|>', lw=1.0, color=RED, ls='--'))
    ax.text(-32.0, 20.0, '生活区（场外租用）\n距现场 1.2 km', ha='left', va='bottom',
            fontsize=7.6, color=RED)
    # 尺寸与指北针
    ax.annotate('', xy=(18, 118.5), xytext=(182, 118.5),
                arrowprops=dict(arrowstyle='<->', lw=0.6, color='k'))
    ax.text(62.0, 119.2, '约 164 m（东西向）', ha='center', fontsize=8)
    ax.annotate('', xy=(-16, 18), xytext=(-16, 112),
                arrowprops=dict(arrowstyle='<->', lw=0.6, color='k'))
    ax.text(-18.0, 65.0, '约 94 m（南北向）', rotation=90, ha='center', va='center', fontsize=8)
    ax.add_patch(Circle((-30.0, 104.0), 4.4, fill=False, lw=0.8))
    ax.annotate('', xy=(-30.0, 107.2), xytext=(-30.0, 100.8),
                arrowprops=dict(arrowstyle='-|>', lw=1.0, color='k'))
    ax.text(-30.0, 108.0, 'N', ha='center', va='bottom', fontsize=9, fontweight='bold')
    ax.text(-30.0, 97.0, '比例 1:500', ha='center', fontsize=8.5)
    # 图例
    lx, ly = 4.0, -52.0
    ax.add_patch(Rectangle((lx, ly), 196.0, 36.0, fill=False, lw=0.8, ec='k'))
    ax.text(lx + 98.0, ly + 32.4, '图  例', ha='center', fontsize=9.5, fontweight='bold')
    items = [('#dbe5f1', '拟建建筑'), ('#f2f2f2', '地下车库范围 / 堆场'), ('#fce4d6', '钢筋加工棚'),
             ('#e2efda', '木工加工棚 / 搅拌区'), ('#ddebf7', '办公与辅助用房'), ('#ffe699', '门卫 / 洗车槽'),
             ('#dedede', '临时道路'), ('#c00000', '混凝土泵位 / 消防箱')]
    for i, (c, t) in enumerate(items):
        col, row = i % 4, i // 4
        x0 = lx + 8.0 + col * 48.0
        y0 = ly + 24.0 - row * 6.6
        ax.add_patch(Rectangle((x0, y0 - 1.5), 6.0, 3.0, fc=c, ec='k', lw=0.7))
        ax.text(x0 + 7.6, y0, t, va='center', fontsize=7.6)
    x0 = lx + 8.0
    ax.add_patch(Rectangle((x0 + 1.6, ly + 9.6), 2.8, 2.8, fc='#404040', ec='k', lw=0.7))
    ax.plot([x0 + 1.6, x0 + 6.0], [ly + 11.0, ly + 11.0], lw=1.2, color='#404040')
    ax.text(x0 + 7.6, ly + 11.0, '塔吊 ST70/27', va='center', fontsize=7.6)
    x0 = lx + 8.0 + 48.0
    ax.plot([x0, x0 + 6.0], [ly + 11.0, ly + 11.0], lw=1.7, color=BLUE, ls=(0, (10, 3)))
    ax.text(x0 + 7.6, ly + 11.0, '临时给水 Φ100', va='center', fontsize=7.6)
    x0 = lx + 8.0 + 96.0
    ax.plot([x0, x0 + 6.0], [ly + 11.0, ly + 11.0], lw=1.7, color=GOLD, ls=(0, (2, 2)))
    ax.text(x0 + 7.6, ly + 11.0, '临时用电（架空）', va='center', fontsize=7.6)
    x0 = lx + 8.0 + 144.0
    ax.plot([x0, x0 + 6.0], [ly + 11.0, ly + 11.0], lw=1.7, color=RED, ls=(0, (6, 2, 2, 2)))
    ax.text(x0 + 7.6, ly + 11.0, '用地红线', va='center', fontsize=7.6)
    ax.add_patch(Circle((lx + 10.0, ly + 5.0), 2.4, fill=False, ls=(0, (4, 6)), lw=0.6, ec='#a6a6a6'))
    ax.text(lx + 15.6, ly + 5.0, '塔吊覆盖半径 70 m', va='center', fontsize=7.6)
    ax.text(lx + 66.0, ly + 5.0,
            '说明：生活区场外租用，场内不设宿舍；塔吊基础与车库底板同步施工；',
            va='center', fontsize=7.6, color=RED)
    ax.text(lx + 66.0, ly + 1.4,
            '施工大门设洗车槽与门卫，出入口道路宽 8.0 m，场内道路环通并硬化；南侧临时出土门仅基础阶段使用，土方回填后封闭。',
            va='center', fontsize=7.6, color=RED)
    ax.set_xlim(-42, 214)
    ax.set_ylim(-56, 128)
    save(fig, 'fig7-1', '图 7-1  施工现场平面布置图（附件 5）')


if __name__ == '__main__':
    fig7_1()
    print('ALL DONE')
