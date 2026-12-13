# -*- coding: utf-8 -*-
"""附件1（基坑支护平/剖面）、附件2（模板支架剖面、梁柱节点）工程图。matplotlib 生成。"""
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
from matplotlib.patches import Rectangle, FancyArrow, Polygon, Circle, FancyBboxPatch, Arc
from matplotlib.lines import Line2D
import numpy as np

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['svg.fonttype'] = 'none'
plt.rcParams['svg.hashsalt'] = 'cod-2026'

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT1 = os.path.join(ROOT, 'attachments', 'annex1')
OUT2 = os.path.join(ROOT, 'attachments', 'annex2')
os.makedirs(OUT1, exist_ok=True)
os.makedirs(OUT2, exist_ok=True)

BLUE = '#1f4e79'
GREY = '#444444'


def save(fig, folder, name, title):
    # 图名由图注给出（Word 图注），图内不再重复标题
    p = os.path.join(folder, name)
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


def north(ax, x, y, r=3.2):
    ax.add_patch(Circle((x, y), r, fill=False, lw=0.8))
    ax.annotate('', xy=(x, y + r * 0.82), xytext=(x, y - r * 0.82),
                arrowprops=dict(arrowstyle='-|>', lw=1.0, color='k'))
    ax.text(x, y + r * 1.12, 'N', ha='center', va='bottom', fontsize=9, fontweight='bold')


# ===================== 图 6-1 基坑支护结构平面布置图 =====================
def fig6_1():
    W, H = 90.7, 28.7
    fig, ax = plt.subplots(figsize=(16.5, 9.0))
    ax.set_aspect('equal')
    ax.axis('off')
    # 基坑开挖线
    ax.add_patch(Rectangle((0, 0), W, H, fill=False, lw=1.4, ec='k'))
    # 轴线
    ax.add_patch(Rectangle((0.35, 0.35), 90.0, 28.0, fill=False, lw=0.6, ls=(0, (6, 3)), ec=GREY))
    # 重力式挡墙带（宽 4.2，长边中部 4.7）
    band = [(0, H, W, 4.2), (0, -4.2, W, 4.2)]
    ax.add_patch(Rectangle((-4.2, -4.2), 4.2, H + 8.4, fill=False, lw=0.8, ec=BLUE))
    ax.add_patch(Rectangle((W, -4.2), 4.2, H + 8.4, fill=False, lw=0.8, ec=BLUE))
    ax.add_patch(Rectangle((-4.2, H), W + 8.4, 4.2, fill=False, lw=0.8, ec=BLUE))
    ax.add_patch(Rectangle((-4.2, -4.2), W + 8.4, 4.2, fill=False, lw=0.8, ec=BLUE))
    for x0 in np.arange(-4.2, W + 4.3, 0.6):
        ax.plot([x0, x0], [H, H + 4.2], lw=0.25, color=BLUE)
        ax.plot([x0, x0], [-4.2, 0], lw=0.25, color=BLUE)
    for y0 in np.arange(-4.2, H + 4.3, 0.6):
        ax.plot([-4.2, 0], [y0, y0], lw=0.25, color=BLUE)
        ax.plot([W, W + 4.2], [y0, y0], lw=0.25, color=BLUE)
    # 长边中部加宽 4.7
    ax.add_patch(Rectangle((33.0, H), 24.7, 0.5, fill=False, lw=1.0, ec=BLUE, ls='--'))
    ax.add_patch(Rectangle((33.0, -4.7), 24.7, 0.5, fill=False, lw=1.0, ec=BLUE, ls='--'))
    # 排桩段（长边中部 20 m）
    for x0 in np.arange(35.0, 55.1, 1.0):
        ax.add_patch(Circle((x0, H + 0.2), 0.35, fill=True, fc='white', ec='k', lw=0.7))
        ax.add_patch(Circle((x0, -0.2), 0.35, fill=True, fc='white', ec='k', lw=0.7))
    # 两道对撑
    for x0 in (40.0, 50.0):
        ax.plot([x0, x0], [0, H], lw=3.2, color=BLUE, solid_capstyle='butt')
        ax.plot([x0, x0], [0, H], lw=0.8, color='white', ls=(0, (4, 4)))
    # 角撑
    for (x0, y0, dx, dy) in [(0, 0, 1, 1), (W, 0, -1, 1), (0, H, 1, -1), (W, H, -1, -1)]:
        ax.plot([x0 + dx * 1.0, x0 + dx * 7.5], [y0 + dy * 1.0, y0 + dy * 7.5],
                lw=3.0, color=BLUE, solid_capstyle='butt')
    # 立柱
    for x0 in (40.0, 50.0):
        for y0 in (7.2, 21.5):
            ax.add_patch(Rectangle((x0 - 0.4, y0 - 0.4), 0.8, 0.8, fc='k'))
    # 剖面线
    ax.plot([45, 45], [-8.5, H + 8.5], lw=1.0, ls=(0, (12, 3, 2, 3)), color='k')
    ax.text(45.8, H + 7.0, '1', fontsize=11, fontweight='bold')
    ax.text(45.8, -8.6, '1', fontsize=11, fontweight='bold')
    ax.annotate('', xy=(44.4, H + 8.0), xytext=(45, H + 8.5), arrowprops=dict(arrowstyle='-|>', lw=0.8))
    ax.annotate('', xy=(44.4, -8.1), xytext=(45, -8.5), arrowprops=dict(arrowstyle='-|>', lw=0.8))
    # 标注
    dim_h(ax, 0, W, -9.6, '90 700（结构外边线）', off=0.4)
    dim_h(ax, 0.35, 90.35, -11.4, '90 000（轴线）', off=0.4)
    dim_v(ax, 0, H, W + 6.4, '28 700', off=0.5)
    dim_v(ax, 0.35, 28.35, W + 8.8, '28 000', off=0.5)
    dim_h(ax, -4.2, 0, H + 5.4, '4 200', off=0.3)
    dim_h(ax, 33.0, 57.7, H + 5.3, '4 700', off=0.35)
    # 文字标注
    ax.text(11.0, 19.5, '基  坑  开  挖  区\n开挖面积 2 603 ㎡\n挖深 5.00 m',
            ha='center', va='center', fontsize=10, color='#333333',
            bbox=dict(fc='white', ec='#999999', lw=0.5, pad=3))
    ax.text(-7.0, H / 2, '水泥搅拌桩重力式挡墙\n宽 4 200  桩长 11 000\n水泥掺量 13%', ha='center', va='center',
            fontsize=8.5, rotation=90, color=BLUE)
    ax.text(W + 7.4, H / 2, '水泥搅拌桩重力式挡墙\n宽 4 200  桩长 11 000', ha='center', va='center',
            fontsize=8.5, rotation=90, color=BLUE)
    ax.text(W / 2, H + 7.0, '水泥搅拌桩重力式挡墙（格栅式）', ha='center', va='bottom', fontsize=8.5, color=BLUE)
    ax.text(45, H + 2.3, '钻孔灌注桩排桩 Φ700@1000  L=12 000', ha='center', va='bottom', fontsize=8.5,
            bbox=dict(fc='white', ec='none', pad=1.0))
    ax.text(40.0, 14.0, 'Φ609×16\n钢支撑', ha='center', va='center', fontsize=8, color='white',
            bbox=dict(fc=BLUE, ec='none', pad=1.2))
    ax.text(50.0, 14.0, 'Φ609×16\n钢支撑', ha='center', va='center', fontsize=8, color='white',
            bbox=dict(fc=BLUE, ec='none', pad=1.2))
    ax.text(6.2, 6.2, '角撑', fontsize=8, rotation=45, color=BLUE)
    north(ax, -16.0, H + 8.0)
    ax.text(-16.0, -9.5, '比例 1:200', ha='center', fontsize=9)
    # 图例
    lx, ly = -20.0, -2.0
    ax.add_patch(Rectangle((lx - 0.5, ly - 8.5), 15.0, 15.5, fill=False, lw=0.8, ec='k'))
    ax.text(lx + 6.8, ly + 6.2, '图  例', ha='center', fontsize=9, fontweight='bold')
    items = [('搅拌桩重力式挡墙', 'band'), ('钻孔灌注桩排桩', 'pile'),
             ('钢支撑 Φ609×16', 'strut'), ('钢立柱 4L125×12', 'col'), ('剖面线', 'sec')]
    for i, (name, kind) in enumerate(items):
        yy = ly + 4.2 - i * 2.3
        if kind == 'band':
            ax.add_patch(Rectangle((lx, yy - 0.5), 3.0, 1.2, fc='white', ec=BLUE, lw=0.8))
            for xx in np.arange(lx, lx + 3.0, 0.3):
                ax.plot([xx, xx], [yy - 0.5, yy + 0.7], lw=0.3, color=BLUE)
        elif kind == 'pile':
            for xx in np.arange(lx + 0.3, lx + 2.9, 0.7):
                ax.add_patch(Circle((xx, yy), 0.28, fc='white', ec='k', lw=0.7))
        elif kind == 'strut':
            ax.plot([lx, lx + 3.0], [yy, yy], lw=3.2, color=BLUE)
        elif kind == 'col':
            ax.add_patch(Rectangle((lx + 1.1, yy - 0.4), 0.8, 0.8, fc='k'))
        else:
            ax.plot([lx, lx + 3.0], [yy, yy], lw=1.0, ls=(0, (12, 3, 2, 3)), color='k')
        ax.text(lx + 3.6, yy, name, va='center', fontsize=8)
    ax.set_xlim(-24, W + 12)
    ax.set_ylim(-14, H + 11)
    save(fig, OUT1, 'fig6-1', '图 6-1  基坑支护结构平面布置图')


# ===================== 图 6-2 基坑支护结构剖面图 =====================
def fig6_2():
    fig, ax = plt.subplots(figsize=(16.5, 9.0))
    ax.set_aspect('equal')
    ax.axis('off')
    PW = 28.7
    layers = [(-0.45, -2.25, '① 杂填土', '#e8e2d5'),
              (-2.25, -4.50, '② 吹填土', '#d9e6ef'),
              (-4.50, -8.20, '③ 淤泥质粉质黏土', '#c9d9e4'),
              (-8.20, -12.00, '④ 粉质黏土', '#e6dcc8'),
              (-12.00, -17.50, '⑤ 粉砂', '#efe6cf')]
    for (y1, y2, name, c) in layers:
        ax.add_patch(Rectangle((-9.0, y2), PW + 9.0 + 9.0, y1 - y2, fc=c, ec='k', lw=0.5))
        ax.text(-8.4, (y1 + y2) / 2.0, name, va='center', fontsize=8.5)
    # 地面线
    ax.plot([-9.0, PW + 9.0], [-0.45, -0.45], lw=1.4, color='k')
    ax.plot([-9.0, -0.45], [-0.45, -0.45], lw=1.4, color='k')
    # 左侧搅拌桩挡墙
    ax.add_patch(Rectangle((-4.2, -11.45), 4.2, 11.0, fc='none', ec=BLUE, lw=1.2))
    for xx in np.arange(-4.2, 0.01, 0.35):
        ax.plot([xx, xx], [-11.45, -0.45], lw=0.3, color=BLUE)
    for yy in np.arange(-11.45, -0.44, 0.35):
        ax.plot([-4.2, 0], [yy, yy], lw=0.3, color=BLUE)
    ax.text(-2.1, -12.6, '水泥搅拌桩重力式挡墙\n宽 4 200  L=11 000', ha='center', va='top',
            fontsize=8, color=BLUE)
    # 右侧灌注桩
    for yy in np.arange(-12.45, -0.45, 0.7):
        ax.add_patch(Circle((PW + 0.35, yy + 0.35), 0.35, fc='white', ec='k', lw=0.8))
    ax.add_patch(Rectangle((PW - 0.4, -0.45), 1.5, 0.6, fc='#cccccc', ec='k', lw=1.0))
    ax.text(PW + 2.4, -13.6, '钻孔灌注桩 Φ700@1000\nL=12 000  水下 C30', ha='center', va='top', fontsize=8)
    ax.annotate('冠梁 800×600', xy=(PW + 0.6, -0.75), xytext=(PW + 2.2, 0.55), fontsize=7.5,
                arrowprops=dict(arrowstyle='-', lw=0.5), va='center')
    # 坑底
    ax.plot([0, PW], [-5.45, -5.45], lw=1.6, color='k')
    ax.plot([0, 0], [-5.45, -0.45], lw=1.4, color='k')
    ax.plot([PW, PW], [-5.45, -0.45], lw=1.4, color='k')
    # 钢支撑
    for y0 in (-1.70, -3.70):
        ax.add_patch(Rectangle((0, y0 - 0.30), PW, 0.60, fc=BLUE, ec='k', lw=0.8, alpha=0.85))
        ax.text(8.5, y0, 'Φ609×16 钢管支撑', ha='center', va='center', fontsize=8.5, color='white')
    # 降水井
    for x0 in (4.0, 16.0, 26.0):
        ax.add_patch(Rectangle((x0 - 0.2, -8.45), 0.4, 8.0, fc='#9ecae1', ec='k', lw=0.6))
    ax.text(16.0, -9.2, '降水井 Φ400  L=8 000  @20 000', ha='center', va='top', fontsize=7.5)
    # 超载
    for x0 in (-8.0, -6.0, -5.4):
        ax.annotate('', xy=(x0, -0.45), xytext=(x0, 1.6),
                    arrowprops=dict(arrowstyle='-|>', lw=0.8, color='#c00000'))
    ax.text(-8.6, 1.8, 'q = 20 kPa', fontsize=8, color='#c00000')
    # 标高标注
    for y0, txt in [(-0.45, '-0.450'), (-1.70, '-1.700'), (-3.70, '-3.700'), (-5.45, '-5.450'),
                    (-11.45, '-11.450'), (-12.45, '-12.450')]:
        ax.plot([PW + 6.0, PW + 6.9], [y0, y0], lw=0.5, color='k')
        ax.text(PW + 7.1, y0, txt, va='center', fontsize=8)
    ax.plot([PW + 6.45, PW + 6.45], [-12.6, -0.3], lw=0.5, color='k')
    dim_v(ax, -5.45, -0.45, PW + 4.6, '5 000', off=0.3)
    dim_h(ax, 0, PW, -15.4, '28 700', off=0.4)
    dim_h(ax, -4.2, 0, 2.6, '4 200', off=0.3)
    ax.text(-2.1, -0.15, '自然地面', ha='center', va='bottom', fontsize=7.5)
    ax.set_xlim(-10, PW + 10)
    ax.set_ylim(-17.8, 3.6)
    save(fig, OUT1, 'fig6-2', '图 6-2  基坑支护结构剖面图（1-1 剖面）')


# ===================== 图 6-3 楼面模板支架剖面图 =====================
def fig6_3():
    fig, ax = plt.subplots(figsize=(16.5, 9.5))
    ax.set_aspect('equal')
    ax.axis('off')
    LH, TH = 4.50, 0.12
    BT = LH - TH
    poles = [0.0, 0.9, 1.8, 2.7, 3.6]
    top = BT - 0.30
    ledgers = [0.20, 1.70, 3.20, top]
    # 楼板
    ax.add_patch(Rectangle((-0.6, BT), 5.4, TH, fc='#d9d9d9', ec='k', lw=1.2))
    # 次楞
    for x0 in np.arange(-0.5, 4.75, 0.25):
        ax.add_patch(Rectangle((x0, BT - 0.05), 0.06, 0.05, fc='#f0e0c0', ec='k', lw=0.4))
    # 主楞（双钢管）
    for x0 in poles:
        for dx in (-0.03, 0.03):
            ax.add_patch(Circle((x0 + dx, BT - 0.10), 0.045, fc='white', ec='k', lw=0.6))
    # 立杆
    for x0 in poles:
        ax.plot([x0 - 0.024, x0 - 0.024], [0, top], lw=1.2, color='k')
        ax.plot([x0 + 0.024, x0 + 0.024], [0, top], lw=1.2, color='k')
        # 可调托座
        ax.plot([x0 - 0.05, x0 - 0.05, x0 + 0.05, x0 + 0.05], [top, BT - 0.15, BT - 0.15, top],
                lw=0.8, color='k')
        # 垫板
        ax.add_patch(Rectangle((x0 - 0.10, -0.05), 0.20, 0.05, fc='#c8a165', ec='k', lw=0.6))
    # 水平杆
    for y0 in ledgers:
        ax.plot([-0.05, 3.65], [y0, y0], lw=1.0, color='k')
        ax.plot([-0.05, 3.65], [y0 + 0.02, y0 + 0.02], lw=0.5, color='k')
    # 竖向剪刀撑
    ax.plot([-0.05, 3.65], [0.20, 3.20], lw=0.7, ls=(0, (8, 3)), color=BLUE)
    ax.plot([3.65, -0.05], [0.20, 3.20], lw=0.7, ls=(0, (8, 3)), color=BLUE)
    # 梁（右侧示意 300×700）
    ax.add_patch(Rectangle((4.0, BT - 0.70), 0.30, 0.70, fc='#d9d9d9', ec='k', lw=1.0))
    for x0 in (3.82, 4.48):
        ax.plot([x0 - 0.022, x0 - 0.022], [0, BT - 0.72], lw=1.1, color='k')
        ax.plot([x0 + 0.022, x0 + 0.022], [0, BT - 0.72], lw=1.1, color='k')
        ax.plot([x0 - 0.05, x0 - 0.05, x0 + 0.05, x0 + 0.05],
                [BT - 0.72, BT - 0.66, BT - 0.66, BT - 0.72], lw=0.8, color='k')
        ax.plot([x0 - 0.08, x0 + 0.08], [BT - 0.66, BT - 0.66], lw=1.4, color='k')
        ax.add_patch(Rectangle((x0 - 0.09, -0.05), 0.18, 0.05, fc='#c8a165', ec='k', lw=0.5))
    ax.plot([3.9, 4.4], [0, 0], lw=1.2, color='k')
    ax.text(4.15, BT - 0.35, '梁\n300×700', ha='center', va='center', fontsize=7.5)
    ax.annotate('梁下立杆加密 @900', xy=(4.48, 1.55), xytext=(5.35, 2.55), fontsize=7.5,
                arrowprops=dict(arrowstyle='-', lw=0.5), va='center')
    # 尺寸标注
    dim_h(ax, 0, 0.9, -0.55, '900', off=-0.30, fs=8)
    dim_h(ax, 0.9, 1.8, -0.55, '900', off=-0.30, fs=8)
    dim_h(ax, 1.8, 2.7, -0.55, '900', off=-0.30, fs=8)
    dim_h(ax, 2.7, 3.6, -0.55, '900', off=-0.30, fs=8)
    ax.text(1.8, -1.15, '立杆纵距 900（共 4 跨）', ha='center', fontsize=8.5)
    dim_v(ax, 0, top, 4.85, '4 080', off=0.12)
    dim_v(ax, 0, 1.70, 5.55, '1 500', off=0.12)
    dim_v(ax, 1.70, 3.20, 5.55, '1 500', off=0.12)
    dim_v(ax, 0, LH, 6.25, '层高 4 500', off=0.12)
    # 引线标注
    notes = [(1.35, BT - 0.02, '面板 15 mm 覆膜多层板', (2.0, LH + 0.75)),
             (2.05, BT - 0.05, '次楞 50×100@250', (2.6, LH + 0.45)),
             (2.72, BT - 0.10, '主楞 双钢管 Φ48.3×3.6', (3.3, LH + 0.15)),
             (2.72, top, '可调托座 伸出 ≤300', (4.4, LH + 1.15)),
             (1.80, 1.70, '水平杆（步距 1 500）', (1.30, 0.95)),
             (0.45, 0.20, '扫地杆（距底 200）', (-0.5, 0.55)),
             (0.90, 0.02, '木垫板 200×200×50', (-0.9, -0.35)),
             (2.40, 1.60, '竖向剪刀撑', (2.35, 1.35))]
    for (x1, y1, txt, (x2, y2)) in notes:
        ax.annotate(txt, xy=(x1, y1), xytext=(x2, y2), fontsize=7.5,
                    arrowprops=dict(arrowstyle='-', lw=0.5, color=GREY, shrinkA=0, shrinkB=2),
                    va='center')
    ax.plot([-0.05, 3.65], [0, 0], lw=1.4, color='k')
    ax.text(-0.35, -0.15, '楼面（-0.450）', ha='right', va='top', fontsize=8)
    ax.text(1.8, LH + 1.55, '支架搭设：立杆 Φ48.3×3.6  纵距 900  横距 900  步距 1 500',
            ha='center', fontsize=9, color=BLUE)
    ax.set_xlim(-1.6, 8.4)
    ax.set_ylim(-1.7, LH + 2.0)
    save(fig, OUT2, 'fig6-3', '图 6-3  楼面模板支架剖面图')


# ===================== 图 6-4 梁柱节点模板构造图 =====================
def fig6_4():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 8.6), gridspec_kw={'width_ratios': [1, 1.25]})
    for ax in (ax1, ax2):
        ax.set_aspect('equal')
        ax.axis('off')
    # --- 平面 ---
    ax1.add_patch(Rectangle((0, 0), 0.7, 0.7, fc='#d9d9d9', ec='k', lw=1.2))
    ax1.text(0.35, 0.35, '柱\n700×700', ha='center', va='center', fontsize=8)
    ax1.add_patch(Rectangle((-0.9, 0.20), 0.9, 0.30, fc='#eeeeee', ec='k', lw=1.0))
    ax1.add_patch(Rectangle((0.7, 0.20), 0.9, 0.30, fc='#eeeeee', ec='k', lw=1.0))
    ax1.add_patch(Rectangle((0.20, -0.9), 0.30, 0.9, fc='#eeeeee', ec='k', lw=1.0))
    ax1.add_patch(Rectangle((0.20, 0.7), 0.30, 0.9, fc='#eeeeee', ec='k', lw=1.0))
    # 柱箍
    for t in np.arange(0.0, 0.71, 0.175):
        ax1.plot([-0.05, 0.75], [t, t], lw=0.6, color=BLUE)
        ax1.plot([t, t], [-0.05, 0.75], lw=0.6, color=BLUE)
    # 对拉螺栓
    for t in np.arange(0.1, 0.71, 0.2):
        ax1.plot([-0.12, 0.82], [t, t], lw=0.4, color='#c00000', ls=(0, (1, 2)))
        ax1.plot([t, t], [-0.12, 0.82], lw=0.4, color='#c00000', ls=(0, (1, 2)))
    ax1.annotate('柱箍', xy=(0.0, 0.175), xytext=(-1.5, 0.85), fontsize=7.5,
                 arrowprops=dict(arrowstyle='-', lw=0.5))
    ax1.annotate('对拉螺栓 M12@600×500', xy=(0.5, 0.30), xytext=(-1.7, -0.55), fontsize=7.5,
                 arrowprops=dict(arrowstyle='-', lw=0.5))
    ax1.annotate('梁底模', xy=(1.2, 0.28), xytext=(1.05, 1.05), fontsize=7.5,
                 arrowprops=dict(arrowstyle='-', lw=0.5))
    ax1.annotate('梁侧模', xy=(1.55, 0.50), xytext=(1.6, -0.35), fontsize=7.5,
                 arrowprops=dict(arrowstyle='-', lw=0.5))
    dim_h(ax1, 0, 0.7, 1.35, '700', off=0.05)
    dim_h(ax1, -0.9, 0, -1.15, '900', off=-0.35)
    ax1.set_xlim(-2.0, 2.1)
    ax1.set_ylim(-1.7, 1.7)
    ax1.text(0.05, 1.62, '(a) 梁柱节点模板平面', ha='center', fontsize=9.5, fontweight='bold')
    # --- 立面 ---
    ax2.add_patch(Rectangle((0, 0), 0.7, 3.6, fc='#d9d9d9', ec='k', lw=1.2))
    ax2.add_patch(Rectangle((0, 2.9), 3.6, 0.7, fc='#d9d9d9', ec='k', lw=1.2))
    # 柱模
    ax2.plot([-0.03, -0.03], [0, 3.6], lw=1.4, color=BLUE)
    ax2.plot([0.73, 0.73], [0, 3.6], lw=1.4, color=BLUE)
    # 梁模
    ax2.plot([0, 3.6], [2.87, 2.87], lw=1.4, color=BLUE)
    ax2.plot([0, 3.6], [3.63, 3.63], lw=1.4, color=BLUE)
    # 柱箍
    for t in np.arange(0.2, 3.61, 0.4):
        ax2.plot([-0.08, 0.78], [t, t], lw=0.6, color=BLUE)
    # 梁侧对拉螺栓
    for t in np.arange(0.6, 3.61, 0.9):
        ax2.plot([t, t], [2.80, 3.70], lw=0.4, color='#c00000', ls=(0, (1, 2)))
    # 梁底支撑立杆
    for t in (0.95, 2.05, 3.15):
        ax2.plot([t - 0.02, t - 0.02], [0, 2.87], lw=0.9, color='k')
        ax2.plot([t + 0.02, t + 0.02], [0, 2.87], lw=0.9, color='k')
        ax2.plot([t - 0.06, t + 0.06], [2.87, 2.87], lw=1.6, color='k')
    # 清扫口
    ax2.add_patch(Rectangle((0.05, 0.05), 0.16, 0.14, fc='white', ec='#c00000', lw=0.9))
    ax2.annotate('清扫口', xy=(0.13, 0.12), xytext=(-0.95, -0.35), fontsize=7.5,
                 arrowprops=dict(arrowstyle='-', lw=0.5), color='#c00000')
    ax2.annotate('梁柱接头定型模板', xy=(0.55, 3.15), xytext=(1.55, 4.15), fontsize=7.5,
                 arrowprops=dict(arrowstyle='-', lw=0.5))
    ax2.annotate('梁底模 + 50×100 楞', xy=(1.45, 2.87), xytext=(2.35, 2.15), fontsize=7.5,
                 arrowprops=dict(arrowstyle='-', lw=0.5))
    ax2.annotate('梁侧模 对拉螺栓 M12@600', xy=(1.8, 3.25), xytext=(2.55, 3.95), fontsize=7.5,
                 arrowprops=dict(arrowstyle='-', lw=0.5))
    ax2.annotate('梁底承重立杆 @900', xy=(2.05, 1.2), xytext=(2.45, 0.45), fontsize=7.5,
                 arrowprops=dict(arrowstyle='-', lw=0.5))
    ax2.annotate('柱箍 @400', xy=(0.78, 2.0), xytext=(1.35, 1.55), fontsize=7.5,
                 arrowprops=dict(arrowstyle='-', lw=0.5))
    dim_v(ax2, 2.9, 3.6, -0.55, '700', off=-0.1, ha='right')
    dim_v(ax2, 0, 3.6, 4.1, '3 600', off=0.1)
    ax2.text(1.8, 4.55, '(b) 梁柱节点模板立面', ha='center', fontsize=9.5, fontweight='bold')
    ax2.set_xlim(-1.2, 4.6)
    ax2.set_ylim(-0.8, 4.9)
    save(fig, OUT2, 'fig6-4', '图 6-4  梁柱节点模板构造图')


if __name__ == '__main__':
    fig6_1()
    fig6_2()
    fig6_3()
    fig6_4()
    print('ALL DONE')
