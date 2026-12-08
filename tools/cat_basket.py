"""고양이 등에 메는 바구니 + 멜빵 (햄스터를 잡으면 나타남, 사용자 참고 그림 기반).
※ 2026-12-08 B안: 지금 게임은 tools/cat_basket_small.gd 가 만든 작은 바구니(24×26)를 쓴다. 이 파일을 다시 돌리면 큰 바구니로 돌아가므로, 돌린 뒤에는 cat_basket_small.gd 를 다시 돌린다.

출력 (assets/sprites/cat/):
  cat_basket_back.png   36×40  바구니 손잡이 + 안쪽(어두운 입구). 잡힌 햄스터보다 뒤에 그린다.
  cat_basket_front.png  36×40  바구니 앞 테두리 + 엮은 몸통. 햄스터 아랫몸을 가린다.
  cat_harness_4dir.png  704×288  고양이 시트와 같은 칸(88×72)에 멜빵 끈·버클만 그린 덧그림.
  cat_basket.json       칸마다 바구니 위치 {"anchors": [[x, y] × 32], "behind": [행별 bool]}
                         (x, y) = 칸 안에서 바구니 그림 밑변 가운데. behind = 고양이 그림 뒤에 그릴지 (정면).

바구니 그림 안 좌표: 밑변 가운데 = (18, 40). 햄스터는 (HAM_Y 부터 RIM_Y) 아래가 앞 테두리에 가려진다.
사용: python tools/cat_basket.py   (tools/cat_sheet.py 로 고양이 시트를 만든 다음)
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "house_art"))
import pal  # noqa: E402

OUT = ROOT / "assets" / "sprites" / "cat"
CW, CH = 88, 72
BW, BH = 36, 40
RIM_Y = 26          # 앞 테두리 윗줄 (바구니 그림 안)
HAM_Y = RIM_Y - 18  # 잡힌 햄스터 그림(32칸) 윗변: 얼굴까지 테두리 위로 보인다

C = {n: pal.rgb(pal.IDX[n]) + (255,) for n in ("out", "o0", "o1", "o2", "o3", "o4", "n1", "n0", "t0", "t1", "t2", "y0", "y1", "y2", "y3")}
LINE = C["n0"]


def img(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def ell(x, y, cx, cy, rx, ry):
    return ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2


def outline(im, color=LINE):
    """불투명 칸 바깥 테두리 1px"""
    w, h = im.size
    px = im.load()
    add = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] and px[nx, ny] != color:
                    add.append((x, y))
                    break
    for p in add:
        px[p] = color


def basket_back():
    im = img(BW, BH)
    px = im.load()
    # 손잡이: 위로 둥근 고리 (두께 2, 감은 무늬)
    for y in range(BH):
        for x in range(BW):
            if y > RIM_Y:
                continue
            o = ell(x, y, 18, RIM_Y + 1, 17.5, RIM_Y - 0.5)
            i = ell(x, y, 18, RIM_Y + 1, 14.6, RIM_Y - 3.2)
            if o <= 1.0 and i > 1.0:
                band = (x + y) // 2 % 2
                px[x, y] = C["o4"] if band else C["o3"]
    # 안쪽 입구 (어두운 타원 윗반쪽 + 뒤 테두리)
    for y in range(RIM_Y - 4, RIM_Y + 3):
        for x in range(BW):
            e = ell(x, y, 18, RIM_Y + 0.5, 17.0, 4.0)
            if e <= 1.0:
                inner = ell(x, y, 18, RIM_Y + 0.8, 15.0, 2.8)
                px[x, y] = C["n1"] if inner <= 1.0 else C["o2"]
    outline(im)
    return im


def basket_front():
    im = img(BW, BH)
    px = im.load()
    top, bot = RIM_Y + 1, BH - 2
    for y in range(top, bot + 1):
        k = (y - top) / (bot - top)
        half = 17.0 - 3.0 * k * k          # 아래로 갈수록 살짝 좁게
        for x in range(BW):
            dx = x + 0.5 - 18
            if abs(dx) > half:
                continue
            row = (y - top - 2) // 3
            if y - top < 3:                 # 앞 테두리 (굵게 감은 줄)
                c = C["o4"] if (x // 2) % 2 == 0 else C["o3"]
                if y - top == 2:
                    c = C["o2"]
            elif (y - top - 2) % 3 == 0:    # 엮은 줄 사이 그늘
                c = C["o1"]
            else:
                brick = (x + (2 if row % 2 else 0)) // 4 % 2
                c = C["o3"] if brick else C["o4"]
                if (y - top - 2) % 3 == 2:
                    c = C["o2"] if brick else C["o3"]
            if abs(dx) > half - 1.6:        # 양옆 둥근 그늘
                c = C["o1"] if c in (C["o2"], C["o1"]) else C["o2"]
            px[x, y] = c
    # 앞 테두리가 입구 타원 아랫부분을 덮도록 위로 살짝 둥글게
    for x in range(BW):
        for y in range(RIM_Y - 2, top):
            e = ell(x, y, 18, RIM_Y + 0.5, 17.0, 4.0)
            if e <= 1.0 and y >= RIM_Y + 0.5 - 4.0 * (1 - ((x + 0.5 - 18) / 17.0) ** 2) ** 0.5 + 3.2:
                px[x, y] = C["o4"] if (x // 2) % 2 == 0 else C["o3"]
    outline(im)
    return im


# --- 멜빵 ----------------------------------------------------------------------

def opaque(cell, x, y):
    return 0 <= x < CW and 0 <= y < CH and cell[x, y][3] > 0


def col_top(cell, x):
    for y in range(CH):
        if opaque(cell, x, y):
            return y
    return None


def strap_v(out, cell, x0, y_from, y_to, buckle_y=None):
    """세로 끈 (폭 3: 그늘 / 밝은 / 그늘) — 고양이 그림이 있는 칸에만"""
    for y in range(y_from, y_to + 1):
        for i, c in enumerate((C["t0"], C["t1"], C["t0"])):
            x = x0 + i
            if opaque(cell, x, y) and cell[x, y][:3] != LINE[:3] and cell[x, y][:3] != C["out"][:3]:
                out[x, y] = c
    if buckle_y is not None:
        buckle(out, cell, x0 - 1, buckle_y)


def strap_h(out, cell, y0, x_from, x_to, buckle_x=None):
    """가로 끈 (높이 3)"""
    for x in range(x_from, x_to + 1):
        for i, c in enumerate((C["t1"], C["t1"], C["t0"])):
            y = y0 + i
            if opaque(cell, x, y) and cell[x, y][:3] != LINE[:3] and cell[x, y][:3] != C["out"][:3]:
                out[x, y] = c
    if buckle_x is not None:
        buckle(out, cell, buckle_x, y0 - 1)


def buckle(out, cell, x0, y0):
    """금색 네모 버클 5×5 (가운데 구멍은 끈 색)"""
    for dy in range(5):
        for dx in range(5):
            x, y = x0 + dx, y0 + dy
            if not opaque(cell, x, y):
                continue
            edge = dx in (0, 4) or dy in (0, 4)
            if edge:
                out[x, y] = C["y0"] if (dx == 4 or dy == 4) else C["y2"]
            elif dx == 2 and dy in (1, 2, 3):
                out[x, y] = C["y1"]


def rows_span(cell, y):
    xs = [x for x in range(CW) if opaque(cell, x, y)]
    return (min(xs), max(xs)) if xs else None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    basket_back().save(OUT / "cat_basket_back.png")
    basket_front().save(OUT / "cat_basket_front.png")

    sheet = Image.open(OUT / "cat_4dir.png").convert("RGBA")
    harness = img(CW * 8, CH * 4)
    anchors = []
    for row in range(4):
        for col in range(8):
            cell_im = sheet.crop((col * CW, row * CH, col * CW + CW, row * CH + CH))
            cell = cell_im.load()
            out_im = img(CW, CH)
            out = out_im.load()
            if row in (2, 3):
                # 옆모습: 가슴·배 두 줄 세로 끈 + 버클, 바구니는 두 끈 사이 등 위
                flip = row == 3
                fx = (lambda x: CW - 1 - x - 2) if flip else (lambda x: x)
                xa, xb = fx(30), fx(50)
                for xs, by in ((xa, 44), (xb, 46)):
                    top = col_top(cell, xs + 1) or 30
                    strap_v(out, cell, xs, top, 58, by)
                mid = (xa + xb) // 2 + 1
                anchors.append([mid, (col_top(cell, mid) or 30) + 5])
            elif row == 0:
                # 정면: 목 아래 가슴 끈 + 양어깨 끈, 바구니는 머리 뒤 (귀 위로 햄스터가 보인다)
                span = rows_span(cell, 43)
                if span:
                    strap_h(out, cell, 43, span[0], span[1], 42)
                top = col_top(cell, 44) or 10
                anchors.append([44, top + 8])
            else:
                # 뒷모습: 어깨 가로 끈 + 등 세로 끈, 바구니는 등 가운데
                top = col_top(cell, 44) or 10
                span = rows_span(cell, top + 26)
                if span:
                    strap_h(out, cell, top + 26, span[0], span[1], None)
                strap_v(out, cell, 43, top + 20, top + 44, None)
                anchors.append([44, top + 46])
            harness.paste(out_im, (col * CW, row * CH))
    harness.save(OUT / "cat_harness_4dir.png")
    (OUT / "cat_basket.json").write_text(json.dumps({
        "anchors": anchors,
        "behind": [True, False, False, False],
        "rim_y": RIM_Y,
        "ham_y": HAM_Y,
        "size": [BW, BH],
    }), encoding="utf-8")
    print("ok", len(anchors))


if __name__ == "__main__":
    main()
