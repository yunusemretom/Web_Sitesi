#!/usr/bin/env python3
"""Generate the YT brand assets from one vector definition.

Writes into public/:
  imgs/logo-mark.svg   the mark alone (transparent), used in nav and footer
  favicon.svg          the mark on a dark rounded tile
  favicon.ico          16/32/48 px
  favicon-32.png       32 px PNG fallback
  apple-touch-icon.png 180 px, square tile (iOS rounds the corners itself)
  imgs/logo-512.png    512 px tile, e.g. for structured data or profiles
  imgs/og-image.png    1200x630 social share image

The polygon coordinates were measured from the original logo render
(2000 px canvas) and are shifted into a 0-based viewBox by OX/OY.

Usage: python3 scripts/generate-brand-assets.py   (needs numpy, opencv-python, Pillow)
"""
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public')
OX, OY, W, H = 560, 386, 1046, 888

Y = [(566, 398), (710, 396), (956, 773), (1130, 505), (1292, 507), (809, 1267), (645, 1265), (873, 896)]
T = [(797, 393), (1600, 392), (1527, 508), (1013, 505), (1041, 567), (969, 674)]
D = [(1334, 562), (1495, 560), (1058, 1266), (901, 1268), (1127, 893), (1114, 868), (1178, 760), (1197, 776)]
K = [(1304, 968), (1331, 1268), (1222, 1264), (1192, 1148)]

BLUE = '#2F6AD9'      # the Y
ACCENT = '#4DA8FF'    # site accent, the small piece
GRAD_T = [(0, '#EEF2F5'), (.55, '#C9D6E2'), (1, '#4DA8FF')]   # T bar: silver -> accent, left to right
GRAD_D = [(0, '#E4EAEF'), (.6, '#B9CCDD'), (1, '#5FB1FF')]    # diagonal: bottom-left to top-right
TILE_BG = '#0B0F14'
PAGE_BG = (8, 10, 13)


def pts(poly):
    return ' '.join(f'{x - OX},{y - OY}' for x, y in poly)


def svg_parts():
    stops = lambda g: ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in g)
    defs = ('<defs>'
            f'<linearGradient id="ytm-a" x1="0" y1="0" x2="1" y2="0">{stops(GRAD_T)}</linearGradient>'
            f'<linearGradient id="ytm-b" x1="0" y1="1" x2="1" y2="0">{stops(GRAD_D)}</linearGradient>'
            '</defs>')
    shapes = (f'<polygon fill="{BLUE}" points="{pts(Y)}"/>'
              f'<polygon fill="url(#ytm-a)" points="{pts(T)}"/>'
              f'<polygon fill="url(#ytm-b)" points="{pts(D)}"/>'
              f'<polygon fill="{ACCENT}" points="{pts(K)}"/>')
    return defs, shapes


def write_svgs():
    defs, shapes = svg_parts()
    with open(os.path.join(ROOT, 'imgs', 'logo-mark.svg'), 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Yunus Emre Tom">{defs}{shapes}</svg>\n')
    s = 1300
    with open(os.path.join(ROOT, 'favicon.svg'), 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}">{defs}'
                f'<rect width="{s}" height="{s}" rx="260" fill="{TILE_BG}"/>'
                f'<g transform="translate({(s - W) / 2:.0f} {(s - H) / 2:.0f})">{shapes}</g></svg>\n')


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def gradient(t, stops):
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,))
    for (o0, c0), (o1, c1) in zip(stops, stops[1:]):
        m = (t >= o0) & (t <= o1)
        f = ((t - o0) / max(o1 - o0, 1e-6))[..., None]
        out[m] = (hexrgb(c0) * (1 - f) + hexrgb(c1) * f)[m]
    return out


def render_mark(width, ss=4):
    """RGBA image of the mark, `width` px wide, antialiased by supersampling."""
    s = width / W
    ww, hh = int(round(W * s * ss)), int(round(H * s * ss))
    rgb = np.zeros((hh, ww, 3))
    alpha = np.zeros((hh, ww))
    yy, xx = np.mgrid[0:hh, 0:ww]

    def poly(p, fill):
        sp = np.array([((x - OX) * s * ss, (y - OY) * s * ss) for x, y in p])
        m = np.zeros((hh, ww), np.uint8)
        cv2.fillPoly(m, [sp.astype(np.int32)], 255)
        m = m > 0
        x0, x1, y0, y1 = sp[:, 0].min(), sp[:, 0].max(), sp[:, 1].min(), sp[:, 1].max()
        if fill == 'T':
            col = gradient((xx - x0) / (x1 - x0), GRAD_T)
        elif fill == 'D':
            col = gradient(((xx - x0) / (x1 - x0) + (y1 - yy) / (y1 - y0)) / 2, GRAD_D)
        else:
            col = np.broadcast_to(hexrgb(fill), (hh, ww, 3))
        rgb[m] = col[m]
        alpha[m] = 255

    poly(Y, BLUE)
    poly(T, 'T')
    poly(D, 'D')
    poly(K, ACCENT)
    big = np.dstack([rgb, alpha])
    small = cv2.resize(big, (int(round(W * s)), int(round(H * s))), interpolation=cv2.INTER_AREA)
    return Image.fromarray(np.clip(small, 0, 255).astype(np.uint8), 'RGBA')


def tile(size, radius_frac=0.2, mark_frac=0.8):
    ss = 4
    big = Image.new('RGBA', (size * ss, size * ss), (0, 0, 0, 0))
    ImageDraw.Draw(big).rounded_rectangle([0, 0, size * ss - 1, size * ss - 1], radius=int(size * ss * radius_frac),
                                          fill=tuple(hexrgb(TILE_BG).astype(int)) + (255,))
    canvas = big.resize((size, size), Image.LANCZOS)
    mark = render_mark(int(size * mark_frac))
    canvas.alpha_composite(mark, ((size - mark.width) // 2, (size - mark.height) // 2))
    return canvas


def share_image():
    w, h = 1200, 630
    img = Image.new('RGBA', (w, h), PAGE_BG + (255,))
    # faint grid, faded out away from the mark
    grid = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    g = ImageDraw.Draw(grid)
    for x in range(0, w, 48):
        g.line([(x, 0), (x, h)], fill=(242, 244, 245, 12))
    for y in range(0, h, 48):
        g.line([(0, y), (w, y)], fill=(242, 244, 245, 12))
    yy, xx = np.mgrid[0:h, 0:w]
    fade = np.clip(1 - np.hypot((xx - 300) / 700, (yy - 315) / 420), 0, 1)
    ga = np.array(grid)
    ga[..., 3] = (ga[..., 3] * fade).astype(np.uint8)
    img.alpha_composite(Image.fromarray(ga))
    mark = render_mark(400)
    img.alpha_composite(mark, (96, (h - mark.height) // 2))
    d = ImageDraw.Draw(img)
    bold = ImageFont.truetype('/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf', 64)
    mono = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 22)
    d.text((580, 238), 'Yunus Emre Tom', font=bold, fill=(242, 244, 245, 255))
    d.text((582, 330), 'ENGINEERING · SOFTWARE · ROBOTICS', font=mono, fill=(154, 164, 174, 255))
    d.rectangle([582, 382, 622, 384], fill=(77, 168, 255, 255))
    img.convert('RGB').save(os.path.join(ROOT, 'imgs', 'og-image.png'), optimize=True)


def main():
    os.makedirs(os.path.join(ROOT, 'imgs'), exist_ok=True)
    write_svgs()
    tile(32).save(os.path.join(ROOT, 'favicon-32.png'))
    tile(180, radius_frac=0).save(os.path.join(ROOT, 'apple-touch-icon.png'))
    icons = [tile(s) for s in (16, 32, 48)]
    icons[2].save(os.path.join(ROOT, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)], append_images=icons[:2])
    tile(512).save(os.path.join(ROOT, 'imgs', 'logo-512.png'))
    share_image()
    print('brand assets written to', os.path.normpath(ROOT))


if __name__ == '__main__':
    main()
