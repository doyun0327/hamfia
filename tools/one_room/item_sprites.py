"""챕터 1(자취생의 원룸) 물건 임시 그림. 표준 라이브러리만 쓴다 (Pillow 없이 PNG 를 직접 쓴다).

사용: python3 tools/one_room/item_sprites.py  → asset_paths.item_png(<id>) (챕터별 items 또는 common/items)

도형(사각형·타원)으로 채운 뒤 바깥 1px 외곽선을 자동으로 두른다. 정식 그림이 나오면 같은 이름으로 바꾼다.
"""
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = None   # 물건마다 asset_paths.item_png(id) (챕터별 폴더)
OUTLINE = (58, 36, 34, 255)


def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.p = [[(0, 0, 0, 0)] * w for _ in range(h)]

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[y][x] = c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                    self.px(x, y, c)

    def outline(self, c=OUTLINE):
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if self.p[y][x][3]:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.w and 0 <= ny < self.h and self.p[ny][nx][3] and self.p[ny][nx] != c:
                        add.append((x, y))
                        break
        for x, y in add:
            self.p[y][x] = c

    def save(self, path):
        raw = b"".join(b"\x00" + b"".join(struct.pack("4B", *c) for c in row) for row in self.p)

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 6, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
        path.write_bytes(png)


def hairpin():
    """리본 달린 똑딱 핀: 양쪽 나비 날개(삼각) + 가운데 매듭 + 아래 금속 핀"""
    c = Canvas(22, 16)
    pink, light, dark = hexc("f28aa6"), hexc("fbc3d1"), hexc("c45b7c")
    c.rect(4, 12, 19, 13, hexc("b9b2c4"))         # 금속 핀
    c.rect(4, 12, 19, 12, hexc("e4e0ec"))
    for i in range(7):                            # 왼쪽 날개 (가운데로 좁아짐)
        c.rect(2 + i, 2 + i // 2, 2 + i, 11 - i // 2, pink)
    for i in range(7):                            # 오른쪽 날개
        c.rect(19 - i, 2 + i // 2, 19 - i, 11 - i // 2, pink)
    c.rect(3, 3, 5, 5, light)
    c.rect(16, 3, 18, 5, light)
    c.rect(3, 9, 6, 10, dark)
    c.rect(15, 9, 18, 10, dark)
    c.rect(9, 4, 12, 9, dark)                     # 매듭
    c.rect(10, 5, 11, 6, light)
    c.outline()
    return c


def coin():
    c = Canvas(16, 16)
    c.ellipse(8, 8, 6.5, 6.5, hexc("d9a43a"))
    c.ellipse(8, 8, 5, 5, hexc("f3c95a"))
    c.ellipse(6.5, 6.5, 1.8, 1.8, hexc("fff0b0"))
    c.rect(7, 5, 8, 10, hexc("c48a26"))           # 새김
    c.outline()
    return c


def wallet():
    c = Canvas(28, 22)
    c.rect(2, 4, 25, 19, hexc("8a5a3c"))
    c.rect(2, 4, 25, 6, hexc("a8734e"))
    c.rect(3, 7, 4, 15, hexc("a8734e"))           # 왼쪽 반사광
    c.rect(3, 17, 24, 18, hexc("6c432c"))
    c.rect(16, 9, 25, 14, hexc("6c432c"))         # 똑딱이 덮개
    c.rect(19, 11, 21, 12, hexc("e8c860"))        # 똑딱이
    c.rect(5, 1, 14, 4, hexc("e9e2c8"))           # 튀어나온 지폐
    c.rect(6, 2, 13, 2, hexc("9bc49a"))
    c.outline()
    return c


def mug():
    c = Canvas(22, 22)
    body, light, dark = hexc("eef2f6"), hexc("ffffff"), hexc("b9c4d0")
    c.rect(3, 4, 15, 19, body)
    c.rect(3, 17, 15, 19, dark)
    c.rect(4, 5, 5, 15, light)
    c.ellipse(9, 4, 6.5, 2, hexc("7a4a32"))       # 커피
    c.rect(16, 8, 19, 9, body)                    # 손잡이
    c.rect(18, 8, 19, 15, body)
    c.rect(16, 14, 19, 15, body)
    c.rect(7, 9, 11, 12, hexc("e86a6a"))          # 하트 무늬 대신 빨간 띠
    c.outline()
    return c


def remote():
    c = Canvas(14, 28)
    c.rect(3, 2, 10, 25, hexc("3c3f4a"))
    c.rect(4, 3, 9, 24, hexc("50545f"))
    c.rect(5, 4, 8, 6, hexc("e05a4e"))            # 전원 버튼
    for y in (9, 12, 15, 18):
        c.rect(5, y, 5, y, hexc("cfd6df"))
        c.rect(8, y, 8, y, hexc("cfd6df"))
    c.rect(5, 21, 8, 22, hexc("7fb2e0"))
    c.outline()
    return c


def snack_box():
    """해바라기씨 과자 상자: 앞면 그림(씨앗 셋) + 줄무늬 띠 + 리본 손잡이"""
    c = Canvas(36, 30)
    c.rect(3, 9, 32, 27, hexc("e9a04a"))          # 앞면
    c.rect(3, 4, 32, 9, hexc("f6c36f"))           # 뚜껑
    c.rect(3, 4, 32, 4, hexc("fde2a6"))
    c.rect(3, 25, 32, 27, hexc("c27a30"))
    c.rect(3, 9, 32, 10, hexc("c27a30"))          # 뚜껑 그림자
    for x in range(5, 32, 4):                     # 줄무늬 띠
        c.rect(x, 22, x + 1, 23, hexc("fff1d6"))
    c.rect(8, 12, 27, 20, hexc("fff1d6"))         # 그림 칸
    for cx in (12, 18, 24):                       # 해바라기씨 셋
        c.ellipse(cx, 16, 2.2, 3.2, hexc("3e2a2a"))
        c.rect(cx - 1, 14, cx - 1, 17, hexc("efe6d6"))
    c.rect(15, 1, 20, 4, hexc("e05a4e"))          # 리본 손잡이
    c.rect(16, 1, 17, 2, hexc("f59a8e"))
    c.outline()
    return c


def small_bag():
    c = Canvas(34, 32)
    body, light, dark = hexc("6f86c8"), hexc("97aae0"), hexc("4d62a0")
    c.rect(9, 3, 24, 4, dark)                     # 손잡이
    c.rect(9, 3, 10, 11, dark)
    c.rect(23, 3, 24, 11, dark)
    c.rect(3, 10, 30, 29, body)
    c.rect(3, 10, 30, 13, light)
    c.rect(4, 14, 5, 25, light)                   # 왼쪽 반사광
    c.rect(3, 20, 30, 20, dark)                   # 바느질 선
    c.rect(3, 27, 30, 29, dark)
    c.rect(14, 15, 19, 19, hexc("e8c860"))        # 잠금쇠
    c.rect(16, 16, 17, 18, hexc("b8902e"))
    c.outline()
    return c


def gold_watch():
    c = Canvas(32, 36)
    band, band_l = hexc("c9952a"), hexc("e8bb4a")
    for y0, y1 in ((1, 9), (26, 34)):             # 금속 줄 (마디)
        c.rect(11, y0, 20, y1, band)
        for y in range(y0, y1 + 1, 3):
            c.rect(11, y, 20, y, band_l)
    c.ellipse(16, 18, 10.5, 10.5, hexc("d9a43a"))  # 금 테두리
    c.ellipse(16, 18, 8.5, 8.5, hexc("fff6dc"))     # 문자판
    c.ellipse(16, 18, 8.5, 8.5, hexc("fff6dc"))
    for x, y in ((16, 11), (16, 25), (9, 18), (23, 18)):
        c.px(x, y, hexc("8a6a2a"))
    c.rect(16, 13, 16, 18, hexc("3a2a22"))         # 시침·분침
    c.rect(16, 18, 20, 18, hexc("3a2a22"))
    c.rect(27, 16, 28, 19, band)                    # 용두
    c.ellipse(12, 13, 2, 1.4, hexc("ffffff"))       # 반짝
    c.outline()
    return c


SPRITES = {
    "hairpin": hairpin, "coin": coin, "wallet": wallet, "mug": mug, "remote": remote,
    "snack_box": snack_box, "small_bag": small_bag, "gold_watch": gold_watch,
}

if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import asset_paths
    for name, fn in SPRITES.items():
        im = fn()
        out = asset_paths.item_png(name)
        out.parent.mkdir(parents=True, exist_ok=True)
        im.save(out)
        print(name, im.w, im.h)
