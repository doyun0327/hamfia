"""가구 그래픽 재제작 시안 (16bit 코지 픽셀 스타일) — 소파·옷장·책상·서랍장·신발장 5종.

규칙
- 16px 타일 밀도로 직접 찍고 게임에서는 2배(nearest) 확대 → 기존 32px 맵 크기와 같은 자리를 차지한다.
- 빛은 왼쪽 위. 3/4 시점: 윗면(밝음) / 앞면(기본) / 아래·오른쪽(어둠).
- 명암은 램프 3~5단계만. 그라데이션·안티앨리어싱 없음.
- 모서리는 계단식으로 깎는다. 외곽선은 MCP auto_outline 으로 짙은 갈색(o)을 두른다.
- 소재 질감: 나무 = 짧은 결 대시와 옹이, 천 = 성긴 점과 바느질선, 금속(손잡이) = 1px 하이라이트.

문자 → 팔레트(cozy16) 색. 결과는 격자(JSON)로 저장하고 Pixel Art MCP draw_grid 로 찍는다.
사용: python tools/house_art/restyle16.py  → build/restyle/grids.json
"""
import json
import random
from pathlib import Path

LEGEND = {
    "o": 1, "a": 2, "b": 3, "c": 4, "e": 5, "f": 6,           # 외곽선 + 나무 5단계
    "g": 7, "G": 8, "H": 9,                                   # 금속(손잡이)
    "m": 10, "n": 11, "p": 12, "q": 13, "r": 14,              # 민트 천
    "1": 15, "2": 16, "3": 17, "4": 18, "5": 19,              # 분홍 칠
    "6": 20, "7": 21, "8": 22,                                # 버터 쿠션
    "U": 23, "u": 24, "v": 25, "w": 26, "x": 27,              # 크림 + 안쪽 어둠
}


class G:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = [["_"] * w for _ in range(h)]

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = c

    def get(self, x, y):
        return self.g[y][x] if 0 <= x < self.w and 0 <= y < self.h else "_"

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.px(xx, yy, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def cut_corners(self, x, y, w, h, steps=(2, 1)):
        """계단식 모서리: 위 두 모서리를 steps 만큼 깎는다."""
        for i, s in enumerate(steps):
            for k in range(s):
                self.px(x + k, y + i, "_")
                self.px(x + w - 1 - k, y + i, "_")

    def cut_bottom_corners(self, x, y, w, h, steps=(1,)):
        for i, s in enumerate(steps):
            for k in range(s):
                self.px(x + k, y + h - 1 - i, "_")
                self.px(x + w - 1 - k, y + h - 1 - i, "_")

    def grain(self, x, y, w, h, c, seed, n, lmin=2, lmax=5, vertical=False, on=None):
        """나무결: 짧은 대시를 불규칙하게. on 이 있으면 그 색 위에만."""
        rnd = random.Random(seed)
        for _ in range(n):
            gx, gy = x + rnd.randrange(w), y + rnd.randrange(h)
            ln = rnd.randint(lmin, lmax)
            for i in range(ln):
                xx, yy = (gx, gy + i) if vertical else (gx + i, gy)
                if xx < x + w and yy < y + h and (on is None or self.get(xx, yy) in on):
                    self.px(xx, yy, c)

    def speckle(self, x, y, w, h, c, seed, dens, on):
        rnd = random.Random(seed)
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if self.get(xx, yy) in on and rnd.random() < dens:
                    self.px(xx, yy, c)

    def rows(self):
        return ["".join(r) for r in self.g]


def knob(g, x, y):
    g.px(x, y, "H"); g.px(x + 1, y, "G")
    g.px(x, y + 1, "G"); g.px(x + 1, y + 1, "g")


def wood_top(g, x, y, w, d, seed):
    """3/4 윗면: 위 가장자리 약간 어둡게, 앞 가장자리 밝은 립, 결 대시."""
    g.rect(x, y, w, d, "e")
    g.hline(x, y, w, "c")
    g.grain(x + 2, y + 1, w - 4, d - 3, "c", seed, n=max(2, w * d // 34), lmin=3, lmax=6)
    g.grain(x + 2, y + 1, w // 3, d - 3, "f", seed + 1, n=max(1, w // 18), lmin=3, lmax=5, on="e")
    g.hline(x, y + d - 1, w, "f")
    g.vline(x, y, d, "c")
    g.vline(x + w - 1, y, d, "c")


def front_shadow(g, x, y, w, c="a"):
    """윗판 바로 아래 그늘 한 줄."""
    g.hline(x, y, w, c)


def drawer(g, x, y, w, h, base, hi, lo, deep):
    """서랍 한 칸: 왼·위 밝게, 아래·오른쪽 어둡게, 가운데 손잡이."""
    g.rect(x, y, w, h, base)
    g.hline(x, y, w, hi)
    g.vline(x, y, h, hi)
    g.hline(x, y + h - 1, w, lo)
    g.vline(x + w - 1, y, h, lo)
    g.hline(x + 1, y + h, w - 1, deep) if False else None
    knob(g, x + w // 2 - 1, y + h // 2 - 1)


# ---------------------------------------------------------------- 서랍장 (분홍) 45×33 → 90×66
def dresser():
    g = G(45, 33)
    wood_top(g, 0, 0, 45, 7, 11)
    g.cut_corners(0, 0, 45, 7, (1,))
    g.rect(1, 7, 43, 23, "3")
    g.hline(1, 7, 43, "1")           # 윗판 그늘
    g.vline(1, 8, 22, "4")            # 왼쪽 빛
    g.vline(43, 8, 22, "2")
    for row in range(3):
        for col in range(2):
            x = 3 + col * 20
            y = 9 + row * 7
            drawer(g, x, y, 19, 6, "3", "4", "2", "1")
            g.px(x + 1, y + 1, "5")   # 칠 반짝임
    g.vline(22, 9, 20, "2")
    g.rect(1, 29, 43, 2, "2")
    g.hline(1, 30, 43, "1")
    for lx in (2, 40):
        g.rect(lx, 31, 3, 2, "b")
        g.vline(lx, 31, 2, "c")
        g.vline(lx + 2, 31, 2, "a")
    return g


# ---------------------------------------------------------------- 신발장 50×36 → 100×72
def shoe_cabinet():
    g = G(50, 36)
    wood_top(g, 0, 0, 50, 7, 21)
    g.cut_corners(0, 0, 50, 7, (1,))
    g.rect(1, 7, 48, 24, "c")
    front_shadow(g, 1, 7, 48)
    g.vline(1, 8, 23, "e")
    g.vline(48, 8, 23, "b")
    for dx in (3, 26):
        # 문 틀
        g.rect(dx, 9, 21, 21, "c")
        g.hline(dx, 9, 21, "e"); g.vline(dx, 9, 21, "e")
        g.hline(dx, 29, 21, "a"); g.vline(dx + 20, 9, 21, "b")
        # 루버(비늘살): 3줄마다 밝은 살·기본·틈
        for i, y in enumerate(range(11, 28)):
            k = (y - 11) % 3
            c = "f" if k == 0 else ("e" if k == 1 else "b")
            g.hline(dx + 2, y, 17, c)
        g.vline(dx + 1, 10, 19, "b")
        g.vline(dx + 19, 10, 19, "a")
    g.rect(24, 9, 2, 21, "a")
    knob(g, 21, 18); knob(g, 27, 18)
    g.rect(1, 31, 48, 3, "b")
    g.hline(1, 31, 48, "c")
    g.hline(1, 33, 48, "a")
    g.grain(4, 32, 42, 1, "a", 22, 2, lmin=3, lmax=5)
    for lx in (2, 45):
        g.rect(lx, 34, 3, 2, "a")
    return g


# ---------------------------------------------------------------- 책상 75×43 → 150×86
def desk():
    g = G(75, 43)
    # 상판: 판자 3장 + 이음선
    g.rect(0, 0, 75, 12, "e")
    for i, y0 in enumerate((0, 4, 8)):
        g.hline(0, y0, 75, "c" if i else "c")
        g.grain(2, y0 + 1, 71, 3, "c", 31 + i, n=4, lmin=3, lmax=7)
        g.grain(2, y0 + 1, 30, 2, "f", 41 + i, n=2, lmin=3, lmax=6, on="e")
        # 판자 끝 이음 (엇갈림)
        jx = (19, 47, 33)[i]
        g.vline(jx, y0 + 1, 3, "b")
    g.px(58, 2, "b"); g.px(59, 2, "a"); g.px(60, 2, "b")   # 옹이
    g.hline(0, 11, 75, "f")
    g.vline(0, 0, 12, "c"); g.vline(74, 0, 12, "b")
    g.cut_corners(0, 0, 75, 12, (1,))
    # 앞판(에이프런)
    g.rect(0, 12, 75, 5, "c")
    g.hline(0, 12, 75, "a")
    g.hline(0, 16, 75, "b")
    g.vline(0, 12, 5, "e")
    g.grain(3, 14, 46, 1, "b", 51, 3, lmin=3, lmax=6)
    # 서랍 기둥 (오른쪽)
    g.rect(52, 17, 21, 24, "c")
    g.vline(52, 17, 24, "e"); g.vline(72, 17, 24, "a")
    for k in range(3):
        drawer(g, 54, 18 + k * 7, 17, 6, "c", "e", "a", "a")
        g.grain(57, 20 + k * 7, 11, 2, "b", 61 + k, 1, lmin=3, lmax=4, on="c")
    g.hline(52, 40, 21, "a")
    g.rect(52, 41, 21, 2, "a")
    # 다리 (왼쪽 앞 + 뒤)
    g.rect(4, 17, 2, 18, "a")                # 뒤 다리 (어둡게, 짧게)
    g.rect(1, 17, 3, 26, "c")
    g.vline(1, 17, 26, "e"); g.vline(3, 17, 26, "b")
    g.px(1, 42, "b"); g.px(3, 42, "a")
    return g


# ---------------------------------------------------------------- 옷장 52×75 → 104×150
def wardrobe():
    g = G(52, 75)
    wood_top(g, 0, 0, 52, 5, 71)
    g.cut_corners(0, 0, 52, 5, (2, 1))
    # 몰딩
    g.rect(0, 5, 52, 3, "e")
    g.hline(0, 5, 52, "f"); g.hline(0, 7, 52, "b")
    g.px(0, 5, "_"); g.px(51, 5, "_")
    # 몸통
    g.rect(1, 8, 50, 63, "c")
    front_shadow(g, 1, 8, 50)
    for dx in (2, 27):
        g.rect(dx, 9, 23, 61, "c")
        g.vline(dx, 9, 61, "e"); g.hline(dx, 9, 23, "e")
        g.vline(dx + 22, 9, 61, "b"); g.hline(dx, 69, 23, "a")
        g.grain(dx + 2, 11, 19, 57, "b", 81 + dx, 5, 3, 6, vertical=True, on="c")
        # 들어간 패널 2개 (위·아래): 위·왼쪽 그늘, 아래·오른쪽 빛
        for py, ph in ((13, 22), (40, 26)):
            px0, pw = dx + 4, 15
            g.rect(px0, py, pw, ph, "c")
            g.hline(px0, py, pw, "a"); g.vline(px0, py, ph, "a")
            g.hline(px0 + 1, py + 1, pw - 1, "b"); g.vline(px0 + 1, py + 1, ph - 1, "b")
            g.hline(px0, py + ph - 1, pw, "e"); g.vline(px0 + pw - 1, py, ph, "e")
            g.grain(px0 + 4, py + 4, pw - 7, ph - 7, "b", 91 + py + dx, 2, 3, 5, vertical=True, on="c")
    g.rect(25, 9, 2, 61, "a")
    # 손잡이 (세로 금색)
    for kx in (23, 28):
        g.vline(kx, 34, 4, "G"); g.px(kx, 34, "H"); g.px(kx, 37, "g")
    # 받침 + 다리
    g.rect(1, 70, 50, 2, "b"); g.hline(1, 71, 50, "a")
    for lx in (2, 47):
        g.rect(lx, 72, 3, 3, "b"); g.vline(lx, 72, 3, "c"); g.vline(lx + 2, 72, 3, "a")
    return g


# ---------------------------------------------------------------- 소파 (뒷모습) 104×48 → 208×96
def sofa():
    g = G(104, 48)
    # 좌석 쿠션 3개 (북쪽, 화면 위)
    for i in range(3):
        x0 = 15 + i * 25
        g.rect(x0, 2, 25, 18, "p")
        g.hline(x0 + 1, 2, 23, "r")
        g.hline(x0 + 1, 3, 23, "q")
        g.rect(x0 + 1, 4, 8, 6, "q")
        g.vline(x0, 2, 18, "n"); g.vline(x0 + 24, 2, 18, "n")
        g.hline(x0, 19, 25, "n")
        g.cut_corners(x0, 2, 25, 18, (1,))
        g.speckle(x0 + 3, 7, 19, 10, "n", 100 + i, 0.015, on="p")
        g.speckle(x0 + 2, 4, 8, 6, "p", 110 + i, 0.03, on="q")
    # 던져 둔 쿠션 두 개
    for x0, ramp in ((18, ("2", "3", "4", "5")), (71, ("6", "7", "8", "8"))):
        d, b, l, h = ramp
        g.rect(x0, 4, 14, 10, b)
        g.hline(x0 + 1, 4, 12, l); g.vline(x0, 5, 8, l)
        g.hline(x0 + 1, 13, 12, d); g.vline(x0 + 13, 5, 8, d)
        g.px(x0 + 2, 5, h); g.px(x0 + 3, 5, h); g.px(x0 + 2, 6, h)
        g.px(x0 + 7, 8, d)   # 가운데 단추
        g.cut_corners(x0, 4, 14, 10, (1,))
        g.cut_bottom_corners(x0, 4, 14, 10, (1,))
    # 등받이 윗부분(롤)
    g.rect(13, 19, 78, 8, "p")
    g.hline(14, 19, 76, "r")
    g.hline(14, 20, 76, "q")
    g.rect(14, 21, 38, 2, "q")
    g.hline(13, 26, 78, "n")
    g.cut_corners(13, 19, 78, 8, (2, 1))
    g.speckle(15, 23, 74, 3, "n", 120, 0.012, on="p")
    # 등판 (뒷면)
    g.rect(14, 27, 76, 15, "n")
    g.hline(14, 27, 76, "m")
    for x in range(26, 88, 13):
        g.vline(x, 28, 13, "m")
        g.vline(x + 1, 28, 13, "p")
    g.speckle(15, 30, 74, 10, "m", 130, 0.012, on="n")
    g.hline(14, 41, 76, "m")
    # 팔걸이 (양쪽, 앞뒤로 길게)
    for x0, left in ((0, True), (89, False)):
        g.rect(x0, 1, 15, 42, "p")
        g.rect(x0 + 1, 1, 13, 5, "q")
        g.hline(x0 + 2, 1, 11, "r")
        if left:
            g.vline(x0, 3, 39, "q")
            g.vline(x0 + 14, 6, 37, "n")
        else:
            g.vline(x0, 6, 37, "n")
            g.vline(x0 + 14, 3, 39, "n")
        g.hline(x0, 42, 15, "m")
        g.hline(x0 + 1, 6, 13, "n")
        g.cut_corners(x0, 1, 15, 42, (3, 2, 1))
        g.cut_bottom_corners(x0, 1, 15, 42, (1,))
        g.speckle(x0 + 3, 9, 9, 30, "n", 140 + x0, 0.015, on="p")
    # 다리
    for lx in (4, 96, 20, 82):
        g.rect(lx, 43, 3, 5 if lx in (4, 96) else 4, "b")
        g.vline(lx, 43, 4, "c"); g.vline(lx + 2, 43, 4, "a")
    return g


ITEMS = {"dresser": dresser, "shoe_cabinet": shoe_cabinet, "desk": desk, "wardrobe": wardrobe, "sofa_back": sofa}


# ---------------------------------------------------------------- 뒤질 곳: 열린 모습 (닫힌 그림과 같은 크기)
def cavity(g, x, y, w, h):
    """열린 수납칸 안쪽: 위는 가장 어둡고 바닥판 쪽이 한 단계 밝다."""
    g.rect(x, y, w, h, "x")
    g.hline(x, y + h - 1, w, "a")


def pulled_drawer(g, x, y, w, h, base, hi, lo, items):
    """앞으로 빼낸 서랍: 원래 자리 위쪽에 서랍 속(물건)이 보이고, 앞판은 2도트 아래로 내려온다."""
    cavity(g, x, y, w, 3)
    g.vline(x, y, 3, hi); g.vline(x + w - 1, y, 3, lo)
    for ix, iw, c, c2 in items:
        g.rect(x + ix, y + 1, iw, 2, c)
        g.px(x + ix, y + 1, c2)
    g.rect(x, y + 3, w, h, base)
    g.hline(x, y + 3, w, hi); g.vline(x, y + 3, h, hi)
    g.hline(x, y + 3 + h - 1, w, lo); g.vline(x + w - 1, y + 3, h, lo)
    g.hline(x, y + 3 + h, w, "o")
    knob(g, x + w // 2 - 1, y + 3 + h // 2 - 1)


def dresser_open():
    g = dresser()
    pulled_drawer(g, 3, 9, 19, 6, "3", "4", "2",
                  [(3, 4, "G", "H"), (9, 3, "q", "r"), (13, 4, "u", "w")])
    return g


def desk_open():
    g = desk()
    pulled_drawer(g, 54, 18, 17, 6, "c", "e", "a",
                  [(2, 6, "w", "w"), (10, 4, "G", "H")])
    return g


def shoe_pair(g, x, y, c, hi):
    for dx in (0, 3):
        g.rect(x + dx, y, 2, 3, c)
        g.px(x + dx, y, hi)
        g.hline(x + dx, y + 3, 2, "v")


def shoe_cabinet_open():
    g = shoe_cabinet()
    cavity(g, 3, 9, 44, 21)
    g.rect(3, 19, 44, 2, "b"); g.hline(3, 19, 44, "c")      # 가운데 선반
    g.hline(3, 29, 44, "a")
    for i, (c, hi) in enumerate([("2", "4"), ("n", "q"), ("u", "w"), ("c", "e"), ("2", "4"), ("U", "v")]):
        shoe_pair(g, 6 + (i % 3) * 14, 15 if i < 3 else 25, c, hi)
    # 활짝 젖힌 문짝 (옆에서 본 얇은 판)
    g.rect(1, 8, 2, 23, "e"); g.vline(1, 8, 23, "f")
    g.rect(47, 8, 2, 23, "b"); g.vline(48, 8, 23, "a")
    return g


def wardrobe_open():
    g = wardrobe()
    cavity(g, 2, 9, 48, 61)
    g.rect(2, 9, 48, 61, "a")
    g.grain(4, 11, 44, 56, "x", 7, 6, 3, 6, vertical=True, on="a")
    g.hline(3, 13, 46, "G"); g.hline(3, 14, 46, "g")       # 옷걸이 봉
    x = 4
    for c, hi, lo, h in [("3", "4", "2", 28), ("p", "q", "n", 34), ("7", "8", "6", 24), ("n", "p", "m", 31),
                         ("u", "w", "U", 27), ("2", "3", "1", 33), ("e", "f", "b", 25), ("q", "r", "p", 30)]:
        g.vline(x + 2, 13, 2, "U")                          # 옷걸이 고리
        g.rect(x, 15, 5, h, c)
        g.hline(x, 15, 5, hi); g.vline(x, 15, h, hi); g.vline(x + 4, 15, h, lo)
        x += 6
    g.rect(2, 53, 48, 2, "c"); g.hline(2, 53, 48, "e"); g.hline(2, 54, 48, "b")   # 아래 선반
    for bx, bw, bh, c, hi, lo in [(5, 15, 9, "e", "f", "b"), (23, 12, 7, "3", "4", "2")]:
        g.rect(bx, 69 - bh, bw, bh, c)
        g.hline(bx, 69 - bh, bw, hi); g.vline(bx + bw - 1, 69 - bh, bh, lo)
        g.hline(bx + 1, 69 - bh + 2, bw - 2, lo)
    # 젖힌 문짝
    g.rect(0, 8, 2, 63, "e"); g.vline(0, 8, 63, "f")
    g.rect(50, 8, 2, 63, "b"); g.vline(51, 8, 63, "a")
    return g


def sofa_open():
    g = sofa()
    # 가운데 방석을 들어 올림: 아래 빈틈(부스러기·동전) + 세워진 방석
    g.rect(41, 5, 23, 15, "x")
    g.hline(41, 19, 23, "a")
    rnd = random.Random(5)
    for _ in range(9):
        g.px(42 + rnd.randrange(21), 8 + rnd.randrange(10), rnd.choice(["G", "e", "u"]))
    g.rect(41, 0, 23, 6, "p")
    g.hline(42, 0, 21, "r"); g.hline(42, 1, 21, "q")
    g.hline(41, 5, 23, "n")
    g.px(41, 0, "_"); g.px(63, 0, "_")
    return g


OPEN = {"dresser": dresser_open, "shoe_cabinet": shoe_cabinet_open, "desk": desk_open,
        "wardrobe": wardrobe_open, "sofa_back": sofa_open}


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[2] / "build" / "restyle"
    out.mkdir(parents=True, exist_ok=True)
    data = {}
    for name, fn in ITEMS.items():
        g = fn()
        data[name] = {"w": g.w, "h": g.h, "rows": g.rows()}
        print(name, g.w, g.h)
    (out / "grids.json").write_text(json.dumps({"legend": LEGEND, "items": data}, ensure_ascii=False), encoding="utf-8")
