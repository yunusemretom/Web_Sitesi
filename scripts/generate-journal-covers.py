#!/usr/bin/env python3
"""Draw illustrative cover images for the engineering journal posts.

These are diagrams, not photographs: each one illustrates the topic of its
article (a PCB layout, a GNSS signal chart, a simulated tracking view) in the
site's palette. Output: 1600x1000 PNGs in the directory given as argv[1].

Usage: python3 scripts/generate-journal-covers.py <out_dir>
"""
import math
import os
import random
import sys
from PIL import Image, ImageDraw, ImageFont

W, H, SS = 1600, 1000, 2
BG = (8, 10, 13)
PANEL = (16, 20, 25)
LINE = (242, 244, 245, 26)
INK = (242, 244, 245)
MUTED = (154, 164, 174)
FAINT = (101, 113, 125)
ACCENT = (77, 168, 255)
BLUE = (47, 106, 217)
COPPER = (201, 168, 106)
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'


def font(px):
    return ImageFont.truetype(MONO, px * SS)


def canvas():
    img = Image.new('RGBA', (W * SS, H * SS), BG + (255,))
    grid = Image.new('RGBA', img.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(grid)
    for x in range(0, W * SS, 40 * SS):
        g.line([(x, 0), (x, H * SS)], fill=(242, 244, 245, 8), width=SS)
    for y in range(0, H * SS, 40 * SS):
        g.line([(0, y), (W * SS, y)], fill=(242, 244, 245, 8), width=SS)
    img.alpha_composite(grid)
    return img


def S(*v):
    return [x * SS for x in v]


def finish(img, path):
    img.resize((W, H), Image.LANCZOS).convert('RGB').save(path, optimize=True)


def label(d, xy, text, size=18, fill=MUTED):
    d.text(S(*xy), text, font=font(size), fill=fill)


# ---------------------------------------------------------------- 1. PCB layout
def pcb(path):
    img = canvas()
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    bx0, by0, bx1, by1 = 330, 150, 1270, 850
    d.rounded_rectangle(S(bx0, by0, bx1, by1), radius=40 * SS, fill=(14, 22, 28, 255))
    # ground pour hatch, clipped to the board outline
    hatch = Image.new('RGBA', img.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(hatch)
    for k in range(-700, 1000, 22):
        hd.line(S(bx0 + k, by1, bx0 + k + 700, by0), fill=(30, 46, 56, 255), width=SS)
    clip = Image.new('L', img.size, 0)
    ImageDraw.Draw(clip).rounded_rectangle(S(bx0, by0, bx1, by1), radius=40 * SS, fill=255)
    layer.paste(hatch, (0, 0), Image.composite(hatch.getchannel('A'), Image.new('L', img.size, 0), clip))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(S(bx0, by0, bx1, by1), radius=40 * SS, outline=(60, 82, 96, 255), width=3 * SS)
    # mounting holes
    for hx, hy in [(bx0 + 55, by0 + 55), (bx1 - 55, by0 + 55), (bx0 + 55, by1 - 55), (bx1 - 55, by1 - 55)]:
        d.ellipse(S(hx - 26, hy - 26, hx + 26, hy + 26), fill=COPPER + (255,))
        d.ellipse(S(hx - 15, hy - 15, hx + 15, hy + 15), fill=BG + (255,))

    def trace(points, col=COPPER, w=5):
        d.line([tuple(S(*p)) for p in points], fill=col + (255,), width=w * SS, joint='curve')

    def via(x, y):
        d.ellipse(S(x - 9, y - 9, x + 9, y + 9), fill=COPPER + (255,))
        d.ellipse(S(x - 4, y - 4, x + 4, y + 4), fill=BG + (255,))

    # MCU (QFP)
    mx, my, ms = 760, 520, 150
    for i in range(12):
        px = mx - ms / 2 + 10 + i * 11.5
        py = my - ms / 2 + 10 + i * 11.5
        d.rectangle(S(px, my - ms / 2 - 16, px + 5, my - ms / 2), fill=COPPER + (255,))
        d.rectangle(S(px, my + ms / 2, px + 5, my + ms / 2 + 16), fill=COPPER + (255,))
        d.rectangle(S(mx - ms / 2 - 16, py, mx - ms / 2, py + 5), fill=COPPER + (255,))
        d.rectangle(S(mx + ms / 2, py, mx + ms / 2 + 16, py + 5), fill=COPPER + (255,))
    d.rectangle(S(mx - ms / 2, my - ms / 2, mx + ms / 2, my + ms / 2), fill=(10, 12, 15, 255))
    d.ellipse(S(mx - ms / 2 + 14, my - ms / 2 + 14, mx - ms / 2 + 24, my - ms / 2 + 24), fill=(40, 46, 52, 255))
    # IMU near the board centre, with a dashed keep-out zone
    ix, iy = 960, 520
    for a in range(0, 360, 12):
        r0, r1 = math.radians(a), math.radians(a + 6)
        d.arc(S(ix - 92, iy - 92, ix + 92, iy + 92), a, a + 6, fill=ACCENT + (200,), width=2 * SS)
    d.rectangle(S(ix - 34, iy - 34, ix + 34, iy + 34), fill=(10, 12, 15, 255))
    for i in range(4):
        d.rectangle(S(ix - 34 + 10 + i * 14, iy - 44, ix - 34 + 16 + i * 14, iy - 34), fill=COPPER + (255,))
        d.rectangle(S(ix - 34 + 10 + i * 14, iy + 34, ix - 34 + 16 + i * 14, iy + 44), fill=COPPER + (255,))
    # SPI traces MCU -> IMU (equal length, over solid ground)
    for k, off in enumerate((-30, -10, 10, 30)):
        trace([(mx + ms / 2 + 16, my + off), (ix - 70, my + off), (ix - 70 + 0, iy + off * 0.6), (ix - 44, iy + off * 0.6)], ACCENT if k == 0 else COPPER, 4)
    # crystal with guard ring close to the MCU
    cx, cy = 600, 380
    d.rounded_rectangle(S(cx - 46, cy - 26, cx + 46, cy + 26), radius=6 * SS, outline=COPPER + (255,), width=3 * SS)
    d.rectangle(S(cx - 30, cy - 14, cx + 30, cy + 14), fill=(190, 196, 202, 255))
    trace([(cx + 46, cy), (mx - ms / 2 - 16, my - 50)], COPPER, 4)
    trace([(cx + 46, cy + 12), (mx - ms / 2 - 16, my - 38)], COPPER, 4)
    # buck regulator + inductor in a corner, isolated from the IMU
    lx, ly = 470, 720
    d.rounded_rectangle(S(lx - 60, ly - 60, lx + 60, ly + 60), radius=14 * SS, fill=(24, 28, 34, 255), outline=(90, 100, 110, 255), width=2 * SS)
    d.ellipse(S(lx - 36, ly - 36, lx + 36, ly + 36), outline=(120, 130, 140, 255), width=3 * SS)
    d.rectangle(S(lx + 90, ly - 30, lx + 150, ly + 30), fill=(10, 12, 15, 255))
    trace([(lx + 60, ly), (lx + 90, ly)], COPPER, 10)
    trace([(lx + 150, ly), (lx + 230, ly), (lx + 230, my + ms / 2 + 16)], COPPER, 8)
    # separate LDO for the IMU rail
    d.rectangle(S(1100, 700, 1160, 750), fill=(10, 12, 15, 255))
    trace([(1130, 700), (1130, 600), (ix + 20, iy + 44)], ACCENT, 4)
    # bottom-layer traces + vias
    for pts in [[(mx - 40, my + ms / 2 + 16), (mx - 40, 760), (640, 760)], [(mx + 40, my - ms / 2 - 16), (mx + 40, 250), (1080, 250), (1080, 330)]]:
        trace(pts, (91, 163, 217), 4)
    for v in [(640, 760), (1080, 330), (mx - 40, 760), (mx + 40, 250), (ix - 70, my - 30)]:
        via(*v)
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    label(d, (mx - 26, my - 10), 'U1', 20, INK)
    label(d, (ix - 22, iy - 120), 'U2 IMU', 18, ACCENT)
    label(d, (cx - 34, cy - 58), 'Y1 HSE', 18)
    label(d, (lx - 50, ly + 76), 'L1 BUCK', 18)
    label(d, (1086, 760), 'LDO', 18, ACCENT)
    label(d, (bx0 + 10, by1 + 26), 'F.Cu', 18, COPPER)
    label(d, (bx0 + 90, by1 + 26), 'B.Cu', 18, (91, 163, 217))
    label(d, (bx1 - 300, by1 + 26), 'IMU keep-out / solid GND', 18, FAINT)
    finish(img, path)


# ---------------------------------------------------------- 2. GNSS C/N0 chart
def gnss(path):
    img = canvas()
    d = ImageDraw.Draw(img)
    # sky plot
    cx, cy, r = 400, 500, 260
    for k in (1, 2, 3):
        d.ellipse(S(cx - r * k / 3, cy - r * k / 3, cx + r * k / 3, cy + r * k / 3), outline=(60, 70, 80, 255), width=2 * SS)
    d.line(S(cx - r, cy, cx + r, cy), fill=(50, 58, 66, 255), width=SS)
    d.line(S(cx, cy - r, cx, cy + r), fill=(50, 58, 66, 255), width=SS)
    for t, xy in (('N', (cx - 6, cy - r - 36)), ('E', (cx + r + 14, cy - 12)), ('S', (cx - 6, cy + r + 12)), ('W', (cx - r - 34, cy - 12))):
        label(d, xy, t, 18, FAINT)
    wedge = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(wedge).pieslice(S(cx - r, cy - r, cx + r, cy + r), 20, 50, fill=(77, 168, 255, 46))
    img.alpha_composite(wedge)
    d = ImageDraw.Draw(img)
    random.seed(7)
    sats = [('G05', 40, .55), ('G12', 120, .3), ('G17', 200, .7), ('G21', 250, .45), ('G24', 310, .8), ('E03', 160, .9), ('E11', 20, .85), ('G29', 280, .2)]
    for name, az, el in sats:
        a = math.radians(az - 90)
        x, y = cx + math.cos(a) * r * el, cy + math.sin(a) * r * el
        col = ACCENT if name in ('G12', 'G24') else INK
        d.ellipse(S(x - 9, y - 9, x + 9, y + 9), fill=col + (255,))
        label(d, (x + 14, y - 12), name, 16, MUTED)
    # interference source wedge
    label(d, (cx + 130, cy + 150), 'RFI?', 18, ACCENT)
    # C/N0 bars
    x0, y0, x1, y1 = 780, 260, 1480, 760
    d.line(S(x0, y1, x1, y1), fill=(70, 80, 90, 255), width=2 * SS)
    for k in range(5):
        yy = y1 - k * (y1 - y0) / 4
        d.line(S(x0, yy, x1, yy), fill=(242, 244, 245, 12), width=SS)
        label(d, (x0 - 54, yy - 10), f'{20 + k * 7}', 15, FAINT)
    label(d, (x0 - 54, y0 - 46), 'C/N0 dB-Hz', 16, FAINT)
    names = [s[0] for s in sats]
    bw = (x1 - x0) / len(names)
    for i, n in enumerate(names):
        nominal = 0.62 + 0.25 * random.random()
        jammed = nominal * (0.35 + 0.15 * random.random())
        bx = x0 + i * bw + bw * 0.18
        d.rectangle(S(bx, y1 - (y1 - y0) * nominal, bx + bw * 0.28, y1), fill=(70, 82, 96, 255))
        d.rectangle(S(bx + bw * 0.34, y1 - (y1 - y0) * jammed, bx + bw * 0.62, y1), fill=ACCENT + (255,))
        label(d, (bx - 2, y1 + 14), n, 15, MUTED)
    # AGC line
    pts = []
    for k in range(60):
        t = k / 59
        v = 0.25 + (0.55 if t > 0.55 else 0.0) * min(1, (t - 0.55) * 8) if t > 0.55 else 0.25 + 0.02 * math.sin(k)
        pts.append((x0 + t * (x1 - x0), y0 - 40 - v * 120 + 120))
    d.line([tuple(S(*p)) for p in pts], fill=COPPER + (255,), width=3 * SS)
    label(d, (x1 - 70, y0 - 70), 'AGC', 16, COPPER)
    d.rectangle(S(x0 + 10, y1 + 60, x0 + 30, y1 + 74), fill=(70, 82, 96, 255))
    label(d, (x0 + 40, y1 + 56), 'nominal', 15, MUTED)
    d.rectangle(S(x0 + 170, y1 + 60, x0 + 190, y1 + 74), fill=ACCENT + (255,))
    label(d, (x0 + 200, y1 + 56), 'under interference', 15, MUTED)
    finish(img, path)


# ------------------------------------------------- 3. simulated tracking view
def tracking(path):
    img = Image.new('RGBA', (W * SS, H * SS), BG + (255,))
    d = ImageDraw.Draw(img)
    # sky gradient + horizon (simulation viewport)
    for y in range(0, H * SS, 2 * SS):
        t = y / (H * SS)
        c = (int(14 + 22 * t), int(20 + 30 * t), int(30 + 40 * t))
        d.rectangle([0, y, W * SS, y + 2 * SS], fill=c + (255,))
    hz = 690
    d.rectangle(S(0, hz, W, H), fill=(18, 24, 22, 255))
    for k in range(-20, 40):
        d.line(S(800 + k * 60, hz, 800 + k * 260, H), fill=(30, 38, 34, 255), width=SS)
    d.line(S(0, hz, W, hz), fill=(70, 86, 96, 255), width=2 * SS)
    # target: fixed-wing silhouette
    tx, ty, sc = 1040, 360, 1.0
    wing = [(-170, 6), (-20, -10), (0, -24), (20, -10), (170, 6), (20, 14), (8, 60), (40, 76), (-40, 76), (-8, 60), (-20, 14)]
    d.polygon([tuple(S(tx + x * sc, ty + y * sc)) for x, y in wing], fill=(205, 212, 220, 255))
    # bounding box + label
    bx0, by0, bx1, by1 = tx - 200, ty - 60, tx + 200, ty + 110
    for (ax, ay, sx, sy) in [(bx0, by0, 1, 1), (bx1, by0, -1, 1), (bx0, by1, 1, -1), (bx1, by1, -1, -1)]:
        d.line(S(ax, ay, ax + 46 * sx, ay), fill=ACCENT + (255,), width=4 * SS)
        d.line(S(ax, ay, ax, ay + 46 * sy), fill=ACCENT + (255,), width=4 * SS)
    d.rectangle(S(bx0, by0 - 40, bx0 + 210, by0 - 6), fill=ACCENT + (255,))
    d.text(S(bx0 + 10, by0 - 36), 'uav  conf 0.87', font=font(18), fill=(6, 9, 12))
    # crosshair + error vector
    cx, cy = W / 2, H / 2
    d.ellipse(S(cx - 34, cy - 34, cx + 34, cy + 34), outline=INK + (200,), width=2 * SS)
    for a, b in [((cx - 70, cy), (cx - 40, cy)), ((cx + 40, cy), (cx + 70, cy)), ((cx, cy - 70), (cx, cy - 40)), ((cx, cy + 40), (cx, cy + 70))]:
        d.line(S(*a, *b), fill=INK + (200,), width=2 * SS)
    for k in range(0, 100, 6):
        t0, t1 = k / 100, min(1, (k + 3) / 100)
        d.line(S(cx + (tx - cx) * t0, cy + (ty + 20 - cy) * t0, cx + (tx - cx) * t1, cy + (ty + 20 - cy) * t1), fill=ACCENT + (255,), width=3 * SS)
    # HUD readouts
    d.rectangle(S(40, 40, 420, 210), fill=(8, 10, 13, 190))
    for i, (k, v) in enumerate([('mode', 'OFFBOARD'), ('alt', '84.2 m'), ('err_x', '+0.21'), ('err_y', '-0.13'), ('track', 'id 3')]):
        label(d, (64, 58 + i * 28), f'{k:<7}{v}', 18, INK if i == 0 else MUTED)
    d.rectangle(S(W - 380, H - 120, W - 40, H - 40), fill=(8, 10, 13, 190))
    label(d, (W - 356, H - 104), 'gazebo  /camera/image', 17, FAINT)
    label(d, (W - 356, H - 74), 'ros2  /tracker/target', 17, FAINT)
    finish(img, path)


# ------------------------------------- 4. fixed-wing UAV blueprint + mission
def uav(path):
    img = canvas()
    # mission layer: waypoint route and loiter circle behind the airframe
    route = Image.new('RGBA', img.size, (0, 0, 0, 0))
    r = ImageDraw.Draw(route)
    wps = [(170, 820), (330, 300), (700, 170), (1180, 210), (1440, 520), (1250, 860)]
    for (ax, ay), (bx, by) in zip(wps, wps[1:]):
        n = int(math.hypot(bx - ax, by - ay) / 18)
        for k in range(0, n, 2):
            t0, t1 = k / n, (k + 1) / n
            r.line(S(ax + (bx - ax) * t0, ay + (by - ay) * t0, ax + (bx - ax) * t1, ay + (by - ay) * t1), fill=ACCENT + (120,), width=3 * SS)
    lx, ly, lr = 1250, 860, 90
    for a in range(0, 360, 10):
        r.arc(S(lx - lr, ly - lr, lx + lr, ly + lr), a, a + 5, fill=ACCENT + (110,), width=2 * SS)
    img.alpha_composite(route)
    d = ImageDraw.Draw(img)
    for i, (x, y) in enumerate(wps):
        d.ellipse(S(x - 12, y - 12, x + 12, y + 12), outline=ACCENT + (255,), width=3 * SS, fill=BG + (255,))
        label(d, (x + 20, y - 30), 'HOME' if i == 0 else f'WP{i}', 16, ACCENT if i == 0 else MUTED)
    label(d, (lx - 60, ly + lr + 12), 'LOITER', 15, FAINT)

    # airframe, top view (high wing, twin-boom-free conventional tail, pusher prop)
    cx, cy = 800, 520
    air = Image.new('RGBA', img.size, (0, 0, 0, 0))
    a = ImageDraw.Draw(air)
    body = [(0, -250), (26, -215), (34, -120), (30, 120), (14, 230), (-14, 230), (-30, 120), (-34, -120), (-26, -215)]
    wing = [(-470, -50), (-34, -78), (34, -78), (470, -50), (470, 10), (34, 18), (-34, 18), (-470, 10)]
    tail = [(-170, 190), (-14, 176), (14, 176), (170, 190), (170, 232), (14, 236), (-14, 236), (-170, 232)]
    fill_wing, fill_body, edge = (36, 52, 68, 255), (210, 218, 226, 255), (120, 150, 175, 255)
    a.polygon([tuple(S(cx + x, cy + y)) for x, y in wing], fill=fill_wing, outline=edge)
    a.polygon([tuple(S(cx + x, cy + y)) for x, y in tail], fill=fill_wing, outline=edge)
    # control surfaces: ailerons + elevator hinge lines
    for sx in (-1, 1):
        a.line(S(cx + sx * 260, cy - 4, cx + sx * 450, cy - 2), fill=ACCENT + (255,), width=2 * SS)
        a.line(S(cx + sx * 260, cy - 4, cx + sx * 260, cy + 12), fill=ACCENT + (255,), width=2 * SS)
        a.line(S(cx + sx * 450, cy - 2, cx + sx * 450, cy + 10), fill=ACCENT + (255,), width=2 * SS)
    a.line(S(cx - 160, cy + 212, cx + 160, cy + 212), fill=ACCENT + (255,), width=2 * SS)
    a.polygon([tuple(S(cx + x, cy + y)) for x, y in body], fill=fill_body)
    # canopy / payload bay and pusher prop
    a.rounded_rectangle(S(cx - 16, cy - 190, cx + 16, cy - 120), radius=14 * SS, fill=(14, 20, 26, 255))
    a.rectangle(S(cx - 20, cy + 40, cx + 20, cy + 100), outline=(90, 100, 110, 255), width=2 * SS)
    a.line(S(cx - 70, cy + 246, cx + 70, cy + 246), fill=(150, 160, 170, 255), width=6 * SS)
    a.ellipse(S(cx - 8, cy + 238, cx + 8, cy + 254), fill=(150, 160, 170, 255))
    img.alpha_composite(air)
    d = ImageDraw.Draw(img)

    # blueprint annotations (no numeric specs: this is a generic illustration)
    def dim(x0, y0, x1, y1, text, tx, ty):
        d.line(S(x0, y0, x1, y1), fill=FAINT + (255,), width=SS)
        for x, y in ((x0, y0), (x1, y1)):
            if y0 == y1:
                d.line(S(x, y - 10, x, y + 10), fill=FAINT + (255,), width=SS)
            else:
                d.line(S(x - 10, y, x + 10, y), fill=FAINT + (255,), width=SS)
        label(d, (tx, ty), text, 16, FAINT)
    dim(cx - 470, cy - 130, cx + 470, cy - 130, 'SPAN', cx - 300, cy - 162)
    dim(cx + 520, cy - 250, cx + 520, cy + 254, 'LENGTH', cx + 536, cy - 10)
    # centre of gravity marker
    d.ellipse(S(cx - 16, cy - 46, cx + 16, cy - 14), outline=INK + (255,), width=2 * SS)
    d.pieslice(S(cx - 16, cy - 46, cx + 16, cy - 14), 0, 90, fill=INK + (255,))
    d.pieslice(S(cx - 16, cy - 46, cx + 16, cy - 14), 180, 270, fill=INK + (255,))
    label(d, (cx + 48, cy - 40), 'CG', 16, INK)
    for (px, py, tx, ty, t) in [(cx + 355, cy + 4, cx + 330, cy + 60, 'AILERON'), (cx + 100, cy + 212, cx + 190, cy + 270, 'ELEVATOR'),
                                (cx, cy + 246, cx - 210, cy + 300, 'PUSHER'), (cx, cy - 155, cx - 230, cy - 230, 'PAYLOAD / CAM')]:
        d.line(S(px, py, tx + (60 if tx > px else 120), ty + 10), fill=MUTED + (255,), width=SS)
        label(d, (tx, ty), t, 15, MUTED)

    # telemetry readout
    d.rectangle(S(40, 40, 400, 180), fill=(8, 10, 13, 210), outline=(40, 48, 56, 255))
    for i, (k, v) in enumerate([('mode', 'AUTO'), ('target', 'WP3'), ('link', 'MAVLink'), ('fence', 'armed')]):
        label(d, (64, 58 + i * 28), f'{k:<8}{v}', 18, INK if i == 0 else MUTED)
    label(d, (W - 340, 58), 'fixed-wing / mission plan', 17, FAINT)
    finish(img, path)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    pcb(os.path.join(out, 'cover-stm32-pcb.png'))
    gnss(os.path.join(out, 'cover-gnss.png'))
    tracking(os.path.join(out, 'cover-tracking.png'))
    uav(os.path.join(out, 'cover-uav-systems.png'))
    print('covers written to', out)


if __name__ == '__main__':
    main()
