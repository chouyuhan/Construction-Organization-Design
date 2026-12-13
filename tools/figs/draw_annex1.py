# -*- coding: utf-8 -*-
"""附件 1：图 6-1 基坑支护结构平面布置图（1:200）；图 6-2 基坑支护结构剖面图 1-1（1:100）。

绘制引擎：ezdxf（https://github.com/mozman/ezdxf）+ matplotlib 后端。
全部按 1:1 实尺寸（mm）建模，同时导出 .dxf（AutoCAD/QCAD/LibreCAD 可编辑）与 .png（插 Word）。
"""
import os


import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dxf_lib as D

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'attachments', 'annex1')

PL = 90700.0     # 基坑外包长（东西）
PW = 28700.0     # 基坑外包宽（南北）
AX = 350.0
DW = 4200.0
DW2 = 4700.0
PD = 700.0
PS = 1000.0
SEG = 20000.0
SD = 609.0
COL = 480.0


def fig6_1():
    doc = D.new_doc()
    msp = doc.modelspace()

    # ---------- 基坑轮廓 ----------
    D.rect(msp, 0, 0, PL, PW, layer='OUTLINE')
    D.rect(msp, AX, AX, PL - 2 * AX, PW - 2 * AX, layer='CENTER')

    # ---------- 水泥搅拌桩重力式挡墙（四周环带） ----------
    walls = [(0, -DW, PL, DW), (0, PW, PL, DW), (-DW, -DW, DW, PW + 2 * DW), (PL, -DW, DW, PW + 2 * DW)]
    for (x, y, w, h) in walls:
        pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        D.poly(msp, pts, close=True, layer='OUTLINE')
        D.hatch(msp, pts, pattern='ANSI31', scale=520, angle=45, layer='HATCH', color=8)
    for sy in (0, 1):
        xa, xb = PL / 2 - 14000, PL / 2 + 14000
        y0 = -DW2 if sy == 0 else PW
        pts = [(xa, y0), (xb, y0), (xb, y0 + DW2), (xa, y0 + DW2)]
        D.poly(msp, pts, close=True, layer='OUTLINE')
        D.hatch(msp, pts, pattern='ANSI31', scale=520, angle=45, layer='HATCH', color=8)

    # ---------- 钻孔灌注桩排桩（南、北长边中部各 20 m） ----------
    xa = (PL - SEG) / 2.0
    n = int(SEG / PS) + 1
    for i in range(n):
        x = xa + i * PS
        D.circle(msp, (x, -DW / 2.0), PD / 2.0, layer='PILE')
        D.circle(msp, (x, PW + DW / 2.0), PD / 2.0, layer='PILE')
    for yy in (-DW / 2.0, PW + DW / 2.0):
        D.rect(msp, xa - 350, yy - 400, SEG + 700, 800, layer='DASHED')

    # ---------- 两道钢管对撑 + 格构柱 ----------
    for i in range(3):
        x = xa + 2200 + i * 6700
        D.line(msp, (x, -DW / 2.0), (x, PW + DW / 2.0), layer='STEEL')
        D.circle(msp, (x, PW / 2.0), COL / 2.0, layer='CENTER')
    for (cx, sy) in [(xa, -1), (xa + SEG, -1), (xa, 1), (xa + SEG, 1)]:
        y0 = -DW / 2.0 if sy < 0 else PW + DW / 2.0
        p2 = (cx + (3600 if cx == xa else -3600), y0 + sy * 4200)
        D.line(msp, (cx, y0), p2, layer='STEEL')

    # ---------- 剖面线 ----------
    D.line(msp, (PL / 2, -DW - 3500), (PL / 2, PW + DW + 3500), layer='CENTER')
    D.text(msp, '1', PL / 2 + 600, PW + DW + 3800, h=800, align='LEFT')
    D.text(msp, '1', PL / 2 + 600, -DW - 4300, h=800, align='LEFT')
    D.line(msp, (-DW - 3500, PW / 2), (PL + DW + 3500, PW / 2), layer='CENTER')
    D.text(msp, '2', -DW - 4300, PW / 2 + 600, h=800, align='CENTER')
    D.text(msp, '2', PL + DW + 4300, PW / 2 + 600, h=800, align='CENTER')

    # ---------- 尺寸 ----------
    D.dim_h(msp, (0, 0), (PL, 0), -DW - 7000, text_h=780)
    D.dim_h(msp, (xa, 0), (xa + SEG, 0), -DW - 11500, text_h=640)
    D.dim_v(msp, (0, 0), (0, PW), -DW - 7000, text_h=780)
    D.dim_v(msp, (PL, 0), (PL, PW), PL + DW + 7000, text_h=780)

    # ---------- 说明（顶部） ----------
    note = ('说明：1. 基坑开挖深度 5.00 m，侧壁安全等级二级，环境保护等级二级；外包尺寸 90 700×28 700，面积 2 603 m²。\n'
            '          2. 南、北长边中部各 20 000 范围采用 Φ700@1000 钻孔灌注桩排桩，桩长 12 000，桩顶设 800×600 冠梁。\n'
            '          3. 其余部位采用水泥搅拌桩重力式挡墙，宽 4 200（长边中部加宽至 4 700），深 11 000，格栅式，水泥掺量 13%。\n'
            '          4. 内支撑两道，Φ609×16 钢管，标高 -1.700、-3.700，间距 6 700；立柱 4L125×12 格构柱。')
    D.mtext(msp, note, -DW - 4000, PW + DW + 9500, h=620, layer='TEXT', width=74000, align='LEFT')

    # ---------- 图例 ----------
    rows = [
        ('line', ('OUTLINE',), '基坑外包线'),
        ('line', ('CENTER',), '轴线 / 支撑中心线'),
        ('circle', (350.0, None), '钻孔灌注桩 Φ700@1000'),
        ('rect', (8,), '水泥搅拌桩重力式挡墙'),
        ('line', ('STEEL',), '钢管支撑 Φ609×16'),
        ('line', ('CENTER',), '冠梁 800×600'),
    ]
    D.legend_box(msp, PL + DW + 9000, PW + DW + 12000, 16000, rows, h=560)

    # ---------- 指北针 / 比例 / 标题栏 ----------
    D.north_arrow(msp, (-DW - 8000, PW + DW + 13000), r=2800, h=620)
    D.scale_bar(msp, -DW - 8000, -DW - 20000, label='比例 1:200', h=620, length=10000, seg=2000)
    D.title_block(msp, PL - 26000, -DW - 30000, 26000, '基坑支护结构平面布置图',
                  code='结施-01', scale='1:200')

    D.save(doc, OUT, 'fig6-1', figsize=(17.2, 9.6), dpi=200)


def fig6_2():
    doc = D.new_doc()
    msp = doc.modelspace()

    XSL = -DW - 8000.0            # 图面左边界
    XSR = PW + DW + 1500.0        # 土层右边界
    G = -450.0
    BOT = -5450.0
    DW_BOT = -11450.0
    PILE_TOP = -1050.0
    PILE_BOT = -13050.0
    SOIL_BOT = -21000.0
    NOTE_Y = -26500.0
    BASE = -33500.0

    layers = [(0.0, -1800.0, '① 杂填土'), (-1800.0, -4200.0, '② 吹填土'),
              (-4200.0, -9500.0, '③ 淤泥质粉质黏土'), (-9500.0, -16500.0, '④ 粉质黏土'),
              (-16500.0, SOIL_BOT, '⑤ 粉砂')]
    pats = {'① 杂填土': ('ANSI31', 450), '② 吹填土': ('ANSI37', 450),
            '③ 淤泥质粉质黏土': ('ANSI32', 500), '④ 粉质黏土': ('ANSI33', 500),
            '⑤ 粉砂': ('ANSI34', 380)}

    def soil_pieces(y1, y2):
        """土体填充分三块：坑左侧、坑右侧、坑底以下，避开基坑开挖空腔。"""
        return [
            [(XSL, y1), (-DW, y1), (-DW, y2), (XSL, y2)],
            [(PW + DW, y1), (XSR, y1), (XSR, y2), (PW + DW, y2)],
            [(-DW, max(min(y1, BOT), y2)), (PW + DW, max(min(y1, BOT), y2)),
             (PW + DW, min(y1, y2)), (-DW, min(y1, y2))],
        ]

    for (y1, y2, nm) in layers:
        p, s = pats[nm]
        if y1 > BOT:
            pieces = [[(XSL, y1), (-DW, y1), (-DW, y2), (XSL, y2)],
                      [(PW + DW, y1), (XSR, y1), (XSR, y2), (PW + DW, y2)]]
            if y2 < BOT:
                pieces.append([(XSL, BOT), (XSR, BOT), (XSR, y2), (XSL, y2)])
        else:
            pieces = [[(XSL, y1), (XSR, y1), (XSR, y2), (XSL, y2)]]
        for pts in pieces:
            D.poly(msp, pts, close=True, layer='SOIL')
            D.hatch(msp, pts, pattern=p, scale=s, layer='HATCH', color=8)
        D.text(msp, nm, XSL + 400, max((y1 + y2) / 2.0, -20200.0), h=520, align='LEFT')

    # 地面线、坑底轮廓
    D.line(msp, (XSL, G), (XSR, G), layer='OUTLINE')
    D.line(msp, (-DW, G), (-DW, DW_BOT), layer='OUTLINE')
    D.line(msp, (0, G), (0, BOT), layer='OUTLINE')
    D.line(msp, (0, BOT), (PW, BOT), layer='OUTLINE')
    D.line(msp, (PW, BOT), (PW, G), layer='OUTLINE')

    # 地下水位
    D.line(msp, (XSL, -1300), (XSR, -1300), layer='BLUE')
    D.text(msp, '地下水位 -1.300', 24000, -980, h=480, align='LEFT', layer='BLUE')

    # 重力式挡墙（格栅式）
    pts = [(0, G), (-DW, G), (-DW, DW_BOT), (0, DW_BOT)]
    D.poly(msp, pts, close=True, layer='OUTLINE')
    D.hatch(msp, pts, pattern='ANSI31', scale=300, angle=45, layer='HATCH', color=8)
    for k in range(5):
        xx = -DW + 420 + k * 840
        D.line(msp, (xx, G - 200), (xx, DW_BOT + 200), layer='THIN')

    # 冠梁 + 排桩
    cx = PW + DW / 2.0
    D.rect(msp, cx - 400, PILE_TOP, 800, 600, layer='OUTLINE')
    D.hatch(msp, [(cx - 400, PILE_TOP), (cx + 400, PILE_TOP), (cx + 400, PILE_TOP + 600),
                  (cx - 400, PILE_TOP + 600)], pattern='ANSI31', scale=150, layer='HATCH', color=8)
    pts = [(cx - PD / 2.0, PILE_TOP), (cx + PD / 2.0, PILE_TOP),
           (cx + PD / 2.0, PILE_BOT), (cx - PD / 2.0, PILE_BOT)]
    D.poly(msp, pts, close=True, layer='PILE')
    D.hatch(msp, pts, pattern='ANSI31', scale=420, angle=45, layer='HATCH', color=8)
    D.line(msp, (cx, PILE_TOP), (cx, PILE_BOT), layer='CENTER')

    # 支撑（坑内空腔标注）与围檩
    for (yy, nm) in [(-1700.0, '第一道支撑 Φ609×16  -1.700'), (-3700.0, '第二道支撑 Φ609×16  -3.700')]:
        D.line(msp, (0, yy), (PW, yy), layer='STEEL')
        D.rect(msp, -300, yy - SD / 2.0, 300, SD, layer='STEEL')
        D.rect(msp, PW, yy - SD / 2.0, 300, SD, layer='STEEL')
        D.text(msp, nm, PW / 2.0, yy + 700, h=520, align='CENTER')
    for yy in (-1700.0, -3700.0):
        D.rect(msp, PW - 260, yy - 460, 260, 920, layer='DASHED')
    D.line(msp, (PW - 130, -2700), (PW + 2200, -2700), layer='THIN')
    D.text(msp, '钢围檩 2[40b', PW + 2400, -2700, h=470, align='LEFT')

    D.text(msp, '坑底 -5.450', 17000, BOT - 900, h=540, align='LEFT')
    D.text(msp, '开挖深度 5.00 m', PW / 2.0, BOT + 760, h=540, align='CENTER')

    # 降水井
    for xx in (4500.0, 14500.0, 24500.0):
        pts = [(xx - 200, BOT), (xx + 200, BOT), (xx + 200, BOT - 8000), (xx - 200, BOT - 8000)]
        D.poly(msp, pts, close=True, layer='BLUE')
        D.hatch(msp, pts, pattern='ANSI37', scale=140, layer='HATCH', color=5)
    D.text(msp, '降水井 Φ400  L=8 000  @20 000（坑内）', PW / 2.0, BOT - 8900, h=490, align='CENTER')

    # 坑外超载
    for k in range(3):
        x0 = XSL + 500 + k * 1400
        D.line(msp, (x0, G + 700), (x0 + 800, G + 700), layer='RED')
        D.line(msp, (x0 + 400, G + 700), (x0 + 400, G), layer='RED')
    D.text(msp, 'q = 20 kPa', XSL + 4700, G + 700, h=470, align='LEFT', layer='RED')

    # 挡墙与排桩引出标注
    D.line(msp, (-DW / 2.0, G), (-DW / 2.0, G + 2600), layer='THIN')
    D.text(msp, '水泥搅拌桩重力式挡墙  宽 4 200  深 11 000  格栅式', -DW / 2.0, G + 3050,
           h=520, align='CENTER')
    D.text(msp, '水泥掺量 13%  28 d 抗压强度 ≥0.8 MPa', -DW / 2.0, G + 3850, h=480, align='CENTER')
    D.line(msp, (cx + PD / 2.0, -7000), (XSR + 900, -7000), layer='THIN')
    D.text(msp, 'Φ700 钻孔灌注桩', XSR + 1100, -6600, h=520, align='LEFT')
    D.text(msp, '桩长 12 000  桩顶 -1.050  桩底 -13.050', XSR + 1100, -7350, h=480, align='LEFT')
    D.text(msp, '桩顶冠梁 800×600  嵌固 7 600（插入比 1.52）', XSR + 1100, -8050, h=480, align='LEFT')

    # 标高标注
    marks = [(0.0, '±0.000'), (G, '-0.450'), (-1700.0, '-1.700'), (-3700.0, '-3.700'),
             (BOT, '-5.450'), (DW_BOT, '-11.450'), (PILE_BOT, '-13.050'), (SOIL_BOT, '-21.000')]
    for (yy, tx) in marks:
        D.line(msp, (XSR + 300, yy), (XSR + 1300, yy), layer='THIN')
        D.poly(msp, [(XSR + 300, yy), (XSR - 400, yy + 240), (XSR - 400, yy - 240)], close=True,
               layer='THIN')
        D.text(msp, tx, XSR + 1700, yy, h=500, align='LEFT')

    # 尺寸
    D.dim_v(msp, (-DW, G), (-DW, BOT), XSL - 1600, text_h=560)
    D.dim_v(msp, (-DW, G), (-DW, DW_BOT), XSL - 5200, text_h=560)
    D.dim_h(msp, (0, BOT), (PW, BOT), SOIL_BOT - 2600, text_h=780)

    # 说明
    note = ('注：1. 本图为合并表示的典型剖面——左侧为重力式挡墙段、右侧为排桩段，二者不在同一剖面位置，分别对应图 6-1 的 2-2、1-1 位置。\n'
            '        2. 土层：①杂填土 ②吹填土 ③淤泥质粉质黏土 ④粉质黏土 ⑤粉砂；场地土类别Ⅳ类，地下水位 -1.300。\n'
            '        3. 支撑与围檩随土方开挖分层设置：开挖至 -1.700 前完成第一道支撑，开挖至 -3.700 前完成第二道支撑，严禁超挖。\n'
            '        4. 坑内设 Φ400 降水井，井深 8 000，间距 20 000；坑外地面超载按 20 kPa 控制。')
    D.mtext(msp, note, XSL, NOTE_Y, h=520, layer='TEXT', width=56000, align='LEFT')

    # 图例与标题栏
    rows = [('rect', (8,), '水泥搅拌桩挡墙'), ('circle', (350.0, None), '钻孔灌注桩 Φ700'),
            ('line', ('STEEL',), '钢管支撑 Φ609×16'), ('line', ('BLUE',), '地下水位 / 降水井'),
            ('line', ('RED',), '坑外地面超载'), ('line', ('DASHED',), '冠梁 / 钢围檩')]
    D.legend_box(msp, XSR + 12500, -12500, 16000, rows, h=520, row_h=1400)
    D.scale_bar(msp, XSL, BASE + 3200, label='比例 1:100', h=640, length=5000, seg=1000)
    D.title_block(msp, XSR + 12500, BASE, 16000, '基坑支护结构剖面图 1-1',
                  code='结施-02', scale='1:100')
    D.text(msp, '1', PW / 2.0, G + 6200, h=1000, align='CENTER')
    D.text(msp, '1', PW / 2.0, SOIL_BOT - 1200, h=1000, align='CENTER')

    D.save(doc, OUT, 'fig6-2', figsize=(17.0, 9.4), dpi=200)


if __name__ == '__main__':
    fig6_1()
    fig6_2()
    print('ALL DONE')
