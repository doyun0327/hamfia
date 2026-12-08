"""바닥·벽 타일 (16px 밀도, 내보낼 때 2배 → 32×32). tiles.py 와 같은 종류·순서·이름을 쓴다.

- 바닥: 이어 붙여도 이음새가 안 보이게. 판자 한 장 = 4도트(화면 8px).
- 벽 윗면(cap): 이웃이 벽인지에 따라 16가지 (N=1, E=2, S=4, W=8 비트가 '벽 아님'이면 짙은 갈색 테두리).
- 벽 앞면(face): 방마다 벽지 테마, 높이 3타일(16×48 띠). 문 옆은 문틀(end_l/end_r).
"""
import random

from pixel16 import Grid

T = 16


def tile():
    return Grid(T, T)


def wpx(s, x, y, c):
    s.px(x % T, y % T, c)


# ---------------------------------------------------------------- 바닥
def planks(base, line, light, grain, seed, joints=(10, None, 3, None)):
    """판자 4줄: 바닥색 3도트 + 이음 줄 1도트. 결은 짧은 대시. 판자 끝 이음은 두 줄에 하나만 있어 길어 보인다."""
    s = tile()
    rnd = random.Random(seed)
    for r in range(4):
        y0 = r * 4
        s.rect(0, y0, T, 4, base)
        s.hline(0, y0 + 3, T, line)
        j = joints[r]
        if j is None:
            j = -9
        else:
            s.vline(j, y0, 3, line)
            wpx(s, j + 1, y0, light)
        gx, gy = rnd.randrange(T), y0 + rnd.randint(0, 2)
        for i in range(rnd.randint(3, 5)):
            if (gx + i) % T not in (j, j + 1):
                wpx(s, gx + i, gy, grain)
    return s


def floor_oak():
    return planks("W4", "W3", "W5", "W3", 1)


def floor_oak_light():
    return planks("W5", "W4", "C3", "W4", 2, joints=(None, 12, None, 5))


def floor_walnut():
    return planks("W3", "W2", "W4", "W2", 3, joints=(13, None, 6, None))


def floor_checker():
    s = tile()
    for qy in range(2):
        for qx in range(2):
            mint = (qx + qy) % 2 == 1
            x0, y0 = qx * 8, qy * 8
            s.rect(x0, y0, 8, 8, "M3" if mint else "C4")
            s.hline(x0, y0 + 7, 8, "M2" if mint else "C2")
            s.vline(x0 + 7, y0, 8, "M2" if mint else "C2")
            s.px(x0 + 1, y0 + 1, "M4" if mint else "S5")
            if mint:
                s.px(x0 + 2, y0 + 1, "M4")
    return s


def floor_bath():
    s = tile()
    for qy in range(2):
        for qx in range(2):
            x0, y0 = qx * 8, qy * 8
            s.rect(x0, y0, 8, 8, "B4")
            s.hline(x0, y0 + 7, 8, "B3")
            s.vline(x0 + 7, y0, 8, "B3")
            s.hline(x0 + 1, y0 + 1, 2, "S5")
    for x, y in ((7, 7), (15, 15), (7, 15), (15, 7)):
        s.px(x, y, "B2")
    return s


def floor_terracotta():
    s = tile()
    rnd = random.Random(8)
    for r in range(2):
        off = 0 if r == 0 else 4
        y0 = r * 8
        s.rect(0, y0, T, 8, "T2")
        s.hline(0, y0 + 7, T, "T1")
        s.hline(0, y0, T, "T3")
        for k in range(2):
            x = (off + k * 8) % T
            s.vline(x, y0, 8, "T1")
            wpx(s, x + 1, y0 + 1, "T3")
    for _ in range(6):
        x, y = rnd.randrange(T), rnd.randrange(T)
        if s.get(x, y) == s.get(x + 1, y):
            s.px(x, y, "T1" if rnd.random() < 0.5 else "T3")
    return s


FLOORS = {
    "oak": floor_oak, "oak_light": floor_oak_light, "walnut": floor_walnut,
    "checker": floor_checker, "bath": floor_bath, "terracotta": floor_terracotta,
}


# ---------------------------------------------------------------- 벽 윗면
def wall_cap(mask):
    """mask 비트: 1=북,2=동,4=남,8=서 쪽 이웃이 벽이 아님(테두리를 그림)."""
    s = tile()
    s.rect(0, 0, T, T, "W1")
    rnd = random.Random(mask + 40)
    for _ in range(4):
        s.hline(rnd.randrange(2, 12), rnd.randrange(2, 14), rnd.randint(2, 3), "W0")
    if mask & 1:
        s.hline(0, 0, T, "O"); s.hline(0, 1, T, "W2")
    if mask & 8:
        s.vline(0, 0, T, "O"); s.vline(1, 0, T, "W2")
    if mask & 4:
        s.hline(0, 15, T, "O")
    if mask & 2:
        s.vline(15, 0, T, "O")
    if mask & 1 and mask & 8:
        s.px(1, 1, "W2")
    return s


# ---------------------------------------------------------------- 벽 앞면 (16×48 띠 → 3타일)
H = 48


def crown(s, light="C4", dark="C1"):
    s.hline(0, 0, T, "O")
    s.hline(0, 1, T, light)
    s.hline(0, 2, T, dark)


def baseboard(s, y=45):
    s.rect(0, y, T, H - y, "W3")
    s.hline(0, y, T, "W4")
    s.hline(0, H - 1, T, "W1")


def chair_rail(s, y):
    s.hline(0, y, T, "C4")
    s.hline(0, y + 1, T, "C1")


def beadboard(s, y0, y1):
    s.rect(0, y0, T, y1 - y0, "C3")
    for x in (0, 4, 8, 12):
        s.vline(x, y0, y1 - y0, "C2")
        s.vline(x + 1, y0, y1 - y0, "C4")


def wainscot(s, y0, y1, base, top, edge, frame):
    s.rect(0, y0, T, y1 - y0, base)
    s.hline(0, y0, T, top)
    s.hline(0, y0 + 1, T, edge)
    for x0 in (1, 9):
        s.rect(x0, y0 + 4, 6, y1 - y0 - 6, base)
        s.hline(x0, y0 + 4, 6, frame); s.vline(x0, y0 + 4, y1 - y0 - 6, frame)
        s.hline(x0, y1 - 3, 6, top); s.vline(x0 + 5, y0 + 4, y1 - y0 - 6, top)


def face_strip(theme):
    s = Grid(T, H)
    if theme == "bed":
        for x in range(T):
            s.vline(x, 0, H, "P4" if (x // 4) % 2 == 0 else "P3")
        for x in (3, 7, 11, 15):
            s.vline(x, 0, H, "P2")
        for y in range(5, 28, 6):
            s.px(1, y, "C4"); s.px(9, y + 3, "C4")
        crown(s)
        chair_rail(s, 28)
        beadboard(s, 30, 45)
        baseboard(s)
    elif theme == "bath":
        s.rect(0, 0, T, H, "B4")
        for y in range(3, 45, 4):
            s.hline(0, y + 3, T, "S3")
            for x in range(0, T, 4):
                s.vline(x + 3, y, 4, "S3")
                s.px(x, y, "S5")
        s.rect(0, 26, T, 3, "B2"); s.hline(0, 26, T, "B3"); s.hline(0, 28, T, "B1")
        for x in range(0, T, 4):
            s.rect(x, 30, 3, 3, "B3")
        crown(s)
        s.rect(0, 45, T, 3, "S2"); s.hline(0, 45, T, "S4"); s.hline(0, 47, T, "S0")
    elif theme == "study":
        s.rect(0, 0, T, H, "M1")
        for y in range(3, 28):
            for x in range(T):
                a = abs((x % 8) - 4) + abs((y % 8) - 4)
                if a == 4:
                    s.px(x, y, "M2")
                if a == 0:
                    s.px(x, y, "Y2")
        crown(s, "W3", "W1")
        wainscot(s, 28, 44, "W2", "W4", "W1", "W1")
        baseboard(s, 44)
    elif theme == "living":
        s.rect(0, 0, T, H, "Y4")
        for r, y in enumerate(range(5, 28, 4)):
            for x in range(0, T, 4):
                xx = x + (2 if r % 2 else 0)
                s.px(xx, y, "Y2")
                s.px(xx + 1, y, "Y3")
        crown(s)
        chair_rail(s, 28)
        beadboard(s, 30, 45)
        baseboard(s)
    elif theme == "kitchen":
        s.rect(0, 0, T, H, "C4")
        for r, y in enumerate(range(3, 45, 4)):
            s.hline(0, y + 3, T, "C2")
            off = 0 if r % 2 == 0 else 4
            for x in range(off, T + 8, 8):
                s.vline(x % T, y, 4, "C2")
        s.rect(0, 23, T, 3, "M2"); s.hline(0, 23, T, "M3"); s.hline(0, 25, T, "M1")
        crown(s)
        s.rect(0, 45, T, 3, "M1"); s.hline(0, 45, T, "M2"); s.hline(0, 47, T, "M0")
    else:  # hall / entry
        for x in range(T):
            s.vline(x, 0, H, "C3" if (x // 2) % 4 == 0 else "C2")
        for y in range(6, 28, 8):
            for x in (3, 11):
                s.px(x, y, "T3"); s.px(x - 1, y + 1, "T3"); s.px(x + 1, y + 1, "T3"); s.px(x, y + 2, "T3")
                s.px(x, y + 1, "T2")
        crown(s)
        wainscot(s, 28, 44, "W3", "W5", "W1", "W2")
        baseboard(s, 44)
    return s


def door_trim(s, side):
    if side == "l":
        s.vline(0, 0, H, "O"); s.vline(1, 0, H, "W4"); s.vline(2, 0, H, "W2")
        s.px(1, H - 1, "W1"); s.px(2, H - 1, "W1")
    else:
        s.vline(13, 0, H, "W4"); s.vline(14, 0, H, "W2"); s.vline(15, 0, H, "O")
        s.px(13, H - 1, "W1"); s.px(14, H - 1, "W1")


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
