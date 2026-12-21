# -*- coding: utf-8 -*-
"""Chapter 2 CRT + VHS furniture sprite, HAMFIA Ch2 Video 16 only.

python tools/chapter2_1990s/draw_crt_vhs.py
  -> assets/chapter2_1990s/map/props/crt_vhs.png
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "chapter2_1990s" / "map" / "props" / "crt_vhs.png"

S = (37, 42, 61, 255)
TD = (58, 70, 77, 255)
TL = (90, 107, 110, 255)
WS = (105, 100, 90, 255)
WB = (153, 145, 126, 255)
FG = (199, 190, 153, 255)
LH = (234, 224, 189, 255)
WD = (59, 40, 34, 255)
MT = (77, 84, 102, 255)
BL = (59, 122, 158, 255)
GN = (79, 138, 107, 255)
RD = (168, 59, 74, 255)
YL = (212, 165, 89, 255)
Z = (0, 0, 0, 0)

W, H = 74, 94


def put(im: Image.Image, x: int, y: int, c) -> None:
    if 0 <= x < W and 0 <= y < H:
        im.putpixel((x, y), c)


def get(im: Image.Image, x: int, y: int):
    if 0 <= x < W and 0 <= y < H:
        return im.getpixel((x, y))
    return Z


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
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(im, x, y, c)


def fill_quad(im, pts, c) -> None:
    """Scanline fill for a convex quad. pts = [(x,y), ...]"""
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
            if (y < min(yA, yB)) or (y > max(yA, yB)):
                continue
            t = (y - yA) / (yB - yA)
            xs.append(int(round(xA + t * (xB - xA))))
        if len(xs) >= 2:
            hline(im, min(xs), max(xs), y, c)


def draw_box(im, x, y, fw, fh, d, front, side, top, outline) -> None:
    """3/4 box. Front top-left (x,y). Depth goes +d x, -d y (1:1 pixel iso)."""
    # top
    fill_quad(
        im,
        [(x, y), (x + fw - 1, y), (x + fw - 1 + d, y - d), (x + d, y - d)],
        top,
    )
    # right side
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
    # front
    rect(im, x, y, x + fw - 1, y + fh - 1, front)
    # outline
    hline(im, x, x + fw - 1, y, outline)
    hline(im, x, x + fw - 1, y + fh - 1, outline)
    vline(im, x, y, y + fh - 1, outline)
    vline(im, x + fw - 1, y, y + fh - 1, outline)
    # top rim
    hline(im, x + d, x + fw - 1 + d, y - d, outline)
    for i in range(d + 1):
        put(im, x + i, y - i, outline)
        put(im, x + fw - 1 + i, y - i, outline)
    # side outer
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


def draw_vhs(im: Image.Image) -> tuple[int, int, int, int, int]:
    x, y, fw, fh, d = 4, 66, 52, 20, 12
    # contact shadow
    rect(im, x + 2, y + fh + 2, x + fw + d - 2, y + fh + 4, S)

    draw_box(im, x, y, fw, fh, d, MT, TD, TL, S)

    # top shade strip
    for i in range(1, d):
        hline(im, x + i + 1, x + fw - 2 + i, y - i, MT if i > 2 else TL)

    # front lip
    hline(im, x + 1, x + fw - 2, y + 1, TL)
    hline(im, x + 1, x + fw - 2, y + fh - 2, TD)

    # power
    rect(im, x + 2, y + 3, x + 5, y + 6, TD)
    put(im, x + 3, y + 4, TL)
    put(im, x + 4, y + 5, S)

    # tape door
    rect(im, x + 7, y + 3, x + 25, y + 8, TD)
    hline(im, x + 8, x + 24, y + 4, S)
    hline(im, x + 13, x + 19, y + 6, TL)

    # clock window
    rect(im, x + 27, y + 3, x + 40, y + 8, S)
    # 8
    rect(im, x + 28, y + 4, x + 30, y + 7, GN)
    put(im, x + 29, y + 5, S)
    put(im, x + 29, y + 6, S)
    put(im, x + 31, y + 5, GN)
    put(im, x + 31, y + 6, GN)
    # 00
    rect(im, x + 33, y + 4, x + 35, y + 7, YL)
    put(im, x + 34, y + 5, S)
    put(im, x + 34, y + 6, S)
    rect(im, x + 37, y + 4, x + 39, y + 7, YL)
    put(im, x + 38, y + 5, S)
    put(im, x + 38, y + 6, S)

    # buttons
    for i, bx in enumerate(range(x + 8, x + 40, 5)):
        rect(im, bx, y + 12, bx + 3, y + 15, TD)
        hline(im, bx, bx + 3, y + 12, TL)

    # side screw
    put(im, x + fw + 5, y + 6, TL)
    put(im, x + fw + 5, y + 7, S)

    return x, y, fw, fh, d


def draw_crt(im: Image.Image, vhs_top: int) -> None:
    x, y, fw, fh, d = 14, 16, 38, 44, 12
    draw_box(im, x, y, fw, fh, d, FG, WB, LH, WD)

    # front shading
    vline(im, x + 1, y + 1, y + fh - 2, LH)
    hline(im, x + 1, x + fw - 2, y + 1, LH)
    vline(im, x + fw - 2, y + 2, y + fh - 2, WB)
    hline(im, x + 2, x + fw - 3, y + fh - 2, WB)

    # top vents
    for row, yy in enumerate(range(y - d + 3, y - 2)):
        shift = y - yy
        for vx in range(x + 16 + shift, x + 32 + shift, 2):
            put(im, vx, yy, WS)

    # side vents
    for row in range(5):
        yy = y + 8 + row * 2
        for i in range(4, d - 1):
            put(im, x + fw - 1 + i, yy - i, WD)

    # bezel + glass
    bx, by, bw, bh = x + 4, y + 5, 30, 30
    rect(im, bx, by, bx + bw - 1, by + bh - 1, WS)
    sx, sy, sw, sh = bx + 2, by + 2, bw - 4, bh - 4
    for py in range(sy, sy + sh):
        for px in range(sx, sx + sw):
            if not crt_glass(px, py, sx, sy, sw, sh):
                continue
            put(im, px, py, S if (py - sy) % 2 == 0 else BL)

    lines = [(3, 9), (5, 14), (2, 8), (4, 16), (3, 11), (6, 13), (2, 7)]
    ty = sy + 3
    for indent, length in lines:
        if ty >= sy + sh - 2:
            break
        if (ty - sy) % 2 == 0:
            ty += 1
        for k in range(length):
            px = sx + 2 + indent + k
            if crt_glass(px, ty, sx, sy, sw, sh):
                put(im, px, ty, GN)
        ty += 3

    # chin details
    hline(im, x + 5, x + 11, y + fh - 4, WS)
    put(im, x + fw - 10, y + fh - 4, RD)
    rect(im, x + fw - 8, y + fh - 5, x + fw - 6, y + fh - 3, WB)
    put(im, x + fw - 7, y + fh - 4, LH)

    # stand into VHS top
    stand_y0 = y + fh
    stand_y1 = vhs_top - 1
    if stand_y1 >= stand_y0:
        rect(im, x + 9, stand_y0, x + fw - 8, stand_y1, WB)
        vline(im, x + 9, stand_y0, stand_y1, WD)
        vline(im, x + fw - 8, stand_y0, stand_y1, WD)
        hline(im, x + 9, x + fw - 8, stand_y1, WD)


def hard_alpha(im: Image.Image) -> None:
    px = im.load()
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 0 if a < 128 else 255)


def main() -> None:
    im = Image.new("RGBA", (W, H), Z)
    vx, vy, vfw, vfh, vd = draw_vhs(im)
    draw_crt(im, vy)
    hard_alpha(im)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT)
    print(OUT, im.size)


if __name__ == "__main__":
    main()
