"""32×32 바닥·벽 타일.

- 바닥: 가로·세로로 이어 붙여도 이음새가 안 보이게 그린다 (MCP check_seams 로 확인).
- 벽 윗면(cap): 이웃이 벽인지에 따라 16가지 모양 (N=1, E=2, S=4, W=8 비트가 '벽 아님'이면 테두리).
- 벽 앞면(face): 방마다 벽지 테마, 높이 3타일(top/mid/bot). 문 옆은 문틀(end_l/end_r)이 붙는다.
"""
import random

from gfx import Spr, C, ramp

T = 32
O = ramp("o"); W = ramp("w"); N = ramp("n"); CR = ramp("c"); P = ramp("p"); M = ramp("m")
B = ramp("b"); Y = ramp("y"); TR = ramp("t"); S = ramp("s"); G = ramp("g")


def tile():
    return Spr(T, T, pad=0)


def wpx(s, x, y, c):
    s.px(x % T, y % T, c)


# ---------------------------------------------------------------- 바닥
def planks(rows_base, line, light, dark, grain, seed, joints=(20, 4, 28, 12)):
    s = tile()
    rnd = random.Random(seed)
    for r in range(4):
        y0 = r * 8
        s.rect(0, y0, T, 8, rows_base[r % len(rows_base)])
        s.hline(0, y0, T, light)
        s.hline(0, y0 + 7, T, line)
        j = joints[r]
        s.vline(j, y0 + 1, 6, dark)
        wpx(s, j + 1, y0 + 1, light)
        for _ in range(3):
            gx, gy = rnd.randrange(T), y0 + rnd.randint(2, 5)
            for i in range(rnd.randint(3, 8)):
                if (gx + i) % T != j:
                    wpx(s, gx + i, gy, grain)
    return s


def floor_oak():
    return planks([O[3], O[3], O[3], O[3]], O[1], O[4], O[1], O[2], 1)


def floor_oak_light():
    return planks([O[4], O[4], O[4], O[4]], O[2], C["y4"], O[2], O[3], 2, joints=(8, 24, 16, 0))


def floor_walnut():
    return planks([W[3], W[3], W[3], W[3]], W[1], W[4], W[1], W[2], 3, joints=(26, 10, 2, 18))


def floor_checker():
    s = tile()
    for qy in range(2):
        for qx in range(2):
            c = CR[4] if (qx + qy) % 2 == 0 else M[3]
            x0, y0 = qx * 16, qy * 16
            s.rect(x0, y0, 16, 16, c)
            s.hline(x0, y0, 15, CR[4] if c == M[3] else C["s5"])
            s.hline(x0, y0 + 15, 16, CR[1])
            s.vline(x0 + 15, y0, 16, CR[1])
            if c == M[3]:
                s.px(x0 + 3, y0 + 3, M[4]); s.px(x0 + 4, y0 + 3, M[4])
    return s


def floor_bath():
    s = tile()
    for qy in range(2):
        for qx in range(2):
            x0, y0 = qx * 16, qy * 16
            s.rect(x0, y0, 16, 16, B[4])
            s.hline(x0, y0 + 15, 16, B[3])
            s.vline(x0 + 15, y0, 16, B[3])
            s.hline(x0 + 1, y0 + 1, 3, C["s5"]); s.px(x0 + 1, y0 + 2, C["s5"])
    s.px(15, 15, B[2]); s.px(31, 31, B[2]); s.px(15, 31, B[2]); s.px(31, 15, B[2])
    return s


def floor_terracotta():
    s = tile()
    rnd = random.Random(8)
    for r in range(2):
        off = 0 if r == 0 else 8
        y0 = r * 16
        s.rect(0, y0, T, 16, TR[2])
        s.hline(0, y0 + 15, T, TR[1])
        s.hline(0, y0, T, TR[3])
        for k in range(2):
            x = (off + k * 16) % T
            s.vline(x, y0, 16, TR[1])
            wpx(s, x + 1, y0 + 1, TR[3])
    for _ in range(14):
        wpx(s, rnd.randrange(T), rnd.randrange(T), TR[1] if rnd.random() < 0.5 else TR[3])
    return s


FLOORS = {
    "oak": floor_oak, "oak_light": floor_oak_light, "walnut": floor_walnut,
    "checker": floor_checker, "bath": floor_bath, "terracotta": floor_terracotta,
}


# ---------------------------------------------------------------- 벽 윗면
def wall_cap(mask):
    """mask 비트: 1=북,2=동,4=남,8=서 쪽 이웃이 벽이 아님(테두리를 그림)."""
    s = tile()
    s.rect(0, 0, T, T, N[2])
    rnd = random.Random(mask + 40)
    for _ in range(10):
        s.hline(rnd.randrange(2, 26), rnd.randrange(3, 29), rnd.randint(2, 5), N[1])
    if mask & 1:
        s.hline(0, 0, T, C["out"]); s.hline(0, 1, T, N[3])
    if mask & 8:
        s.vline(0, 0, T, C["out"]); s.vline(1, 0, T, N[3])
    if mask & 4:
        s.hline(0, 31, T, C["out"]); s.hline(0, 30, T, N[1])
    if mask & 2:
        s.vline(31, 0, T, C["out"]); s.vline(30, 0, T, N[1])
    # 모서리 정리
    if mask & 1 and mask & 8:
        s.px(1, 1, N[3])
    return s


# ---------------------------------------------------------------- 벽 앞면 (32×96 띠 → 3타일)
def crown(s, rp=CR):
    s.rect(0, 0, T, 6, rp[3])
    s.hline(0, 0, T, C["out"])
    s.hline(0, 1, T, rp[4]); s.hline(0, 4, T, rp[2]); s.hline(0, 5, T, rp[1])


def baseboard(s, y=90, rp=W):
    s.rect(0, y, T, 96 - y, rp[3])
    s.hline(0, y, T, rp[5]); s.hline(0, y + 1, T, rp[4]); s.hline(0, 95, T, rp[0]); s.hline(0, 94, T, rp[1])


def chair_rail(s, y, rp=CR):
    s.hline(0, y, T, rp[4]); s.hline(0, y + 1, T, rp[3]); s.hline(0, y + 2, T, rp[1])


def beadboard(s, y0, y1, rp=CR):
    s.rect(0, y0, T, y1 - y0, rp[3])
    for x in (0, 8, 16, 24):
        s.vline(x, y0, y1 - y0, rp[2])
        s.vline(x + 1, y0, y1 - y0, rp[4])


def face_strip(theme):
    s = Spr(T, 96, pad=0)
    if theme == "bed":
        for x in range(T):
            c = P[4] if (x // 8) % 2 == 0 else P[3]
            s.vline(x, 0, 96, c)
        for x in (7, 15, 23, 31):
            s.vline(x, 0, 96, P[2])
        for y in range(10, 58, 12):
            s.px(3, y, CR[4]); s.px(19, y + 6, CR[4])
        crown(s)
        chair_rail(s, 58)
        beadboard(s, 61, 90)
        baseboard(s)
    elif theme == "bath":
        s.rect(0, 0, T, 96, B[4])
        for y in range(6, 90, 8):
            s.hline(0, y + 7, T, S[3])
        for y in range(6, 90, 8):
            for x in range(0, T, 8):
                s.vline(x + 7, y, 8, S[3])
                s.px(x + 1, y + 1, C["s5"])
        s.rect(0, 54, T, 6, B[2]); s.hline(0, 54, T, B[3]); s.hline(0, 59, T, B[1])
        for x in range(0, T, 8):
            s.rect(x, 62, 7, 7, B[3])
        crown(s)
        s.rect(0, 90, T, 6, S[2]); s.hline(0, 90, T, S[4]); s.hline(0, 95, T, S[0])
    elif theme == "study":
        s.rect(0, 0, T, 96, M[1])
        for y in range(0, 56):
            for x in range(T):
                a = abs((x % 16) - 8) + abs((y % 16) - 8)
                if a == 7:
                    s.px(x, y, M[2])
                if a == 0:
                    s.px(x, y, Y[2])
        crown(s, W[1:])
        s.rect(0, 56, T, 34, W[2])
        s.hline(0, 56, T, W[4]); s.hline(0, 57, T, W[3]); s.hline(0, 58, T, W[1])
        for x0 in (2, 18):
            s.frame(x0, 62, 12, 24, W[1])
            s.hline(x0 + 1, 85, 11, W[4]); s.vline(x0 + 11, 63, 23, W[3])
        baseboard(s, 88)
    elif theme == "living":
        s.rect(0, 0, T, 96, Y[4])
        for y in range(6, 58, 8):
            for x in range(0, T, 8):
                s.px(x + (4 if (y // 8) % 2 else 0), y, Y[2])
                s.px(x + (4 if (y // 8) % 2 else 0) + 1, y, Y[3])
        crown(s)
        chair_rail(s, 58)
        beadboard(s, 61, 90, CR)
        baseboard(s)
    elif theme == "kitchen":
        s.rect(0, 0, T, 96, CR[4])
        for r, y in enumerate(range(6, 90, 8)):
            s.hline(0, y + 7, T, CR[2])
            off = 0 if r % 2 == 0 else 8
            for x in range(off, T + 16, 16):
                s.vline(x % T, y, 8, CR[2])
        s.rect(0, 46, T, 6, M[2]); s.hline(0, 46, T, M[3]); s.hline(0, 51, T, M[1])
        crown(s)
        s.rect(0, 90, T, 6, M[1]); s.hline(0, 90, T, M[2]); s.hline(0, 95, T, M[0])
    else:  # hall / entry
        for x in range(T):
            s.vline(x, 0, 96, CR[2] if (x // 4) % 4 else CR[3])
        for y in range(12, 56, 16):
            for x in (6, 22):
                s.px(x, y, TR[3]); s.px(x - 1, y + 1, TR[3]); s.px(x + 1, y + 1, TR[3]); s.px(x, y + 2, TR[3])
        crown(s)
        s.rect(0, 56, T, 34, W[3])
        s.hline(0, 56, T, W[5]); s.hline(0, 57, T, W[4]); s.hline(0, 59, T, W[1])
        for x0 in (2, 18):
            s.frame(x0, 64, 12, 22, W[2])
            s.hline(x0 + 1, 85, 11, W[4])
        baseboard(s, 88)
    # 위쪽: 벽 윗면 아래 그림자
    return s


def door_trim(s, side):
    x0 = 0 if side == "l" else T - 5
    s.rect(x0, 0, 5, 96, W[3])
    s.vline(x0, 0, 96, W[4] if side == "l" else W[1])
    s.vline(x0 + 4, 0, 96, W[1] if side == "l" else W[4])
    s.vline(x0 + 2, 0, 96, W[2])
    s.hline(x0, 95, 5, W[0])
    s.vline(0 if side == "l" else T - 1, 0, 96, C["out"])


THEMES = ["bed", "bath", "study", "living", "kitchen", "hall"]


def face_tiles(theme, end):
    s = face_strip(theme)
    if end in ("l", "lr"):
        door_trim(s, "l")
    if end in ("r", "lr"):
        door_trim(s, "r")
    out = []
    for k in range(3):
        t = tile()
        for y in range(T):
            t.p[y] = s.p[k * T + y][:]
        out.append(t)
    return out
