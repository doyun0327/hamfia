"""팔레트 인덱스 단위 픽셀 드로잉 도구.

모든 가구가 같은 규칙으로 그려지도록 음영 규칙을 한 곳에 모은다.
- 빛은 왼쪽 위에서 온다.
- 3/4 탑다운: 물체는 윗면(밝음) + 앞면(중간) 으로 보인다.
- 외곽선은 여기서 그리지 않는다. Pixel Art MCP auto_outline(selective) 으로 통일해서 넣는다.
  그래서 모든 스프라이트는 사방 1px 여백(PAD)을 갖는다.
"""
import math
import random

from PIL import Image

import pal

PAD = 1
C = pal.IDX


def ramp(p):
    return pal.RAMPS[p]


class Spr:
    def __init__(self, w, h, pad=PAD):
        self.w, self.h, self.pad = w, h, pad
        self.W, self.H = w + 2 * pad, h + 2 * pad
        self.p = [[0] * self.W for _ in range(self.H)]

    # --- 기본 ---
    def px(self, x, y, c):
        if c is None:
            return
        X, Y = int(x) + self.pad, int(y) + self.pad
        if 0 <= X < self.W and 0 <= Y < self.H:
            self.p[Y][X] = c

    def get(self, x, y):
        X, Y = int(x) + self.pad, int(y) + self.pad
        if 0 <= X < self.W and 0 <= Y < self.H:
            return self.p[Y][X]
        return 0

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.px(xx, yy, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def frame(self, x, y, w, h, c):
        self.hline(x, y, w, c)
        self.hline(x, y + h - 1, w, c)
        self.vline(x, y, h, c)
        self.vline(x + w - 1, y, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def mask_ellipse(self, cx, cy, rx, ry):
        pts = set()
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                u = (x + 0.5 - cx) / rx
                v = (y + 0.5 - cy) / ry
                if u * u + v * v <= 1.0:
                    pts.add((x, y))
        return pts

    def mask_rrect(self, x, y, w, h, r):
        pts = set()
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                # 모서리 둥글리기
                cx = min(max(xx + 0.5, x + r), x + w - r)
                cy = min(max(yy + 0.5, y + r), y + h - r)
                if r == 0 or (xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2 <= r * r:
                    pts.add((xx, yy))
        return pts

    def fill(self, pts, c):
        for x, y in pts:
            self.px(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        self.fill(self.mask_ellipse(cx, cy, rx, ry), c)

    def rrect(self, x, y, w, h, r, c):
        self.fill(self.mask_rrect(x, y, w, h, r), c)

    # --- 음영 ---
    def shade(self, pts, rp, base=2, k=2.2, rim=True, hi=True, bias=0.0):
        """둥근 덩어리 음영: 왼쪽 위 밝게, 오른쪽 아래와 가장자리 어둡게.
        rp: 램프(어두움→밝음), base: 기본 단계."""
        if not pts:
            return
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        cx, cy = (x0 + x1 + 1) / 2, (y0 + y1 + 1) / 2
        rx, ry = max(1, (x1 - x0 + 1) / 2), max(1, (y1 - y0 + 1) / 2)
        for x, y in pts:
            u = (x + 0.5 - cx) / rx
            v = (y + 0.5 - cy) / ry
            L = -0.45 * u - 0.75 * v + bias
            lvl = base + int(math.floor(L * k / 2 + 0.5))
            if rim:
                if (x, y + 1) not in pts or (x + 1, y) not in pts:
                    lvl -= 1
            lvl = max(0, min(len(rp) - 1, lvl))
            self.px(x, y, rp[lvl])
        if hi:
            # 왼쪽 위 작은 하이라이트
            cand = sorted(pts, key=lambda p: (p[0] - x0) * 0.6 + (p[1] - y0))
            for p in cand[: max(1, len(pts) // 60)]:
                if (p[0] - 1, p[1]) in pts and (p[0], p[1] - 1) in pts:
                    self.px(p[0], p[1], rp[-1])

    def box(self, x, y, w, top, front, rt, rf=None, lip=True, grain=False, seed=0, edge=True):
        """3/4 상자: 윗면(top 높이) + 앞면(front 높이). rt/rf 는 램프."""
        rf = rf or rt
        # 윗면
        self.rect(x, y, w, top, rt[-2])
        self.hline(x, y, w, rt[-3])           # 뒤쪽 가장자리 (조금 어둡게)
        if lip:
            self.hline(x, y + top - 1, w, rt[-1])  # 앞쪽 립 하이라이트
        if edge:
            self.vline(x, y, top, rt[-3])
        # 앞면
        fy = y + top
        self.rect(x, fy, w, front, rf[-3])
        self.vline(x, fy, front, rf[-2])        # 왼쪽 빛
        self.vline(x + w - 1, fy, front, rf[-4] if len(rf) > 3 else rf[0])
        self.hline(x, fy, w, rf[-4] if len(rf) > 3 else rf[0])  # 윗면 아래 그림자 선
        self.hline(x, fy + front - 1, w, rf[0])
        if grain:
            self.grain(x + 1, y + 1, w - 2, top - 2, rt[-3], seed)
            self.grain(x + 2, fy + 2, w - 4, front - 4, rf[-4] if len(rf) > 3 else rf[0], seed + 7, dens=0.5)

    def grain(self, x, y, w, h, c, seed=0, dens=1.0):
        """나뭇결: 가로로 짧은 줄."""
        rnd = random.Random(seed)
        n = int(w * h / 40 * dens)
        for _ in range(n):
            gx = x + rnd.randrange(max(1, w))
            gy = y + rnd.randrange(max(1, h))
            ln = rnd.randint(3, 9)
            for i in range(ln):
                if gx + i < x + w:
                    self.px(gx + i, gy, c)

    def dither(self, x, y, w, h, c, phase=0, only=None):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if (xx + yy + phase) % 2 == 0:
                    if only is None or self.get(xx, yy) in only:
                        self.px(xx, yy, c)

    def sprinkle(self, pts, c, dens, seed=0):
        rnd = random.Random(seed)
        for p in sorted(pts):
            if rnd.random() < dens:
                self.px(p[0], p[1], c)

    def blit(self, other, x, y):
        for yy in range(other.H):
            for xx in range(other.W):
                v = other.p[yy][xx]
                if v:
                    self.px(x + xx - other.pad, y + yy - other.pad, v)

    def flip(self):
        s = Spr(self.w, self.h, self.pad)
        s.p = [row[::-1] for row in self.p]
        return s

    def recolor(self, mapping):
        s = Spr(self.w, self.h, self.pad)
        s.p = [[mapping.get(v, v) for v in row] for row in self.p]
        return s

    def image(self):
        im = Image.new("P", (self.W, self.H), 0)
        flat = [0, 0, 0]
        for i in range(1, len(pal.PALETTE) + 1):
            flat += list(pal.rgb(i))
        flat += [0, 0, 0] * (256 - len(flat) // 3)
        im.putpalette(flat)
        im.putdata([v for row in self.p for v in row])
        im.info["transparency"] = 0
        return im

    def save(self, path):
        self.image().save(path, transparency=0)


def legs(s, xs, y, h, rp, w=4):
    """다리: 왼쪽 빛, 오른쪽 그림자."""
    for x in xs:
        s.rect(x, y, w, h, rp[-3])
        s.vline(x, y, h, rp[-2])
        s.vline(x + w - 1, y, h, rp[-4])
