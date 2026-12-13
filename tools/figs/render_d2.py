# -*- coding: utf-8 -*-
"""render_d2 —— 用 D2（https://github.com/terrastruct/d2）把 .d2 源文件渲染为 SVG + PNG。

D2 的 PNG 后端依赖 Playwright，本机未安装；这里改为「D2 出 SVG → Chrome headless 截屏 →
PIL 按内容裁边」，得到与 SVG 同尺寸的干净 PNG。
"""
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
D2 = os.path.join(ROOT, 'tools', 'bin', 'd2-v0.6.7', 'bin', 'd2.exe')
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
FONT = r'C:\Windows\Fonts\simhei.ttf'


def _svg_size(path):
    root = ET.parse(path).getroot()
    vb = root.get('viewBox')
    if vb:
        parts = [float(v) for v in re.split(r'[\s,]+', vb.strip())]
        return int(parts[2]), int(parts[3])
    w = root.get('width', '1000').replace('px', '')
    h = root.get('height', '600').replace('px', '')
    return int(float(w)), int(float(h))


def _trim(path, pad=16):
    im = Image.open(path).convert('RGB')
    bg = Image.new('RGB', im.size, (255, 255, 255))
    diff = ImageChops.difference(im, bg)
    box = diff.getbbox()
    if box:
        x0, y0, x1, y1 = box
        x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
        x1, y1 = min(im.width, x1 + pad), min(im.height, y1 + pad)
        im = im.crop((x0, y0, x1, y1))
    im.save(path)
    return im.size


def render(src, outdir, name, layout='elk', scale=2, theme=None):
    os.makedirs(outdir, exist_ok=True)
    svg = os.path.join(outdir, name + '.svg')
    png = os.path.join(outdir, name + '.png')
    cmd = [D2, '--font-regular', FONT, '--font-bold', FONT,
           '--layout', layout, '--pad', '20']
    if theme:
        cmd += ['--theme', str(theme)]
    cmd += [src, svg]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError('d2 failed: ' + (r.stderr or r.stdout))
    w, h = _svg_size(svg)
    tmp = os.path.join(outdir, '_' + name + '_raw.png')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--default-background-color=FFFFFFFF',
                    '--force-device-scale-factor=%d' % scale,
                    '--window-size=%d,%d' % (w + 40, h + 40),
                    '--screenshot=' + tmp, svg],
                   capture_output=True, text=True)
    if not os.path.exists(tmp):
        raise RuntimeError('chrome screenshot failed for ' + svg)
    os.replace(tmp, png)
    size = _trim(png)
    print('  d2 -> %s  (%dx%d)' % (png, size[0], size[1]))
    return png


if __name__ == '__main__':
    src, outdir, name = sys.argv[1], sys.argv[2], sys.argv[3]
    layout = sys.argv[4] if len(sys.argv) > 4 else 'elk'
    render(src, outdir, name, layout=layout)