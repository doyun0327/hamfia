"""해바라기씨(해씨) 그림: 사용자가 준 그림 두 장을 게임 크기로 줄인다 (2026-12-09).

입력: build/seed_src/seed1.png (검은 씨 = 보통 해씨), build/seed_src/seed2.png (갈색·금색 씨 = 황금 해씨)
출력: assets/sprites/items/sunflower_seed.png  (CELL_W×CELL_H 칸 2개 가로: 0 = 보통, 1 = 황금)
줄이는 법: 원본 덩어리마다 가장 많은 색 (tools/cat_walk8.py shrink 와 같은 방법) → 원본처럼 진한 테두리 1px, 칸 아래 가운데 정렬.
사용: python tools/items/seed_from_art.py
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import cat_walk8 as W  # noqa: E402

SRC = ROOT / "build" / "seed_src"
OUT = ROOT / "assets" / "sprites" / "items" / "sunflower_seed.png"
CELL_W, CELL_H = 12, 17
TARGET_H = 15          # 테두리 1px 를 두르면 17 (더 작으면 줄무늬가 뭉개진다)
INK = (26, 16, 16, 255)  # 원본의 진한 테두리 색


def cut(path):
    im = Image.open(path).convert("RGBA")
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255) if a >= 128 else (0, 0, 0, 0)
    return im.crop(im.getbbox())


def outline(img):
    w, h = img.size
    out = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    out.alpha_composite(img, (1, 1))
    src = out.copy().load()
    px = out.load()
    for y in range(h + 2):
        for x in range(w + 2):
            if src[x, y][3]:
                continue
            if any(0 <= x + dx < w + 2 and 0 <= y + dy < h + 2 and src[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = INK
    return out


def main():
    arts = [cut(SRC / "seed1.png"), cut(SRC / "seed2.png")]
    sheet = Image.new("RGBA", (CELL_W * 2, CELL_H), (0, 0, 0, 0))
    for i, art in enumerate(arts):
        k = TARGET_H / art.size[1]
        pal = W.palette_of([art])
        small, _ = W.shrink(art, k, pal)
        small = outline(small)
        x = i * CELL_W + (CELL_W - small.size[0]) // 2
        sheet.alpha_composite(small, (x, CELL_H - small.size[1]))
    sheet.save(OUT)
    print("saved", OUT, [a.size for a in arts])


if __name__ == "__main__":
    main()
