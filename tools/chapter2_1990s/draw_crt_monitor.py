# -*- coding: utf-8 -*-
"""Chapter 2 CRT monitor map prop, 68x89 like Chapter 1 crt_tv.

python tools/chapter2_1990s/draw_crt_monitor.py
  -> assets/chapter2_1990s/map/props/crt_monitor.png
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "chapter2_1990s" / "map" / "props" / "crt_monitor.png"

S = (37, 42, 61, 255)
WS = (105, 100, 90, 255)
WB = (153, 145, 126, 255)
FG = (199, 190, 153, 255)
LH = (234, 224, 189, 255)
WD = (59, 40, 34, 255)
BL = (59, 122, 158, 255)
GN = (79, 138, 107, 255)
RD = (168, 59, 74, 255)
Z = (0, 0, 0, 0)

W, H = 68, 89


def put(im: Image.Image, x: int, y: int, c) -> None:
    if 0 <= x < W and 0 <= y < H:
        im.putpixel((x, y), c)


def hline(im, x0, x1, y, c) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(im, x, y, c)


def vline(im, x, y0, y1, c) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(im, x, y, c)


def rect(im, x0, y0, x1, y1, c) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            put(im, x, y, c)


def fill_quad(im, pts, c) -> None:
    ys = [p[1] for p in pts]
    y0, y1 = min(ys), max(ys)
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            xA, yA = pts[i]
            xB, yB = pts[(i + 1) % n]
            if yA == yB:
                if y == yA:
                    xs.extend([xA, xB])
                continue
            if y < min(yA, yB) or y > max(yA, yB):
                continue
            t = (y - yA) / (yB - yA)
            xs.append(int(round(xA + t * (xB - xA))))
        if len(xs) >= 2:
            hline(im, min(xs), max(xs), y, c)


def draw_box(im, x, y, fw, fh, d, front, side, top, outline) -> None:
    fill_quad(
        im,
        [(x, y), (x + fw - 1, y), (x + fw - 1 + d, y - d), (x + d, y - d)],
        top,
    )
    fill_quad(
        im,
        [
            (x + fw - 1, y),
            (x + fw - 1 + d, y - d),
            (x + fw - 1 + d, y - d + fh - 1),
            (x + fw - 1, y + fh - 1),
        ],
        side,
    )
    rect(im, x, y, x + fw - 1, y + fh - 1, front)
    hline(im, x, x + fw - 1, y, outline)
    hline(im, x, x + fw - 1, y + fh - 1, outline)
    vline(im, x, y, y + fh - 1, outline)
    vline(im, x + fw - 1, y, y + fh - 1, outline)
    hline(im, x + d, x + fw - 1 + d, y - d, outline)
    for i in range(d + 1):
        put(im, x + i, y - i, outline)
        put(im, x + fw - 1 + i, y - i, outline)
    vline(im, x + fw - 1 + d, y - d, y - d + fh - 1, outline)
    hline(im, x + fw - 1, x + fw - 1 + d, y + fh - 1, outline)
    for i in range(d + 1):
        put(im, x + fw - 1 + i, y + fh - 1 - i, outline)


def crt_glass(px, py, sx, sy, sw, sh) -> bool:
    if px < sx or py < sy or px >= sx + sw or py >= sy + sh:
        return False
    lx, ly = px - sx, py - sy
    rx, by = sw - 1 - lx, sh - 1 - ly
    if lx + ly < 2 or rx + ly < 2 or lx + by < 3 or rx + by < 3:
        return False
    return True


def draw_monitor(im: Image.Image) -> None:
    # Fit 68x89: front + 1:1 depth, small feet.
    x, y, fw, fh, d = 3, 16, 48, 64, 14

    # contact shadow
    rect(im, x + 6, y + fh + 3, x + fw + d - 8, y + fh + 5, S)

    draw_box(im, x, y, fw, fh, d, FG, WB, LH, WD)

    # front shading
    vline(im, x + 1, y + 1, y + fh - 2, LH)
    hline(im, x + 1, x + fw - 2, y + 1, LH)
    vline(im, x + fw - 2, y + 2, y + fh - 2, WB)
    hline(im, x + 2, x + fw - 3, y + fh - 2, WB)

    # top vents
    for yy in range(y - d + 3, y - 2):
        shift = y - yy
        for vx in range(x + 18 + shift, x + 40 + shift, 2):
            put(im, vx, yy, WS)

    # side vents
    for row in range(7):
        yy = y + 12 + row * 2
        for i in range(4, d - 1):
            put(im, x + fw - 1 + i, yy - i, WD)

    # bezel + glass
    bx, by, bw, bh = x + 5, y + 6, 38, 44
    rect(im, bx, by, bx + bw - 1, by + bh - 1, WS)
    sx, sy, sw, sh = bx + 2, by + 2, bw - 4, bh - 4
    for py in range(sy, sy + sh):
        for px in range(sx, sx + sw):
            if not crt_glass(px, py, sx, sy, sw, sh):
                continue
            put(im, px, py, S if (py - sy) % 2 == 0 else BL)

    lines = [(3, 12), (5, 18), (2, 10), (4, 20), (3, 14), (6, 16), (2, 9), (4, 15)]
    ty = sy + 4
    for indent, length in lines:
        if ty >= sy + sh - 3:
            break
        if (ty - sy) % 2 == 0:
            ty += 1
        for k in range(length):
            px = sx + 2 + indent + k
            if crt_glass(px, ty, sx, sy, sw, sh):
                put(im, px, ty, GN)
        ty += 3

    # chin
    hline(im, x + 6, x + 14, y + fh - 6, WS)
    put(im, x + fw - 12, y + fh - 6, RD)
    rect(im, x + fw - 9, y + fh - 7, x + fw - 7, y + fh - 5, WB)
    put(im, x + fw - 8, y + fh - 6, LH)

    # feet
    rect(im, x + 10, y + fh, x + 18, y + fh + 2, WB)
    rect(im, x + fw - 16, y + fh, x + fw - 8, y + fh + 2, WB)
    hline(im, x + 10, x + 18, y + fh + 2, WD)
    hline(im, x + fw - 16, x + fw - 8, y + fh + 2, WD)


def hard_alpha(im: Image.Image) -> None:
    px = im.load()
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            px[x, y] = (0, 0, 0, 0) if a < 128 else (r, g, b, 255)


def main() -> None:
    im = Image.new("RGBA", (W, H), Z)
    draw_monitor(im)
    hard_alpha(im)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT)
    print(OUT, im.size)


if __name__ == "__main__":
    main()
