"""집 고양이 8방향 걷기/대기 시트 (사용자가 준 걷기 그림 한 장, 5방향 × 5칸, 2026-12-09 두 번째 판).

입력: build/cat_src/walk_v2/cat_walk_sheet.webp (배경 투명)
  줄 = 정면 · 앞 비스듬히(왼쪽 아래) · 옆(왼쪽) · 뒤 비스듬히(왼쪽 위) · 뒷모습
  칸 = 서 있기 + 걷기 4칸. 칸들이 같은 간격으로 놓여 있어서 칸 안 자리를 그대로 살린다 (걷는 동안 몸이 제자리)
출력: assets/sprites/cat/cat_8dir.png  (128×72 칸, 8행 × 14열)
  행 = down, up, left, right, down_left, down_right, up_left, up_right (오른쪽은 왼쪽 그림 좌우 반전)
  열 = walk0..9 (walk_cycle: 정면·뒤는 왼발 5칸 + 반전 오른발 5칸, 옆·비스듬히는 1→5→1 왕복), idle0..3 (1칸: 기본 / 숨쉬기 / 기본 / 눈 깜빡임)
  칸 안의 (64, 71) 이 발밑. 모든 줄을 같은 배율(정면 키 62px)로 줄인다.
사용: python tools/cat_walk8.py
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "build" / "cat_src" / "walk_v2"
SHEET = "cat_walk_sheet"
OUT = ROOT / "assets" / "sprites" / "cat" / "cat_8dir.png"
CW, CH = 128, 72      # 옆모습(꼬리 포함 약 76px)이 잘리지 않게 넉넉히
FOOT = (64, 71)
FRONT_H = 62          # 정면 키 (px) → 모든 줄 같은 배율
# 원본 줄 번호 → (시트 행 이름, 좌우 반전)
VIEWS = {
    "down": (0, False),
    "down_left": (1, False),
    "down_right": (1, True),
    "left": (2, False),
    "right": (2, True),
    "up_left": (3, False),
    "up_right": (3, True),
    "up": (4, False),
}
ROWS = ["down", "up", "left", "right", "down_left", "down_right", "up_left", "up_right"]
WALK_N = 10            # 걷기 칸 수 (walk_cycle 참고, 원본 25칸을 모두 쓴다)
COLS = WALK_N + 4      # + 대기 4칸
SYMMETRIC = {"down", "up"}   # 좌우 대칭인 방향: 반전해서 반대 발 걸음을 만든다


def walk_cycle(row, cells, flip_fn):
    """원본은 방향마다 한쪽 앞발만 내딛는다 (5칸 모두 같은 발). 원본 5칸은 모두 쓴다.
    정면·뒷모습: 1~5칸(왼발 걸음) → 같은 5칸을 좌우 반전(오른발 걸음) = 10칸으로 왼발·오른발이 번갈아 나간다.
    옆·비스듬히: 반전하면 보는 방향이 바뀌므로 1→5칸 → 5→1칸 왕복 10칸 (다리가 앞뒤로 흔들리고 뒤로 튀지 않게)."""
    c = list(cells[:5])
    if row in SYMMETRIC:
        return c + [flip_fn(x) for x in c]
    return c + c[::-1]
BLINK = {"down", "left", "right", "down_left", "down_right"}   # 눈이 보이는 방향


def load(name):
    im = Image.open(SRC / (name + ".webp")).convert("RGBA")
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255) if a >= 128 else (0, 0, 0, 0)
    return im


def split5(im):
    """열마다 불투명 칸이 있는지 보고, 빈 열로 나뉜 덩어리 5개"""
    w, h = im.size
    a = im.split()[3].load()
    filled = [any(a[x, y] for y in range(0, h, 2)) for x in range(w)]
    segs, start = [], None
    for x, f in enumerate(filled + [False]):
        if f and start is None:
            start = x
        elif not f and start is not None:
            segs.append((start, x))
            start = None
    segs = [s for s in segs if s[1] - s[0] > 20]
    assert len(segs) == 5, segs
    return [im.crop((s0, 0, s1, h)) for s0, s1 in segs]


def palette_of(images):
    """모든 그림을 한 번에 40색으로 (같은 털이 칸마다 다른 색이 되지 않게)"""
    tiles = []
    for im in images:
        bb = im.getbbox()
        tiles.append(im.crop(bb))
    W = sum(t.size[0] for t in tiles)
    H = max(t.size[1] for t in tiles)
    sheet = Image.new("RGB", (W, H), (255, 255, 255))
    x = 0
    for t in tiles:
        sheet.paste(t, (x, 0), t)
        x += t.size[0]
    return sheet.quantize(colors=40, method=Image.Quantize.MEDIANCUT)


def shrink(frame, k, pal):
    """덩어리마다 가장 많은 색. 덩어리 절반 이상이 투명하면 투명.
    눈(노란 연두)은 작아서 24색으로 줄이면 회색이 되므로 원본에서 따로 세어, 덩어리의 1/4 이상이면 눈 색으로"""
    bb = frame.getbbox()
    fr = frame.crop(bb)
    q = fr.convert("RGB").quantize(palette=pal, dither=Image.Dither.NONE)
    qp = q.load()
    ap = fr.split()[3].load()
    rp = fr.load()
    w, h = fr.size
    tw, th = max(1, round(w * k)), max(1, round(h * k))
    out = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    op = out.load()
    colors = pal.getpalette()
    for ty in range(th):
        y0, y1 = int(ty / k), max(int(ty / k) + 1, int((ty + 1) / k))
        for tx in range(tw):
            x0, x1 = int(tx / k), max(int(tx / k) + 1, int((tx + 1) / k))
            count, opaque = {}, 0
            total = 0
            eyes = []
            for y in range(y0, min(y1, h)):
                for x in range(x0, min(x1, w)):
                    total += 1
                    if ap[x, y]:
                        opaque += 1
                        c = qp[x, y]
                        count[c] = count.get(c, 0) + 1
                        if is_eye(rp[x, y]):
                            eyes.append(rp[x, y])
            if total and opaque * 2 >= total and len(eyes) * 4 >= opaque:
                op[tx, ty] = tuple(sum(e[i] for e in eyes) // len(eyes) for i in range(3)) + (255,)
            elif total and opaque * 2 >= total:
                c = max(count, key=count.get)
                op[tx, ty] = tuple(colors[c * 3:c * 3 + 3]) + (255,)
    return out, bb


def is_eye(c):
    r, g, b = c[0], c[1], c[2]
    return g > b + 25 and r > b + 10 and g >= r - 10


def anchor(img):
    """(발밑 y, 윗몸 60%의 무게중심 x)"""
    a = img.split()[3].load()
    w, h = img.size
    ys = [y for y in range(h) for x in range(w) if a[x, y]]
    top, bottom = min(ys), max(ys)
    cut = top + (bottom - top) * 0.6
    xs = [x for y in range(h) for x in range(w) if a[x, y] and y <= cut]
    return bottom, sum(xs) / len(xs)


def luma(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def blink(img):
    """눈(노란 연두) 칸을 감은 눈으로: 가운데 줄은 진한 선, 나머지는 주변 털색"""
    px = img.load()
    w, h = img.size
    eye = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] and is_eye(px[x, y]):
                eye.append((x, y))
    if not eye:
        return img
    out = img.copy()
    op = out.load()
    dark = min((px[x, y] for y in range(h) for x in range(w) if px[x, y][3]), key=luma)
    for x, y in eye:
        op[x, y] = (0, 0, 0, 0)
    # 눈 덩어리마다 가운데 줄
    rows = {}
    for x, y in eye:
        rows.setdefault(x, []).append(y)
    for x, y in eye:
        mid = (min(rows[x]) + max(rows[x])) // 2
        if y == mid:
            op[x, y] = dark
        else:
            near = [px[x + dx, y + dy] for dx, dy in ((0, -2), (0, 2), (-2, 0), (2, 0), (0, -3), (0, 3))
                    if 0 <= x + dx < w and 0 <= y + dy < h and px[x + dx, y + dy][3] and (x + dx, y + dy) not in eye]
            op[x, y] = max(near, key=luma) if near else dark
    return out


def breathe(img, foot_y):
    """숨쉬기: 다리 위 몸통을 1px 내린다"""
    w, h = img.size
    cut = int(foot_y - (foot_y - img.getbbox()[1]) * 0.35)
    out = img.copy()
    upper = img.crop((0, 0, w, cut))
    out.paste((0, 0, 0, 0), (0, 0, w, cut + 1))
    out.alpha_composite(upper, (0, 1))
    return out


def bands(flags, min_len):
    out, st = [], None
    for i, f in enumerate(flags + [False]):
        if f and st is None:
            st = i
        elif not f and st is not None:
            if i - st >= min_len:
                out.append((st, i))
            st = None
    return out


def grid(im):
    """줄 5개 × 칸 5개의 (원본 좌표 bbox)"""
    w, h = im.size
    a = im.split()[3].load()
    rows = bands([any(a[x, y] for x in range(0, w, 2)) for y in range(h)], 40)
    assert len(rows) == 5, rows
    out = []
    for y0, y1 in rows:
        cols = bands([any(a[x, y] for y in range(y0, y1)) for x in range(w)], 16)
        assert len(cols) == 5, cols
        out.append([(x0, y0, x1, y1) for x0, x1 in cols])
    return out


def scale():
    """정면 키 FRONT_H 가 되는 배율 (바구니 멘 시트도 같은 배율을 쓴다)"""
    return FRONT_H / max(b[3] - b[1] for b in grid(load(SHEET))[0])


def build_rows(name=SHEET, k=None, ch=CH, foot=FOOT):
    """그림 한 장(5줄 × 5칸) → 줄마다 칸 그림 5개 (cw×ch, 발밑 foot)"""
    im = load(name)
    boxes = grid(im)
    if k is None:
        k = FRONT_H / max(b[3] - b[1] for b in boxes[0])
    pal = palette_of([im.crop(b) for row in boxes for b in row])
    rows = []
    for row in boxes:
        # 칸 간격이 같으니 줄 안에서 칸마다 같은 기준 (가운데 = 칸 사이 간격의 중심, 바닥 = 줄의 가장 아래)
        bottom = max(b[3] for b in row)
        cells = []
        for i, (x0, y0, x1, y1) in enumerate(row):
            crop = im.crop((x0, y0, x1, y1))
            small, bb = shrink(crop, k, pal)
            cells.append((small, x0 + bb[0], y0 + bb[1]))
        # 1칸(서 있기)의 윗몸 중심을 가운데로, 나머지 칸은 같은 칸 간격만큼 옮긴 자리
        pitch = (row[-1][0] + row[-1][2] - row[0][0] - row[0][2]) / 2 / (len(row) - 1)
        s0, X0, Y0 = cells[0]
        _, cx0 = anchor(s0)
        ref_x = X0 + cx0 / k
        out = []
        for i, (small, X, Y) in enumerate(cells):
            cell = Image.new("RGBA", (CW, ch), (0, 0, 0, 0))
            px = round(foot[0] + (X - (ref_x + pitch * i)) * k)
            py = round(foot[1] + 1 - (bottom - Y) * k)
            cell.alpha_composite(small, (px, py))
            out.append(cell)
        rows.append(out)
    return rows


def flip(cell):
    c = cell.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return c.transform(c.size, Image.Transform.AFFINE, (1, 0, -1, 0, 1, 0))  # 반전 뒤 1px 밀림 보정 (44 → 43 을 다시 44 로)


def main():
    src = build_rows()
    sheet = Image.new("RGBA", (CW * COLS, CH * len(ROWS)), (0, 0, 0, 0))
    for r, row in enumerate(ROWS):
        idx, flipped = VIEWS[row]
        cells = [flip(c) if flipped else c for c in src[idx]]
        # 원본 5칸 모두 한 걸음 주기 (1칸을 빼면 한 발짝이 비어 절뚝거린다). 대기는 1칸
        stand, walk = cells[0], walk_cycle(row, cells, flip)
        idle = [stand, breathe(stand, FOOT[1]), stand, blink(stand) if row in BLINK else stand]
        for c, img in enumerate(walk + idle):
            sheet.alpha_composite(img, (c * CW, r * CH))
    sheet.save(OUT)
    print("saved", OUT, sheet.size)


if __name__ == "__main__":
    main()
