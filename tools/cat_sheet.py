"""집 고양이 4방향 걷기/대기 시트 (사용자가 준 정면·옆(걷기)·뒷모습 그림 기반).

입력: build/cat_src/ref_{front,side,back}.png (원본 그림에서 누끼 딴 세 장)
과정: 세 장을 같은 배율(정면 키 64px)로 줄이며 칸마다 가장 많은 색 → 집 팔레트 고양이 색으로 정리
      → 다리·꼬리를 움직여 걷기, 눈·귀·꼬리로 대기 동작
출력: build/cat_src/cat_sheet.png (외곽선 없음 — Pixel Art MCP auto_outline 으로 한 번에 두른다)
      외곽선을 두르면 발밑 아래 1px 이 다음 행 칸 맨 윗줄(y=72·144·216)로 넘어가니 그 줄은 지운다.
시트: 88×72 칸, 행 = down, up, left, right / 열 = walk0..3, idle0..3. 칸 안의 (44, 71) 이 발밑.

걷기 원리 (햄스터와 같은 느낌):
  - 옆: 다리 덩어리를 하나씩 떼어 몸과 붙은 곳은 고정, 발끝으로 갈수록 크게 앞뒤로 흔든다(대각선 다리끼리 같이).
        앞으로 나가는 다리는 발을 1px 든다. 지나가는 프레임에 몸이 1px 올라가고 꼬리가 반대로 살랑.
  - 앞/뒤: 왼발·오른발 쪽을 번갈아 들고, 몸이 좌우로 1px 씰룩, 뒤에선 꼬리가 좌우로 흔들린다.

사용: python tools/cat_sheet.py
"""
import random
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "house_art"))
import pal  # noqa: E402

CW, CH = 88, 72
FOOT_Y = 71
SCALE = 64 / 546                     # 정면 그림 키 546px → 64px (세 장 같은 배율)
N = len(pal.PALETTE)
RGB = {i: pal.rgb(i) for i in range(1, N + 1)}
# 고양이 색 후보 (집 팔레트): 털(크림·회색·라벤더), 분홍, 눈(연두), 진한 선
CAND = [21, 20, 19, 18, 17, 56, 55, 54, 53, 60, 59, 26, 25, 24, 46, 45, 44, 40, 1, 64, 13]
EYE = (44, 45, 46, 40)
DARK = (1, 64, 13)
FUR_MID, FUR_SHADE = 20, 18


def _near(c):
    return min(CAND, key=lambda i: sum((a - b) ** 2 for a, b in zip(c, RGB[i])))


def downscale(name):
    im = Image.open(ROOT / f"build/cat_src/ref_{name}.png").convert("RGBA")
    W, H = im.size
    s = im.load()
    tw, th = round(W * SCALE), round(H * SCALE)
    bx, by = W / tw, H / th
    g = [[0] * tw for _ in range(th)]
    for ty in range(th):
        for tx in range(tw):
            cnt = Counter()
            a = t = 0
            for yy in range(int(ty * by), int((ty + 1) * by)):
                for xx in range(int(tx * bx), int((tx + 1) * bx)):
                    t += 1
                    c = s[xx, yy]
                    if c[3] > 128:
                        a += 1
                        cnt[_near(c[:3])] += 1
            if a * 2 >= t:
                small = [k for k in DARK + EYE if cnt[k] > 0.2 * a]
                g[ty][tx] = small[0] if small else cnt.most_common(1)[0][0]
    return clean(g, HEAD[name])


## 눈·코·입 같은 어두운 색/연두색을 허용할 머리 영역 (줄인 그림 좌표 x0, y0, x1, y1). 뒷모습은 없음
HEAD = {"front": (8, 14, 36, 34), "side": (0, 10, 30, 30), "back": (0, 0, 0, 0)}


def clean(g, head=(0, 0, 0, 0)):
    """줄이면서 생긴 찌꺼기 정리: 테두리 근처 어두운 점·초록 점, 떨어진 수염 조각."""
    h, w = len(g), len(g[0])

    def op(x, y):
        return 0 <= x < w and 0 <= y < h and g[y][x] != 0

    def near_edge(x, y, r):
        return any(not op(x + dx, y + dy) for dx in range(-r, r + 1) for dy in range(-r, r + 1))

    hx0, hy0, hx1, hy1 = head
    for y in range(h):
        for x in range(w):
            v = g[y][x]
            in_head = hx0 <= x < hx1 and hy0 <= y < hy1
            if (v in DARK or v in EYE) and not in_head:
                g[y][x] = FUR_SHADE
                continue
            if v in DARK and near_edge(x, y, 2):
                g[y][x] = FUR_SHADE
            elif v in EYE:
                # 눈동자 옆(어두운 색 곁)이 아니면 그림자
                if not any(op(x + dx, y + dy) and g[y + dy][x + dx] in DARK for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                    g[y][x] = FUR_SHADE
    for _ in range(2):
        for y in range(h):
            for x in range(w):
                if g[y][x] and sum(op(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) <= 1:
                    g[y][x] = 0
    return g


def copy(g):
    return [r[:] for r in g]


def bottom(g):
    return max(y for y, r in enumerate(g) if any(r))


# ---------------------------------------------------------------- 변형 도구
def move_pixels(g, pick, fn):
    """pick(x,y) 인 픽셀을 fn(x,y)->(nx,ny) 로 옮긴다 (나머지는 그대로, 원래 자리는 비움)."""
    h, w = len(g), len(g[0])
    out = copy(g)
    moved = []
    for y in range(h):
        for x in range(w):
            if g[y][x] and pick(x, y):
                moved.append((x, y, g[y][x]))
                out[y][x] = 0
    for x, y, v in moved:
        nx, ny = fn(x, y)
        if 0 <= nx < w and 0 <= ny < h:
            out[ny][nx] = v
    return out


def fill_holes(out, orig):
    """발을 들면서 몸 안쪽에 생긴 빈칸은 원래 털색으로 메운다 (양옆이 막힌 곳만)."""
    h, w = len(out), len(out[0])
    for y in range(h):
        for x in range(w):
            if out[y][x] or not orig[y][x]:
                continue
            left = any(out[y][x - d] for d in range(1, 11) if x - d >= 0)
            right = any(out[y][x + d] for d in range(1, 11) if x + d < w)
            up = y > 0 and out[y - 1][x]
            if left and right and up:
                out[y][x] = orig[y][x]
    return out


def bob(g, y_cut, dy):
    """몸(y_cut 위)만 dy 만큼 위아래로. 생기는 틈은 원래 줄로 메운다."""
    out = move_pixels(g, lambda x, y: y < y_cut, lambda x, y: (x, y + dy))
    if dy < 0:
        for x in range(len(g[0])):
            if not out[y_cut - 1][x] and g[y_cut - 1][x]:
                out[y_cut - 1][x] = g[y_cut - 1][x]
    return out


def sway(g, y_cut, dx):
    return move_pixels(g, lambda x, y: y < y_cut, lambda x, y: (x + dx, y))


def components(g, y_cut):
    """y_cut 아래(다리 부분)의 덩어리들 → [[(x,y)...], ...] 왼쪽부터."""
    h, w = len(g), len(g[0])
    seen = set()
    comps = []
    for y in range(y_cut, h):
        for x in range(w):
            if g[y][x] and (x, y) not in seen:
                stack = [(x, y)]
                seen.add((x, y))
                pts = []
                while stack:
                    a, b = stack.pop()
                    pts.append((a, b))
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        c, d = a + dx, b + dy
                        if y_cut <= d < h and 0 <= c < w and g[d][c] and (c, d) not in seen:
                            seen.add((c, d))
                            stack.append((c, d))
                if len(pts) > 6:
                    comps.append(pts)
    comps.sort(key=lambda p: min(q[0] for q in p))
    return comps


def swing_legs(g, y_cut, offsets, lifts):
    """다리 덩어리마다: 몸과 붙은 위쪽은 고정, 발끝일수록 크게 앞뒤로(shear), 들린 다리는 발을 올린다."""
    comps = components(g, y_cut)
    h = len(g)
    foot = bottom(g)
    out = copy(g)
    for pts in comps:
        for x, y in pts:
            out[y][x] = 0
    for i, pts in enumerate(comps):
        dx = offsets[i % len(offsets)]
        lift = lifts[i % len(lifts)]
        span = max(1, foot - y_cut)
        for x, y in sorted(pts, key=lambda p: p[1]):
            k = (y - y_cut) / span
            nx = x + round(dx * k)
            ny = y - (lift if k > 0.55 else 0)
            if 0 <= ny < h and 0 <= nx < len(g[0]):
                out[ny][nx] = g[y][x]
    return out


def tail_shift(g, pick, dx, dy=0):
    return move_pixels(g, pick, lambda x, y: (x + dx, y + dy))


def eyes(g, y_max):
    """눈 덩어리(연두·검정) 위치들."""
    h, w = len(g), len(g[0])
    pts = [(x, y) for y in range(min(h, y_max)) for x in range(w) if g[y][x] in EYE]
    groups = []
    for p in pts:
        for gp in groups:
            if any(abs(p[0] - q[0]) <= 2 and abs(p[1] - q[1]) <= 2 for q in gp):
                gp.append(p)
                break
        else:
            groups.append([p])
    return groups


def blink(g, y_max):
    out = copy(g)
    for gp in eyes(g, y_max):
        xs = [p[0] for p in gp]
        ys = [p[1] for p in gp]
        x0, x1, y0, y1 = min(xs) - 1, max(xs) + 1, min(ys) - 1, max(ys) + 1
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= y < len(g) and 0 <= x < len(g[0]) and out[y][x] in DARK + EYE:
                    out[y][x] = FUR_MID
        cy = (y0 + y1) // 2 + 1
        for x in range(x0, x1 + 1):
            if out[cy][x]:
                out[cy][x] = 1
        if out[cy - 1][x0]:
            out[cy - 1][x0] = 1
        if out[cy - 1][x1]:
            out[cy - 1][x1] = 1
    return out


def ear_flick(g, x_max, y_max):
    return move_pixels(g, lambda x, y: y < y_max and x < x_max, lambda x, y: (x, y + 1))


# ---------------------------------------------------------------- 방향별 프레임
def front_frames(g):
    w = len(g[0])
    foot = bottom(g)
    cut = foot - 11          # 앞발 부분
    mid = w // 2
    left = lambda x, y: y >= cut and x < mid     # noqa: E731
    right = lambda x, y: y >= cut and x >= mid   # noqa: E731

    def lift(src, pick):
        return fill_holes(move_pixels(src, pick, lambda x, y: (x, y - 2)), src)
    walk = [
        sway(lift(g, left), cut, -1),
        bob(g, cut, -1),
        sway(lift(g, right), cut, 1),
        bob(g, cut, -1),
    ]
    idle = [g, bob(g, cut, 1), ear_flick(g, int(w * 0.38), 12), blink(g, 40)]
    return walk, idle


def back_frames(g):
    w = len(g[0])
    foot = bottom(g)
    cut = foot - 18
    tail = lambda x, y: y >= foot - 12 and 11 <= x <= 26     # noqa: E731
    left = lambda x, y: y >= cut and x < w // 2 and not (11 <= x <= 26 and y >= foot - 12)    # noqa: E731
    right = lambda x, y: y >= cut and x >= w // 2 and not (11 <= x <= 26 and y >= foot - 12)  # noqa: E731

    def step(pick, sdx, tdx):
        f = fill_holes(move_pixels(g, pick, lambda x, y: (x, y - 2)), g)
        f = fill_holes(tail_shift(f, tail, tdx), g)
        return sway(f, cut, sdx)
    walk = [step(left, -1, 2), tail_shift(bob(g, cut, -1), tail, 0), step(right, 1, -2), tail_shift(bob(g, cut, -1), tail, 0)]
    idle = [g, tail_shift(g, tail, 2), ear_flick(g, int(w * 0.4), 12), tail_shift(g, tail, -2)]
    return walk, idle


def side_frames(g):
    """원본 옆모습은 왼쪽을 본다. 다리 3덩어리: 앞발(내민 발) / 가운데 / 뒷발."""
    w = len(g[0])
    cut = 36
    tail = lambda x, y: x >= 64 and y < cut      # noqa: E731
    # 대각선 다리끼리 같이: 0·2번 다리 한 박자, 1번 다리 반대 박자 (왼쪽이 앞)
    walk = [
        swing_legs(g, cut, [-3, 3, -3], [1, 0, 1]),
        tail_shift(bob(swing_legs(g, cut, [0, 0, 0], [0, 0, 0]), cut, -1), tail, 0, -1),
        swing_legs(g, cut, [3, -3, 3], [0, 1, 0]),
        tail_shift(bob(swing_legs(g, cut, [0, 0, 0], [0, 0, 0]), cut, -1), tail, 0, 1),
    ]
    idle = [g, tail_shift(g, tail, 0, -1), ear_flick(g, 26, 13), blink(g, 30)]
    return walk, idle


# ---------------------------------------------------------------- 시트
def place(sheet, g, col, row, flip=False):
    h, w = len(g), len(g[0])
    xs = [x for y in range(h) for x in range(w) if g[y][x]]
    cx = (min(xs) + max(xs)) / 2
    foot = bottom(g)
    ox = col * CW + round(CW / 2 - (w - 1 - cx if flip else cx))
    oy = row * CH + FOOT_Y - foot
    for y in range(h):
        for x in range(w):
            v = g[y][w - 1 - x] if flip else g[y][x]
            if v and 0 <= oy + y < (row + 1) * CH:
                sheet.putpixel((ox + x, oy + y), v)


def build():
    front, side, back = downscale("front"), downscale("side"), downscale("back")
    fw, fi = front_frames(front)
    bw, bi = back_frames(back)
    sw, si = side_frames(side)
    sheet = Image.new("P", (CW * 8, CH * 4), 0)
    flat = [0, 0, 0]
    for i in range(1, N + 1):
        flat += list(RGB[i])
    flat += [0, 0, 0] * (256 - len(flat) // 3)
    sheet.putpalette(flat)
    for c, g in enumerate(fw + fi):
        place(sheet, g, c, 0)
    for c, g in enumerate(bw + bi):
        place(sheet, g, c, 1)
    for c, g in enumerate(sw + si):
        place(sheet, g, c, 2)              # left: 원본 방향
        place(sheet, g, c, 3, flip=True)   # right: 뒤집기
    out = ROOT / "build/cat_src/cat_sheet.png"
    sheet.info["transparency"] = 0
    sheet.save(out, transparency=0)
    return out


if __name__ == "__main__":
    print(build())
