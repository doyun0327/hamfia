"""1980년대 집 가구 그림 (직접 그림): 검은 자개장·나무 가구·꽃무늬·크림색 가전·연두 부엌.

3/4 탑다운: 윗면(밝음) + 앞면, 빛은 왼쪽 위, 1px 진한 갈색 외곽선 (마트·원룸 가구와 같은 방식).
열리는 가구는 같은 함수로 열린 그림(문 젖힘·서랍 빠짐·뚜껑 열림)도 그린다 → 열어도 같은 가구.
열린 그림은 높이가 같고 폭만 넓다 (HouseProp 이 가운데 맞춤).
출력: assets/chapter1_1980s/map/props/<이름>.png, <이름>_open.png
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "mart"))
import art as A  # noqa: E402

OUT = ROOT / "assets" / "chapter1_1980s" / "map" / "props"
H = A.hexc
INK = H("2a1810")
WAL = (H("5a341f"), H("7a4a2c"), H("3e2414"))       # 진한 나무 (앞면, 윗면, 그늘)
OAK = (H("a86a38"), H("c48a52"), H("7e4c26"))       # 밝은 나무
LAC = (H("1c1614"), H("34282a"), H("0e0a0a"))       # 검은 옻칠
PEARL = [H("f2e6ff"), H("bfe8e4"), H("ffd7e6"), H("e8f2c8")]
BRASS = H("d8b058")
CREAM = (H("f0e2bc"), H("faf0d4"), H("cdbd96"))
MINT = (H("8fbf8a"), H("b2d8a4"), H("6c9a68"))
DARK = H("1e1210")
SHELF = H("3a2418")
FLORAL = (H("c0a070"), H("d8bc88"), H("98784e"))
RED = H("c0443a")


def canvas(w, h):
    return A.img(w + 2, h + 2)


def box(im, x, y, w, h, top_h, col):
    """윗면 + 앞면 상자 (오른쪽 가장자리 그늘)"""
    A.rect(im, x, y, w, top_h, col[1])
    A.rect(im, x, y + top_h, w, h - top_h, col[0])
    A.rect(im, x + w - 3, y + top_h, 3, h - top_h, col[2])
    A.rect(im, x, y + top_h, w, 1, col[2])


def panel(im, x, y, w, h, col):
    A.rect(im, x, y, w, h, col[2])
    A.rect(im, x + 1, y + 1, w - 2, h - 2, col[0])
    A.rect(im, x + 2, y + 2, w - 4, 1, col[1])


def knob(im, x, y):
    A.rect(im, x, y, 2, 3, BRASS)


def legs(im, x, y, w, h, col, n=2):
    xs = [x + 2, x + w - 6] if n == 2 else [x + 2, x + w // 2 - 2, x + w - 6]
    for lx in xs:
        A.rect(im, lx, y, 4, h, col[2])


def inside(im, x, y, w, h, shelves=2):
    A.rect(im, x, y, w, h, DARK)
    for i in range(1, shelves + 1):
        A.rect(im, x, y + i * h // (shelves + 1), w, 2, SHELF)


def swing(im, pad, x0, W, y, h, col, i):
    """양옆으로 젖혀진 문짝"""
    sx = 1 if i == 0 else x0 + W
    A.rect(im, sx, y, pad - 1, h, col[0])
    A.rect(im, sx + 2, y + 3, pad - 5, h - 6, col[1])
    A.rect(im, sx + 3, y + 4, pad - 7, h - 8, col[0])


def done(im):
    return A.outline(im, INK)


def two_doors(im, opened, pad, x0, W, y, h, col, shelves=1, deco=None):
    dw = (W - 12) // 2
    for i in range(2):
        dx = x0 + 4 + i * (dw + 2)
        if opened:
            inside(im, dx, y, dw, h, shelves)
            swing(im, pad, x0, W, y + 2, h - 4, col, i)
        else:
            panel(im, dx, y, dw, h, col)
            if deco:
                deco(im, dx, y, dw, h, i)
            knob(im, dx + (dw - 5 if i == 0 else 3), y + h // 2)


# ---------------------------------------------------------------- 거실 겸 안방
def jagae_wardrobe(opened=False):
    W, Hh = 96, 136
    pad = 20 if opened else 0
    im = canvas(W + 2 * pad, Hh)
    x0 = 1 + pad
    box(im, x0, 1, W, Hh - 8, 10, LAC)
    A.rect(im, x0 + 2, 3, W - 4, 2, H("4a3a3a"))
    legs(im, x0, Hh - 7, W, 8, LAC)
    rnd = random.Random(3)

    def pearl(im, dx, y, dw, h, i):
        A.rect(im, dx + 1, y + 1, dw - 2, h - 2, LAC[0])
        for _ in range(10):                                   # 자개 꽃잎
            px, py = dx + 5 + rnd.randrange(dw - 10), y + 8 + rnd.randrange(h - 20)
            c = rnd.choice(PEARL)
            A.rect(im, px, py, 2, 2, c)
            A.put(im, px + 2, py + 1, c)
            A.put(im, px - 1, py + 1, c)
        A.rect(im, dx + 6, y + 10, dw - 12, 1, PEARL[1])      # 학 날개 줄
        A.rect(im, dx + 6, y + h - 12, dw - 12, 1, PEARL[0])

    two_doors(im, opened, pad, x0, W, 14, Hh - 32, LAC, 2, pearl)
    if opened:                                                # 안에 개켜 둔 이불
        dw = (W - 12) // 2
        A.rect(im, x0 + 7, 36, dw - 6, 8, H("e8a0b0"))
        A.rect(im, x0 + 9 + dw, 36, dw - 6, 8, H("a8c8e8"))
    A.rect(im, x0 + 4, Hh - 16, W - 8, 4, LAC[1])
    return done(im)


def wood_cabinet(opened=False):
    """이불장: 위 열린 칸에 이불 + 아래 문 두 짝"""
    W, Hh = 88, 100
    pad = 16 if opened else 0
    im = canvas(W + 2 * pad, Hh)
    x0 = 1 + pad
    box(im, x0, 1, W, Hh - 6, 9, WAL)
    legs(im, x0, Hh - 5, W, 6, WAL)
    A.rect(im, x0 + 4, 13, W - 10, 30, DARK)
    A.rect(im, x0 + 6, 31, W - 14, 11, H("f4d0a0"))
    A.rect(im, x0 + 6, 21, W - 14, 10, H("e89090"))
    A.rect(im, x0 + 6, 21, W - 14, 2, H("f4b0b0"))

    def inset(im, dx, y, dw, h, i):
        A.rect(im, dx + 4, y + 4, dw - 8, h - 8, WAL[1])
        A.rect(im, dx + 5, y + 5, dw - 10, h - 10, WAL[0])

    two_doors(im, opened, pad, x0, W, 46, Hh - 58, WAL, 1, inset)
    return done(im)


def vanity(opened=False):
    """경대: 둥근 거울 + 낮은 서랍장 + 화장품"""
    W, Hh = 76, 108
    im = canvas(W, Hh)
    x0 = 1
    cx = x0 + W // 2
    A.ellipse(im, cx, 25, 23, 23, OAK[2])
    A.ellipse(im, cx, 25, 19, 19, H("bfe0ee"))
    A.rect(im, cx - 10, 14, 3, 14, H("ffffff", 200))
    A.rect(im, cx - 3, 46, 6, 10, OAK[2])
    box(im, x0, 54, W, 47, 8, OAK)
    for i, c in enumerate((H("e88aa0"), H("8ac0e8"), H("f0d070"))):
        A.rect(im, x0 + 8 + i * 8, 47, 5, 9, c)
    for row in range(2):
        y = 66 + row * 15
        if opened and row == 0:
            A.rect(im, x0 + 5, y, W - 12, 12, DARK)
            A.rect(im, x0 + 3, y + 9, W - 8, 6, OAK[1])        # 빼낸 서랍 앞판
            A.rect(im, cx - 4, y + 11, 8, 2, BRASS)
        else:
            panel(im, x0 + 5, y, W - 12, 12, OAK)
            A.rect(im, cx - 4, y + 5, 8, 2, BRASS)
    legs(im, x0, 101, W, 7, OAK)
    return done(im)


def tv_stand(opened=False):
    """TV 받침장 (위에 작은 브라운관 TV)"""
    W, Hh = 100, 76
    im = canvas(W, Hh)
    x0 = 1
    # TV
    A.rect(im, x0 + 30, 1, 40, 26, H("6a5038"))
    A.rect(im, x0 + 33, 4, 28, 19, H("2a3a3a"))
    A.rect(im, x0 + 35, 6, 8, 3, H("5a7a7a"))
    A.rect(im, x0 + 63, 6, 4, 3, H("c0c0c0"))
    A.rect(im, x0 + 63, 12, 4, 3, H("c0c0c0"))
    A.rect(im, x0 + 42, 0, 1, 2, INK)
    y0 = 22
    box(im, x0, y0, W, Hh - y0 - 5, 8, WAL)
    legs(im, x0, Hh - 5, W, 6, WAL, 3)
    A.rect(im, x0 + 36, y0 + 12, 26, 14, DARK)              # 가운데 비디오 칸
    A.rect(im, x0 + 38, y0 + 18, 22, 6, H("3a3a40"))
    for dx in (x0 + 5, x0 + 67):
        if opened:
            inside(im, dx, y0 + 12, 26, Hh - y0 - 22, 1)
        else:
            panel(im, dx, y0 + 12, 26, Hh - y0 - 22, WAL)
            knob(im, dx + 12, y0 + 24)
    return done(im)


def drawer_chest(opened=False):
    W, Hh = 88, 76
    im = canvas(W, Hh)
    x0 = 1
    box(im, x0, 1, W, Hh - 6, 9, WAL)
    legs(im, x0, Hh - 5, W, 6, WAL)
    A.rect(im, x0 + 10, 2, 22, 6, H("f4f0e4"))              # 위에 레이스 덮개
    for row in range(3):
        y = 14 + row * 18
        if opened and row == 1:
            A.rect(im, x0 + 5, y, W - 12, 15, DARK)
            A.rect(im, x0 + 2, y + 11, W - 6, 7, WAL[1])
            A.rect(im, x0 + W // 2 - 6, y + 13, 12, 3, BRASS)
        else:
            panel(im, x0 + 5, y, W - 12, 15, WAL)
            A.rect(im, x0 + W // 2 - 6, y + 6, 12, 3, BRASS)
    return done(im)


def bandaji(opened=False):
    """반닫이: 앞판 위쪽 반이 열리는 궤 (놋쇠 장식)"""
    W, Hh = 88, 60
    im = canvas(W, Hh)
    x0 = 1
    box(im, x0, 1, W, Hh - 6, 10, WAL)
    legs(im, x0, Hh - 5, W, 6, WAL)
    if opened:                                                # 앞판 위 반을 내려 연 모습
        A.rect(im, x0 + 4, 13, W - 10, 16, DARK)
        A.rect(im, x0 + 8, 22, 20, 6, H("e8c0a0"))
        A.rect(im, x0 + 4, 30, W - 10, 3, WAL[1])
    else:
        A.rect(im, x0 + 4, 28, W - 10, 1, WAL[2])
        A.rect(im, x0 + W // 2 - 5, 14, 10, 14, BRASS)
        A.ellipse(im, x0 + W // 2, 30, 4, 4, BRASS)
    for bx in (x0 + 6, x0 + W - 19):                          # 아래 쇠 장식
        A.rect(im, bx, 36, 12, 12, BRASS)
        A.rect(im, bx + 2, 38, 8, 8, WAL[2])
    return done(im)


def display_cabinet(opened=False):
    """장식장: 위 유리문 안 그릇, 아래 나무 문"""
    W, Hh = 80, 116
    pad = 14 if opened else 0
    im = canvas(W + 2 * pad, Hh)
    x0 = 1 + pad
    box(im, x0, 1, W, Hh - 6, 9, WAL)
    legs(im, x0, Hh - 5, W, 6, WAL)
    A.rect(im, x0 + 4, 13, W - 10, 50, H("cfe4ea"))
    for sy in (29, 45):
        A.rect(im, x0 + 4, sy, W - 10, 2, WAL[2])
    for i, c in enumerate((H("f2f2f2"), H("8ab0e0"), H("f2f2f2"), H("e8c080"))):
        A.ellipse(im, x0 + 12 + i * 16, 24, 5, 4, c)
        A.rect(im, x0 + 9 + i * 16, 36, 8, 8, c)
        A.rect(im, x0 + 10 + i * 16, 52, 6, 10, c)
    A.rect(im, x0 + W // 2 - 2, 13, 2, 50, WAL[0])
    A.rect(im, x0 + 7, 16, 2, 40, H("ffffff", 170))
    two_doors(im, opened, pad, x0, W, 67, Hh - 79, WAL, 1)
    return done(im)


def low_table():
    """둥근 앉은뱅이 상 (밥상)"""
    im = canvas(76, 40)
    for lx in (12, 62):
        A.rect(im, lx, 22, 4, 16, OAK[2])
    A.rect(im, 36, 26, 4, 12, OAK[2])
    A.ellipse(im, 39, 15, 37, 14, OAK[2])
    A.ellipse(im, 39, 13, 36, 12, OAK[1])
    A.ellipse(im, 39, 13, 30, 9, OAK[0])
    A.ellipse(im, 30, 10, 9, 3, H("d8a868"))
    return done(im)


def cushion(col):
    im = canvas(28, 18)
    light = tuple(min(255, c + 40) for c in col[:3]) + (255,)
    A.rect(im, 2, 2, 24, 14, col)
    A.rect(im, 2, 2, 24, 3, light)
    A.rect(im, 12, 7, 4, 4, H("f0d070"))
    return done(im)


def sofa():
    """꽃무늬 3인 소파 (나무 팔걸이)"""
    W, Hh = 140, 76
    im = canvas(W, Hh)
    x0 = 1
    A.rect(im, x0 + 8, 2, W - 16, 30, FLORAL[1])
    A.rect(im, x0 + 8, 30, W - 16, 26, FLORAL[0])
    cw = (W - 20) // 3
    for i in range(3):
        A.rect(im, x0 + 10 + i * cw, 33, cw - 2, 20, FLORAL[1])
        A.rect(im, x0 + 10 + i * cw, 51, cw - 2, 2, FLORAL[2])
    rnd = random.Random(5)
    for _ in range(46):
        px, py = x0 + 10 + rnd.randrange(W - 22), 4 + rnd.randrange(48)
        A.rect(im, px, py, 2, 2, rnd.choice((RED, H("8a5a3a"), H("6a8a4a"))))
    for ax in (x0, x0 + W - 12):
        A.rect(im, ax, 20, 12, 38, WAL[0])
        A.rect(im, ax, 20, 12, 4, WAL[1])
    A.rect(im, x0 + 4, 56, W - 8, 8, WAL[0])
    legs(im, x0 + 4, 64, W - 8, 10, WAL)
    return done(im)


def sofa_back():
    """같은 꽃무늬 소파를 뒤에서 본 모습 (TV 를 바라보게 러그 아래에 둔다, 인간의 집 거실처럼)"""
    W, Hh = 140, 64
    im = canvas(W, Hh)
    x0 = 1
    A.rect(im, x0 + 8, 2, W - 16, 14, FLORAL[1])                 # 앉는 곳 (멀리)
    A.rect(im, x0 + 8, 14, W - 16, 36, FLORAL[0])                # 등받이 뒷면
    A.rect(im, x0 + 8, 14, W - 16, 3, FLORAL[1])
    rnd = random.Random(6)
    for _ in range(40):
        px, py = x0 + 10 + rnd.randrange(W - 22), 4 + rnd.randrange(44)
        A.rect(im, px, py, 2, 2, rnd.choice((RED, H("8a5a3a"), H("6a8a4a"))))
    for ax in (x0, x0 + W - 12):
        A.rect(im, ax, 6, 12, 44, WAL[0])
        A.rect(im, ax, 6, 12, 4, WAL[1])
    A.rect(im, x0 + 4, 48, W - 8, 6, WAL[0])
    legs(im, x0 + 4, 54, W - 8, 9, WAL)
    return done(im)


def fan():
    im = canvas(32, 60)
    A.rect(im, 14, 30, 4, 22, CREAM[2])
    A.ellipse(im, 16, 54, 11, 5, CREAM[0])
    A.ellipse(im, 16, 16, 15, 15, H("8ab8d8"))
    A.ellipse(im, 16, 16, 12, 12, H("d8eef8"))
    for a in range(0, 360, 120):
        r = math.radians(a)
        A.ellipse(im, int(16 + 6 * math.cos(r)), int(16 + 6 * math.sin(r)), 4, 3, H("6aa0c8"))
    A.ellipse(im, 16, 16, 3, 3, CREAM[0])
    return done(im)


def plant():
    im = canvas(36, 54)
    rnd = random.Random(9)
    for _ in range(16):
        ang = rnd.uniform(-2.7, -0.45)
        L = rnd.randrange(12, 24)
        for t in range(L):
            x, y = int(17 + t * math.cos(ang) * 0.9), int(31 + t * math.sin(ang))
            A.rect(im, x, y, 3, 2, H("4a8a3a") if t % 3 else H("6aaa4a"))
    A.rect(im, 9, 33, 18, 18, H("b86a3a"))
    A.rect(im, 7, 31, 22, 4, H("d08850"))
    return done(im)


def bedding():
    """개켜 쌓은 이부자리"""
    im = canvas(64, 40)
    for i, c in enumerate((H("e8a0b0"), H("f4e0a0"), H("a8c8e8"))):
        y = 26 - i * 10
        light = tuple(min(255, v + 30) for v in c[:3]) + (255,)
        A.rect(im, 2, y, 60, 12, c)
        A.rect(im, 2, y, 60, 2, light)
        for x in range(6, 58, 9):
            A.rect(im, x, y + 6, 3, 3, RED)
    return done(im)


# ---------------------------------------------------------------- 주방
def cupboard(opened=False):
    """찬장: 위 유리문 그릇장 + 아래 나무 문"""
    W, Hh = 80, 112
    pad = 14 if opened else 0
    im = canvas(W + 2 * pad, Hh)
    x0 = 1 + pad
    box(im, x0, 1, W, Hh - 6, 9, OAK)
    legs(im, x0, Hh - 5, W, 6, OAK)
    A.rect(im, x0 + 4, 13, W - 10, 46, H("d8ecee"))
    A.rect(im, x0 + 4, 35, W - 10, 2, OAK[2])
    for i in range(4):
        A.ellipse(im, x0 + 12 + i * 16, 27, 6, 4, H("f6f6f6"))
        A.rect(im, x0 + 8 + i * 16, 45, 9, 12, H("c87a50") if i % 2 else H("f0d070"))
    A.rect(im, x0 + W // 2 - 2, 13, 2, 46, OAK[0])
    two_doors(im, opened, pad, x0, W, 63, Hh - 75, OAK, 1)
    return done(im)


def fridge(opened=False):
    """크림색 2도어 냉장고 (열면 오른쪽으로 문이 열림)"""
    W, Hh = 58, 106
    pad = 13 if opened else 0
    im = canvas(W + 2 * pad, Hh)
    x0 = 1 + pad
    A.rect(im, x0 + 2, 1, W - 4, 6, CREAM[1])
    A.rect(im, x0, 5, W, Hh - 10, CREAM[0])
    A.rect(im, x0 + W - 4, 6, 4, Hh - 12, CREAM[2])
    if opened:
        A.rect(im, x0 + 4, 8, W - 10, Hh - 18, H("eaf2f2"))
        for sy in (34, 58, 80):
            A.rect(im, x0 + 4, sy, W - 10, 2, H("b8c8c8"))
        A.rect(im, x0 + 8, 62, 10, 16, H("e8a040"))
        A.rect(im, x0 + 26, 40, 12, 16, H("8ac08a"))
        A.rect(im, x0 + 10, 18, 16, 12, H("f4f4f4"))
        A.rect(im, x0 + W, 8, 2 * pad - 1, Hh - 18, CREAM[0])    # 오른쪽으로 연 문
        A.rect(im, x0 + W + 3, 14, 2 * pad - 7, Hh - 30, CREAM[1])
    else:
        A.rect(im, x0 + 2, 34, W - 6, 2, CREAM[2])
        A.rect(im, x0 + W - 12, 14, 3, 14, H("b8b8c0"))
        A.rect(im, x0 + W - 12, 44, 3, 20, H("b8b8c0"))
        A.rect(im, x0 + 8, 42, 8, 6, RED)                     # 자석 메모
    A.rect(im, x0, Hh - 6, W, 5, H("8a8a90"))
    return done(im)


def sink(opened=False):
    """연두 싱크대 + 스테인리스 개수대 + 가스레인지"""
    W, Hh = 100, 76
    im = canvas(W, Hh)
    x0 = 1
    A.rect(im, x0, 1, W, 12, H("c8ccd0"))
    A.rect(im, x0 + 8, 3, 40, 8, H("8a9098"))
    A.rect(im, x0 + 26, 1, 3, 5, H("a8b0b8"))
    A.rect(im, x0 + 58, 3, 34, 8, H("3a3a40"))
    A.ellipse(im, x0 + 67, 7, 5, 3, H("1a1a1a"))
    A.ellipse(im, x0 + 84, 7, 5, 3, H("1a1a1a"))
    A.rect(im, x0, 13, W, Hh - 19, MINT[0])
    A.rect(im, x0 + W - 3, 13, 3, Hh - 19, MINT[2])
    A.rect(im, x0, 13, W, 1, MINT[2])
    for i in range(3):
        dx = x0 + 4 + i * 31
        if opened and i < 2:
            inside(im, dx, 18, 28, Hh - 30, 1)
        else:
            A.rect(im, dx, 18, 28, Hh - 30, MINT[2])
            A.rect(im, dx + 1, 19, 26, Hh - 32, MINT[0])
            A.rect(im, dx + 2, 20, 24, 1, MINT[1])
            A.rect(im, dx + 12, 24, 4, 2, H("e8e8e8"))
    A.rect(im, x0, Hh - 6, W, 5, H("5a7a58"))
    return done(im)


# ---------------------------------------------------------------- 화장실
def bathtub():
    W, Hh = 128, 72
    im = canvas(W, Hh)
    A.rect(im, 2, 8, W - 4, Hh - 20, CREAM[0])
    A.rect(im, W - 3, 10, 3, Hh - 22, CREAM[2])
    A.ellipse(im, W // 2, 17, W // 2 - 3, 12, CREAM[1])
    A.ellipse(im, W // 2, 18, W // 2 - 10, 8, H("bfe0ea"))
    A.rect(im, 30, 14, 20, 2, H("e4f4f8"))
    for fx in (10, W - 16):
        A.rect(im, fx, Hh - 12, 6, 12, H("8a6a3a"))
    A.rect(im, 14, 1, 3, 12, H("a8b0b8"))
    return done(im)


def toilet():
    im = canvas(44, 64)
    A.rect(im, 6, 1, 32, 22, CREAM[0])
    A.rect(im, 6, 1, 32, 4, CREAM[1])
    A.rect(im, 14, 48, 16, 14, CREAM[2])
    A.ellipse(im, 22, 38, 18, 12, CREAM[0])
    A.ellipse(im, 22, 36, 13, 8, CREAM[1])
    A.ellipse(im, 22, 36, 9, 5, H("bfe0ea"))
    return done(im)


def washbasin():
    im = canvas(40, 60)
    A.rect(im, 15, 18, 10, 38, CREAM[2])
    A.rect(im, 16, 18, 4, 38, CREAM[0])
    A.rect(im, 9, 54, 22, 5, CREAM[2])
    A.ellipse(im, 20, 12, 18, 9, CREAM[0])
    A.ellipse(im, 20, 11, 13, 5, H("bfe0ea"))
    A.rect(im, 18, 1, 4, 6, H("a8b0b8"))
    return done(im)


# ---------------------------------------------------------------- 벽 장식
def wall_clock():
    im = canvas(28, 64)
    A.rect(im, 2, 2, 24, 60, WAL[0])
    A.rect(im, 2, 2, 24, 4, WAL[1])
    A.ellipse(im, 14, 16, 9, 9, CREAM[1])
    A.rect(im, 13, 9, 2, 8, INK)
    A.rect(im, 13, 15, 6, 2, INK)
    A.rect(im, 8, 30, 12, 28, DARK)
    A.rect(im, 13, 30, 2, 18, BRASS)
    A.ellipse(im, 14, 49, 4, 4, BRASS)
    return done(im)


def calendar():
    im = canvas(30, 40)
    A.rect(im, 2, 2, 26, 36, H("f8f4ea"))
    A.rect(im, 2, 2, 26, 10, RED)
    for r in range(4):
        for c in range(5):
            A.rect(im, 5 + c * 5, 15 + r * 5, 3, 3, RED if (r * 5 + c) % 7 == 6 else H("8a8a8a"))
    return done(im)


def window_curtain():
    im = canvas(76, 52)
    A.rect(im, 10, 6, 56, 40, H("bfe0f0"))
    A.rect(im, 14, 10, 10, 2, H("e8f6fc"))
    A.rect(im, 37, 6, 2, 40, WAL[0])
    A.rect(im, 10, 25, 56, 2, WAL[0])
    A.rect(im, 8, 4, 60, 3, WAL[0])
    A.rect(im, 8, 45, 60, 3, WAL[0])
    for sx in (2, 56):                                        # 꽃무늬 커튼
        A.rect(im, sx, 2, 18, 48, H("f0d8b8"))
        A.rect(im, sx + (16 if sx == 2 else 0), 2, 2, 48, H("d8b890"))
        for y in range(6, 46, 8):
            A.rect(im, sx + 4 + (y // 8 % 2) * 6, y, 3, 3, RED)
    A.rect(im, 0, 1, 76, 2, OAK[2])
    return done(im)


def wall_frame():
    im = canvas(40, 32)
    A.rect(im, 2, 2, 36, 28, OAK[2])
    A.rect(im, 5, 5, 30, 22, H("9ac8e0"))
    A.rect(im, 5, 18, 30, 9, H("6aa04a"))
    A.ellipse(im, 28, 10, 4, 4, H("f0d070"))
    return done(im)


def floral_rug(w=208, h=120):
    """거실 러그: 크림 바탕 + 빨간 테두리 + 꽃무늬"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    dark, cream, gold, green = H("701e1c"), H("f0deba"), H("d6a854"), H("5c8246")
    for y in range(h):
        for x in range(w):
            e = min(x, y, w - 1 - x, h - 1 - y)
            px[x, y] = dark if e == 0 else (RED if (e < 7 and (x + y) % 6) else gold if e < 9 else cream)
    rnd = random.Random(7)
    for _ in range(26):
        cx, cy = rnd.randrange(16, w - 16), rnd.randrange(14, h - 14)
        for dx, dy in ((0, -2), (2, 0), (0, 2), (-2, 0)):
            px[cx + dx, cy + dy] = RED
        px[cx, cy] = gold
        px[cx + 3, cy + 3] = green
    cx, cy = w // 2, h // 2
    for r in range(18):
        for a in range(0, 360, 6):
            if r in (16, 17) or (r < 10 and a % 36 == 0):
                px[int(cx + r * math.cos(math.radians(a)) * 1.6), int(cy + r * math.sin(math.radians(a)))] = RED
    return im


# 이름 → (그리기, 종류, 열림 있음, 충돌 높이)
SPECS = {
    "jagae_wardrobe": (jagae_wardrobe, "furniture", True, 26),
    "wood_cabinet": (wood_cabinet, "furniture", True, 24),
    "vanity": (vanity, "furniture", True, 20),
    "tv_stand": (tv_stand, "furniture", True, 22),
    "drawer_chest": (drawer_chest, "furniture", True, 22),
    "bandaji": (bandaji, "furniture", True, 22),
    "display_cabinet": (display_cabinet, "furniture", True, 24),
    "low_table": (low_table, "furniture", False, 14),
    "cushion_red": (lambda: cushion(RED), "rug", False, 0),
    "cushion_blue": (lambda: cushion(H("4a7ab0")), "rug", False, 0),
    
    "sofa_back": (sofa_back, "furniture", False, 24),
    "fan": (fan, "furniture", False, 12),
    "plant": (plant, "furniture", False, 14),
    "bedding": (bedding, "furniture", False, 18),
    "cupboard": (cupboard, "furniture", True, 24),
    "fridge": (fridge, "furniture", True, 24),
    "sink": (sink, "furniture", True, 24),
    "bathtub": (bathtub, "furniture", False, 26),
    "toilet": (toilet, "furniture", False, 20),
    "washbasin": (washbasin, "furniture", False, 12),
    "wall_clock": (wall_clock, "wall", False, 0),
    "calendar": (calendar, "wall", False, 0),
    "window_curtain": (window_curtain, "wall", False, 0),
    "wall_frame": (wall_frame, "wall", False, 0),
    "rug_floral": (floral_rug, "rug", False, 0),
}


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    info = {}
    for name, (fn, kind, has_open, coll_h) in SPECS.items():
        im = fn()
        im.save(OUT / f"{name}.png")
        info[name] = {"w": im.size[0], "h": im.size[1], "kind": kind, "coll_h": coll_h, "open": None}
        if has_open:
            op = fn(opened=True)
            assert op.size[1] == im.size[1], name
            op.save(OUT / f"{name}_open.png")
            info[name]["open"] = f"{name}_open"
            info[name]["open_pad"] = (op.size[0] - im.size[0]) // 2
    return info


if __name__ == "__main__":
    for k, v in build().items():
        print(k, v["w"], v["h"], v["open"])
