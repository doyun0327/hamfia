"""동네 마트 (Chapter 3) 그림: 타일셋과 가구·소품.

원룸·인간의 집(따뜻한 나무·벽지)과 확 다르게: 형광등 아래 하얀 바닥 + 구역마다 쨍한 색 띠 + 진열대 상품 색.
- 빛은 왼쪽 위. 3/4 탑다운: 윗면(밝음) + 앞면(중간).
- 모든 그림은 마지막에 1px 진한 외곽선(OUT)을 두른다 (원룸·집 가구와 같은 두께).
- 글자는 쓰지 않는다 (다국어): 구역 표지판은 그림 아이콘만.
Pillow 사용. build_map.py 가 불러 쓴다.
"""
import random
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "house_art"))
import pal  # noqa: E402

TS = 32


def C(name, a=255):
    return pal.rgb(pal.IDX[name]) + (a,)


OUT = C("out")
CLEAR = (0, 0, 0, 0)


def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


# 마트 전용 밝은 색 (집 팔레트에 없는 쨍한 색)
NEON = {
    "front": (hexc("2fa89a"), hexc("5fd0bf"), hexc("1f7a70")),      # 청록 (입구)
    "produce": (hexc("5aa83e"), hexc("8fd16a"), hexc("3c7a28")),    # 초록
    "snack": (hexc("f08a2c"), hexc("ffb45e"), hexc("b8621a")),      # 주황
    "drinks": (hexc("2f7fd8"), hexc("6fb0f2"), hexc("1f5aa0")),     # 파랑
    "household": (hexc("8a62c8"), hexc("b394e6"), hexc("634294")),  # 보라
    "pet": (hexc("e56a9a"), hexc("f5a0c0"), hexc("a8466e")),        # 분홍
    "meat": (hexc("d8443c"), hexc("f07a6e"), hexc("9c2c26")),       # 빨강
    "storage": (hexc("8a8f9a"), hexc("aeb3bd"), hexc("5f646e")),    # 콘크리트
    "office": (hexc("c9b48c"), hexc("e3d3ad"), hexc("9a8662")),     # 베이지
    "freezer": (hexc("9fd2ee"), hexc("d4eefa"), hexc("6aa6c8")),    # 얼음
}


def img(w, h):
    return Image.new("RGBA", (w, h), CLEAR)


def rect(im, x, y, w, h, c):
    px = im.load()
    for yy in range(max(0, y), min(im.size[1], y + h)):
        for xx in range(max(0, x), min(im.size[0], x + w)):
            px[xx, yy] = c


def put(im, x, y, c):
    if 0 <= x < im.size[0] and 0 <= y < im.size[1]:
        im.load()[x, y] = c


def ellipse(im, cx, cy, rx, ry, c):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                put(im, x, y, c)


def outline(im, color=OUT):
    """불투명 칸 바깥 1px 테두리 (그림 크기는 그대로, 그림은 1px 여백을 두고 그린다)"""
    w, h = im.size
    src = im.copy().load()
    px = im.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3]:
                    px[x, y] = color
                    break
    return im


# ============================================================ 타일셋
FLOORS = ["mart", "entrance", "meat_tile", "concrete", "carpet", "freezer"]
THEMES = ["front", "produce", "snack", "drinks", "household", "pet", "meat", "storage", "office", "freezer"]
ENDS = ["", "l", "r", "lr"]


def tile_ids():
    ids, n = {}, 0
    for f in FLOORS:
        ids[("floor", f)] = n; n += 1
    for m in range(16):
        ids[("cap", m)] = n; n += 1
    for th in THEMES:
        for end in ENDS:
            for k in range(3):
                ids[("face", th, end, k)] = n; n += 1
    return ids, n


def floor_tile(kind, seed):
    t = img(TS, TS)
    rnd = random.Random(seed)
    if kind == "mart":
        # 형광등 아래 하얀 비닐 바닥: 16px 칸, 옅은 줄눈, 반짝이
        rect(t, 0, 0, TS, TS, C("s5"))
        for i in range(0, TS, 16):
            rect(t, i, 0, 1, TS, C("s4"))
            rect(t, 0, i, TS, 1, C("s4"))
        for (x, y) in ((4, 3), (20, 19), (5, 21)):
            put(t, x, y, (255, 255, 255, 255)); put(t, x + 1, y, (255, 255, 255, 255))
    elif kind == "entrance":
        # 입구: 큰 광택 타일 (따뜻한 회베이지) + 진한 줄눈
        rect(t, 0, 0, TS, TS, C("c2"))
        rect(t, 0, 0, TS, 1, C("c1")); rect(t, 0, 0, 1, TS, C("c1"))
        rect(t, 2, 2, 10, 2, C("c3")); rect(t, 2, 2, 2, 6, C("c3"))
    elif kind == "meat_tile":
        # 정육 코너: 작은 흰 타일 + 파란 줄눈
        rect(t, 0, 0, TS, TS, C("s5"))
        for i in range(0, TS, 8):
            rect(t, i, 0, 1, TS, C("b3"))
            rect(t, 0, i, TS, 1, C("b3"))
    elif kind == "concrete":
        rect(t, 0, 0, TS, TS, C("s3"))
        for _ in range(26):
            put(t, rnd.randrange(TS), rnd.randrange(TS), C("s2") if rnd.random() < 0.6 else C("s4"))
        if seed % 3 == 0:
            for i in range(9):
                put(t, 6 + i, 20 + (i % 3 == 0), C("s2"))
    elif kind == "carpet":
        rect(t, 0, 0, TS, TS, C("b1"))
        for y in range(0, TS, 2):
            for x in range((y // 2) % 2, TS, 2):
                put(t, x, y, C("b2"))
    elif kind == "freezer":
        # 미끄럼 방지 철판 (마름모 무늬) + 서리
        rect(t, 0, 0, TS, TS, C("s4"))
        for y in range(2, TS, 8):
            for x in range(2 + (y // 8 % 2) * 4, TS, 8):
                put(t, x, y, C("s3")); put(t, x + 1, y + 1, C("s3")); put(t, x + 2, y + 2, C("s5"))
        for _ in range(10):
            put(t, rnd.randrange(TS), rnd.randrange(TS), C("b4"))
    return t


def cap_tile(mask):
    """벽 윗면: 진한 남색 + 바닥 쪽 가장자리 밝은 테 (마스크 비트: 1 위, 2 오른쪽, 4 아래, 8 왼쪽이 바닥)"""
    t = img(TS, TS)
    rect(t, 0, 0, TS, TS, C("k1"))
    for y in range(0, TS, 4):
        rect(t, 0, y, TS, 1, C("k0"))
    if mask & 1:
        rect(t, 0, 0, TS, 3, C("k2"))
    if mask & 4:
        rect(t, 0, TS - 3, TS, 3, C("k2"))
    if mask & 8:
        rect(t, 0, 0, 3, TS, C("k2"))
    if mask & 2:
        rect(t, TS - 3, 0, 3, TS, C("k2"))
    return t


def face_strip(theme):
    """벽 앞면 (96px 높이, 32px 폭 한 줄 무늬)"""
    s = img(TS, 96)
    base, light, dark = NEON[theme]
    if theme == "storage":
        # 콘크리트 블록 + 아래 노랑·검정 안전 띠
        rect(s, 0, 0, TS, 96, C("s3"))
        for y in range(0, 80, 12):
            rect(s, 0, y, TS, 1, C("s2"))
            off = 0 if (y // 12) % 2 == 0 else 16
            rect(s, off, y, 1, 12, C("s2"))
        for x in range(0, TS):
            c = C("y2") if ((x + 0) // 6) % 2 == 0 else C("k0")
            rect(s, x, 82, 1, 10, c)
        rect(s, 0, 92, TS, 4, C("s1"))
    elif theme == "office":
        rect(s, 0, 0, TS, 96, base)
        for x in range(0, TS, 8):
            rect(s, x, 0, 1, 60, dark)
        rect(s, 0, 60, TS, 3, C("o2"))
        rect(s, 0, 63, TS, 29, C("c2"))
        rect(s, 0, 88, TS, 8, C("o1"))
    elif theme == "freezer":
        rect(s, 0, 0, TS, 96, C("s4"))
        for y in (0, 30, 62):
            rect(s, 0, y, TS, 2, C("s3"))
        rect(s, 0, 0, 1, 96, C("s3"))
        for x in range(2, TS, 5):
            put(s, x, 3 + x % 4, C("b4")); put(s, x + 1, 33 + x % 3, (255, 255, 255, 255))
        rect(s, 0, 90, TS, 6, C("s2"))
    else:
        # 매장: 위 색 띠(구역 색) + 하얀 벽 + 아래 걸레받이
        rect(s, 0, 0, TS, 6, C("k2"))
        rect(s, 0, 6, TS, 30, base)
        rect(s, 0, 6, TS, 3, light)
        rect(s, 0, 33, TS, 3, dark)
        rect(s, 0, 36, TS, 50, C("s5"))
        for x in range(0, TS, 16):
            rect(s, x, 36, 1, 50, C("s4"))
        rect(s, 0, 86, TS, 10, C("s2"))
        rect(s, 0, 86, TS, 2, C("s3"))
    return s


def face_tiles(theme, end):
    s = face_strip(theme)
    px = s.load()
    if "l" in end:
        for y in range(96):
            px[0, y] = C("k1"); px[1, y] = C("k1")
    if "r" in end:
        for y in range(96):
            px[TS - 1, y] = C("k1"); px[TS - 2, y] = C("k1")
    return [s.crop((0, k * TS, TS, (k + 1) * TS)) for k in range(3)]


def build_tileset(path):
    ids, n = tile_ids()
    cols = 10
    rows = (n + cols - 1) // cols
    sheet = img(cols * TS, rows * TS)
    tiles = {}
    for i, f in enumerate(FLOORS):
        tiles[ids[("floor", f)]] = floor_tile(f, i * 7 + 3)
    for m in range(16):
        tiles[ids[("cap", m)]] = cap_tile(m)
    for th in THEMES:
        for end in ENDS:
            for k, t in enumerate(face_tiles(th, end)):
                tiles[ids[("face", th, end, k)]] = t
    for i, t in tiles.items():
        sheet.alpha_composite(t, ((i % cols) * TS, (i // cols) * TS))
    sheet.save(path)
    return ids, n, cols


# ============================================================ 가구·소품
# 그림마다 (그림, 충돌 상자들(그림 왼쪽 위 기준), 밑으로 지나가기, 층, 종류)
PRODUCT = {
    "snack": [hexc("f04a3c"), hexc("ffd23e"), hexc("3cb4f0"), hexc("f08a2c"), hexc("9ad04a")],
    "drinks": [hexc("2f7fd8"), hexc("e8443c"), hexc("3fc27a"), hexc("ffd23e"), hexc("f5f5f5")],
    "household": [hexc("f5f5f5"), hexc("b394e6"), hexc("6fb0f2"), hexc("f5a0c0"), hexc("ffe27a")],
    "pet": [hexc("f0b060"), hexc("e56a9a"), hexc("8fd16a"), hexc("c98a4a"), hexc("6fb0f2")],
}


def shelf(theme, w=96, h=80, seed=1):
    """곤돌라 진열대: 윗면 + 앞면 선반 3단에 상품"""
    rnd = random.Random(seed)
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    base, light, dark = NEON[theme]
    rect(im, x0, y0, w, 10, C("s4"))                 # 윗면
    rect(im, x0, y0, w, 2, C("s5"))
    rect(im, x0, y0 + 10, w, h - 10, C("s2"))        # 앞면 몸통
    shelf_h = (h - 22) // 3
    for i in range(3):
        sy = y0 + 12 + i * shelf_h
        rect(im, x0 + 2, sy, w - 4, shelf_h - 3, C("s1"))   # 선반 안 그늘
        x = x0 + 3
        while x < x0 + w - 5:
            pw = rnd.choice((5, 6, 7, 8))
            ph = shelf_h - 5 - rnd.choice((0, 1, 2))
            col = rnd.choice(PRODUCT[theme])
            rect(im, x, sy + (shelf_h - 3 - ph), pw, ph, col)
            rect(im, x, sy + (shelf_h - 3 - ph), 1, ph, tuple(min(255, c + 40) for c in col[:3]) + (255,))
            x += pw + 1
        rect(im, x0, sy + shelf_h - 3, w, 3, C("s4"))        # 선반 판
        rect(im, x0 + 4, sy + shelf_h - 3, w - 8, 1, base)   # 가격표 띠 (구역 색)
    rect(im, x0, y0 + h - 10, w, 10, dark)                  # 아래 받침 (구역 색)
    rect(im, x0, y0 + h - 10, w, 2, base)
    return outline(im), [[0, h - 24, w, 22]], False, "objects", "furniture"


def produce_bin(fruit, w=64, h=48):
    """나무 상자 진열대 + 과일 더미"""
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    rect(im, x0, y0 + 16, w, h - 16, C("o2"))
    for y in range(y0 + 20, y0 + h, 7):
        rect(im, x0, y, w, 1, C("o0"))
    rect(im, x0, y0 + 16, w, 3, C("o3"))
    cols = {"apple": (C("r1"), C("r2")), "orange": (hexc("f08a2c"), hexc("ffb45e")),
            "banana": (C("y2"), C("y3")), "melon": (hexc("3c7a28"), hexc("5aa83e")),
            "grape": (C("l1"), C("l2")), "cabbage": (hexc("8fd16a"), hexc("bfe89a"))}
    dk, lt = cols[fruit]
    rnd = random.Random(hash(fruit) % 97)
    if fruit == "melon":
        for cx in (16, 40):
            ellipse(im, x0 + cx, y0 + 12, 13, 11, dk)
            for k in range(-8, 9, 5):
                rect(im, x0 + cx + k, y0 + 3, 1, 18, lt)
            ellipse(im, x0 + cx - 4, y0 + 8, 3, 2, (255, 255, 255, 180))
    elif fruit == "banana":
        for i in range(5):
            bx = x0 + 6 + i * 11
            for t in range(14):
                rect(im, bx + t // 3, y0 + 4 + t, 5, 1, lt if t < 10 else dk)
            put(im, bx, y0 + 4, C("o0"))
    else:
        r = 5 if fruit != "grape" else 3
        for row in range(3):
            for i in range(w // (2 * r + 1)):
                cx = x0 + r + 1 + i * (2 * r + 1) + (row % 2) * r
                cy = y0 + 16 - row * (r + 1)
                if cx > x0 + w - r:
                    continue
                ellipse(im, cx, cy, r, r, dk if rnd.random() < 0.5 else lt)
                put(im, int(cx - r / 2), int(cy - r / 2), (255, 255, 255, 220))
    return outline(im), [[0, h - 22, w, 20]], False, "objects", "furniture"


def fridge(w=64, h=96, seed=1):
    """유리문 음료 냉장고 (벽에 붙여 세운다)"""
    rnd = random.Random(seed)
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    rect(im, x0, y0, w, h, C("s5"))
    rect(im, x0, y0, w, 10, hexc("2f7fd8"))     # 위 광고판 띠 (그림만)
    rect(im, x0 + 3, y0 + 3, w - 6, 4, hexc("6fb0f2"))
    for door in range(2):
        dx = x0 + 3 + door * (w // 2 - 1)
        dw = w // 2 - 4
        rect(im, dx, y0 + 13, dw, h - 22, hexc("bfe2f5"))
        for row in range(5):
            sy = y0 + 16 + row * 14
            x = dx + 2
            while x < dx + dw - 4:
                col = rnd.choice(PRODUCT["drinks"])
                rect(im, x, sy, 3, 10, col)
                rect(im, x + 1, sy - 2, 1, 2, col)
                x += 5
            rect(im, dx, sy + 10, dw, 1, C("s3"))
        rect(im, dx + 2, y0 + 15, 2, h - 30, (255, 255, 255, 160))     # 유리 반사
        rect(im, dx + dw - 3, y0 + 40, 2, 16, C("s2"))                  # 손잡이
    rect(im, x0, y0 + h - 8, w, 8, C("s3"))
    return outline(im), [[0, h - 26, w, 24]], False, "objects", "furniture"


def checkout(w=112, h=56):
    """계산대: 컨베이어 + 계산기 + 봉투"""
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    rect(im, x0, y0 + 10, w, h - 10, C("s4"))
    rect(im, x0, y0 + 10, w, 12, C("k1"))                     # 컨베이어 벨트 (검은 고무)
    for x in range(x0 + 2, x0 + 70, 6):
        rect(im, x, y0 + 12, 1, 8, C("k2"))
    rect(im, x0, y0 + 22, w, 3, C("s5"))
    rect(im, x0 + 2, y0 + 27, w - 4, h - 33, NEON["front"][0])  # 앞판 (청록)
    rect(im, x0 + 2, y0 + 27, w - 4, 2, NEON["front"][1])
    rect(im, x0, y0 + h - 4, w, 4, C("s2"))
    # 계산기 + 화면
    rect(im, x0 + 78, y0, 26, 18, C("s1"))
    rect(im, x0 + 80, y0 + 2, 22, 8, hexc("3fc27a"))
    rect(im, x0 + 80, y0 + 12, 22, 4, C("s3"))
    for x in range(x0 + 81, x0 + 101, 4):
        put(im, x, y0 + 13, C("s5"))
    # 장바구니 속 물건
    rect(im, x0 + 20, y0 + 6, 10, 8, hexc("f04a3c"))
    rect(im, x0 + 34, y0 + 4, 7, 10, hexc("ffd23e"))
    return outline(im), [[0, h - 30, w, 28]], False, "objects", "furniture"


def cart(w=40, h=36):
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    rect(im, x0 + 2, y0 + 4, w - 8, h - 14, C("s3"))
    for x in range(x0 + 4, x0 + w - 8, 4):
        rect(im, x, y0 + 6, 1, h - 18, C("s2"))
    for y in range(y0 + 8, y0 + h - 12, 4):
        rect(im, x0 + 4, y, w - 12, 1, C("s2"))
    rect(im, x0 + w - 7, y0, 6, 3, NEON["front"][0])          # 손잡이 (청록)
    rect(im, x0 + w - 6, y0 + 2, 2, h - 14, C("s2"))
    for wx in (x0 + 4, x0 + w - 12):
        ellipse(im, wx + 2, y0 + h - 5, 3, 3, C("k1"))
    return outline(im), [[4, h - 10, w - 8, 8]], False, "objects", "furniture"


def cart_rack(w=112, h=44):
    im = img(w + 2, h + 2)
    for i in range(5):
        c, _, _, _, _ = cart()
        im.alpha_composite(c, (i * 17, 2))
    return im, [[0, h - 12, w, 10]], False, "objects", "furniture"


def basket_stack(w=32, h=30):
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    for i in range(4):
        y = y0 + 18 - i * 5
        rect(im, x0 + 2, y, w - 4, 10, hexc("e8443c"))
        rect(im, x0 + 2, y, w - 4, 2, hexc("f07a6e"))
        for x in range(x0 + 5, x0 + w - 4, 4):
            rect(im, x, y + 3, 2, 5, hexc("9c2c26"))
    rect(im, x0 + 6, y0 + 1, w - 12, 2, C("s2"))
    return outline(im), [[2, h - 10, w - 4, 8]], False, "objects", "furniture"


def meat_counter(w=128, h=64):
    """정육·수산 유리 진열장"""
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    rect(im, x0, y0 + 6, w, 30, hexc("d4eefa"))               # 유리
    rect(im, x0, y0 + 6, w, 2, (255, 255, 255, 255))
    for i, x in enumerate(range(x0 + 6, x0 + w - 14, 18)):
        if i % 3 == 2:   # 생선
            ellipse(im, x + 7, y0 + 24, 7, 3, C("s3"))
            put(im, x + 2, y0 + 23, C("k0"))
            rect(im, x + 13, y0 + 22, 2, 4, C("s2"))
        else:            # 고기 덩어리
            ellipse(im, x + 7, y0 + 24, 7, 5, C("r1"))
            ellipse(im, x + 5, y0 + 23, 3, 2, C("p3"))
        rect(im, x + 2, y0 + 31, 10, 2, (255, 255, 255, 255))   # 가격표
    rect(im, x0 + 2, y0 + 10, 3, 20, (255, 255, 255, 170))
    rect(im, x0, y0 + 36, w, h - 36, C("s5"))
    rect(im, x0, y0 + 36, w, 4, NEON["meat"][0])
    rect(im, x0, y0 + h - 6, w, 6, C("s3"))
    return outline(im), [[0, h - 28, w, 26]], False, "objects", "furniture"


def boxes_stack(w=64, h=72, seed=1):
    rnd = random.Random(seed)
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    rows = [(0, h - 26, w // 2, 26), (w // 2, h - 26, w // 2, 26), (6, h - 50, w // 2 + 4, 24), (w // 2 + 2, h - 46, w // 2 - 6, 20), (14, h - 70, w // 2, 20)]
    for (bx, by, bw, bh) in rows:
        if by < 0:
            continue
        tone = rnd.choice((C("o2"), C("o3"), C("w4")))
        rect(im, x0 + bx, y0 + by, bw - 1, bh - 1, tone)
        rect(im, x0 + bx, y0 + by, bw - 1, 4, C("o4"))
        rect(im, x0 + bx + bw // 2 - 2, y0 + by, 4, bh - 1, C("c3"))      # 테이프
        rect(im, x0 + bx + 3, y0 + by + bh - 9, 8, 5, (255, 255, 255, 255))  # 송장
    return outline(im), [[0, h - 28, w, 26]], False, "objects", "furniture"


def pallet(w=96, h=64):
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    rect(im, x0, y0 + h - 12, w, 12, C("o1"))
    for x in range(x0, x0 + w, 16):
        rect(im, x, y0 + h - 12, 10, 3, C("o3"))
    rect(im, x0 + 4, y0 + 8, w - 8, h - 20, hexc("cfe6f2"))   # 비닐로 싼 상자
    for y in range(y0 + 10, y0 + h - 14, 9):
        rect(im, x0 + 4, y, w - 8, 1, (255, 255, 255, 255))
    for i in range(4):
        rect(im, x0 + 8 + i * 21, y0 + 14, 18, h - 30, C("o3") if i % 2 else C("o2"))
    rect(im, x0 + 4, y0 + 8, w - 8, 3, (255, 255, 255, 200))
    return outline(im), [[0, h - 26, w, 24]], False, "objects", "furniture"


def forklift(w=72, h=68):
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    rect(im, x0 + 18, y0 + 20, 46, 34, C("y2"))      # 몸통 (노랑)
    rect(im, x0 + 18, y0 + 20, 46, 4, C("y3"))
    rect(im, x0 + 28, y0 + 4, 3, 22, C("k1"))         # 지붕 기둥
    rect(im, x0 + 54, y0 + 4, 3, 22, C("k1"))
    rect(im, x0 + 26, y0 + 2, 34, 4, C("k1"))
    rect(im, x0 + 34, y0 + 26, 16, 10, C("k1"))       # 의자
    rect(im, x0 + 4, y0 + 10, 4, 48, C("s1"))         # 마스트
    rect(im, x0 + 12, y0 + 10, 4, 48, C("s1"))
    rect(im, x0, y0 + 56, 30, 3, C("s2"))             # 포크
    for wx in (x0 + 26, x0 + 54):
        ellipse(im, wx, y0 + h - 8, 7, 7, C("k0"))
        ellipse(im, wx, y0 + h - 8, 3, 3, C("s3"))
    return outline(im), [[0, h - 22, w, 20]], False, "objects", "furniture"


def metal_rack(w=96, h=88, frosty=False, seed=1):
    """창고·냉동창고 철제 선반 (상자 / 얼음 상자)"""
    rnd = random.Random(seed)
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    post = C("b1") if not frosty else C("s3")
    for x in (x0, x0 + w - 4):
        rect(im, x, y0, 4, h, post)
    for i in range(3):
        sy = y0 + 6 + i * 27
        rect(im, x0, sy + 20, w, 4, hexc("f08a2c") if not frosty else C("s4"))   # 선반 (주황 빔)
        x = x0 + 6
        while x < x0 + w - 18:
            bw = rnd.choice((16, 20, 24))
            if frosty:
                rect(im, x, sy + 6, bw - 2, 14, C("b4"))
                rect(im, x, sy + 6, bw - 2, 3, (255, 255, 255, 255))
                rect(im, x + 3, sy + 12, bw - 8, 3, rnd.choice((C("b2"), C("r2"), C("y2"))))
            else:
                rect(im, x, sy + 4, bw - 2, 16, rnd.choice((C("o2"), C("o3"), C("w4"))))
                rect(im, x, sy + 4, bw - 2, 3, C("o4"))
            x += bw
    if frosty:
        for _ in range(30):
            put(im, x0 + rnd.randrange(w), y0 + rnd.randrange(h - 10), (255, 255, 255, 255))
    return outline(im), [[0, h - 24, w, 22]], False, "objects", "furniture"


def locker(w=64, h=88):
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    for i in range(3):
        lx = x0 + i * 21
        rect(im, lx, y0, 20, h, C("b2") if i != 1 else C("b1"))
        rect(im, lx, y0, 20, 3, C("b3"))
        for y in range(y0 + 8, y0 + 20, 3):
            rect(im, lx + 5, y, 10, 1, C("b0"))
        rect(im, lx + 15, y0 + 40, 2, 8, C("s4"))
    return outline(im), [[0, h - 22, w, 20]], False, "objects", "furniture"


def desk_cctv(w=96, h=72):
    """직원실 책상 + CCTV 화면 4개"""
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    rect(im, x0, y0 + 30, w, 14, C("o3"))
    rect(im, x0, y0 + 30, w, 3, C("o4"))
    rect(im, x0 + 2, y0 + 44, w - 4, h - 44, C("o1"))
    for i in range(4):
        mx = x0 + 6 + (i % 2) * 42
        my = y0 + 2 + (i // 2) * 14
        rect(im, mx, my, 38, 13, C("k0"))
        rect(im, mx + 1, my + 1, 36, 11, hexc("3a6a56"))
        rect(im, mx + 3, my + 3 + i % 3, 12, 2, hexc("8fd16a"))
        put(im, mx + 33, my + 2, C("r2"))
    rect(im, x0 + 30, y0 + 34, 30, 6, C("s2"))     # 키보드
    return outline(im), [[0, h - 30, w, 28]], False, "objects", "furniture"


def safe(w=40, h=44):
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    rect(im, x0, y0, w, h, C("s1"))
    rect(im, x0, y0, w, 4, C("s2"))
    rect(im, x0 + 4, y0 + 8, w - 8, h - 14, C("s2"))
    ellipse(im, x0 + 20, y0 + 24, 7, 7, C("s3"))
    ellipse(im, x0 + 20, y0 + 24, 3, 3, C("y2"))
    rect(im, x0 + 30, y0 + 18, 3, 12, C("y2"))
    return outline(im), [[0, h - 20, w, 18]], False, "objects", "furniture"


def water_cooler(w=26, h=56):
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    ellipse(im, x0 + 13, y0 + 9, 10, 9, hexc("6fb0f2"))
    rect(im, x0 + 4, y0 + 8, 18, 6, hexc("6fb0f2"))
    ellipse(im, x0 + 9, y0 + 6, 3, 2, (255, 255, 255, 200))
    rect(im, x0 + 2, y0 + 18, 22, h - 18, C("s5"))
    rect(im, x0 + 8, y0 + 26, 4, 4, C("r1")); rect(im, x0 + 14, y0 + 26, 4, 4, C("b1"))
    rect(im, x0 + 2, y0 + h - 4, 22, 4, C("s3"))
    return outline(im), [[0, h - 14, w, 12]], False, "objects", "furniture"


def petfood_bags(w=56, h=44, seed=1):
    rnd = random.Random(seed)
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    for i, (bx, by) in enumerate(((0, 14), (20, 10), (36, 16), (10, 0))):
        col = rnd.choice(PRODUCT["pet"])
        rect(im, x0 + bx, y0 + by, 20, 28, col)
        rect(im, x0 + bx, y0 + by, 20, 4, tuple(min(255, c + 40) for c in col[:3]) + (255,))
        ellipse(im, x0 + bx + 10, y0 + by + 16, 5, 5, (255, 255, 255, 255))   # 동물 얼굴 그림 자리
        put(im, x0 + bx + 8, y0 + by + 15, C("k0")); put(im, x0 + bx + 12, y0 + by + 15, C("k0"))
    return outline(im), [[0, h - 18, w, 16]], False, "objects", "furniture"


def seed_sack(w=40, h=44):
    """해바라기씨 대용량 포대 (반려동물 코너)"""
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    rect(im, x0 + 2, y0 + 8, w - 4, h - 8, C("c3"))
    rect(im, x0 + 6, y0 + 2, w - 12, 8, C("c3"))
    rect(im, x0 + 8, y0, w - 16, 3, C("c2"))
    ellipse(im, x0 + 20, y0 + 26, 11, 11, C("y2"))      # 해바라기 그림
    ellipse(im, x0 + 20, y0 + 26, 5, 5, C("o0"))
    rect(im, x0 + 2, y0 + h - 4, w - 4, 4, C("c1"))
    return outline(im), [[0, h - 16, w, 14]], False, "objects", "furniture"


def zone_sign(theme, w=64, h=26):
    """구역 표지판 (벽에 거는 그림, 글자 없음): 구역 색 판 + 하얀 아이콘"""
    im = img(w + 2, h + 2)
    x0, y0 = 1, 1
    base, light, dark = NEON[theme]
    rect(im, x0, y0, w, h, base)
    rect(im, x0, y0, w, 3, light)
    rect(im, x0, y0 + h - 3, w, 3, dark)
    W = (255, 255, 255, 255)
    cx, cy = x0 + w // 2, y0 + h // 2
    if theme == "produce":      # 사과
        ellipse(im, cx, cy + 1, 7, 7, W); rect(im, cx, cy - 9, 2, 4, W); ellipse(im, cx + 4, cy - 7, 3, 2, W)
    elif theme == "snack":      # 과자 봉지
        rect(im, cx - 6, cy - 7, 12, 15, W)
        for x in range(cx - 6, cx + 6, 2):
            put(im, x, cy - 8, W); put(im, x + 1, cy + 8, W)
    elif theme == "drinks":     # 병
        rect(im, cx - 3, cy - 4, 7, 13, W); rect(im, cx - 1, cy - 9, 3, 5, W)
    elif theme == "household":  # 휴지
        ellipse(im, cx - 4, cy, 5, 7, W); rect(im, cx - 4, cy - 7, 10, 15, W); ellipse(im, cx - 4, cy, 2, 3, base)
    elif theme == "pet":        # 발바닥
        ellipse(im, cx, cy + 3, 6, 5, W)
        for dx, dy in ((-7, -4), (-2, -8), (3, -8), (8, -4)):
            ellipse(im, cx + dx, cy + dy, 2, 2, W)
    elif theme == "meat":       # 생선
        ellipse(im, cx - 2, cy, 9, 5, W)
        for i in range(5):
            rect(im, cx + 7 + i // 2, cy - i, 1, 2 * i + 1, W)
        put(im, cx - 7, cy - 1, base)
    elif theme == "front":      # 장바구니
        rect(im, cx - 8, cy - 2, 16, 9, W); rect(im, cx - 5, cy - 8, 2, 7, W); rect(im, cx + 3, cy - 8, 2, 7, W)
        rect(im, cx - 5, cy - 8, 10, 2, W)
    return outline(im), [], False, "wall_decor", "wall"


def entrance_mat(w=96, h=60):
    im = img(w, h)
    rect(im, 0, 0, w, h, C("k1"))
    rect(im, 3, 3, w - 6, h - 6, C("k2"))
    for y in range(6, h - 6, 4):
        rect(im, 6, y, w - 12, 1, C("k1"))
    return im, [], False, "rugs", "rug"


def floor_line(w, h, color="y2"):
    """창고 바닥 노란 안전선"""
    im = img(w, h)
    rect(im, 0, 0, w, h, C(color))
    return im, [], False, "rugs", "rug"


def front_door(w=64, h=32):
    """자동문 (유리 두 장)"""
    im = img(w, h)
    rect(im, 0, 0, w, h, C("s3"))
    for i in range(2):
        rect(im, 2 + i * 31, 2, 29, h - 4, hexc("bfe2f5"))
        rect(im, 5 + i * 31, 4, 3, h - 8, (255, 255, 255, 200))
    rect(im, 31, 0, 2, h, C("s2"))
    return im, [], False, "wall_decor", "wall"


def wall_clock_mart(w=26, h=26):
    im = img(w + 2, h + 2)
    ellipse(im, 14, 14, 12, 12, C("s5"))
    rect(im, 13, 6, 2, 9, C("k0")); rect(im, 13, 13, 7, 2, C("k0"))
    return outline(im), [], False, "wall_decor", "wall"


def build_props(out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    made = {}
    specs = {
        "shelf_snack": lambda: shelf("snack", seed=3),
        "shelf_snack2": lambda: shelf("snack", seed=11),
        "shelf_household": lambda: shelf("household", seed=5),
        "shelf_household2": lambda: shelf("household", seed=13),
        "shelf_pet": lambda: shelf("pet", seed=7),
        "shelf_drinks": lambda: shelf("drinks", seed=9),
        "bin_apple": lambda: produce_bin("apple"),
        "bin_orange": lambda: produce_bin("orange"),
        "bin_banana": lambda: produce_bin("banana"),
        "bin_melon": lambda: produce_bin("melon"),
        "bin_grape": lambda: produce_bin("grape"),
        "bin_cabbage": lambda: produce_bin("cabbage"),
        "fridge": lambda: fridge(seed=1),
        "fridge2": lambda: fridge(seed=4),
        "checkout": checkout,
        "cart": cart,
        "cart_rack": cart_rack,
        "basket_stack": basket_stack,
        "meat_counter": meat_counter,
        "boxes_stack": lambda: boxes_stack(seed=1),
        "boxes_stack2": lambda: boxes_stack(seed=6),
        "pallet": pallet,
        "forklift": forklift,
        "storage_rack": lambda: metal_rack(seed=2),
        "freezer_rack": lambda: metal_rack(frosty=True, seed=3),
        "freezer_rack2": lambda: metal_rack(frosty=True, seed=8),
        "locker": locker,
        "desk_cctv": desk_cctv,
        "safe": safe,
        "water_cooler": water_cooler,
        "petfood_bags": lambda: petfood_bags(seed=2),
        "seed_sack": seed_sack,
        "entrance_mat": entrance_mat,
        "safety_line_h": lambda: floor_line(256, 4),
        "front_door": front_door,
        "clock": wall_clock_mart,
    }
    for th in ("front", "produce", "snack", "drinks", "household", "pet", "meat"):
        specs[f"sign_{th}"] = (lambda t=th: zone_sign(t))
    for name, fn in specs.items():
        im, colls, walk_under, layer, kind = fn()
        im.save(out_dir / f"{name}.png")
        made[name] = {"w": im.size[0], "h": im.size[1], "colls": colls, "walk_under": walk_under, "layer": layer, "kind": kind}
    return made
