"""16px 밀도 코지 픽셀 스타일 공용 도구 (가구·소품·타일·캐릭터가 모두 같은 규칙을 쓴다).

- 팔레트: cozy16(restyle16 의 27색)을 다른 소재(파랑·초록·회색·라벤더·빨강·테라코타·화면)까지 넓힌 램프 묶음.
- 그림은 16px 타일 밀도(1도트)로 만들고, 내보낼 때 nearest 로 2배 → 기존 32px 맵 크기와 같다.
- 외곽선: 짙은 갈색(O) 1도트, 상하좌우 이웃만 보고 두른다 → 모서리가 자연스럽게 계단식이 된다.
- 기존 32px 밀도 그림(props.py 의 Spr)은 reduce() 로 2×2 칸마다 대표색 하나를 골라 절반 해상도로 다시 찍는다.
  1px 선은 같은 칸 안에서 2:2 로 겨루면 희귀한 색(선·하이라이트)이 이겨서 굵은 1도트 선으로 남는다.
"""
from collections import Counter

from PIL import Image

import pal

# ---------------------------------------------------------------- 팔레트 (이름 → hex). 램프는 어두움 → 밝음
COZY = {
    "O": "#3b2417",                      # 외곽선 (짙은 갈색)
    "W0": "#2a1a14", "W1": "#5c3420", "W2": "#8a4f2a", "W3": "#b5703c", "W4": "#d9975a", "W5": "#f0c48a",
    "C0": "#9c8870", "C1": "#cdbb9c", "C2": "#dfd0b0", "C3": "#efe2c6", "C4": "#fffaf0",
    "P0": "#7a3b4e", "P1": "#b05a6e", "P2": "#dd8796", "P3": "#f3b5b8", "P4": "#ffe0dc",
    "M0": "#2f6157", "M1": "#3f8a74", "M2": "#62b096", "M3": "#94d4b4", "M4": "#c9eed6",
    "Y0": "#a86a1c", "Y1": "#c98f30", "Y2": "#e8b040", "Y3": "#f2c75a", "Y4": "#fff0a0",
    "B0": "#34497a", "B1": "#4f6fae", "B2": "#7d9fd6", "B3": "#b0cdef", "B4": "#e2eefb",
    "G0": "#24502e", "G1": "#3a7a3a", "G2": "#5fa040", "G3": "#94c858", "G4": "#cce888",
    "T0": "#7a3626", "T1": "#a8523a", "T2": "#d07a50", "T3": "#eca478",
    "S0": "#3a3a48", "S1": "#5e6070", "S2": "#8a8e9c", "S3": "#b8bcc6", "S4": "#e2e4ea", "S5": "#fbfbfd",
    "L0": "#5a4a80", "L1": "#8670b0", "L2": "#ae9ad2", "L3": "#d6caee",
    "R0": "#8a2a30", "R1": "#c8463e", "R2": "#ec7c5e",
    "K0": "#1c2030", "K1": "#2c3a58", "K2": "#4a6a90", "K3": "#82aad0",
}
NAMES = list(COZY)
IDX = {n: i + 1 for i, n in enumerate(NAMES)}      # 0 = 투명


def ramp(prefix):
    return [IDX[n] for n in NAMES if n[0] == prefix and n[1:].isdigit()]


def rgb(i):
    h = COZY[NAMES[i - 1]]
    return tuple(int(h[k:k + 2], 16) for k in (1, 3, 5))


# 기존 32px 팔레트(pal.py) 이름 → cozy 이름. 램프 단계를 맞추되 나무는 6단계를 5단계로 줄인다.
OLD2COZY = {
    "out": "O",
    "w0": "W1", "w1": "W1", "w2": "W2", "w3": "W3", "w4": "W4", "w5": "W5",
    "o0": "W1", "o1": "W2", "o2": "W3", "o3": "W4", "o4": "W5",
    "n0": "W0", "n1": "O", "n2": "W1", "n3": "W2",
    "c0": "C0", "c1": "C1", "c2": "C2", "c3": "C3", "c4": "C4",
    "p0": "P0", "p1": "P1", "p2": "P2", "p3": "P3", "p4": "P4",
    "m0": "M0", "m1": "M1", "m2": "M2", "m3": "M3", "m4": "M4",
    "b0": "B0", "b1": "B1", "b2": "B2", "b3": "B3", "b4": "B4",
    "y0": "Y0", "y1": "Y1", "y2": "Y2", "y3": "Y3", "y4": "Y4",
    "g0": "G0", "g1": "G1", "g2": "G2", "g3": "G3", "g4": "G4",
    "t0": "T0", "t1": "T1", "t2": "T2", "t3": "T3",
    "s0": "S0", "s1": "S1", "s2": "S2", "s3": "S3", "s4": "S4", "s5": "S5",
    "l0": "L0", "l1": "L1", "l2": "L2", "l3": "L3",
    "r0": "R0", "r1": "R1", "r2": "R2",
    "k0": "K0", "k1": "K1", "k2": "K2", "k3": "K3",
}
OLD_MAP = {pal.IDX[o]: IDX[c] for o, c in OLD2COZY.items()}


def lum(i):
    r, g, b = rgb(i)
    return 0.3 * r + 0.59 * g + 0.11 * b


# ---------------------------------------------------------------- 격자
class Grid:
    """cozy 인덱스 격자 (0 = 투명)."""

    def __init__(self, w, h, fill=0):
        self.w, self.h = w, h
        self.p = [[fill] * w for _ in range(h)]

    def px(self, x, y, c):
        if c is not None and 0 <= x < self.w and 0 <= y < self.h:
            self.p[y][x] = IDX[c] if isinstance(c, str) else c

    def get(self, x, y):
        return self.p[y][x] if 0 <= x < self.w and 0 <= y < self.h else 0

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.px(xx, yy, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def copy(self):
        g = Grid(self.w, self.h)
        g.p = [r[:] for r in self.p]
        return g

    def padded(self, n=1):
        g = Grid(self.w + 2 * n, self.h + 2 * n)
        for y in range(self.h):
            g.p[y + n][n:n + self.w] = self.p[y][:]
        return g

    def outline(self, c="O"):
        """투명 칸 중 상하좌우에 그림이 닿는 칸을 외곽선으로 칠한다 (모서리는 계단식으로 비워 둠)."""
        ci = IDX[c]
        src = [r[:] for r in self.p]
        for y in range(self.h):
            for x in range(self.w):
                if src[y][x]:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < self.w and 0 <= yy < self.h and src[yy][xx] and src[yy][xx] != ci:
                        self.p[y][x] = ci
                        break
        return self

    def image(self, scale=2):
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        im.putdata([(rgb(v) + (255,)) if v else (0, 0, 0, 0) for row in self.p for v in row])
        if scale != 1:
            im = im.resize((self.w * scale, self.h * scale), Image.NEAREST)
        return im

    def save(self, path, scale=2):
        self.image(scale).save(path)


def from_rows(rows, legend):
    """문자 격자 → Grid. legend: 문자 → cozy 이름 (없는 문자/'_' 는 투명)."""
    g = Grid(len(rows[0]), len(rows))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in legend:
                g.px(x, y, legend[ch])
    return g


# ---------------------------------------------------------------- 32px 밀도 → 16px 밀도
def reduce(spr):
    """props.Spr(기존 팔레트, 사방 pad) → 외곽선 전 16px 밀도 Grid (pad 없음)."""
    pad = spr.pad
    w, h = spr.w, spr.h
    src = [[OLD_MAP.get(v, 0) for v in row[pad:pad + w]] for row in spr.p[pad:pad + h]]
    freq = Counter(v for row in src for v in row if v)
    W2, H2 = (w + 1) // 2, (h + 1) // 2
    g = Grid(W2, H2)
    for Y in range(H2):
        for X in range(W2):
            cell = [src[y][x] for y in (2 * Y, 2 * Y + 1) if y < h for x in (2 * X, 2 * X + 1) if x < w]
            opaque = [v for v in cell if v]
            if len(opaque) * 2 < len(cell) or not opaque:
                continue
            cnt = Counter(opaque)
            top = max(cnt.values())
            cands = [v for v, n in cnt.items() if n == top]
            # 동점이면 스프라이트 안에서 더 드문 색(선·하이라이트)을 남긴다
            g.p[Y][X] = min(cands, key=lambda v: (freq[v], lum(v)))
    return g


def ramp_of(i):
    n = NAMES[i - 1]
    return n[0] if n[1:].isdigit() else n


def denoise(g):
    """외톨이 점 정리: 상하좌우가 모두 같은 색 X 이고, 자기 색이 X 와 같은 램프에서 한 단계 차이면 X 로 메운다.
    (길이 2 이상인 결 대시·다른 소재의 점·하이라이트는 남는다)"""
    src = [r[:] for r in g.p]
    for y in range(1, g.h - 1):
        for x in range(1, g.w - 1):
            v = src[y][x]
            n = {src[y - 1][x], src[y + 1][x], src[y][x - 1], src[y][x + 1]}
            if not v or len(n) != 1:
                continue
            X = n.pop()
            if X and X != v and ramp_of(X) == ramp_of(v) and abs(X - v) == 1:
                g.p[y][x] = X
    return g


def finish(g):
    """외곽선용 여백 1도트 + 짙은 갈색 외곽선."""
    return g.padded(1).outline()


def convert(spr):
    """기존 Spr → 외곽선까지 끝난 16px 밀도 Grid."""
    return finish(denoise(reduce(spr)))


# restyle16.py(손으로 찍은 격자)의 문자 → cozy 이름
HAND_LEGEND = {
    "o": "O", "a": "W1", "b": "W2", "c": "W3", "e": "W4", "f": "W5",
    "g": "Y0", "G": "Y2", "H": "Y4",
    "m": "M0", "n": "M1", "p": "M2", "q": "M3", "r": "M4",
    "1": "P0", "2": "P1", "3": "P2", "4": "P3", "5": "P4",
    "6": "Y1", "7": "Y3", "8": "Y4",
    "U": "C0", "u": "C1", "v": "C3", "w": "C4", "x": "W0",
}
