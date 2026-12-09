"""챕터 2 전설 보물 '황금 저금통' 아이콘 (44×36, 다른 물건 아이콘과 같은 납작한 그림체).

사용: python tools/items/piggy_bank.py  →  assets/chapter2_house/items/piggy_bank.png
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "house_art"))
import pal  # noqa: E402

W, H = 44, 36
C = {n: pal.rgb(pal.IDX[n]) + (255,) for n in ("out", "y0", "y1", "y2", "y3", "y4", "p1", "p2", "n0")}


def ell(x, y, cx, cy, rx, ry):
    return ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2


def main():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = im.load()

    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            px[x, y] = C[c]

    body = set()
    # 몸통 (옆으로 누운 타원) + 다리 4개 + 귀 + 코 + 꼬리
    for y in range(H):
        for x in range(W):
            if ell(x, y, 21, 19, 16.5, 11.5) <= 1.0:
                body.add((x, y))
    for lx in (10, 16, 26, 32):
        for y in range(28, 34):
            for x in range(lx, lx + 4):
                body.add((x, y))
    for x, y in [(11, 6), (12, 6), (11, 7), (12, 7), (13, 7), (11, 8), (12, 8), (13, 8), (14, 8)]:
        body.add((x, y))
    for y in range(14, 24):          # 코 (왼쪽)
        for x in range(1, 6):
            if ell(x, y, 4.5, 19, 4.0, 5.0) <= 1.0:
                body.add((x, y))
    for (x, y) in body:
        k = ell(x, y, 17, 13, 22, 16)
        c = "y3" if k < 0.10 else "y2" if k < 0.40 else "y1" if k < 0.85 else "y0"
        if y >= 29:
            c = "y0"
        put(x, y, c)
    # 코 끝 (진한 금 + 콧구멍)
    for y in range(15, 23):
        for x in range(1, 4):
            if (x, y) in body:
                put(x, y, "y1")
    put(2, 17, "y0"); put(2, 20, "y0")
    # 눈, 볼
    put(9, 15, "out"); put(9, 16, "out")
    put(10, 20, "p2"); put(11, 20, "p2")
    # 등 위 동전 구멍
    for x in range(19, 26):
        put(x, 9, "out")
    for x in range(20, 25):
        put(x, 10, "y1")
    # 꼬리 (오른쪽 돌돌)
    for x, y in [(37, 16), (38, 15), (39, 14), (40, 14), (41, 15), (41, 16), (40, 17), (39, 17)]:
        put(x, y, "y1")
        body.add((x, y))
    # 반짝이
    for x, y in [(14, 11), (15, 11), (14, 12)]:
        put(x, y, "y4")
    # 외곽선
    add = []
    for y in range(H):
        for x in range(W):
            if px[x, y][3]:
                continue
            if any(0 <= x + dx < W and 0 <= y + dy < H and px[x + dx, y + dy][3] and px[x + dx, y + dy] != C["out"]
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                add.append((x, y))
    for p in add:
        px[p] = C["out"]
    sys.path.insert(0, str(ROOT / "tools"))
    import asset_paths
    out = asset_paths.item_png("piggy_bank")
    im.save(out)
    print("saved", out)


if __name__ == "__main__":
    main()
