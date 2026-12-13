# -*- coding: utf-8 -*-
"""dxf_lib —— 基于 ezdxf（https://github.com/mozman/ezdxf）的施工图绘制助手。

约定：
  * 所有几何量单位为 mm（1:1 实尺寸），出图比例由 dimscale / 文字高度体现；
  * 图框、标题栏、图例、指北针、尺寸标注、填充、中文字体全部由本模块提供；
  * 每个图同时导出 .dxf（可在 AutoCAD / LibreCAD / QCAD 中打开编辑）与 .png（插入 Word）。
"""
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
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

import ezdxf
from ezdxf.enums import TextEntityAlignment
from ezdxf.addons.drawing import RenderContext, Frontend, config
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend

FONT = 'simhei.ttf'
STYLE = 'HZ'

# 图层：名称 -> (颜色索引, 线型)
LAYERS = {
    'OUTLINE': (7, 'CONTINUOUS'),
    'THIN': (8, 'CONTINUOUS'),
    'CENTER': (1, 'CENTER'),
    'DASHED': (2, 'DASHED'),
    'HIDDEN': (3, 'HIDDEN'),
    'PILE': (1, 'CONTINUOUS'),
    'SOIL': (94, 'CONTINUOUS'),
    'CONC': (251, 'CONTINUOUS'),
    'STEEL': (5, 'CONTINUOUS'),
    'HATCH': (253, 'CONTINUOUS'),
    'TEXT': (7, 'CONTINUOUS'),
    'DIM': (4, 'CONTINUOUS'),
    'RED': (1, 'CONTINUOUS'),
    'GREEN': (3, 'CONTINUOUS'),
    'BLUE': (5, 'CONTINUOUS'),
    'YELLOW': (2, 'CONTINUOUS'),
}


def new_doc():
    """新建 DXF 文档，注册中文字体与图层。"""
    doc = ezdxf.new('R2010', setup=True)
    doc.styles.add(STYLE, font=FONT)
    for name, (color, ltype) in LAYERS.items():
        if name not in doc.layers:
            doc.layers.add(name, color=color, linetype=ltype)
    doc.header['$INSUNITS'] = 4  # mm
    return doc


def text(msp, s, x, y, h=250, layer='TEXT', align='LEFT', rot=0.0, width=None):
    t = msp.add_text(s, height=h, rotation=rot,
                     dxfattribs={'style': STYLE, 'layer': layer})
    amap = {'LEFT': TextEntityAlignment.LEFT, 'CENTER': TextEntityAlignment.MIDDLE_CENTER,
            'RIGHT': TextEntityAlignment.RIGHT, 'TOP': TextEntityAlignment.TOP_CENTER,
            'BOTTOM': TextEntityAlignment.BOTTOM_CENTER}
    t.set_placement((x, y), align=amap[align])
    if width:
        t.dxf.width = width
    return t


def mtext(msp, s, x, y, h=250, layer='TEXT', width=6000, align='CENTER'):
    m = msp.add_mtext(s, dxfattribs={'style': STYLE, 'layer': layer,
                                     'char_height': h, 'width': width})
    m.set_location((x, y))
    if align == 'CENTER':
        m.dxf.attachment_point = 5  # MIDDLE_CENTER
    elif align == 'LEFT':
        m.dxf.attachment_point = 4  # MIDDLE_LEFT
    return m


def line(msp, p1, p2, layer='OUTLINE'):
    return msp.add_line(p1, p2, dxfattribs={'layer': layer})


def poly(msp, pts, close=False, layer='OUTLINE'):
    return msp.add_lwpolyline(pts, close=close, dxfattribs={'layer': layer})


def rect(msp, x, y, w, h, layer='OUTLINE'):
    return poly(msp, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True, layer=layer)


def circle(msp, c, r, layer='PILE'):
    return msp.add_circle(c, r, dxfattribs={'layer': layer})


def arc(msp, c, r, a1, a2, layer='OUTLINE'):
    return msp.add_arc(c, r, a1, a2, dxfattribs={'layer': layer})


def hatch(msp, boundary_pts, pattern='ANSI31', scale=400, angle=0.0, layer='HATCH', color=None):
    h = msp.add_hatch(color=color if color is not None else 8,
                      dxfattribs={'layer': layer})
    h.set_pattern_fill(pattern, scale=scale, angle=angle)
    h.paths.add_polyline_path(boundary_pts, is_closed=True)
    return h


def solid(msp, boundary_pts, layer='HATCH', color=8):
    h = msp.add_hatch(color=color, dxfattribs={'layer': layer})
    h.paths.add_polyline_path(boundary_pts, is_closed=True)
    h.set_solid_fill(color=color)
    return h


def _ov(text_h):
    return {
        'dimtxt': text_h,
        'dimasz': text_h * 0.7,
        'dimexe': text_h * 0.6,
        'dimexo': text_h * 0.4,
        'dimgap': text_h * 0.3,
        'dimdec': 0,
        'dimlfac': 1.0,
        'dimlunit': 2,
        'dimtad': 1,
        'dimtix': 1,
        'dimclrd': 4,
        'dimclre': 4,
        'dimclrt': 4,
    }


def dim_h(msp, p1, p2, base_y, text_h=200, layer='DIM'):
    d = msp.add_linear_dim(base=(0, base_y), p1=p1, p2=p2,
                           dxfattribs={'layer': layer}, override=_ov(text_h))
    d.render()
    return d


def dim_v(msp, p1, p2, base_x, text_h=200, layer='DIM'):
    d = msp.add_linear_dim(base=(base_x, 0), p1=p1, p2=p2, angle=90,
                           dxfattribs={'layer': layer}, override=_ov(text_h))
    d.render()
    return d


def dim_aligned(msp, p1, p2, dist, text_h=200, layer='DIM'):
    d = msp.add_aligned_dim(p1=p1, p2=p2, distance=dist,
                            dxfattribs={'layer': layer}, override=_ov(text_h))
    d.render()
    return d


def north_arrow(msp, c, r=1200, h=300):
    x, y = c
    circle(msp, c, r, layer='OUTLINE')
    line(msp, (x, y - r * 0.75), (x, y + r * 0.75), layer='OUTLINE')
    poly(msp, [(x, y + r * 0.78), (x - r * 0.16, y + r * 0.42),
               (x + r * 0.16, y + r * 0.42)], close=True, layer='OUTLINE')
    solid(msp, [(x, y + r * 0.78), (x - r * 0.16, y + r * 0.42),
                (x + r * 0.16, y + r * 0.42)], color=7)
    text(msp, 'N', x, y + r * 1.05, h=h, align='CENTER')


def scale_bar(msp, x, y, label='比例 1:200', h=250, length=5000, seg=1000):
    n = int(length / seg)
    for i in range(n):
        pts = [(x + i * seg, y), (x + (i + 1) * seg, y),
               (x + (i + 1) * seg, y + seg * 0.35), (x + i * seg, y + seg * 0.35)]
        if i % 2 == 0:
            solid(msp, pts, color=7)
        else:
            poly(msp, pts, close=True, layer='OUTLINE')
    for i in range(n + 1):
        line(msp, (x + i * seg, y - seg * 0.18), (x + i * seg, y + seg * 0.5), layer='THIN')
        text(msp, str(i), x + i * seg, y - seg * 0.55, h=h * 0.6, align='CENTER')
    text(msp, label, x + length + seg * 0.6, y, h=h, align='LEFT')


def legend_box(msp, x, y, w, rows, title='图  例', h=220, row_h=None):
    """rows: [(kind, params, label)]；kind ∈ line/rect/circle/tri/cross/hatch"""
    row_h = row_h or h * 3.2
    hh = row_h * (len(rows) + 1) + h
    rect(msp, x, y - hh, w, hh, layer='OUTLINE')
    text(msp, title, x + w / 2.0, y - h * 1.6, h=h, align='CENTER')
    for i, (kind, params, label) in enumerate(rows):
        cy = y - h * 2.4 - row_h * (i + 0.5)
        cx = x + w * 0.13
        _legend_glyph(msp, kind, params, cx, cy, row_h)
        text(msp, label, x + w * 0.26, cy, h=h, align='LEFT')
    return hh


def _legend_glyph(msp, kind, params, cx, cy, row_h):
    s = row_h * 0.55
    if kind == 'line':
        layer = params[0] if isinstance(params, (tuple, list)) else params
        line(msp, (cx - s, cy), (cx + s, cy), layer=layer)
    elif kind == 'rect':
        color, = params
        pts = [(cx - s, cy - s * 0.6), (cx + s, cy - s * 0.6),
               (cx + s, cy + s * 0.6), (cx - s, cy + s * 0.6)]
        poly(msp, pts, close=True, layer='OUTLINE')
        solid(msp, pts, color=color)
    elif kind == 'circle':
        r, color = params
        circle(msp, (cx, cy), r, layer='PILE')
        if color is not None:
            solid(msp, _circle_pts(cx, cy, r), color=color)
    elif kind == 'tri':
        pts = [(cx, cy + s), (cx - s * 0.9, cy - s * 0.8), (cx + s * 0.9, cy - s * 0.8)]
        poly(msp, pts, close=True, layer='OUTLINE')
        solid(msp, pts, color=7)
    elif kind == 'cross':
        line(msp, (cx - s, cy - s * 0.7), (cx + s, cy + s * 0.7), layer='OUTLINE')
        line(msp, (cx + s, cy - s * 0.7), (cx - s, cy + s * 0.7), layer='OUTLINE')
    elif kind == 'dash':
        layer = params[0] if isinstance(params, (tuple, list)) else params
        line(msp, (cx - s, cy), (cx + s, cy), layer=layer)


def _circle_pts(cx, cy, r, n=48):
    import math
    return [(cx + r * math.cos(2 * math.pi * i / n),
             cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def title_block(msp, x, y, w, title, code='', scale='1:200', date='2026-12'):
    """右下角标题栏：图名 / 图号 / 比例 / 日期。"""
    h = w / 6.0
    rect(msp, x, y, w, h * 2, layer='OUTLINE')
    line(msp, (x, y + h), (x + w, y + h), layer='OUTLINE')
    line(msp, (x + w * 0.68, y), (x + w * 0.68, y + h), layer='OUTLINE')
    line(msp, (x + w * 0.68, y + h * 0.5), (x + w, y + h * 0.5), layer='OUTLINE')
    # 标题字号按字数自适应，避免超出图框
    n = max(len(title), 1)
    th = min(h * 0.22, (w * 0.62) / (n * 1.30))
    text(msp, title, x + w * 0.34, y + h * 0.5, h=th, align='CENTER')
    text(msp, '图号  ' + code, x + w * 0.84, y + h * 0.72, h=h * 0.20, align='CENTER')
    text(msp, '比例  ' + scale, x + w * 0.84, y + h * 0.26, h=h * 0.20, align='CENTER')
    return h * 2


def render_png(doc, path, figsize=(16, 10), dpi=200, pad=0.01, title=None):
    """用 ezdxf 的 matplotlib 后端把 DXF 渲染成 PNG。"""
    msp = doc.modelspace()
    fig = plt.figure(figsize=figsize)
    ax = fig.add_axes([pad, pad, 1 - 2 * pad, 1 - 2 * pad])
    ax.set_axis_off()
    ctx = RenderContext(doc)
    cfg = config.Configuration(background_policy=config.BackgroundPolicy.WHITE)
    Frontend(ctx, MatplotlibBackend(ax), config=cfg).draw_layout(msp, finalize=True)
    if title:
        fig.text(0.5, 0.012, title, ha='center', va='bottom', fontsize=13, fontweight='bold')
    fig.savefig(path, dpi=dpi, facecolor='white', bbox_inches='tight')
    plt.close(fig)
    print('  png ->', path)


def save(doc, outdir, name, figsize=(16, 10), dpi=200, title=None):
    os.makedirs(outdir, exist_ok=True)
    dxf = os.path.join(outdir, name + '.dxf')
    doc.saveas(dxf)
    print('  dxf ->', dxf)
    render_png(doc, os.path.join(outdir, name + '.png'), figsize=figsize, dpi=dpi,
               title=title)
    return dxf


def extent(msp, margin=0.05):
    from ezdxf.bbox import extents
    box = extents(msp)
    if not box.has_data:
        return None
    x0, y0 = box.extmin.x, box.extmin.y
    x1, y1 = box.extmax.x, box.extmax.y
    dx, dy = x1 - x0, y1 - y0
    return (x0 - dx * margin, y0 - dy * margin, x1 + dx * margin, y1 + dy * margin)
