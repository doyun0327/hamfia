"""바구니 멘 고양이 8방향 걷기 시트 (사용자가 준 바구니 걷기 그림 한 장, 5방향 × 5칸, 2026-12-09 두 번째 판).

입력: build/cat_src/carry_v4/cat_carry_sheet.webp (배경 투명, 바구니는 비어 있음, 2026-12-09 네 번째 판)
  줄 = 정면 · 앞 비스듬히(왼쪽 아래) · 옆(왼쪽) · 뒤 비스듬히(왼쪽 위) · 뒷모습, 칸 = 서 있기 + 걷기 4칸
  바구니 없는 시트(tools/cat_walk8.py)와 같은 배율로 줄인다
출력 (assets/sprites/cat/):
  cat_carry_8dir.png        고양이 + 바구니 (햄스터보다 뒤) 128×96 칸, 8행 × 9열 (걷기 0~4 = 원본 5칸, 대기 5~8)
  cat_carry_front_8dir.png  햄스터 머리보다 앞에 그릴 칸 (옆·뒤: 바구니 몸통, 정면: 고양이 머리)
  cat_carry.json            {"cell", "foot", "heads": 행마다 열마다 [x, y] (반 크기 머리 왼쪽 위, 발밑 기준),
                             "head_dir_row": 행마다 햄스터 시트 방향 행, "head_rows", "head_scale"}
바구니 자리는 칸마다 바구니(밀짚색) 칸을 찾아 정한다: 옆·뒤는 몸통 윗줄(테두리) 바로 위로 머리가 나오고,
정면은 바구니가 머리 뒤라 손잡이 고리 안에 머리가 보이고 고양이 머리가 그 앞을 가린다.
행: down, up, left, right, down_left, down_right, up_left, up_right (오른쪽은 왼쪽 그림 좌우 반전)
사용: python tools/cat_carry8.py
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import cat_walk8 as W  # noqa: E402

OUT = ROOT / "assets" / "sprites" / "cat"
SHEET = "cat_carry_sheet"
SRC = ROOT / "build" / "cat_src" / "carry_v4"
CW, CH = 128, 96      # 바구니 멘 옆모습(꼬리 포함 약 85px)이 잘리지 않게
FOOT = (64, 93)
HEAD_ROWS = 18          # 햄스터 시트에서 쓸 윗줄 (반 크기면 9줄)
HEAD_W, HEAD_H = 16, 9
SHOW = 8                # 머리(9줄)가 테두리·고양이 머리 위로 보이는 줄 수 (얼굴까지 보이게)
HEAD_DIR = {"up": 1}
WALK_N = 5              # 걷기 칸 = 원본 5칸 전부 (순서대로)
COLS = WALK_N + 4       # + 대기 4칸    # 뒷모습이면 햄스터도 뒷모습, 나머지는 정면


def is_wicker(c):
    r, g, b, a = c
    return a and r > g > b and r - b >= 45 and g - b >= 20 and 110 < W.luma(c) < 225


BASKET_H = 22           # 바구니(손잡이 꼭대기 ~ 밑바닥) 높이 넉넉히


def basket_points(px):
    """밀짚색 칸 덩어리 중 가장 위에 있는 큰 덩어리 = 바구니 (멜빵·귀 같은 비슷한 색은 따로 떨어져 있거나 더 아래)"""
    seen = set()
    best = None
    for y in range(CH):
        for x in range(CW):
            if (x, y) in seen or not is_wicker(px[x, y]):
                continue
            comp, st = [], [(x, y)]
            seen.add((x, y))
            while st:
                cx, cy = st.pop()
                comp.append((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        n = (cx + dx, cy + dy)
                        if 0 <= n[0] < CW and 0 <= n[1] < CH and n not in seen and is_wicker(px[n[0], n[1]]):
                            seen.add(n)
                            st.append(n)
            if len(comp) >= 40 and (best is None or min(p[1] for p in comp) < min(p[1] for p in best)):
                best = comp
    assert best, "basket not found"
    return best


HOLE = (90, 58, 52, 255)


def fill_basket_hole(cell):
    """바구니 안쪽이 투명하게 그려져 있어 바닥이 비친다: 바구니 칸 범위 안에서 밖과 이어지지 않은 투명 칸을 어두운 안쪽 색으로"""
    px = cell.load()
    pts = basket_points(px)
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    outside = set()
    st = [(x, y) for x in range(CW) for y in (0, CH - 1)] + [(x, y) for y in range(CH) for x in (0, CW - 1)]
    while st:
        x, y = st.pop()
        if (x, y) in outside or not (0 <= x < CW and 0 <= y < CH) or px[x, y][3]:
            continue
        outside.add((x, y))
        st.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if not px[x, y][3] and (x, y) not in outside:
                px[x, y] = HOLE


def place_head(cell, front_view):
    """(머리 왼쪽 위, 앞 가림 그림)"""
    px = cell.load()
    pts = basket_points(px)
    occ = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    op = occ.load()
    if front_view:
        top = min(y for _, y in pts)
        xs = [x for x, y in pts if y <= top + 3]
        cx = (min(xs) + max(xs) + 1) / 2
        hx = round(cx - HEAD_W / 2)
        # 고양이 머리 꼭대기(손잡이 아래 첫 털 칸) 위로 얼굴이 나오게
        cat_top = min(y for y in range(CH) for x in range(hx, hx + HEAD_W)
                      if px[x, y][3] and not is_wicker(px[x, y]) and W.luma(px[x, y]) > 140)
        hy = cat_top - SHOW
        # 고양이 머리(밀짚색 아닌 칸)가 햄스터 앞
        for y in range(hy - 1, hy + HEAD_H + 2):
            for x in range(hx - 2, hx + HEAD_W + 2):
                if 0 <= x < CW and 0 <= y < CH and px[x, y][3] and not is_wicker(px[x, y]):
                    op[x, y] = px[x, y]
        return (hx, hy), occ
    top = min(y for _, y in pts)
    rows = {}
    for x, y in pts:
        if y < top + BASKET_H:          # 아래로 이어진 멜빵은 빼고 바구니만
            rows.setdefault(y, []).append(x)
    widest = max(max(v) - min(v) for v in rows.values())
    rim = min(y for y, v in rows.items() if max(v) - min(v) >= 0.6 * widest)
    xs = rows[rim]
    cx = (min(xs) + max(xs) + 1) / 2
    hx, hy = round(cx - HEAD_W / 2), rim - SHOW
    # 테두리부터 아래(바구니 몸통)는 햄스터 앞
    for y in range(rim, min(CH, rim + HEAD_H)):
        for x in range(hx - 2, hx + HEAD_W + 2):
            if 0 <= x < CW and px[x, y][3]:
                op[x, y] = px[x, y]
    return (hx, hy), occ


def main():
    W.SRC = ROOT / "build" / "cat_src" / "walk_v2"
    k = W.scale()               # 바구니 없는 시트와 같은 배율
    W.SRC = SRC
    src = W.build_rows(SHEET, k=k, ch=CH, foot=FOOT)
    sheet = Image.new("RGBA", (CW * COLS, CH * 8), (0, 0, 0, 0))
    fsheet = Image.new("RGBA", (CW * COLS, CH * 8), (0, 0, 0, 0))
    heads_all, dir_rows = [], []
    for r, row in enumerate(W.ROWS):
        idx, flipped = W.VIEWS[row]
        cells = [W.flip(c) if flipped else c for c in src[idx]]
        stand, walk = cells[0], cells[:WALK_N]   # 이 그림은 5칸이 왼발·오른발을 번갈아 내딛는 한 걸음 주기
        idle = [stand, W.breathe(stand, FOOT[1]), stand, W.blink(stand) if row in W.BLINK else stand]
        row_heads = []
        for c, img in enumerate(walk + idle):
            img = img.copy()
            fill_basket_hole(img)
            (hx, hy), occ = place_head(img, row == "down")
            sheet.alpha_composite(img, (c * CW, r * CH))
            fsheet.alpha_composite(occ, (c * CW, r * CH))
            row_heads.append([hx - FOOT[0], hy - FOOT[1]])
        heads_all.append(row_heads)
        dir_rows.append(HEAD_DIR.get(row, 0))
    sheet.save(OUT / "cat_carry_8dir.png")
    fsheet.save(OUT / "cat_carry_front_8dir.png")
    (OUT / "cat_carry.json").write_text(json.dumps({
        "cell": [CW, CH], "foot": list(FOOT), "heads": heads_all, "walk_n": WALK_N, "cols": COLS,
        "head_dir_row": dir_rows, "head_rows": HEAD_ROWS, "head_scale": 0.5,
    }), encoding="utf-8")
    print("saved carry 8dir", sheet.size, "scale %.4f" % k)


if __name__ == "__main__":
    main()
