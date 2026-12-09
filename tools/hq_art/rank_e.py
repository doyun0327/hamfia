"""본부 E등급 그림 「작은 비밀 아지트」 (168×100, hq_rank_f.png 와 같은 팔레트·크기).

사용: python3 tools/hq_art/rank_e.py  → assets/common/ui/hq_rank_e.png
종이상자(F)에서 한 단계 자란 모습: 나무 과일상자 집 + 병뚜껑 빨간 지붕 + 깡통 굴뚝 + 등불 + 도적단 깃발.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "one_room"))
from item_sprites import Canvas, hexc  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "common" / "ui" / "hq_rank_e.png"

INK = hexc("3a2b2e")
DARK = hexc("3e2a2a")
GROUND = hexc("5a3a34")
WOOD = hexc("b88a5c")
WOOD_L = hexc("d1a873")
WOOD_D = hexc("9a6b45")
SEAM = hexc("7a5236")
ROOF = hexc("c04a48")
ROOF_L = hexc("e27a62")
PAPER = hexc("efe6d6")
GLASS = hexc("f7e2a6")
CURTAIN = hexc("f5c4c4")
GOLD = hexc("ecc874")
SEED = hexc("d1a24a")
TIN = hexc("c2b3a2")
TIN_D = hexc("ddd0bd")


def draw():
    c = Canvas(168, 100)
    c.ellipse(84, 93, 70, 6, GROUND)                    # 바닥 그림자
    # 나무 상자 몸통 (가로 판자)
    c.rect(30, 46, 136, 90, WOOD)
    for i, y in enumerate(range(46, 91, 9)):
        c.rect(30, y, 136, y + 1, WOOD_L if i % 2 == 0 else WOOD_D)
        c.rect(30, y + 8, 136, y + 8, SEAM)
        for x in (36, 128):
            c.px(x, y + 4, SEAM)                         # 못
    c.rect(30, 46, 34, 90, SEAM)                          # 모서리 기둥
    c.rect(132, 46, 136, 90, SEAM)
    # 병뚜껑 지붕 (삼각형 + 비늘 줄)
    for y in range(16, 48):
        half = int((y - 14) * 2.0)
        c.rect(83 - half, y, 83 + half, y, ROOF)
    for y in range(22, 46, 6):
        half = int((y - 14) * 2.0)
        for x in range(83 - half + 2, 83 + half - 1, 6):
            c.rect(x, y, x + 2, y + 1, ROOF_L)
    c.rect(18, 46, 148, 47, INK)                          # 처마
    # 깡통 굴뚝
    c.rect(108, 18, 118, 34, TIN)
    c.rect(108, 18, 118, 20, TIN_D)
    c.rect(110, 23, 116, 23, TIN_D)
    # 간판 + 문 + 등불
    c.rect(64, 50, 102, 57, PAPER)
    c.ellipse(69, 53.5, 2.5, 2.5, SEED)
    for x in range(74, 99, 4):
        c.rect(x, 53, x + 2, 54, ROOF)
    c.ellipse(83, 70, 11, 10, SEAM)                       # 문틀
    c.rect(72, 70, 94, 90, SEAM)
    c.ellipse(83, 71, 8.5, 8, DARK)                       # 문
    c.rect(75, 71, 91, 90, DARK)
    c.rect(98, 64, 101, 66, SEAM)                         # 등불 고리
    c.rect(97, 67, 102, 73, GOLD)
    c.rect(98, 68, 101, 72, GLASS)
    # 창문 둘
    for x0 in (42, 110):
        c.rect(x0, 58, x0 + 15, 71, SEAM)
        c.rect(x0 + 2, 60, x0 + 13, 69, GLASS)
        c.rect(x0 + 2, 60, x0 + 4, 69, CURTAIN)
        c.rect(x0 + 11, 60, x0 + 13, 69, CURTAIN)
        c.rect(x0 + 7, 60, x0 + 8, 69, SEAM)
        c.rect(x0 + 2, 64, x0 + 13, 65, SEAM)
    # 문 앞 돌계단
    c.rect(74, 90, 92, 92, TIN)
    # 깃발
    c.rect(146, 4, 147, 46, SEAM)
    c.rect(148, 4, 163, 13, ROOF)
    c.rect(148, 4, 163, 5, ROOF_L)
    c.ellipse(155, 9, 2.5, 2.5, SEED)
    # 해바라기씨 더미
    for x, y in ((10, 86), (15, 84), (20, 86), (13, 88), (18, 89), (24, 88)):
        c.ellipse(x, y, 2.5, 1.6, DARK)
        c.px(x, y - 1, PAPER)
    c.outline(INK)
    return c


if __name__ == "__main__":
    draw().save(OUT)
    print("saved", OUT)
