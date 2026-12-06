#!/usr/bin/env python3
"""THE SUNDAY GLOBE - Sunday 6 December 2026 in one page.

Pure-Python stdlib only (zlib + struct + os). Draws a 1024x1024
newspaper front page to /output/entry.png (or ./entry.png when /output
is not available), using a built-in 5x7 bitmap font and a tiny
span-based rasterizer. No third-party imports, no network, no
randomness: running it twice gives byte-identical output.
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
CARD = (255, 253, 246)
INK = (26, 26, 26)
RED = (163, 22, 33)
BLUE = (31, 78, 121)
GREY = (110, 105, 95)
RULE = (60, 55, 48)

canvas = bytearray(W * H * 3)
for _i in range(W * H):
    canvas[_i * 3] = PAPER[0]
    canvas[_i * 3 + 1] = PAPER[1]
    canvas[_i * 3 + 2] = PAPER[2]


CLIP = [0, 0, W, H]


def set_clip(x, y, w, h):
    CLIP[0], CLIP[1] = x, y
    CLIP[2], CLIP[3] = x + w, y + h


def clear_clip():
    CLIP[0], CLIP[1], CLIP[2], CLIP[3] = 0, 0, W, H


def px(x, y, c):
    if CLIP[0] <= x < CLIP[2] and CLIP[1] <= y < CLIP[3] and 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        canvas[o] = c[0]
        canvas[o + 1] = c[1]
        canvas[o + 2] = c[2]


def rect(x, y, w, h, c):
    x0 = max(0, x, CLIP[0])
    y0 = max(0, y, CLIP[1])
    x1 = min(W, x + w, CLIP[2])
    y1 = min(H, y + h, CLIP[3])
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        for xx in range(x0, x1):
            canvas[o] = c[0]
            canvas[o + 1] = c[1]
            canvas[o + 2] = c[2]
            o += 3


def hline(x, y, w, c):
    rect(x, y, w, 1, c)


def vline(x, y, h, c):
    rect(x, y, 1, h, c)


def box(x, y, w, h, c):
    hline(x, y, w, c)
    hline(x, y + h - 1, w, c)
    vline(x, y, h, c)
    vline(x + w - 1, y, h, c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                px(xx, yy, c)


def tri(x0, y0, x1, y1, x2, y2, c):
    ys = sorted([(y0, x0), (y1, x1), (y2, x2)])
    (ya, xa), (yb, xb), (yc, xc) = ys
    if yc == ya:
        return
    for y in range(ya, yc + 1):
        if y < yb:
            t = 0.0 if yb == ya else (y - ya) / (yb - ya)
            xl = xa + (xb - xa) * t
        else:
            t = 0.0 if yc == yb else (y - yb) / (yc - yb)
            xl = xb + (xc - xb) * t
        t2 = (y - ya) / (yc - ya)
        xr = xa + (xc - xa) * t2
        if xl > xr:
            xl, xr = xr, xl
        for x in range(int(xl), int(xr) + 1):
            px(x, y, c)


def poly(points, c):
    # Filled polygon via scanline.
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append(x0 + (x1 - x0) * t)
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                px(x, y, c)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += canvas[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", comp)
    data += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)

# 5x7 bitmap font. Each glyph is 7 rows of 5 cells ('#' = ink).
FONT = {
"A": ["..#..", ".#.#.", "#...#", "#####", "#...#", "#...#", "#...#"],
"B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
"C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
"D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
"E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
"F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
"G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
"H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
"I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
"J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
"K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
"L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
"M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
"N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
"O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
"P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
"Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
"R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
"S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
"T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
"U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
"V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
"W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
"X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
"Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
"Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
"0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
"1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
"2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
"3": [".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."],
"4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
"5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
"6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
"7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
"8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
"9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
" ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
".": [".....", ".....", ".....", ".....", ".....", "..#..", "..#.."],
",": [".....", ".....", ".....", ".....", "..#..", "..#..", ".#..."],
":": [".....", "..#..", ".....", "..#..", ".....", ".....", "....."],
";": [".....", "..#..", ".....", "..#..", ".....", "..#..", ".#..."],
"'": ["..#..", "..#..", ".....", ".....", ".....", ".....", "....."],
"!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
"?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
"-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
"(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
"/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
"&": [".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"],
"%": ["#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"],
"+": [".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."],
"=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
'"': [".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."],
"$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
"*": [".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."],
"|": ["..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, color, adv=None):
    # adv = horizontal advance per char in px; default 6*scale (5-cell glyph
    # + 1-cell gap). Source lines pass adv=10 at scale 2 so the full
    # "SOURCE: ... | 6 DEC 2026" line fits inside its card (see layout fix).
    s = s.upper()
    step = adv if adv is not None else 6 * scale
    cx = x
    for ch in s:
        g = FONT.get(ch)
        if g is None:
            cx += step
            continue
        for r in range(7):
            row = g[r].ljust(5, ".")[:5]
            for cc in range(5):
                if row[cc] == "#":
                    rect(cx + cc * scale, y + r * scale, scale, scale, color)
        cx += step
    return cx


def wrap(s, max_chars):
    words = s.split()
    lines = []
    cur = ""
    for w in words:
        add = w if not cur else cur + " " + w
        if len(add) <= max_chars:
            cur = add
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(x, y, s, scale, color, max_chars, pitch=None, max_lines=None):
    if pitch is None:
        pitch = 7 * scale + 1
    lines = wrap(s, max_chars)
    if max_lines is not None:
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        draw_text(x, y + i * pitch, ln, scale, color)
    return y + len(lines) * pitch


def draw_scene(fn, x, y, w, h):
    set_clip(x, y, w, h)
    fn(x, y, w, h)
    clear_clip()

# ---- Drawn scenes (each fills its own rect) ----

def scene_fort_hood(x, y, w, h):
    sky = (178, 208, 228)
    rect(x, y, w, h, sky)
    circle(x + int(w * 0.82), y + int(h * 0.20), int(h * 0.13), (250, 214, 120))
    rect(x, y + int(h * 0.62), w, h - int(h * 0.62), (96, 128, 84))
    rect(x, y + int(h * 0.78), w, h - int(h * 0.78), (88, 84, 78))
    # flag pole + US flag
    fx = x + int(w * 0.62)
    rect(fx, y + int(h * 0.10), 3, int(h * 0.68), (40, 40, 40))
    circle(fx + 1, y + int(h * 0.09), 4, (200, 170, 60))
    fw, fh = int(w * 0.30), int(h * 0.30)
    for i in range(7):
        rect(fx + 3, y + int(h * 0.10) + i * (fh // 7), fw, fh // 7 + 1,
             (178, 34, 52) if i % 2 == 0 else (245, 245, 240))
    rect(fx + 3, y + int(h * 0.10), fw // 2, fh // 2 + 2, (28, 48, 96))
    for r in range(3):
        for c in range(4):
            px(fx + 6 + c * 9, y + int(h * 0.10) + 4 + r * 7, (245, 245, 240))
    # gate pillars + sign bar
    rect(x + int(w * 0.08), y + int(h * 0.42), int(w * 0.10), int(h * 0.36), (150, 140, 125))
    rect(x + int(w * 0.42), y + int(h * 0.42), int(w * 0.10), int(h * 0.36), (150, 140, 125))
    rect(x + int(w * 0.08), y + int(h * 0.40), int(w * 0.44), int(h * 0.07), (90, 84, 76))
    rect(x + int(w * 0.20), y + int(h * 0.62), int(w * 0.22), int(h * 0.16), (70, 66, 62))
    # trees
    circle(x + int(w * 0.06), y + int(h * 0.52), int(h * 0.10), (52, 96, 58))
    circle(x + int(w * 0.94), y + int(h * 0.55), int(h * 0.09), (52, 96, 58))


def scene_sea_rescue(x, y, w, h):
    rect(x, y, w, h, (168, 205, 228))
    circle(x + int(w * 0.85), y + int(h * 0.16), int(h * 0.10), (250, 220, 130))
    rect(x, y + int(h * 0.55), w, h - int(h * 0.55), (38, 96, 148))
    for i in range(4):
        yy = y + int(h * 0.60) + i * int(h * 0.10)
        for xx in range(x + 6, x + w - 6, 26):
            line(xx, yy, xx + 14, yy, (210, 230, 240))
    # jet silhouette
    jx, jy = x + int(w * 0.30), y + int(h * 0.30)
    poly([(jx, jy), (jx + 46, jy + 6), (jx + 70, jy + 12), (jx + 46, jy + 14),
          (jx + 10, jy + 16), (jx + 2, jy + 10)], (52, 58, 66))
    tri(jx + 30, jy + 2, jx + 40, jy + 2, jx + 36, jy + 10, (52, 58, 66))
    tri(jx + 34, jy + 12, jx + 44, jy + 12, jx + 38, jy + 22, (52, 58, 66))
    # unmanned boat + pilot ring
    bx, by = x + int(w * 0.58), y + int(h * 0.72)
    poly([(bx, by), (bx + 52, by), (bx + 44, by + 12), (bx + 8, by + 12)], (210, 60, 40))
    rect(bx + 14, by - 10, 18, 10, (240, 240, 235))
    circle(bx + 66, by - 4, 7, (250, 120, 40))
    circle(bx + 66, by - 4, 3, (250, 240, 230))


def scene_fire(x, y, w, h):
    rect(x, y, w, h, (248, 176, 96))
    circle(x + int(w * 0.78), y + int(h * 0.20), int(h * 0.14), (255, 236, 170))
    rect(x, y + int(h * 0.70), w, h - int(h * 0.70), (90, 66, 40))
    # flames
    for fx, fh in [(0.18, 0.52), (0.42, 0.66), (0.66, 0.46)]:
        bx = x + int(w * fx)
        tri(bx, y + int(h * 0.72), bx - int(w * 0.07), y + int(h * 0.72),
            bx, y + int(h * (0.72 - fh)), (224, 82, 20))
        tri(bx, y + int(h * 0.72), bx + int(w * 0.06), y + int(h * 0.72),
            bx + int(w * 0.02), y + int(h * (0.72 - fh * 0.7)), (250, 190, 40))
    # tree silhouettes
    for tx in (0.06, 0.88):
        cx = x + int(w * tx)
        tri(cx - 10, y + int(h * 0.72), cx + 10, y + int(h * 0.72),
            cx, y + int(h * 0.38), (58, 84, 44))
        rect(cx - 2, y + int(h * 0.72), 4, int(h * 0.08), (70, 52, 36))


def scene_runner(x, y, w, h):
    rect(x, y, w, h, (135, 206, 235))
    circle(x + int(w * 0.82), y + int(h * 0.18), int(h * 0.11), (250, 220, 130))
    # track
    rect(x, y + int(h * 0.68), w, h - int(h * 0.68), (178, 90, 50))
    hline(x, y + int(h * 0.76), w, (245, 245, 240))
    hline(x, y + int(h * 0.88), w, (245, 245, 240))
    # runner
    hx, hy = x + int(w * 0.44), y + int(h * 0.34)
    circle(hx, hy, int(h * 0.09), (40, 40, 40))
    line(hx, hy + int(h * 0.09), hx + 2, y + int(h * 0.58), (40, 40, 40))
    line(hx + 2, y + int(h * 0.58), hx - int(w * 0.12), y + int(h * 0.72), (40, 40, 40))
    line(hx + 2, y + int(h * 0.58), hx + int(w * 0.14), y + int(h * 0.68), (40, 40, 40))
    line(hx, hy + int(h * 0.14), hx - int(w * 0.10), y + int(h * 0.44), (40, 40, 40))
    line(hx, hy + int(h * 0.14), hx + int(w * 0.12), y + int(h * 0.52), (40, 40, 40))
    # finish flag
    fx = x + int(w * 0.80)
    vline(fx, y + int(h * 0.30), int(h * 0.42), (40, 40, 40))
    tri(fx, y + int(h * 0.30), fx + int(w * 0.14), y + int(h * 0.36), fx, y + int(h * 0.42), (250, 210, 80))


def scene_factory(x, y, w, h):
    rect(x, y, w, h, (176, 206, 230))
    circle(x + int(w * 0.82), y + int(h * 0.18), int(h * 0.11), (250, 222, 130))
    rect(x, y + int(h * 0.72), w, h - int(h * 0.72), (96, 100, 104))
    # factory block + sawtooth roof
    rect(x + int(w * 0.10), y + int(h * 0.48), int(w * 0.62), int(h * 0.26), (228, 228, 222))
    for i in range(3):
        sx = x + int(w * 0.10) + i * int(w * 0.21)
        tri(sx, y + int(h * 0.48), sx + int(w * 0.21), y + int(h * 0.48),
            sx + int(w * 0.21), y + int(h * 0.34), (180, 184, 178))
    for i in range(5):
        wx = x + int(w * 0.14) + i * int(w * 0.11)
        rect(wx, y + int(h * 0.56), int(w * 0.06), int(h * 0.12), (52, 90, 130))
    # chimneys
    rect(x + int(w * 0.76), y + int(h * 0.30), int(w * 0.05), int(h * 0.44), (150, 70, 60))
    rect(x + int(w * 0.85), y + int(h * 0.38), int(w * 0.05), int(h * 0.36), (150, 70, 60))
    circle(x + int(w * 0.78), y + int(h * 0.26), 5, (220, 220, 215))
    circle(x + int(w * 0.87), y + int(h * 0.34), 5, (220, 220, 215))


def scene_chess(x, y, w, h):
    rect(x, y, w, h, (232, 228, 216))
    # board
    bx, by = x + int(w * 0.10), y + int(h * 0.10)
    s = int((w - int(w * 0.20)) // 8)
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                rect(bx + c * s, by + r * s, s, s, (60, 60, 60))
    box(bx, by, s * 8, s * 8, (40, 40, 40))
    # white king
    kx, ky = x + int(w * 0.34), y + int(h * 0.38)
    circle(kx, ky, int(h * 0.10), (250, 250, 245))
    rect(kx - int(w * 0.07), ky + int(h * 0.08), int(w * 0.14), int(h * 0.10), (250, 250, 245))
    hline(kx - 4, ky - int(h * 0.14), 8, (250, 250, 245))
    vline(kx, ky - int(h * 0.18), 8, (250, 250, 245))
    # black king
    jx, jy = x + int(w * 0.66), y + int(h * 0.62)
    circle(jx, jy, int(h * 0.10), (40, 40, 40))
    rect(jx - int(w * 0.07), jy + int(h * 0.08), int(w * 0.14), int(h * 0.10), (40, 40, 40))
    hline(jx - 4, jy - int(h * 0.14), 8, (40, 40, 40))
    vline(jx, jy - int(h * 0.18), 8, (40, 40, 40))

def scene_missile(x, y, w, h):
    rect(x, y, w, h, (24, 30, 52))
    for sx, sy in [(0.12, 0.18), (0.3, 0.1), (0.55, 0.22), (0.8, 0.12), (0.9, 0.3)]:
        px(x + int(w * sx), y + int(h * sy), (245, 245, 240))
        px(x + int(w * sx) + 1, y + int(h * sy), (245, 245, 240))
    # skyline
    for i, bh in enumerate([0.34, 0.46, 0.30, 0.52, 0.38]):
        bx = x + int(w * (0.06 + i * 0.19))
        rect(bx, y + h - int(h * bh) - int(h * 0.10), int(w * 0.14), int(h * bh), (52, 58, 78))
    rect(x, y + int(h * 0.90), w, h - int(h * 0.90), (16, 18, 30))
    # missile arc + intercept flash
    for t in range(0, 21):
        ax = x + int(w * 0.10) + t * int(w * 0.035)
        ay = y + int(h * 0.85) - int((h * 0.55) * (t / 20.0) * (2 - t / 20.0))
        px(ax, ay, (250, 190, 60))
        px(ax, ay + 1, (250, 190, 60))
    circle(x + int(w * 0.80), y + int(h * 0.34), 8, (250, 220, 90))
    circle(x + int(w * 0.80), y + int(h * 0.34), 4, (255, 245, 200))
    line(x + int(w * 0.80), y + int(h * 0.34) - 12, x + int(w * 0.80), y + int(h * 0.34) + 12, (250, 220, 90))
    line(x + int(w * 0.80) - 12, y + int(h * 0.34), x + int(w * 0.80) + 12, y + int(h * 0.34), (250, 220, 90))


def scene_candle(x, y, w, h):
    rect(x, y, w, h, (28, 34, 64))
    for sx, sy in [(0.12, 0.16), (0.30, 0.10), (0.55, 0.20), (0.78, 0.12), (0.90, 0.26)]:
        px(x + int(w * sx), y + int(h * sy), (245, 245, 240))
    # table
    rect(x, y + int(h * 0.80), w, h - int(h * 0.80), (90, 70, 55))
    # three candles with flames
    for fx, fh in [(0.20, 0.42), (0.48, 0.52), (0.76, 0.36)]:
        cx0 = x + int(w * fx)
        top = y + int(h * (0.80 - fh))
        rect(cx0 - 3, top, 7, int(h * fh), (245, 242, 230))
        tri(cx0, top - int(h * 0.12), cx0 - 4, top - 2, cx0 + 4, top - 2, (250, 190, 60))
        circle(cx0, top - int(h * 0.05), 3, (255, 230, 120))


def scene_chip(x, y, w, h):
    rect(x, y, w, h, (30, 34, 48))
    # chip
    cx, cy = x + int(w * 0.30), y + int(h * 0.30)
    cw = int(w * 0.42)
    chh = int(h * 0.52)
    rect(cx, cy, cw, chh, (24, 90, 70))
    rect(cx + 6, cy + 6, cw - 12, chh - 12, (16, 60, 48))
    for i in range(5):
        px0 = cx - 8
        hline(px0, cy + 8 + i * (chh // 6), 8, (180, 180, 170))
        hline(cx + cw, cy + 8 + i * (chh // 6), 8, (180, 180, 170))
    draw_text(cx + 8, cy + int(chh * 0.36), "AI", 2, (240, 240, 235))
    # falling chart
    pts = [(0.62, 0.30), (0.70, 0.38), (0.78, 0.34), (0.86, 0.52), (0.94, 0.68)]
    for i in range(len(pts) - 1):
        line(x + int(w * pts[i][0]), y + int(h * pts[i][1]),
             x + int(w * pts[i + 1][0]), y + int(h * pts[i + 1][1]), (230, 70, 60))
    ax, ay = x + int(w * 0.94), y + int(h * 0.68)
    tri(ax - 8, ay - 10, ax + 8, ay - 10, ax, ay + 4, (230, 70, 60))


def scene_trophy(x, y, w, h):
    rect(x, y, w, h, (28, 60, 110))
    for sx, sy, c in [(0.12, 0.2, (250, 210, 80)), (0.3, 0.12, (245, 245, 240)),
                      (0.55, 0.16, (250, 120, 90)), (0.75, 0.1, (250, 210, 80)),
                      (0.9, 0.24, (120, 200, 240))]:
        circle(x + int(w * sx), y + int(h * sy), 3, c)
    # stadium lights
    rect(x + int(w * 0.08), y + int(h * 0.30), 3, int(h * 0.30), (200, 200, 190))
    rect(x + int(w * 0.86), y + int(h * 0.30), 3, int(h * 0.30), (200, 200, 190))
    circle(x + int(w * 0.08), y + int(h * 0.28), 6, (255, 250, 210))
    circle(x + int(w * 0.86), y + int(h * 0.28), 6, (255, 250, 210))
    # trophy cup
    tx, ty = x + int(w * 0.5), y + int(h * 0.38)
    poly([(tx - 16, ty), (tx + 16, ty), (tx + 12, ty + 22), (tx - 12, ty + 22)], (250, 210, 80))
    line(tx - 16, ty + 4, tx - 24, ty + 12, (250, 210, 80))
    line(tx + 16, ty + 4, tx + 24, ty + 12, (250, 210, 80))
    rect(tx - 3, ty + 22, 6, 10, (250, 210, 80))
    rect(tx - 12, ty + 32, 24, 5, (250, 210, 80))
    rect(x, y + int(h * 0.82), w, h - int(h * 0.82), (52, 128, 70))


def scene_bitcoin(x, y, w, h):
    rect(x, y, w, h, (240, 238, 228))
    # coin
    cx, cy = x + int(w * 0.34), y + int(h * 0.48)
    circle(cx, cy, int(h * 0.30), (240, 170, 40))
    circle(cx, cy, int(h * 0.30) - 5, (250, 200, 90))
    draw_text(cx - 6, cy - 7, "B", 2, (150, 95, 20))
    # down arrow + chart
    line(x + int(w * 0.58), y + int(h * 0.24), x + int(w * 0.72), y + int(h * 0.40), (200, 50, 40))
    line(x + int(w * 0.72), y + int(h * 0.40), x + int(w * 0.86), y + int(h * 0.58), (200, 50, 40))
    ax, ay = x + int(w * 0.86), y + int(h * 0.58)
    tri(ax - 9, ay - 12, ax + 9, ay - 12, ax, ay + 2, (200, 50, 40))


def scene_podium(x, y, w, h):
    rect(x, y, w, h, (196, 208, 224))
    # columns + pediment
    for i in range(3):
        cx0 = x + int(w * (0.14 + i * 0.30))
        rect(cx0, y + int(h * 0.30), int(w * 0.10), int(h * 0.48), (240, 240, 235))
        rect(cx0 - 3, y + int(h * 0.26), int(w * 0.10) + 6, 5, (230, 230, 225))
    tri(x + int(w * 0.08), y + int(h * 0.28), x + int(w * 0.92), y + int(h * 0.28),
        x + int(w * 0.50), y + int(h * 0.10), (232, 232, 226))
    rect(x, y + int(h * 0.78), w, h - int(h * 0.78), (96, 100, 104))
    # podium + mics
    px0 = x + int(w * 0.38)
    rect(px0, y + int(h * 0.58), int(w * 0.24), int(h * 0.20), (90, 60, 44))
    line(px0 + 8, y + int(h * 0.58), px0 + 2, y + int(h * 0.42), (40, 40, 40))
    line(px0 + int(w * 0.24) - 8, y + int(h * 0.58), px0 + int(w * 0.24) + 2, y + int(h * 0.42), (40, 40, 40))
    circle(px0 + 2, y + int(h * 0.40), 3, (40, 40, 40))
    circle(px0 + int(w * 0.24) + 2, y + int(h * 0.40), 3, (40, 40, 40))
    rect(px0 + 4, y + int(h * 0.64), int(w * 0.24) - 8, 3, (240, 240, 235))

# ---- Story data: 26 stories, 12 drawn scenes, 6 regions ----
# Every story was reported 6 December 2026 (sources as named on the page).

LEAD = {
    "kicker": "LEAD STORY",
    "headline": "ZELENSKYY SALUTES UKRAINE'S TROOPS ON ARMED FORCES DAY",
    "body": ("President Volodymyr Zelenskyy marked Armed Forces Day in Kyiv, "
             "saluting the troops and naming Gen. Mykhailo Drapaty a "
             "lieutenant general."),
    "source": "SOURCE: PRESIDENT.GOV.UA | 6 DEC 2026",
    "scene": scene_podium,
    "caption": "ILLUSTRATION: KYIV, UKRAINE",
}

MEDIUM = [
    {
        "headline": "THOUSANDS GATHER AT BONDI BEACH TO REMEMBER",
        "body": "15,000 mark a year since the Bondi attack.",
        "source": "SOURCE: REUTERS | 6 DEC 2026",
        "scene": scene_sea_rescue,
    },
    {
        "headline": "ISRAEL KILLS HAMAS MILITARY CHIEF IN GAZA",
        "body": "Sobaih killed in a Gaza City strike; six dead.",
        "source": "SOURCE: AP | 6 DEC 2026",
        "scene": scene_missile,
    },
    {
        "headline": "EISENKOT FACES DEADLINE TO OUST NETANYAHU",
        "body": "Must tell president if he can form a government.",
        "source": "SOURCE: REUTERS | 6 DEC 2026",
        "scene": scene_fort_hood,
    },
]

COMPACT = [
    {
        "headline": "BITCOIN BELOW $44,000 AFTER WEEK OF LOSSES",
        "body": "Bitcoin traded at $43,728 on Sunday, down 26.6% in a week.",
        "source": "SOURCE: COINGECKO | 6 DEC 2026",
        "scene": scene_bitcoin,
    },
    {
        "headline": "NGETICH WINS VALENCIA MARATHON ON DEBUT",
        "body": "Agnes Ngetich wins in 2:15:31; Deriba takes the men's race.",
        "source": "SOURCE: WATCH ATHLETICS | 6 DEC 2026",
        "scene": scene_trophy,
    },
    {
        "headline": "FORTNITE INFINITE GOES LIVE AFTER FINALE",
        "body": "Servers back at 01:16 UTC; new map, first-person mode.",
        "source": "SOURCE: EPIC GAMES | 6 DEC 2026",
        "scene": scene_chip,
    },
    {
        "headline": "BUSHFIRE RISK SPIKES IN AUSTRALIA'S SOUTH-EAST",
        "body": "Heatwaves hit Queensland and WA; 43C forecast in Victoria.",
        "source": "SOURCE: THE GUARDIAN | 6 DEC 2026",
        "scene": scene_fire,
    },
    {
        "headline": "CHEPTEGEI WINS SHANGHAI MARATHON ON DEBUT",
        "body": "Cheptegei wins debut marathon in 2:07:00; Tele wins women's.",
        "source": "SOURCE: ATHLETICS WEEKLY | 6 DEC 2026",
        "scene": scene_runner,
    },
    {
        "headline": "GUKESH FACES MUST-WIN GAME 10 AGAINST SINDAROV",
        "body": "Gukesh has white in Game 10, trailing 5.5-3.5 in the match.",
        "source": "SOURCE: CHESS.COM | 6 DEC 2026",
        "scene": scene_chess,
    },
    {
        "headline": "CANADA REMEMBERS 14 WOMEN KILLED IN 1989",
        "body": "Vigils across Canada mark the National Day of Remembrance.",
        "source": "SOURCE: LOCAL REPORTS | 6 DEC 2026",
        "scene": scene_candle,
    },
    {
        "headline": "CONGRESS HAS 7 DAYS TO BLOCK SAUDI NUCLEAR DEAL",
        "body": "Deal takes effect Dec 13 unless Congress acts; no vote yet.",
        "source": "SOURCE: BYTESEU | 6 DEC 2026",
        "scene": scene_factory,
    },
]

BRIEFS_LEFT = [
    "SOUTH KOREA MINISTER NOMINEE APOLOGISES FOR 2011 REMARK (AFP)",
    "MODI CALLS FOR 10-YEAR POLICE MODERNISATION ROADMAP (INDIA)",
    "DUTCH MINISTER SALUTES UKRAINE TROOPS ON ARMED FORCES DAY (UKRINFORM)",
    "UKRAINE: 2,293 RUSSIAN TROOPS LOST IN A DAY; TOTAL 1,670,117 (UKRINFORM)",
    "TIGER THAT FLED CHENNAI ZOO SIGHTED ON CAMPUS ON SUNDAY (NDTV)",
    "POPE LEADS ANGELUS IN ST PETER'S SQUARE AT NOON (VATICAN)",
    "FINLAND MARKS 109TH INDEPENDENCE DAY (PRESIDENT.FI)",
]

BRIEFS_RIGHT = [
    "DOHA FORUM PANEL DEBATES TRUST IN GLOBAL GOVERNANCE (QNA)",
    "SPAIN MARKS CONSTITUTION DAY AS HOLIDAY FALLS ON SUNDAY",
    "BADENOCH CALLS BBC LICENCE PLAN A 'NETFLIX POLL TAX' (BBC)",
    "NO 10 DRAWS UP PLANS FOR POSSIBLE JUNE 2027 ELECTION (MAIL ON SUNDAY)",
    "UKRAINE: 117 COMBAT CLASHES IN PAST DAY (GENERAL STAFF)",
    "ZELENSKYY: FIRST GRIPEN JETS ARRIVE AT START OF NEW YEAR",
    "UKRAINE LIBERATED 875 SQ KM IN 2026, ZELENSKYY SAYS (KYIV POST)",
]


def build():
    # ---- Masthead ----
    rect(0, 0, W, 6, RED)
    title = "THE SUNDAY GLOBE"
    draw_text((W - text_w(title, 5)) // 2, 10, title, 5, INK)
    rect(16, 48, 992, 2, RULE)
    line1 = "SUNDAY 6 DECEMBER 2026  |  26 STORIES  |  12 DRAWN SCENES  |  6 REGIONS"
    draw_text((W - text_w(line1, 2)) // 2, 56, line1, 2, INK)
    line2 = "ALL STORIES REPORTED 6 DECEMBER 2026 - SOURCES NAMED ON EVERY STORY"
    draw_text((W - text_w(line2, 2)) // 2, 72, line2, 2, GREY)
    rect(16, 88, 992, 2, INK)
    rect(16, 92, 992, 1, INK)

    # ---- Lead story ----
    rect(16, 96, 992, 172, CARD)
    box(16, 96, 992, 172, INK)
    draw_text(28, 104, LEAD["kicker"], 2, RED)
    hl = wrap(LEAD["headline"], 30)
    for i, ln in enumerate(hl):
        draw_text(28, 124 + i * 22, ln, 3, INK)
    text_block(28, 172, LEAD["body"], 2, INK, 48, pitch=16, max_lines=5)
    draw_text(28, 254, LEAD["source"], 2, BLUE, adv=10)
    draw_scene(LEAD["scene"], 624, 104, 372, 142)
    draw_text(624, 252, LEAD["caption"], 2, GREY)

    # ---- Medium row: 3 cards ----
    for i, card in enumerate(MEDIUM):
        cx = 16 + i * 333
        rect(cx, 280, 325, 152, CARD)
        box(cx, 280, 325, 152, INK)
        draw_scene(card["scene"], cx + 4, 284, 317, 62)
        hl = wrap(card["headline"], 25)
        for j, ln in enumerate(hl[:2]):
            draw_text(cx + 10, 350 + j * 16, ln, 2, INK)
        text_block(cx + 10, 384, card["body"], 2, INK, 25, pitch=16, max_lines=2)
        draw_text(cx + 10, 416, card["source"], 2, BLUE, adv=10)

    # ---- Compact grid: 2 cols x 4 rows ----
    for i, card in enumerate(COMPACT):
        cx = 16 + (i % 2) * 504
        cy = 446 + (i // 2) * 84
        rect(cx, cy, 488, 84, CARD)
        box(cx, cy, 488, 84, INK)
        draw_scene(card["scene"], cx + 4, cy + 4, 76, 76)
        tx = cx + 88
        hl = wrap(card["headline"], 32)[:2]
        for j, ln in enumerate(hl):
            draw_text(tx, cy + 5 + j * 15, ln, 2, INK)
        body_y = cy + 5 + len(hl) * 15 + 2
        room = (cy + 67 - body_y) // 15
        text_block(tx, body_y, card["body"], 2, INK, 32, pitch=15, max_lines=max(room, 0))
        draw_text(tx, cy + 69, card["source"], 2, BLUE, adv=10)

    # ---- In brief ----
    draw_text(16, 788, "IN BRIEF", 2, RED)
    hline(16, 806, 992, RULE)
    for col, items in ((16, BRIEFS_LEFT), (520, BRIEFS_RIGHT)):
        for i, item in enumerate(items):
            text_block(col, 812 + i * 30, item, 2, INK, 40, pitch=15, max_lines=2)


def main():
    build()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        write_png(out)
    except OSError:
        out = "entry.png"
        write_png(out)
    print("wrote", out)
    print("stories: 26, scenes: 12, regions: 6")


if __name__ == "__main__":
    main()
