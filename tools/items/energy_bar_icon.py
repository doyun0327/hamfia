"""상점 아이콘 '해씨 에너지바' (16×16, 다른 상점 아이콘처럼 테두리 없는 2~3톤).

assets/common/ui/shop_icons.png 의 8번째 칸(x = 7 × 16)에 그린다. 칸이 없으면 그림을 넓힌다 (여러 번 돌려도 같은 결과).
사용: python tools/items/energy_bar_icon.py
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "house_art"))
import pal  # noqa: E402

SLOT = 7
ATLAS = ROOT / "assets" / "common" / "ui" / "shop_icons.png"
C = {k: pal.rgb(pal.IDX[n]) + (255,) for k, n in {
    "w": "t1", "W": "t2", "h": "t3",     # 포장지 (주황 갈색 / 밝은 / 하이라이트)
    "e": "t0",                           # 끝 주름 (진한 갈색)
    "l": "y4", "L": "y3",                # 가운데 띠지
    "s": "n1", "S": "c3",                # 해바라기씨 (진한 / 줄무늬)
    "z": "y2", "Z": "y1",                # 번개
}.items()}
ART = [
    "................",
    "...........zz...",
    "..........zz....",
    ".........zzzz...",
    "...........zZ...",
    "..........zZ....",
    "................",
    ".e.hhhhhhhhhh.e.",
    "eewWWWllllWWWwee",
    ".ewWWlLssLlWWwe.",
    "eewwwlLsSLlwwwee",
    ".ewwwllssllwwwe.",
    "eewwwwllllwwwwee",
    ".e.wwwwwwwwww.e.",
    "................",
    "................",
]


def main():
    atlas = Image.open(ATLAS).convert("RGBA")
    need = (SLOT + 1) * 16
    if atlas.size[0] < need:
        wide = Image.new("RGBA", (need, 16), (0, 0, 0, 0))
        wide.paste(atlas, (0, 0))
        atlas = wide
    px = atlas.load()
    for y, row in enumerate(ART):
        for x, ch in enumerate(row):
            px[SLOT * 16 + x, y] = C[ch] if ch in C else (0, 0, 0, 0)
    atlas.save(ATLAS)
    print("saved", ATLAS, atlas.size)


if __name__ == "__main__":
    main()
