"""인간의 집 가구·소품 스프라이트 (외곽선 전 원본).

크기 기준: 햄스터 = 32px 높이(1타일). 가구는 햄스터의 3~6배로 크게 그린다.
각 함수는 Spr 를 돌려준다. PROPS 에 이름 → (함수, 충돌 박스 목록, 기본 레이어) 를 등록한다.
충돌 박스는 스프라이트 좌표(PAD 제외, 왼쪽 위 0,0) 기준 [x, y, w, h].
"""
import random

from gfx import Spr, C, ramp, legs

W = ramp("w")
O = ramp("o")
N = ramp("n")
CR = ramp("c")
P = ramp("p")
M = ramp("m")
B = ramp("b")
Y = ramp("y")
G = ramp("g")
T = ramp("t")
S = ramp("s")
L = ramp("l")
RD = ramp("r")
K = ramp("k")


def step(s, x, y, rp, d=-1):
    v = s.get(x, y)
    if v in rp:
        i = max(0, min(len(rp) - 1, rp.index(v) + d))
        s.px(x, y, rp[i])


def knob(s, x, y):
    s.rect(x, y, 3, 3, Y[2])
    s.px(x, y, Y[4])
    s.px(x + 2, y + 2, Y[0])


def panel(s, x, y, w, h, rp):
    """오목한 문짝 패널: 위·왼쪽 그림자, 아래·오른쪽 빛."""
    s.rect(x, y, w, h, rp[-3])
    s.hline(x, y, w, rp[-4])
    s.vline(x, y, h, rp[-4])
    s.hline(x, y + h - 1, w, rp[-2])
    s.vline(x + w - 1, y, h, rp[-2])


def drawer(s, x, y, w, h, rp):
    s.rect(x, y, w, h, rp[-3])
    s.hline(x, y, w, rp[-2])
    s.hline(x, y + h - 1, w, rp[-5] if len(rp) > 4 else rp[0])
    s.vline(x + w - 1, y, h, rp[-4])
    knob(s, x + w // 2 - 1, y + h // 2 - 1)


# ---------------------------------------------------------------- 침실
def bed():
    s = Spr(128, 184)
    hb = s.mask_rrect(0, 0, 128, 46, 12)
    s.fill(hb, W[3])
    for x, y in hb:
        if y < 7:
            s.px(x, y, W[4])
        if y == 7:
            s.px(x, y, W[5])
    s.grain(4, 9, 120, 34, W[2], 3)
    s.rrect(12, 14, 104, 26, 6, W[2])
    s.rrect(14, 16, 100, 22, 5, W[3])
    s.hline(18, 16, 92, W[2])
    s.hline(18, 37, 92, W[4])
    s.grain(16, 18, 96, 18, W[2], 9, 0.6)
    # 하트 장식
    for dx, dy in [(0, 0), (1, 0), (3, 0), (4, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2), (2, 3)]:
        s.px(62 + dx, 24 + dy, P[2])
    # 옆 레일
    for x0 in (0, 122):
        s.rect(x0, 46, 6, 122, W[2])
        s.vline(x0, 46, 122, W[3])
        s.vline(x0 + 5, 46, 122, W[1])
    # 시트
    s.rect(6, 46, 116, 44, CR[3])
    s.rect(6, 46, 116, 3, CR[1])
    s.vline(6, 46, 44, CR[2])
    # 베개
    for px0 in (12, 68):
        pts = s.mask_rrect(px0, 50, 48, 28, 9)
        s.shade(pts, CR, base=3, k=1.6)
        s.hline(px0 + 8, 64, 32, CR[2])
    # 이불
    duv = s.mask_rrect(3, 82, 122, 90, 8)
    s.shade(duv, P, base=3, k=1.4, hi=False)
    for x, y in duv:
        if y >= 96 and ((x + y) % 18 == 0 or (x - y) % 18 == 0):
            step(s, x, y, P, -1)
        if y >= 96 and ((x + y) % 18 == 9 and (x - y) % 18 == 9):
            s.px(x, y, P[4])
    # 접힌 시트 띠
    s.rect(3, 82, 122, 12, CR[4])
    s.rect(3, 90, 122, 4, CR[2])
    s.hline(3, 94, 122, P[1])
    s.hline(3, 82, 122, CR[3])
    # 이불 옆 처짐 그림자
    for y in range(94, 168):
        s.px(3, y, P[1])
        s.px(124, y, P[0])
    s.hline(4, 171, 120, P[1])
    # 발판
    s.box(0, 166, 128, 6, 14, W, grain=True, seed=5)
    legs(s, [0, 122], 180, 4, W, w=6)
    return s


def nightstand():
    s = Spr(44, 58)
    s.box(0, 0, 44, 12, 40, W, grain=True, seed=11)
    drawer(s, 4, 16, 36, 15, W)
    drawer(s, 4, 33, 36, 15, W)
    legs(s, [1, 39], 52, 6, W)
    return s


def table_lamp():
    s = Spr(24, 36)
    pts = set()
    for y in range(0, 17):
        half = 7 + y * 5 // 16
        for x in range(12 - half, 12 + half):
            pts.add((x, y))
    s.shade(pts, Y, base=3, k=1.4)
    s.hline(12 - 12, 16, 24, Y[1])
    s.hline(4, 0, 16, Y[4])
    s.rect(11, 17, 2, 9, W[2])
    s.vline(11, 17, 9, W[4])
    base = s.mask_ellipse(12, 30, 9, 5)
    s.shade(base, CR, base=3, k=1.5)
    return s


def alarm_clock():
    s = Spr(16, 16)
    s.ellipse(3, 3, 3, 3, RD[1])
    s.ellipse(13, 3, 3, 3, RD[1])
    face = s.mask_ellipse(8, 9, 7, 7)
    s.fill(face, RD[1])
    s.fill(s.mask_ellipse(8, 9, 5, 5), CR[4])
    s.vline(8, 5, 4, "out" and 1)
    s.hline(8, 9, 3, 1)
    s.px(4, 5, RD[2])
    s.rect(3, 15, 2, 1, RD[0])
    s.rect(11, 15, 2, 1, RD[0])
    return s


def wardrobe():
    s = Spr(104, 150)
    s.box(0, 0, 104, 10, 134, W, grain=True, seed=21)
    s.rect(-0, 10, 104, 4, W[4])           # 몰딩
    s.hline(0, 13, 104, W[1])
    for dx in (4, 54):
        s.rect(dx, 16, 46, 124, W[3])
        s.vline(dx, 16, 124, W[4])
        s.vline(dx + 45, 16, 124, W[1])
        panel(s, dx + 5, 22, 36, 50, W)
        panel(s, dx + 5, 80, 36, 54, W)
    s.vline(51, 16, 124, W[0])
    s.vline(52, 16, 124, W[1])
    s.vline(53, 16, 124, W[2])
    s.rect(46, 70, 3, 10, Y[2]); s.px(46, 70, Y[4]); s.vline(48, 70, 10, Y[0])
    s.rect(56, 70, 3, 10, Y[2]); s.px(56, 70, Y[4]); s.vline(58, 70, 10, Y[0])
    s.hline(0, 143, 104, W[0])
    legs(s, [3, 95], 144, 6, W, w=6)
    return s


def dresser():
    s = Spr(90, 66)
    s.box(0, 0, 90, 14, 46, P[0:1] + P, rf=P, grain=False)
    s.rect(0, 0, 90, 14, W[4])
    s.hline(0, 0, 90, W[3])
    s.hline(0, 13, 90, W[5])
    s.grain(2, 2, 86, 10, W[3], 31)
    for row in range(3):
        for col in range(2):
            drawer(s, 4 + col * 42, 17 + row * 14, 40, 12, P)
    legs(s, [2, 82], 60, 6, W, w=6)
    return s


def perfume():
    s = Spr(22, 16)
    s.rrect(0, 4, 8, 12, 2, L[2]); s.rect(2, 1, 4, 3, Y[2]); s.vline(1, 6, 6, L[3])
    s.rrect(10, 2, 11, 14, 3, P[3]); s.rect(13, 0, 5, 3, Y[1]); s.vline(11, 5, 6, P[4]); s.vline(19, 5, 8, P[1])
    return s


def rug_bedroom():
    s = Spr(164, 104)
    s.ellipse(82, 52, 82, 52, L[1])
    s.ellipse(82, 52, 78, 48, L[3])
    s.ellipse(82, 52, 70, 41, L[2])
    s.ellipse(82, 52, 67, 38, L[3])
    rnd = random.Random(4)
    pts = s.mask_ellipse(82, 52, 60, 33)
    for x, y in pts:
        if (x // 2 + y // 2) % 9 == 0 and (x + y) % 2 == 0:
            s.px(x, y, CR[4])
    # 꽃무늬
    for cx, cy in [(82, 52), (50, 44), (114, 44), (60, 66), (104, 66)]:
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            s.ellipse(cx + dx, cy + dy, 2, 2, P[2])
        s.ellipse(cx, cy, 1.5, 1.5, Y[3])
    inner_ring = s.mask_ellipse(82, 52, 77, 47)
    for x, y in s.mask_ellipse(82, 52, 80, 50):
        if (x, y) not in inner_ring and (x + y) % 3 == 0:
            s.px(x, y, L[2])
    return s


def laundry_basket():
    s = Spr(38, 40)
    body = set()
    for y in range(12, 40):
        inset = (y - 12) // 7
        for x in range(1 + inset, 37 - inset):
            body.add((x, y))
    for x, y in body:
        c = O[2] if ((x // 3) + (y // 3)) % 2 == 0 else O[3]
        s.px(x, y, c)
    for x, y in body:
        if (x + 1, y) not in body or (x, y + 1) not in body:
            s.px(x, y, O[0])
    s.rrect(0, 10, 38, 5, 2, O[1])
    s.hline(1, 10, 36, O[4])
    # 빨래
    for cx, cy, rp in [(11, 8, P), (24, 6, B), (18, 10, CR), (30, 10, Y)]:
        s.shade(s.mask_ellipse(cx, cy, 8, 6), rp, base=3, k=1.4)
    return s


def slippers():
    s = Spr(30, 18)
    for x0 in (0, 16):
        pts = s.mask_rrect(x0, 0, 13, 18, 6)
        s.shade(pts, P, base=3, k=1.2)
        s.rrect(x0 + 1, 1, 11, 8, 4, P[4])
        s.hline(x0 + 2, 8, 9, P[1])
    return s


def plant_small():
    s = Spr(30, 48)
    for cx, cy, rx, ry in [(15, 12, 9, 10), (8, 18, 7, 7), (22, 17, 7, 8), (15, 22, 9, 6)]:
        s.shade(s.mask_ellipse(cx, cy, rx, ry), G, base=2, k=1.8)
    for x, y in [(12, 8), (18, 13), (9, 17), (23, 19), (15, 20)]:
        s.px(x, y, G[4]); s.px(x + 1, y, G[3])
    s.box(5, 28, 20, 4, 15, T, grain=False)
    s.rect(4, 28, 22, 4, T[3]); s.hline(4, 28, 22, T[2]); s.hline(4, 31, 22, T[1])
    s.rect(6, 29, 18, 2, N[1])
    return s


def plant_big():
    s = Spr(56, 84)
    rnd = random.Random(7)
    leaves = [(28, 18, 13, 11), (12, 26, 11, 9), (44, 27, 11, 9), (20, 40, 12, 8), (38, 41, 12, 8), (28, 8, 9, 8), (8, 42, 8, 6), (48, 43, 8, 6)]
    for i, (cx, cy, rx, ry) in enumerate(leaves):
        pts = s.mask_ellipse(cx, cy, rx, ry)
        s.shade(pts, G, base=2, k=2.0)
        # 몬스테라 잎맥·갈라짐
        for t in range(-int(rx) + 2, int(rx) - 1):
            s.px(cx + t, cy + t * 0 // 2, G[1])
        for k in range(3):
            sx = cx - rx + 3 + k * int(rx * 0.7)
            s.px(sx, cy - ry + 2, 0)
            s.px(sx, cy + ry - 2, 0)
    for x, y in [(24, 13), (10, 22), (42, 23), (17, 37), (35, 38)]:
        s.hline(x, y, 3, G[4])
    # 줄기
    for x0, y0 in [(28, 30), (16, 34), (40, 35)]:
        s.line(x0, y0, 28, 56, G[1])
    s.box(10, 54, 36, 6, 24, CR, grain=False)
    s.rect(8, 54, 40, 6, CR[3]); s.hline(8, 54, 40, CR[2]); s.hline(8, 59, 40, CR[1])
    s.rect(10, 55, 36, 3, N[1])
    s.hline(10, 68, 36, B[2]); s.hline(10, 69, 36, B[1])
    return s


def plush_bunny():
    s = Spr(22, 26)
    for ex in (6, 14):
        s.shade(s.mask_rrect(ex - 2, 0, 5, 12, 2), CR, base=3, k=1)
        s.vline(ex, 2, 7, P[3])
    s.shade(s.mask_ellipse(10.5, 14, 8, 7), CR, base=3, k=1.4)
    s.shade(s.mask_ellipse(10.5, 22, 7, 4), CR, base=3, k=1.4)
    s.px(7, 13, 1); s.px(14, 13, 1)
    s.px(10, 15, P[1]); s.px(11, 15, P[1])
    s.px(5, 16, P[3]); s.px(16, 16, P[3])
    return s


# ---------------------------------------------------------------- 화장실
def bathtub():
    s = Spr(94, 170)
    outer = s.mask_rrect(0, 0, 94, 156, 18)
    s.shade(outer, CR, base=3, k=1.0, hi=False)
    for x, y in outer:
        if y < 2:
            s.px(x, y, CR[2])
    s.rect(4, 140, 86, 30, CR[2])
    s.shade(s.mask_rrect(0, 140, 94, 30, 6), CR, base=2, k=1.2, hi=False)
    s.hline(2, 141, 90, CR[4])
    inner = s.mask_rrect(9, 12, 76, 130, 14)
    s.fill(inner, CR[1])
    water = s.mask_rrect(10, 22, 74, 119, 13)
    s.shade(water, B, base=3, k=1.2, hi=False)
    for x, y in inner:
        if y < 22:
            s.px(x, y, CR[1] if y > 15 else CR[0])
    rnd = random.Random(3)
    for _ in range(40):
        x, y = rnd.randrange(14, 80), rnd.randrange(26, 136)
        if (x, y) in water and rnd.random() < 0.5:
            s.hline(x, y, rnd.randint(2, 5), B[4])
    # 거품
    for cx, cy, r in [(30, 28, 7), (40, 26, 6), (52, 30, 8), (63, 27, 6), (24, 36, 5), (70, 36, 5), (45, 36, 6)]:
        s.shade(s.mask_ellipse(cx, cy, r, r * 0.8), CR, base=3, k=1.2)
    # 수도꼭지
    s.rect(42, 2, 10, 6, S[3]); s.hline(42, 2, 10, S[5]); s.rect(45, 8, 4, 8, S[2]); s.vline(45, 8, 8, S[4])
    s.ellipse(37, 5, 3, 3, S[3]); s.ellipse(57, 5, 3, 3, S[3]); s.px(36, 4, S[5]); s.px(56, 4, S[5])
    return s


def rubber_duck():
    s = Spr(16, 14)
    s.shade(s.mask_ellipse(7, 9, 7, 5), Y, base=2, k=1.2)
    s.shade(s.mask_ellipse(11, 5, 4, 4), Y, base=2, k=1.2)
    s.rect(14, 5, 2, 2, T[2])
    s.px(12, 4, 1)
    return s


def toilet():
    s = Spr(46, 68)
    s.box(5, 0, 36, 8, 20, CR, grain=False)
    s.rect(18, 9, 10, 3, S[3]); s.hline(18, 9, 10, S[5])
    bowl = s.mask_ellipse(23, 40, 21, 17)
    s.shade(bowl, CR, base=3, k=1.3)
    lid = s.mask_ellipse(23, 38, 17, 13)
    s.shade(lid, CR, base=3, k=1.0, rim=False)
    for x, y in lid:
        if (x, y + 1) not in lid:
            s.px(x, y, CR[1])
    s.rect(13, 54, 20, 13, CR[2])
    s.vline(13, 54, 13, CR[3]); s.vline(32, 54, 13, CR[1]); s.hline(13, 66, 20, CR[0])
    return s


def vanity():
    s = Spr(74, 78)
    s.box(0, 0, 74, 20, 54, CR, rf=M, grain=False)
    s.hline(0, 19, 74, CR[4])
    basin = s.mask_ellipse(37, 11, 20, 7)
    s.fill(basin, S[3])
    s.fill(s.mask_ellipse(37, 12, 17, 5), S[4])
    s.px(37, 13, S[1]); s.px(38, 13, S[1])
    s.rect(35, 0, 4, 5, S[3]); s.rect(36, 4, 2, 3, S[2]); s.px(35, 0, S[5])
    for dx in (4, 38):
        s.rect(dx, 24, 32, 46, M[2])
        panel(s, dx + 4, 28, 24, 38, M)
    s.vline(36, 22, 50, M[0]); s.vline(37, 22, 50, M[1])
    knob(s, 32, 44); knob(s, 40, 44)
    s.rect(2, 74, 70, 4, M[0])
    return s


def washer():
    s = Spr(62, 80)
    s.box(0, 0, 62, 10, 70, CR, grain=False)
    s.rect(2, 11, 58, 12, S[4]); s.hline(2, 22, 58, S[2])
    s.ellipse(48, 16, 4, 4, S[2]); s.ellipse(48, 16, 2, 2, S[4])
    s.rect(6, 14, 22, 5, K[1]); s.hline(8, 16, 8, K[3])
    s.px(34, 16, RD[1]); s.px(38, 16, M[2])
    s.ellipse(31, 50, 21, 21, S[2])
    s.ellipse(31, 50, 18, 18, S[4])
    glass = s.mask_ellipse(31, 50, 14, 14)
    s.shade(glass, K, base=2, k=1.3, hi=False)
    for x, y in s.mask_ellipse(33, 56, 9, 6):
        if (x, y) in glass:
            s.px(x, y, P[2] if (x // 4) % 2 else B[2])
    s.line(23, 42, 27, 38, K[3]); s.line(24, 45, 30, 39, K[3])
    return s


def bath_mat():
    s = Spr(66, 42)
    pts = s.mask_rrect(0, 0, 66, 42, 10)
    s.fill(pts, M[3])
    inner = s.mask_rrect(4, 4, 58, 34, 7)
    s.fill(inner, M[4])
    s.sprinkle(pts, M[2], 0.12, 5)
    s.sprinkle(inner, M[3], 0.25, 6)
    for x, y in pts:
        if (x, y + 1) not in pts:
            s.px(x, y, M[1])
    return s


def towel_rack():
    s = Spr(56, 44)
    s.rect(0, 2, 56, 3, S[3]); s.hline(0, 2, 56, S[5]); s.hline(0, 4, 56, S[1])
    s.rect(0, 0, 4, 7, S[2]); s.rect(52, 0, 4, 7, S[2])
    for x0, rp in [(5, P), (30, B)]:
        s.rect(x0, 3, 21, 40, rp[3])
        s.vline(x0, 3, 40, rp[4]); s.vline(x0 + 20, 3, 40, rp[1])
        s.rect(x0, 30, 21, 3, rp[2]); s.rect(x0, 35, 21, 2, rp[2])
        s.hline(x0, 42, 21, rp[1])
        s.rect(x0, 3, 21, 4, rp[2])
    return s


def mirror_round():
    s = Spr(46, 48)
    s.ellipse(23, 24, 23, 24, Y[1])
    s.ellipse(23, 24, 21, 22, Y[2])
    s.ellipse(23, 24, 18, 19, B[3])
    glass = s.mask_ellipse(23, 24, 18, 19)
    for x, y in glass:
        t = x + y
        if 26 < t < 34 or 38 < t < 41:
            s.px(x, y, B[4])
        if x - y > 14:
            s.px(x, y, B[2])
    s.px(6, 12, Y[4]); s.px(7, 11, Y[4])
    return s


def toilet_paper():
    s = Spr(14, 14)
    s.ellipse(7, 7, 7, 7, CR[3])
    s.shade(s.mask_ellipse(7, 7, 7, 7), CR, base=3, k=1.2)
    s.ellipse(7, 7, 2, 2, CR[0])
    return s


# ---------------------------------------------------------------- 서재
BOOK_RAMPS = [RD, B, M, Y, P, L, T, G, O]


def books_row(s, x, y_bottom, width, seed, hmin=18, hmax=27):
    rnd = random.Random(seed)
    cx = x
    while cx < x + width - 4:
        bw = rnd.randint(4, 8)
        if cx + bw > x + width:
            break
        bh = rnd.randint(hmin, hmax)
        rp = rnd.choice(BOOK_RAMPS)
        top = y_bottom - bh
        if rnd.random() < 0.08 and cx + 14 < x + width:
            # 기울어진 책
            for i in range(bh):
                s.hline(cx + i * 6 // bh, top + i, 6, rp[-2])
                s.px(cx + i * 6 // bh, top + i, rp[-1])
            cx += 13
            continue
        s.rect(cx, top, bw, bh, rp[-3] if len(rp) > 3 else rp[1])
        s.vline(cx, top, bh, rp[-2])
        s.vline(cx + bw - 1, top, bh, rp[0])
        s.hline(cx, top, bw, rp[-1])
        band = top + bh // 4
        s.hline(cx + 1, band, bw - 2, Y[2])
        s.hline(cx + 1, top + bh - 5, bw - 2, rp[-1])
        cx += bw
        if rnd.random() < 0.1:
            cx += 2


def bookshelf():
    s = Spr(98, 150)
    s.box(0, 0, 98, 8, 140, W, grain=False)
    s.rect(5, 12, 88, 132, W[1])
    s.rect(5, 12, 88, 3, W[0])
    shelves = [44, 78, 112, 144]
    top = 15
    for i, sy in enumerate(shelves):
        if i == 1:
            books_row(s, 6, sy, 58, 40 + i)
            # 화분 + 상자
            s.box(70, sy - 12, 18, 3, 9, T, grain=False)
            for cx, cy in [(79, sy - 20), (75, sy - 16), (83, sy - 16)]:
                s.shade(s.mask_ellipse(cx, cy, 5, 5), G, base=2, k=1.6)
        elif i == 2:
            books_row(s, 6, sy, 40, 40 + i)
            for k in range(4):
                s.rect(52, sy - 5 - k * 5, 32 - k * 3, 5, BOOK_RAMPS[k][-3])
                s.hline(52, sy - 5 - k * 5, 32 - k * 3, BOOK_RAMPS[k][-1])
                s.vline(52 + 32 - k * 3 - 1, sy - 5 - k * 5, 5, CR[4])
        else:
            books_row(s, 6, sy, 86, 40 + i)
        if i < 3:
            s.rect(5, sy, 88, 4, W[3])
            s.hline(5, sy, 88, W[4])
            s.hline(5, sy + 3, 88, W[1])
            s.hline(5, sy + 4, 88, W[0])
    s.vline(5, 12, 132, W[0])
    s.rect(0, 144, 98, 6, W[2]); s.hline(0, 144, 98, W[3]); s.hline(0, 149, 98, W[0])
    return s


def desk():
    s = Spr(150, 86)
    s.box(0, 0, 150, 26, 10, W, grain=True, seed=51)
    s.rect(104, 36, 42, 50, W[2])
    s.vline(104, 36, 50, W[3]); s.vline(145, 36, 50, W[1])
    for k in range(3):
        drawer(s, 107, 38 + k * 15, 36, 13, W)
    s.hline(104, 85, 42, W[0])
    # 뒤쪽 다리(어둡게) + 앞 다리
    s.rect(8, 36, 4, 22, W[0])
    legs(s, [2], 36, 50, W, w=6)
    return s


def monitor():
    s = Spr(52, 46)
    s.rrect(0, 0, 52, 34, 3, K[0])
    scr = s.mask_rrect(3, 3, 46, 28, 1)
    s.shade(scr, K, base=2, k=1.0, hi=False)
    rnd = random.Random(2)
    for i in range(6):
        y = 6 + i * 4
        x = 6 + rnd.randint(0, 6)
        s.hline(x, y, rnd.randint(8, 28), [M[2], Y[2], P[2], B[3]][i % 4])
    s.line(30, 4, 46, 20, K[3])
    s.rect(22, 34, 8, 6, S[1]); s.vline(22, 34, 6, S[2])
    s.rrect(12, 40, 28, 6, 2, S[2]); s.hline(13, 40, 26, S[3])
    return s


def keyboard():
    s = Spr(36, 12)
    s.rrect(0, 0, 36, 12, 2, S[3])
    for r in range(3):
        for c in range(8):
            s.rect(2 + c * 4, 2 + r * 3, 3, 2, S[5])
    s.hline(0, 11, 36, S[1])
    return s


def desk_lamp():
    s = Spr(28, 36)
    s.ellipse(9, 32, 8, 4, S[1]); s.hline(4, 30, 10, S[2])
    s.line(9, 30, 9, 16, S[1]); s.line(10, 30, 10, 16, S[2])
    s.line(9, 16, 18, 6, S[1]); s.line(10, 16, 19, 6, S[2])
    head = set()
    for y in range(0, 12):
        for x in range(14, 28):
            if (x - 14) + (11 - y) * 0.6 > 4 and (x - 14) < 13 and y < 11 - (x - 14) * 0.2:
                head.add((x, y))
    s.shade(head, Y, base=2, k=1.6)
    s.ellipse(20, 10, 4, 2, Y[4])
    return s


def book_stack():
    s = Spr(28, 18)
    for k, (dx, rp) in enumerate([(0, B), (3, RD), (1, M)]):
        y = 12 - k * 6
        s.rect(dx, y, 24, 6, rp[-3] if len(rp) > 3 else rp[1])
        s.hline(dx, y, 24, rp[-1])
        s.vline(dx + 23, y + 1, 4, CR[4])
        s.hline(dx, y + 5, 24, rp[0])
    return s


def mug():
    s = Spr(12, 12)
    s.rrect(0, 1, 9, 11, 2, CR[3]); s.vline(0, 2, 8, CR[4]); s.vline(8, 2, 9, CR[1])
    s.ellipse(4.5, 2, 4, 1.5, N[2])
    s.rect(9, 4, 3, 5, CR[2]); s.px(10, 5, 0); s.px(10, 6, 0)
    s.hline(1, 7, 7, P[2])
    return s


def papers():
    s = Spr(26, 18)
    s.rect(4, 0, 20, 15, CR[3]); s.rect(0, 2, 20, 15, CR[4])
    for i in range(4):
        s.hline(3, 5 + i * 3, 13 - (i % 2) * 4, CR[1])
    s.rect(15, 11, 8, 2, RD[1])
    return s


def office_chair():
    s = Spr(56, 72)
    s.rrect(2, 22, 52, 16, 5, B[0])
    for x0 in (0, 47):
        s.rrect(x0, 12, 9, 22, 3, S[1]); s.vline(x0, 13, 20, S[2])
    back = s.mask_rrect(8, 0, 40, 46, 10)
    s.shade(back, B, base=2, k=1.6)
    for x, y in back:
        if x in (21, 34) and 8 < y < 40:
            step(s, x, y, B, -1)
    s.rect(25, 46, 6, 10, S[1]); s.vline(25, 46, 10, S[3])
    for (x0, y0, x1, y1) in [(28, 58, 6, 64), (28, 58, 50, 64), (28, 58, 14, 70), (28, 58, 42, 70), (28, 58, 28, 70)]:
        s.line(x0, y0, x1, y1, S[0]); s.line(x0, y0 - 1, x1, y1 - 1, S[1])
    for wx, wy in [(6, 64), (50, 64), (14, 70), (42, 70), (28, 70)]:
        s.ellipse(wx, wy, 2.5, 2, K[0])
    return s


def armchair(rp=Y, seed=0):
    s = Spr(78, 76)
    back = s.mask_rrect(8, 0, 62, 38, 12)
    s.shade(back, rp, base=2, k=1.6)
    for x, y in back:
        if (x - 8) % 15 == 0 and 6 < y < 32:
            step(s, x, y, rp, -1)
    seat = s.mask_rrect(16, 32, 46, 22, 5)
    s.shade(seat, rp, base=3, k=1.2)
    s.rect(15, 52, 48, 14, rp[1])
    s.hline(15, 52, 48, rp[3]); s.hline(15, 65, 48, rp[0])
    for x0 in (0, 60):
        arm = s.mask_rrect(x0, 18, 18, 50, 7)
        s.shade(arm, rp, base=2, k=1.6)
        for x, y in arm:
            if y < 26:
                step(s, x, y, rp, 1)
    legs(s, [6, 68], 68, 8, W, w=4)
    legs(s, [20, 54], 66, 6, W, w=3)
    return s


def floor_lamp():
    s = Spr(32, 94)
    shade = set()
    for y in range(0, 24):
        half = 9 + y * 6 // 23
        for x in range(16 - half, 16 + half):
            shade.add((x, y))
    s.shade(shade, CR, base=3, k=1.2)
    s.hline(1, 23, 30, Y[1])
    s.hline(7, 0, 18, CR[4])
    s.rect(15, 24, 3, 62, S[1]); s.vline(15, 24, 62, S[3])
    base = s.mask_ellipse(16, 88, 12, 5)
    s.shade(base, S, base=2, k=1.4)
    return s


def globe():
    s = Spr(34, 48)
    sph = s.mask_ellipse(17, 16, 14, 14)
    s.shade(sph, B, base=3, k=1.6)
    for cx, cy, rx, ry in [(12, 12, 5, 4), (21, 20, 4, 5), (22, 9, 3, 2), (10, 21, 2, 3)]:
        for x, y in s.mask_ellipse(cx, cy, rx, ry):
            if (x, y) in sph:
                v = s.get(x, y)
                s.px(x, y, G[2] if v in (B[3], B[4]) else G[1])
    for t in range(0, 30):
        import math
        a = t / 29 * 3.4 - 1.7
        s.px(17 + int(16 * math.sin(a)), 16 - int(16 * math.cos(a)) + 0, Y[1])
    s.rect(16, 31, 3, 9, W[2])
    s.box(7, 39, 20, 4, 5, W, grain=False)
    return s


def boxes():
    s = Spr(52, 56)
    s.box(0, 22, 52, 12, 22, O, grain=False)
    s.rect(23, 22, 6, 12, CR[2]); s.vline(23, 22, 12, CR[3])
    s.rect(8, 40, 16, 6, CR[4]); s.hline(9, 42, 10, CR[0])
    s.box(8, 0, 36, 10, 14, O, grain=False)
    s.rect(24, 0, 5, 10, CR[2])
    s.hline(8, 24, 36, O[0])
    return s


def rug_study():
    s = Spr(134, 94)
    s.rect(6, 0, 122, 94, B[1])
    s.rect(9, 3, 116, 88, B[3])
    s.rect(14, 8, 106, 78, B[2])
    s.rect(16, 10, 102, 74, B[4])
    for x in range(16, 118):
        for y in range(10, 84):
            a = abs((x - 67) % 24 - 12) + abs((y - 47) % 24 - 12)
            if a == 8:
                s.px(x, y, B[2])
            elif a < 3:
                s.px(x, y, Y[2])
    for y in range(2, 92, 3):
        s.hline(0, y, 6, CR[3]); s.hline(128, y, 6, CR[3])
    return s


# ---------------------------------------------------------------- 거실
def tv_cabinet():
    s = Spr(168, 66)
    s.box(0, 0, 168, 16, 42, W, grain=True, seed=61)
    for dx in (4, 116):
        s.rect(dx, 20, 48, 34, W[3])
        panel(s, dx + 4, 23, 40, 28, W)
        knob(s, dx + (40 if dx == 4 else 6), 36)
    s.rect(56, 20, 56, 34, W[0])
    s.rect(56, 36, 56, 3, W[3]); s.hline(56, 36, 56, W[4])
    s.rrect(64, 27, 26, 8, 2, S[0]); s.px(86, 30, M[2])
    books_row(s, 60, 54, 40, 77, hmin=11, hmax=15)
    s.rect(100, 44, 8, 10, S[1])
    legs(s, [4, 158], 58, 8, W, w=6)
    return s


def tv():
    s = Spr(120, 84)
    s.rrect(0, 0, 120, 70, 3, K[0])
    scr = set((x, y) for x in range(4, 116) for y in range(4, 66))
    s.shade(scr, K, base=1, k=1.2, rim=False, hi=False)
    for x, y in scr:
        if 54 < x + y * 1.4 < 70 or 78 < x + y * 1.4 < 84:
            step(s, x, y, K, 1)
    s.hline(2, 0, 116, S[1])
    s.px(60, 67, M[2])
    s.rect(48, 70, 24, 6, S[1]); s.hline(48, 70, 24, S[2])
    s.rrect(32, 76, 56, 8, 3, S[1]); s.hline(34, 76, 52, S[3])
    return s


def rug_living():
    s = Spr(232, 142)
    s.rrect(0, 0, 232, 142, 8, Y[1])
    s.rrect(4, 4, 224, 134, 6, Y[3])
    s.rrect(12, 12, 208, 118, 4, P[2])
    s.rrect(15, 15, 202, 112, 3, Y[4])
    for x in range(15, 217):
        for y in range(15, 127):
            dx, dy = (x - 116), (y - 71)
            a = abs(dx) / 1.6 + abs(dy)
            if 40 < a < 43 or 22 < a < 24:
                s.px(x, y, P[2])
            elif a < 8:
                s.px(x, y, P[3])
            elif (x % 12 == 0 and y % 12 == 0):
                s.px(x, y, Y[2])
    for x in range(8, 224, 6):
        s.px(x, 8, P[2]); s.px(x, 133, P[2])
    return s


def sofa_back(rp=M):
    s = Spr(208, 96)
    # 좌석 쿠션 (북쪽, 화면 위쪽)
    for i in range(3):
        cush = s.mask_rrect(30 + i * 50, 4, 50, 40, 8)
        s.shade(cush, rp, base=3, k=1.4)
    # 쿠션(던짐) 두 개
    s.shade(s.mask_rrect(36, 8, 30, 22, 7), P, base=3, k=1.4)
    s.shade(s.mask_rrect(144, 8, 28, 22, 7), Y, base=3, k=1.4)
    # 팔걸이
    for x0 in (0, 176):
        arm = s.mask_rrect(x0, 0, 32, 90, 12)
        s.shade(arm, rp, base=2, k=1.4)
        for x, y in arm:
            if y < 10:
                step(s, x, y, rp, 1)
    # 등받이 윗부분 + 뒷면
    roll = s.mask_rrect(26, 38, 156, 22, 9)
    s.shade(roll, rp, base=3, k=1.4)
    s.rect(28, 56, 152, 30, rp[1])
    s.hline(28, 56, 152, rp[2])
    s.hline(28, 85, 152, rp[0])
    for x in range(40, 176, 28):
        s.vline(x, 60, 22, rp[0])
        s.vline(x + 1, 60, 22, rp[2])
    legs(s, [10, 192], 88, 8, W, w=6)
    legs(s, [40, 164], 86, 6, W, w=4)
    return s


def coffee_table():
    s = Spr(118, 64)
    s.box(0, 0, 118, 34, 10, W, grain=True, seed=71)
    s.rrect(10, 4, 98, 26, 4, W[4])
    s.grain(12, 6, 94, 22, W[3], 72)
    s.rect(10, 52, 98, 4, W[1])
    legs(s, [2, 112], 44, 20, W, w=4)
    s.rect(10, 44, 3, 10, W[0]); s.rect(105, 44, 3, 10, W[0])
    return s


def tea_set():
    s = Spr(34, 20)
    s.shade(s.mask_ellipse(10, 12, 9, 7), CR, base=3, k=1.3)
    s.rect(7, 3, 6, 3, CR[2]); s.px(9, 2, P[2])
    s.line(18, 10, 23, 7, CR[2])
    s.hline(4, 12, 12, P[2])
    s.rrect(26, 10, 8, 8, 2, CR[3]); s.ellipse(30, 11, 3, 1.2, T[1])
    return s


def magazines():
    s = Spr(30, 22)
    s.rect(6, 0, 22, 17, B[3]); s.rect(8, 2, 18, 6, B[1])
    s.rect(0, 5, 22, 17, P[3]); s.rect(2, 7, 18, 7, P[1]); s.hline(2, 17, 14, P[0]); s.hline(2, 19, 10, P[0])
    return s


def remote():
    s = Spr(8, 18)
    s.rrect(0, 0, 8, 18, 2, S[0]); s.px(3, 2, RD[1]); s.px(4, 2, RD[1])
    for r in range(4):
        s.px(2, 6 + r * 3, S[3]); s.px(5, 6 + r * 3, S[3])
    return s


def side_table():
    s = Spr(44, 52)
    top = s.mask_ellipse(22, 10, 22, 10)
    s.fill(top, W[4])
    s.fill(s.mask_ellipse(22, 9, 20, 8), W[5])
    s.grain(6, 4, 32, 10, W[4], 81)
    for x, y in top:
        if (x, y + 1) not in top:
            s.px(x, y, W[2])
    s.rect(2, 10, 40, 4, W[2])
    s.rect(19, 14, 6, 30, W[2]); s.vline(19, 14, 30, W[3])
    s.shade(s.mask_ellipse(22, 46, 14, 5), W, base=3, k=1.4)
    return s


def pouf(rp=P):
    s = Spr(42, 36)
    s.shade(s.mask_rrect(0, 6, 42, 30, 10), rp, base=2, k=1.4)
    top = s.mask_ellipse(21, 12, 20, 10)
    s.shade(top, rp, base=3, k=1.2)
    s.px(21, 12, rp[1]); s.px(20, 12, rp[1])
    for a in range(0, 360, 45):
        import math
        x = 21 + int(10 * math.cos(math.radians(a)))
        y = 12 + int(5 * math.sin(math.radians(a)))
        s.line(21, 12, x, y, rp[2])
    return s


# ---------------------------------------------------------------- 주방
def fridge():
    s = Spr(72, 142)
    s.box(0, 0, 72, 10, 130, M, grain=False)
    for x, y in [(0, 10), (71, 10)]:
        pass
    s.rect(2, 11, 68, 38, M[3])
    s.rect(2, 52, 68, 86, M[3])
    s.hline(2, 49, 68, M[0]); s.hline(2, 50, 68, M[1]); s.hline(2, 51, 68, M[4])
    for y0, h in [(11, 38), (52, 86)]:
        s.vline(2, y0, h, M[4]); s.vline(69, y0, h, M[1])
    s.rect(8, 22, 4, 20, S[3]); s.vline(8, 22, 20, S[5]); s.vline(11, 22, 20, S[1])
    s.rect(8, 58, 4, 34, S[3]); s.vline(8, 58, 34, S[5]); s.vline(11, 58, 34, S[1])
    # 메모 + 자석
    s.rect(36, 62, 18, 22, CR[4]); s.hline(36, 62, 18, CR[3])
    for i in range(4):
        s.hline(39, 67 + i * 4, 11 - (i % 2) * 4, B[2])
    s.ellipse(45, 62, 2, 2, RD[1])
    s.ellipse(28, 20, 3, 3, Y[2]); s.ellipse(52, 28, 3, 3, P[2]); s.ellipse(40, 100, 3, 3, L[2])
    s.rect(18, 96, 14, 12, CR[4]); s.rect(20, 98, 10, 6, Y[3]); s.ellipse(25, 96, 2, 2, B[1])
    s.rect(2, 138, 68, 4, M[0])
    return s


def counter_base(w, seed):
    s = Spr(w, 94)
    s.box(0, 0, w, 22, 6, O, grain=True, seed=seed)
    s.rect(0, 28, w, 62, CR[3])
    s.vline(0, 28, 62, CR[4]); s.vline(w - 1, 28, 62, CR[1])
    s.hline(0, 28, w, CR[1])
    s.rect(0, 88, w, 6, W[1]); s.hline(0, 88, w, W[0])
    return s


def counter_sink():
    s = counter_base(98, 91)
    s.rrect(26, 5, 46, 14, 3, S[2])
    s.rrect(28, 7, 42, 10, 2, S[3])
    s.hline(29, 8, 40, S[1])
    s.px(49, 13, S[0])
    s.rect(46, 0, 6, 3, S[3]); s.rect(48, 2, 2, 6, S[2]); s.px(46, 0, S[5])
    for dx in (4, 50):
        panel(s, dx, 33, 44, 50, CR)
        knob(s, dx + (40 if dx == 4 else 2), 44)
    s.rect(80, 2, 12, 10, Y[2]); s.hline(80, 2, 12, Y[4])   # 주방세제
    s.rect(84, 0, 4, 2, P[2])
    return s


def stove():
    s = counter_base(68, 92)
    s.rect(2, 1, 64, 20, S[1]); s.hline(2, 1, 64, S[2]); s.hline(2, 20, 64, S[3])
    for cx, cy in [(17, 6), (50, 6), (17, 15), (50, 15)]:
        s.ellipse(cx, cy, 7, 3.5, S[0]); s.ellipse(cx, cy, 4, 2, S[2]); s.px(cx, cy, S[0])
    s.rect(4, 30, 60, 6, S[4])
    for k in range(5):
        s.ellipse(10 + k * 12, 33, 2, 2, S[1])
    s.rect(6, 40, 56, 44, S[3])
    s.rect(10, 50, 48, 28, K[1]); s.hline(10, 50, 48, K[0]); s.line(14, 74, 30, 54, K[2])
    s.rect(12, 43, 44, 3, S[5]); s.hline(12, 45, 44, S[1])
    # 냄비
    s.shade(s.mask_rrect(39, -6, 22, 14, 3), RD, base=1, k=1.2)
    s.rect(37, -4, 3, 2, RD[0]); s.rect(60, -4, 3, 2, RD[0])
    return s


def counter_plain():
    s = counter_base(66, 93)
    for k in range(2):
        drawer(s, 4, 31 + k * 14, 58, 12, CR)
    panel(s, 4, 60, 58, 24, CR)
    knob(s, 31, 71)
    return s


def toaster():
    s = Spr(30, 24)
    s.shade(s.mask_rrect(0, 4, 30, 20, 6), P, base=3, k=1.2)
    s.rect(6, 6, 7, 2, S[0]); s.rect(17, 6, 7, 2, S[0])
    s.rect(7, 3, 5, 3, O[3]); s.rect(18, 2, 5, 4, O[3]); s.hline(7, 3, 5, O[4])
    s.rect(26, 12, 2, 5, S[2])
    return s


def cutting_board():
    s = Spr(34, 20)
    s.rrect(0, 2, 30, 16, 3, O[3]); s.hline(1, 2, 28, O[4]); s.hline(1, 17, 28, O[1])
    s.ellipse(31, 10, 3, 3, O[3]); s.ellipse(31, 10, 1, 1, 0)
    s.shade(s.mask_ellipse(9, 9, 5, 5), RD, base=1, k=1.2)
    s.rect(8, 3, 2, 2, G[2])
    for i in range(4):
        s.ellipse(18 + i * 3, 11, 1.5, 3, T[3])
    return s


def kettle():
    s = Spr(22, 22)
    s.shade(s.mask_ellipse(11, 14, 10, 8), Y, base=2, k=1.2)
    s.rect(7, 3, 8, 3, S[1])
    s.line(20, 12, 22, 8, Y[1])
    s.ellipse(11, 5, 6, 2, Y[3])
    return s


def upper_cabinet(w=98):
    s = Spr(w, 46)
    s.rect(0, 0, w, 46, CR[3])
    s.hline(0, 0, w, CR[4]); s.hline(0, 45, w, CR[0]); s.vline(w - 1, 0, 46, CR[1])
    n = w // 48
    dw = (w - 4) // max(1, n)
    for i in range(n):
        panel(s, 4 + i * dw, 5, dw - 4, 34, CR)
        knob(s, 4 + i * dw + (dw - 8 if i % 2 == 0 else 2), 34)
    s.rect(0, 40, w, 6, O[2]); s.hline(0, 40, w, O[3])
    return s


def range_hood():
    s = Spr(70, 44)
    pts = set()
    for y in range(44):
        half = 14 + (y * 21 // 43 if y > 16 else 0)
        for x in range(35 - half, 35 + half):
            pts.add((x, y))
    s.shade(pts, S, base=4, k=1.4, hi=False)
    s.rect(2, 38, 66, 6, S[2]); s.hline(2, 38, 66, S[4])
    s.px(10, 41, Y[3]); s.px(14, 41, Y[3])
    return s


def dining_table():
    s = Spr(134, 92)
    s.box(0, 0, 134, 48, 10, W, grain=True, seed=101)
    s.rect(54, 0, 26, 48, P[3])
    for y in range(0, 48, 4):
        s.hline(54, y, 26, P[4])
    s.vline(54, 0, 48, P[2]); s.vline(79, 0, 48, P[2])
    s.rect(54, 48, 26, 14, P[2]); s.hline(54, 61, 26, P[1])
    for i in range(54, 80, 3):
        s.px(i, 62, P[2])
    s.rect(8, 58, 3, 18, W[0]); s.rect(123, 58, 3, 18, W[0])
    legs(s, [2, 127], 58, 34, W, w=5)
    return s


def chair_front():
    s = Spr(40, 62)
    s.rect(4, 0, 32, 6, W[3]); s.hline(4, 0, 32, W[4]); s.hline(4, 5, 32, W[1])
    for x in (4, 13, 22, 31):
        s.rect(x, 6, 5, 24, W[2]); s.vline(x, 6, 24, W[3]); s.vline(x + 4, 6, 24, W[1])
    s.box(0, 28, 40, 14, 6, W, grain=False)
    s.shade(s.mask_rrect(3, 29, 34, 12, 4), M, base=3, k=1.0)
    legs(s, [1, 35], 48, 14, W, w=4)
    s.rect(8, 48, 3, 8, W[0]); s.rect(29, 48, 3, 8, W[0])
    return s


def chair_back():
    s = Spr(40, 62)
    s.box(0, 6, 40, 14, 6, W, grain=False)
    s.shade(s.mask_rrect(3, 7, 34, 12, 4), M, base=3, k=1.0)
    for x in (4, 31):
        s.rect(x, 0, 5, 46, W[2]); s.vline(x, 0, 46, W[3]); s.vline(x + 4, 0, 46, W[1])
    for y in (18, 28, 38):
        s.rect(4, y, 32, 5, W[3]); s.hline(4, y, 32, W[4]); s.hline(4, y + 4, 32, W[1])
    legs(s, [1, 35], 46, 16, W, w=4)
    return s


def fruit_bowl():
    s = Spr(38, 24)
    for cx, cy, r, rp in [(12, 9, 6, RD), (23, 8, 6, Y), (18, 5, 5, T), (29, 11, 5, G)]:
        s.shade(s.mask_ellipse(cx, cy, r, r), rp, base=1 if rp is RD else 2, k=1.3)
    s.px(12, 3, G[1]); s.px(13, 2, G[2])
    bowl = set((x, y) for x, y in s.mask_ellipse(19, 13, 18, 10) if y >= 12)
    s.shade(bowl, B, base=3, k=1.2, hi=False)
    s.hline(2, 12, 34, B[4])
    return s


def trash_bin():
    s = Spr(32, 42)
    s.rect(2, 8, 28, 34, S[3]); s.vline(2, 8, 34, S[4]); s.vline(3, 8, 34, S[5]); s.vline(29, 8, 34, S[1])
    for x in range(8, 28, 6):
        s.vline(x, 10, 30, S[2])
    lid = s.mask_ellipse(16, 7, 15, 6)
    s.shade(lid, S, base=3, k=1.2)
    s.rect(12, 38, 8, 4, S[0])
    return s


def kitchen_mat():
    s = Spr(86, 34)
    s.rrect(0, 0, 86, 34, 5, T[2])
    for y in range(3, 31, 6):
        s.rect(3, y, 80, 3, CR[3])
    s.rect(3, 15, 80, 4, T[1])
    for x in range(0, 86, 3):
        s.px(x, 0, T[3]); s.px(x, 33, T[1])
    return s


def vase_flowers():
    s = Spr(24, 38)
    for cx, cy, rp in [(7, 6, P), (15, 4, Y), (12, 10, L), (18, 11, P), (5, 13, RD)]:
        s.shade(s.mask_ellipse(cx, cy, 4, 4), rp, base=2, k=1.2)
        s.px(cx, cy, Y[3])
    for x0 in (8, 12, 16):
        s.line(x0, 14, 12, 24, G[1])
    s.shade(s.mask_rrect(5, 22, 14, 16, 5), B, base=2, k=1.4)
    s.rect(7, 21, 10, 3, B[1])
    return s


# ---------------------------------------------------------------- 현관 / 복도
def shoe_cabinet():
    s = Spr(100, 72)
    s.box(0, 0, 100, 14, 52, W, rf=[W[1], W[2], W[3], W[4], W[5], W[5]], grain=True, seed=111)
    for dx in (4, 52):
        s.rect(dx, 18, 44, 44, W[4])
        for y in range(20, 60, 4):
            s.hline(dx + 2, y, 40, W[3])
        s.vline(dx, 18, 44, W[5]); s.vline(dx + 43, 18, 44, W[2])
    knob(s, 44, 38); knob(s, 54, 38)
    s.rect(0, 66, 100, 6, W[1]); s.hline(0, 71, 100, W[0])
    return s


def coat_rack():
    s = Spr(52, 118)
    s.rect(24, 6, 5, 104, W[2]); s.vline(24, 6, 104, W[4]); s.vline(28, 6, 104, W[0])
    s.shade(s.mask_ellipse(26.5, 112, 18, 5), W, base=3, k=1.4)
    for hx, hy in [(14, 12), (38, 12), (18, 18), (34, 18)]:
        s.line(26, hy + 4, hx, hy, W[1])
    # 모자
    s.shade(s.mask_ellipse(26, 6, 14, 4), Y, base=2, k=1.2)
    s.shade(s.mask_rrect(18, -2, 17, 9, 5), Y, base=2, k=1.2)
    s.hline(18, 4, 17, RD[1])
    # 코트 두 벌
    for x0, rp in [(4, RD), (28, B)]:
        coat = set()
        for y in range(16, 74):
            half = 7 + (y - 16) * 5 // 58
            for x in range(x0 + 10 - half, x0 + 10 + half):
                coat.add((x, y))
        s.shade(coat, rp, base=1 if rp is RD else 2, k=1.6)
        s.vline(x0 + 10, 26, 46, rp[0])
        for by in (34, 46, 58):
            s.px(x0 + 12, by, Y[3])
    # 가방
    s.rrect(30, 70, 14, 12, 3, T[1]); s.hline(31, 70, 12, T[2]); s.line(32, 70, 37, 60, T[0]); s.line(42, 70, 37, 60, T[0])
    return s


def umbrella_stand():
    s = Spr(30, 52)
    for x0, rp, h in [(6, RD, 6), (16, Y, 2), (11, B, 0)]:
        s.rect(x0, h + 6, 3, 18, S[1])
        s.line(x0 + 1, h + 6, x0 - 3, h, rp[1]); s.line(x0 + 2, h + 6, x0 - 2, h, rp[1])
    for x0, rp in [(4, RD), (13, B), (20, Y)]:
        cone = set()
        for y in range(14, 30):
            half = 2 + (y - 14) // 4
            for x in range(x0 + 3 - half, x0 + 3 + half):
                cone.add((x, y))
        s.shade(cone, rp, base=2, k=1.2)
    s.rect(1, 26, 28, 26, S[3]); s.vline(1, 26, 26, S[4]); s.vline(28, 26, 26, S[1])
    s.shade(s.mask_ellipse(15, 27, 14, 4), S, base=1, k=1)
    s.hline(1, 32, 28, B[2]); s.hline(1, 46, 28, B[2])
    s.hline(1, 51, 28, S[0])
    return s


def sneakers():
    s = Spr(34, 20)
    for x0 in (0, 17):
        s.rrect(x0, 0, 15, 20, 6, CR[4])
        s.shade(s.mask_rrect(x0 + 1, 0, 13, 17, 5), B, base=2, k=1.2)
        s.rrect(x0 + 3, 2, 9, 8, 3, B[1])
        for y in (11, 13):
            s.hline(x0 + 4, y, 7, CR[4])
        s.hline(x0, 19, 15, CR[1])
    return s


def boots():
    s = Spr(36, 28)
    for x0 in (0, 19):
        s.shade(s.mask_rrect(x0, 0, 15, 28, 5), T, base=1, k=1.4)
        s.rrect(x0 + 3, 1, 9, 7, 3, T[0])
        s.hline(x0, 27, 15, N[0])
    return s


def door_mat():
    s = Spr(70, 42)
    s.rrect(0, 0, 70, 42, 3, T[1])
    s.rect(3, 3, 64, 36, T[2])
    s.sprinkle(set((x, y) for x in range(3, 67) for y in range(3, 39)), T[3], 0.2, 9)
    # 하트 패턴
    for cx in (20, 35, 50):
        for dx, dy in [(-2, -1), (-1, -1), (1, -1), (2, -1), (-3, 0), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (3, 0), (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1), (-1, 2), (0, 2), (1, 2), (0, 3)]:
            s.px(cx + dx, 20 + dy, RD[1])
    s.frame(5, 5, 60, 32, T[0])
    return s


def front_door():
    s = Spr(64, 32, pad=0)
    s.rect(0, 0, 64, 32, C["c1"])
    s.rect(0, 12, 64, 14, W[2])
    s.hline(0, 12, 64, W[4]); s.hline(0, 13, 64, W[3]); s.hline(0, 25, 64, W[0])
    for x in (2, 21, 42):
        s.rect(x, 15, 18, 8, W[1]); s.hline(x, 22, 18, W[3])
    s.rect(54, 16, 4, 6, Y[2]); s.px(54, 16, Y[4])
    s.rect(0, 26, 64, 6, C["c2"]); s.hline(0, 26, 64, C["c3"])
    s.rect(0, 0, 64, 12, C["c2"]); s.hline(0, 11, 64, C["c0"])
    return s


def console_table():
    s = Spr(94, 60)
    s.box(0, 0, 94, 14, 10, W, grain=True, seed=121)
    drawer(s, 8, 15, 36, 7, W); drawer(s, 50, 15, 36, 7, W)
    s.rect(4, 46, 86, 3, W[2]); s.hline(4, 46, 86, W[3])
    legs(s, [2, 88], 24, 36, W, w=4)
    return s


def runner_rug():
    s = Spr(288, 50)
    s.rect(0, 0, 288, 50, RD[0])
    s.rect(3, 3, 282, 44, RD[1])
    s.rect(7, 7, 274, 36, T[3])
    s.rect(10, 10, 268, 30, Y[3])
    for x in range(10, 278):
        for y in range(10, 40):
            a = abs((x - 10) % 30 - 15) + abs(y - 25)
            if a == 12 or a == 6:
                s.px(x, y, RD[1])
            elif a < 3:
                s.px(x, y, B[1])
    for x in range(0, 288, 2):
        s.px(x, 0, CR[3])
        s.px(x, 49, CR[2])
    return s


def cat_bed():
    s = Spr(60, 44)
    ring = s.mask_ellipse(30, 24, 30, 20)
    s.shade(ring, P, base=2, k=1.6)
    inner = s.mask_ellipse(30, 22, 21, 13)
    s.shade(inner, CR, base=3, k=-1.0, hi=False, rim=False)
    for x, y in s.mask_ellipse(30, 22, 22, 14):
        if (x, y) not in inner:
            s.px(x, y, P[1])
    # 쥐 장난감
    s.shade(s.mask_ellipse(36, 24, 4, 3), S, base=3, k=1)
    s.line(32, 25, 28, 27, P[1])
    return s


def pet_bowl():
    s = Spr(28, 16)
    s.shade(s.mask_ellipse(14, 9, 14, 7), RD, base=1, k=1.2)
    s.fill(s.mask_ellipse(14, 7, 10, 3.5), T[1])
    for x, y in [(10, 6), (13, 7), (16, 6), (18, 8), (12, 8)]:
        s.px(x, y, T[3])
    s.hline(8, 12, 12, RD[2])
    return s


# ---------------------------------------------------------------- 벽 장식
def frame_landscape():
    s = Spr(40, 30)
    s.rect(0, 0, 40, 30, W[3]); s.frame(0, 0, 40, 30, W[1]); s.hline(1, 1, 38, W[5])
    s.rect(3, 3, 34, 24, B[4])
    s.ellipse(28, 9, 3, 3, Y[3])
    s.fill(set((x, y) for x in range(3, 37) for y in range(3, 27) if y > 18 - abs(x - 14) * 0.6), G[2])
    s.fill(set((x, y) for x in range(3, 37) for y in range(3, 27) if y > 22 - abs(x - 30) * 0.4), G[3])
    s.hline(3, 26, 34, G[1])
    return s


def frame_portrait():
    s = Spr(28, 34)
    s.rect(0, 0, 28, 34, Y[1]); s.frame(0, 0, 28, 34, Y[0]); s.hline(1, 1, 26, Y[3])
    s.rect(3, 3, 22, 28, P[4])
    s.shade(s.mask_ellipse(14, 14, 6, 7), Y, base=3, k=1)
    s.fill(set((x, y) for x in range(3, 25) for y in range(22, 31)), L[2])
    return s


def frame_small():
    s = Spr(22, 20)
    s.rect(0, 0, 22, 20, CR[4]); s.frame(0, 0, 22, 20, W[1])
    s.rect(3, 3, 16, 14, M[3])
    s.ellipse(8, 10, 3, 4, O[3]); s.ellipse(14, 11, 3, 3, P[3])
    return s


def wall_clock():
    s = Spr(28, 28)
    s.ellipse(14, 14, 14, 14, W[2])
    s.ellipse(14, 14, 12, 12, CR[4])
    for a in range(12):
        import math
        x = 14 + int(round(10 * math.sin(a * math.pi / 6)))
        y = 14 - int(round(10 * math.cos(a * math.pi / 6)))
        s.px(x, y, CR[0])
    s.line(14, 14, 14, 7, 1); s.line(14, 14, 19, 16, 1); s.px(14, 14, RD[1])
    s.px(5, 6, W[4])
    return s


def window_big():
    s = Spr(76, 54)
    s.rect(6, 0, 64, 50, CR[4])
    s.rect(10, 4, 56, 40, B[3])
    s.fill(set((x, y) for x in range(10, 66) for y in range(4, 44) if y > 30 - (x - 10) * 0.1), B[4])
    s.ellipse(22, 14, 6, 3, CR[4]); s.ellipse(50, 10, 8, 3, CR[4])
    s.rect(36, 4, 4, 40, CR[3]); s.rect(10, 22, 56, 3, CR[3])
    s.rect(4, 44, 68, 6, CR[3]); s.hline(4, 44, 68, CR[4]); s.hline(4, 49, 68, CR[1])
    # 커튼
    for x0 in (0, 60):
        cur = set((x, y) for x in range(x0, x0 + 16) for y in range(0, 52) if not (y > 30 and ((x0 == 0 and x > x0 + 12 - (y - 30) // 4) or (x0 == 60 and x < x0 + 4 + (y - 30) // 4))))
        s.fill(cur, P[3])
        for x, y in cur:
            if (x - x0) % 5 == 0:
                s.px(x, y, P[2])
            if (x - x0) % 5 == 2:
                s.px(x, y, P[4])
    s.rect(0, 0, 76, 3, W[2]); s.hline(0, 0, 76, W[4])
    return s


def window_small():
    s = Spr(44, 40)
    s.rect(0, 0, 44, 40, CR[4])
    s.rect(4, 4, 36, 30, B[3])
    s.fill(set((x, y) for x in range(4, 40) for y in range(4, 34) if (x + y) % 17 < 3), B[4])
    s.rect(20, 4, 3, 30, CR[3])
    s.rect(0, 34, 44, 6, CR[3]); s.hline(0, 39, 44, CR[1])
    s.shade(s.mask_ellipse(36, 30, 5, 5), G, base=2, k=1.4)
    s.rect(32, 33, 9, 5, T[2])
    return s


def shelf_spices():
    s = Spr(60, 22)
    s.rect(0, 14, 60, 5, O[2]); s.hline(0, 14, 60, O[4]); s.hline(0, 18, 60, O[0])
    for i, rp in enumerate([RD, Y, G, T, B, P]):
        x = 3 + i * 9
        s.rect(x, 4, 6, 10, CR[4]); s.rect(x, 7, 6, 5, rp[-2] if len(rp) > 3 else rp[1]); s.rect(x, 2, 6, 2, rp[0])
    return s


# 이름: (함수, 충돌[[x,y,w,h]...] 또는 None=전체 아랫부분 자동, 레이어)
#   레이어: rug(바닥 깔개, 충돌 없음) / furniture / decor(가구 위 소품, 충돌 없음) / wall(벽 장식)
PROPS = {
    "bed": (bed, [[0, 46, 128, 138]], "furniture"),
    "nightstand": (nightstand, [[0, 12, 44, 46]], "furniture"),
    "table_lamp": (table_lamp, None, "decor"),
    "alarm_clock": (alarm_clock, None, "decor"),
    "wardrobe": (wardrobe, [[0, 110, 104, 40]], "furniture"),
    "dresser": (dresser, [[0, 30, 90, 36]], "furniture"),
    "perfume": (perfume, None, "decor"),
    "rug_bedroom": (rug_bedroom, None, "rug"),
    "laundry_basket": (laundry_basket, [[0, 14, 38, 26]], "furniture"),
    "slippers": (slippers, None, "rug"),
    "plant_small": (plant_small, [[4, 30, 22, 18]], "furniture"),
    "plant_big": (plant_big, [[8, 56, 40, 28]], "furniture"),
    "plush_bunny": (plush_bunny, None, "decor"),
    "bathtub": (bathtub, [[0, 0, 94, 170]], "furniture"),
    "rubber_duck": (rubber_duck, None, "decor"),
    "toilet": (toilet, [[4, 24, 38, 44]], "furniture"),
    "vanity": (vanity, [[0, 20, 74, 58]], "furniture"),
    "washer": (washer, [[0, 30, 62, 50]], "furniture"),
    "bath_mat": (bath_mat, None, "rug"),
    "towel_rack": (towel_rack, None, "wall"),
    "mirror_round": (mirror_round, None, "wall"),
    "toilet_paper": (toilet_paper, None, "decor"),
    "bookshelf": (bookshelf, [[0, 112, 98, 38]], "furniture"),
    "desk": (desk, [[0, 0, 150, 30], [104, 36, 42, 50], [2, 60, 8, 26]], "furniture"),
    "monitor": (monitor, None, "decor"),
    "keyboard": (keyboard, None, "decor"),
    "desk_lamp": (desk_lamp, None, "decor"),
    "book_stack": (book_stack, None, "decor"),
    "mug": (mug, None, "decor"),
    "papers": (papers, None, "decor"),
    "office_chair": (office_chair, [[8, 30, 40, 30]], "furniture"),
    "armchair_butter": (lambda: armchair(Y), [[0, 30, 78, 46]], "furniture"),
    "armchair_pink": (lambda: armchair(P), [[0, 30, 78, 46]], "furniture"),
    "floor_lamp": (floor_lamp, [[6, 82, 20, 12]], "furniture"),
    "globe": (globe, [[6, 34, 22, 14]], "furniture"),
    "boxes": (boxes, [[0, 28, 52, 28]], "furniture"),
    "rug_study": (rug_study, None, "rug"),
    "rug_living": (rug_living, None, "rug"),
    "tv_cabinet": (tv_cabinet, [[0, 16, 168, 50]], "furniture"),
    "tv": (tv, None, "decor"),
    "sofa_back": (sofa_back, [[0, 30, 208, 66]], "furniture"),
    "coffee_table": (coffee_table, [[2, 44, 6, 20], [110, 44, 6, 20]], "furniture"),
    "tea_set": (tea_set, None, "decor"),
    "magazines": (magazines, None, "decor"),
    "remote": (remote, None, "decor"),
    "side_table": (side_table, [[10, 38, 24, 14]], "furniture"),
    "pouf_pink": (lambda: pouf(P), [[0, 10, 42, 26]], "furniture"),
    "pouf_lav": (lambda: pouf(L), [[0, 10, 42, 26]], "furniture"),
    "fridge": (fridge, [[0, 100, 72, 42]], "furniture"),
    "counter_sink": (counter_sink, [[0, 28, 98, 66]], "furniture"),
    "stove": (stove, [[0, 28, 68, 66]], "furniture"),
    "counter_plain": (counter_plain, [[0, 28, 66, 66]], "furniture"),
    "toaster": (toaster, None, "decor"),
    "cutting_board": (cutting_board, None, "decor"),
    "kettle": (kettle, None, "decor"),
    "upper_cabinet": (upper_cabinet, None, "wall"),
    "range_hood": (range_hood, None, "wall"),
    "dining_table": (dining_table, [[2, 58, 6, 34], [126, 58, 6, 34]], "furniture"),
    "chair_front": (chair_front, [[0, 34, 40, 28]], "furniture"),
    "chair_back": (chair_back, [[0, 30, 40, 32]], "furniture"),
    "fruit_bowl": (fruit_bowl, None, "decor"),
    "trash_bin": (trash_bin, [[2, 16, 28, 26]], "furniture"),
    "kitchen_mat": (kitchen_mat, None, "rug"),
    "vase_flowers": (vase_flowers, None, "decor"),
    "shoe_cabinet": (shoe_cabinet, [[0, 20, 100, 52]], "furniture"),
    "coat_rack": (coat_rack, [[10, 104, 34, 14]], "furniture"),
    "umbrella_stand": (umbrella_stand, [[0, 30, 30, 22]], "furniture"),
    "sneakers": (sneakers, None, "rug"),
    "boots": (boots, None, "rug"),
    "door_mat": (door_mat, None, "rug"),
    "console_table": (console_table, [[2, 40, 6, 20], [86, 40, 6, 20]], "furniture"),
    "runner_rug": (runner_rug, None, "rug"),
    "cat_bed": (cat_bed, [[0, 10, 60, 34]], "furniture"),
    "pet_bowl": (pet_bowl, None, "rug"),
    "frame_landscape": (frame_landscape, None, "wall"),
    "frame_portrait": (frame_portrait, None, "wall"),
    "frame_small": (frame_small, None, "wall"),
    "wall_clock": (wall_clock, None, "wall"),
    "window_big": (window_big, None, "wall"),
    "window_small": (window_small, None, "wall"),
    "shelf_spices": (shelf_spices, None, "wall"),
}


# 햄스터가 밑으로 지나갈 수 있는 가구: 충돌은 다리(바닥에 닿는 부분)만. 그림은 그대로.
# 밑에 들어가면 발밑 y 정렬로 가구가 햄스터를 자연스럽게 가린다.
WALK_UNDER = {
    "bed": [[0, 28, 128, 18], [0, 176, 6, 8], [122, 176, 6, 8]],
    "sofa_back": [[10, 0, 6, 6], [192, 0, 6, 6], [10, 88, 6, 8], [192, 88, 6, 8]],
    "coffee_table": [[2, 58, 4, 6], [112, 58, 4, 6], [10, 48, 3, 6], [105, 48, 3, 6]],
    "dining_table": [[2, 86, 5, 6], [127, 86, 5, 6], [8, 70, 3, 6], [123, 70, 3, 6]],
    "desk": [[104, 60, 42, 26], [2, 80, 6, 6], [8, 52, 4, 6]],
    "chair_front": [[1, 56, 4, 6], [35, 56, 4, 6], [8, 50, 3, 6], [29, 50, 3, 6]],
    "chair_back": [[1, 56, 4, 6], [35, 56, 4, 6], [4, 26, 5, 4], [31, 26, 5, 4]],
    "console_table": [[2, 54, 4, 6], [88, 54, 4, 6]],
    "armchair_butter": [[6, 68, 4, 8], [68, 68, 4, 8], [20, 66, 3, 6], [54, 66, 3, 6]],
    "armchair_pink": [[6, 68, 4, 8], [68, 68, 4, 8], [20, 66, 3, 6], [54, 66, 3, 6]],
    "office_chair": [[20, 58, 16, 10]],
    "side_table": [[10, 40, 24, 10]],
}


# ---------------------------------------------------------------- 훔칠 물건 (작전용)
def loot_sock():
    s = Spr(28, 20)
    pts = s.mask_rrect(0, 2, 18, 10, 4) | s.mask_rrect(10, 4, 18, 14, 6)
    s.shade(pts, P, base=3, k=1.4)
    for x, y in pts:
        if (x // 3) % 2 == 0 and y < 10:
            step(s, x, y, P, -1)
    s.rect(0, 2, 5, 10, CR[3]); s.vline(0, 3, 8, CR[4]); s.vline(4, 2, 10, CR[1])
    s.ellipse(21, 13, 3, 2.5, P[4])
    return s


def loot_ring():
    s = Spr(14, 13)
    s.ellipse(7, 8, 6.5, 4.5, Y[1])
    s.ellipse(7, 8.5, 4.5, 2.5, 0)
    s.ellipse(7, 7.5, 6, 4, Y[2]); s.ellipse(7, 8.4, 4.3, 2.4, 0)
    s.px(2, 7, Y[4]); s.px(3, 6, Y[3])
    s.ellipse(7, 3, 3, 2.5, B[3]); s.px(6, 2, CR[4]); s.px(8, 4, B[1])
    return s


def loot_phone():
    s = Spr(22, 32)
    s.rrect(0, 0, 22, 32, 4, S[0])
    s.rrect(2, 3, 18, 25, 2, K[1])
    scr = set((x, y) for x in range(2, 20) for y in range(3, 28))
    s.shade(scr, K, base=2, k=1.0, rim=False, hi=False)
    s.line(4, 22, 14, 6, K[3]); s.line(5, 25, 17, 9, K[2])
    s.rect(4, 5, 5, 4, M[2]); s.rect(11, 5, 5, 4, Y[2]); s.rect(4, 11, 5, 4, P[2]); s.rect(11, 11, 5, 4, B[3])
    s.rect(9, 29, 4, 1, S[2]); s.hline(2, 0, 18, S[1])
    return s


def loot_laptop():
    s = Spr(58, 38)
    s.box(0, 0, 58, 30, 6, S, grain=False)
    s.rrect(3, 2, 52, 26, 3, S[4])
    s.ellipse(29, 15, 5, 5, S[2]); s.ellipse(29, 15, 3, 3, S[5]); s.px(30, 11, S[2])
    s.hline(4, 2, 50, S[5])
    s.rect(14, 32, 30, 2, S[1])
    s.rect(46, 31, 4, 2, M[2])
    return s


LOOT = {
    "loot_sock": loot_sock,
    "loot_ring": loot_ring,
    "loot_phone": loot_phone,
    "loot_laptop": loot_laptop,
}


# ---------------------------------------------------------------- 뒤질 곳: 열린 모습 (닫힌 그림과 같은 크기)
def _dark_box(s, x, y, w, h, back=None):
    """열린 수납칸 안쪽: 위쪽이 더 어둡고 아래 바닥판이 살짝 밝다."""
    s.rect(x, y, w, h, back or W[0])
    s.hline(x, y, w, N[0] if back is None else back)
    s.hline(x, y + h - 2, w, W[1])
    s.hline(x, y + h - 1, w, W[2])


def _shoe_pair(s, x, y, rp):
    for dx in (0, 6):
        s.rrect(x + dx, y, 5, 7, 2, rp[-2] if len(rp) > 3 else rp[1])
        s.hline(x + dx, y + 6, 5, CR[3])
        s.px(x + dx + 1, y + 1, rp[-1])


def shoe_cabinet_open():
    s = shoe_cabinet()
    _dark_box(s, 4, 18, 92, 44)
    s.rect(4, 38, 92, 3, W[2]); s.hline(4, 38, 92, W[3])
    for i, rp in enumerate([RD, B, CR, T, P, S]):
        _shoe_pair(s, 7 + (i % 3) * 30, 28 if i < 3 else 49, rp)
    s.rect(0, 18, 4, 44, W[4]); s.vline(0, 18, 44, W[5])
    s.rect(96, 18, 4, 44, W[2]); s.vline(99, 18, 44, W[1])
    return s


def tv_cabinet_open():
    s = tv_cabinet()
    for dx in (4, 116):
        _dark_box(s, dx, 20, 48, 34)
        s.rect(dx, 36, 48, 2, W[2])
        rnd = random.Random(dx)
        for k in range(9):
            rp = rnd.choice(BOOK_RAMPS)
            s.rect(dx + 3 + k * 5, 24, 4, 12, rp[-2]); s.hline(dx + 3 + k * 5, 24, 4, rp[-1])
        s.rrect(dx + 6, 44, 20, 8, 2, S[1]); s.rrect(dx + 28, 46, 14, 6, 2, RD[1])
    s.rect(0, 20, 4, 34, W[4]); s.rect(164, 20, 4, 34, W[2])
    return s


def sofa_back_open():
    s = sofa_back()
    # 가운데 방석을 들어 올림: 아래 빈틈 + 세워진 방석
    s.rrect(80, 10, 50, 32, 4, N[0])
    s.rect(82, 30, 46, 10, N[1])
    rnd = random.Random(5)
    for _ in range(14):
        s.px(82 + rnd.randrange(46), 14 + rnd.randrange(24), rnd.choice([Y[2], O[3], CR[2]]))
    cush = s.mask_rrect(84, 0, 42, 13, 5)
    s.shade(cush, M, base=3, k=1.2)
    s.hline(86, 12, 38, M[1])
    return s


def dresser_open():
    s = dresser()
    _dark_box(s, 4, 15, 40, 10, N[1])
    s.rect(7, 18, 8, 4, Y[2]); s.px(8, 18, Y[4]); s.rect(18, 19, 6, 3, L[2]); s.rect(28, 17, 9, 5, B[3])
    s.vline(3, 15, 10, P[3]); s.vline(44, 15, 10, P[1])
    drawer(s, 4, 25, 40, 12, P)
    return s


def nightstand_open():
    s = nightstand()
    _dark_box(s, 4, 14, 36, 10, N[1])
    s.vline(3, 14, 10, W[4]); s.vline(40, 14, 10, W[2])
    s.rect(8, 17, 10, 4, CR[3]); s.rect(22, 16, 6, 5, RD[1])
    drawer(s, 4, 24, 36, 13, W)
    return s


def wardrobe_open():
    s = wardrobe()
    _dark_box(s, 4, 16, 96, 124)
    s.rect(4, 16, 96, 124, W[1])
    s.grain(6, 18, 92, 118, W[0], 3)
    s.rect(6, 26, 92, 2, S[3]); s.hline(6, 26, 92, S[5])
    rnd = random.Random(8)
    x = 8
    for rp in [P, B, Y, M, L, RD, CR, G, T]:
        w = rnd.randint(8, 11)
        h = rnd.randint(46, 70)
        s.line(x + w // 2, 27, x + w // 2, 30, S[1])
        s.rect(x, 30, w, h, rp[-3] if len(rp) > 3 else rp[1])
        s.vline(x, 30, h, rp[-2]); s.vline(x + w - 1, 30, h, rp[0])
        s.hline(x, 30, w, rp[-1])
        x += w + 1
        if x > 92:
            break
    s.rect(4, 108, 96, 4, W[3]); s.hline(4, 108, 96, W[4])
    s.box(10, 114, 30, 6, 18, O, grain=False); s.box(46, 118, 26, 5, 15, P, grain=False)
    s.rect(0, 16, 4, 124, W[4]); s.vline(0, 16, 124, W[5])
    s.rect(100, 16, 4, 124, W[2]); s.vline(103, 16, 124, W[1])
    return s


def laundry_basket_open():
    s = laundry_basket()
    s.rect(0, 0, 38, 10, 0)
    s.ellipse(19, 12, 16, 3.5, O[0])
    s.rrect(0, 10, 38, 5, 2, O[1]); s.ellipse(19, 12, 15, 2.5, O[0])
    s.hline(1, 10, 36, O[4])
    for x, y in [(3, 9), (4, 13), (5, 17), (6, 21)]:
        s.rect(x, y, 5, 4, P[3])
    s.rect(28, 6, 8, 7, B[2]); s.hline(28, 6, 8, B[3])
    return s


def vanity_open():
    s = vanity()
    _dark_box(s, 4, 24, 66, 46, M[0])
    s.rect(4, 46, 66, 2, M[1])
    for i, rp in enumerate([B, P, Y, M, L]):
        x = 8 + i * 12
        s.rrect(x, 32 if i % 2 else 34, 7, 12 if i % 2 else 10, 2, rp[-2] if len(rp) > 3 else rp[1])
        s.rect(x + 2, 30 if i % 2 else 32, 3, 2, CR[4])
    s.rrect(10, 54, 22, 12, 3, CR[3]); s.rrect(40, 56, 18, 10, 3, P[3])
    s.rect(0, 24, 4, 46, M[3]); s.rect(70, 24, 4, 46, M[1])
    return s


def desk_open():
    s = desk()
    _dark_box(s, 107, 36, 36, 10, N[1])
    s.rect(110, 39, 14, 5, CR[4]); s.rect(127, 38, 10, 6, Y[2])
    s.vline(106, 36, 10, W[4]); s.vline(143, 36, 10, W[2])
    drawer(s, 107, 46, 36, 13, W)
    return s


def boxes_open():
    s = boxes()
    s.rect(9, 1, 34, 8, O[0])
    s.hline(9, 8, 34, O[1])
    s.rect(2, 0, 7, 7, O[3]); s.hline(2, 0, 7, O[4]); s.vline(2, 0, 7, O[2])
    s.rect(43, 0, 7, 7, O[3]); s.hline(43, 0, 7, O[4]); s.vline(49, 0, 7, O[1])
    s.rect(14, 3, 10, 4, CR[3]); s.rect(28, 2, 8, 5, P[2])
    return s


def counter_plain_open():
    s = counter_plain()
    _dark_box(s, 4, 60, 58, 24, CR[0])
    s.ellipse(18, 74, 9, 6, S[2]); s.ellipse(18, 72, 8, 3, S[4])
    s.rrect(34, 66, 20, 14, 3, RD[1]); s.hline(35, 66, 18, RD[2])
    s.rect(0, 60, 4, 24, CR[4])
    return s


OPEN = {
    "shoe_cabinet": shoe_cabinet_open,
    "tv_cabinet": tv_cabinet_open,
    "sofa_back": sofa_back_open,
    "dresser": dresser_open,
    "nightstand": nightstand_open,
    "wardrobe": wardrobe_open,
    "laundry_basket": laundry_basket_open,
    "vanity": vanity_open,
    "desk": desk_open,
    "boxes": boxes_open,
    "counter_plain": counter_plain_open,
}
