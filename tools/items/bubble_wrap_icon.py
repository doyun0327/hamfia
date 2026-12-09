"""상점 아이콘 '뽁뽁이 갑옷' (16×16, 테두리 없는 2~3톤): 살짝 기운 투명한 파란 뽁뽁이 판 + 동그란 공기방울.

assets/common/ui/shop_icons.png 의 9번째 칸(x = 8 × 16)에 그린다. 칸이 없으면 그림을 넓힌다 (여러 번 돌려도 같은 결과).
사용: python tools/items/bubble_wrap_icon.py
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "house_art"))
import pal  # noqa: E402

SLOT = 8
ATLAS = ROOT / "assets" / "common" / "ui" / "shop_icons.png"
C = {k: pal.rgb(pal.IDX[n]) + (255,) for k, n in {
    "s": "b2", "S": "b1",          # 판 (밝은 / 그늘)
    "o": "b4", "O": "s5",          # 공기방울 / 반짝
    "d": "b0",                     # 판 아래 그늘
}.items()}
ART = [
    "................",
    "................",
    "....ssssssssss..",
    "...sooOssooOsss.",
    "...soooSsoooSss.",
    "..ssSSSssSSSsss.",
    "..sooOssooOssoO.",
    "..soooSsoooSsoo.",
    ".ssSSSssSSSssSS.",
    ".sooOssooOssoOs.",
    ".soooSsoooSsoos.",
    ".sSSSssSSSssSSs.",
    ".ssssssssssssss.",
    ".dddddddddddddd.",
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
