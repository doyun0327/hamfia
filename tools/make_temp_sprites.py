"""임시 인게임 햄스터 스프라이트 생성기 (Phase 1 크기 비교용).

고해상도 대장 그림(assets/common/characters/thief_*.png)을 24px / 32px 높이로 줄이고,
머리카락·귀의 갈색만 다른 털색으로 바꿔 동료 후보 임시 그림을 만든다.
정식 스프라이트가 나오면 assets/common/hamster/temp/ 는 통째로 교체한다.

사용: python tools/make_temp_sprites.py
"""
import colorsys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "common" / "characters"
OUT = ROOT / "assets" / "common" / "hamster" / "temp"
SIZES = (24, 32)

# 동료 임시 털색: id -> (바탕 그림, 털 기준 RGB)
FOLLOWER_FURS = {
    "golden": ("girl", (214, 150, 62)),
    "white":  ("boy",  (232, 228, 224)),
    "gray":   ("girl", (150, 150, 158)),
    "black":  ("boy",  (70, 64, 66)),
    "cream":  ("girl", (236, 206, 160)),
    "cocoa":  ("boy",  (140, 92, 64)),
    "orange": ("girl", (222, 120, 60)),
    "silver": ("boy",  (190, 194, 206)),
    "choco":  ("girl", (96, 60, 44)),
}


def downscale(img: Image.Image, height: int) -> Image.Image:
    w = round(img.width * height / img.height)
    small = img.convert("RGBa").resize((w, height), Image.Resampling.BOX).convert("RGBA")
    # 픽셀 아트답게 알파를 0/255로 끊는다
    px = small.load()
    for y in range(small.height):
        for x in range(small.width):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255 if a >= 110 else 0)
    return small


def is_fur(r: int, g: int, b: int) -> tuple[bool, float]:
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    hue = h * 360
    return (8 <= hue <= 45 and s >= 0.25 and 0.30 <= v <= 0.82), v


def recolor(img: Image.Image, base: tuple[int, int, int]) -> Image.Image:
    out = img.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            fur, v = is_fur(r, g, b)
            if fur:
                f = v / 0.55  # 원래 밝기 차이(그림자/하이라이트)를 유지
                px[x, y] = tuple(max(0, min(255, round(c * f))) for c in base) + (255,)
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    bases = {k: Image.open(SRC / f"thief_{k}.png").convert("RGBA") for k in ("girl", "boy")}
    for size in SIZES:
        small = {k: downscale(v, size) for k, v in bases.items()}
        for k, im in small.items():
            im.save(OUT / f"leader_{k}_{size}.png")
        for fur_id, (base_key, rgb) in FOLLOWER_FURS.items():
            recolor(small[base_key], rgb).save(OUT / f"{fur_id}_{size}.png")
    print("written:", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
