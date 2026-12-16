"""사용자가 그린 1980년대 집 가구·소품 그림을 하나씩 오려 챕터 1 폴더와 배치 편집기 목록에 넣는다.

입력: build/furniture_user/src/<번호>.png|webp (대화에 올린 그림을 그대로 복사한 것)
과정:
  1. 배경 지우기: 가장자리 배경색(체크무늬 회색·흰색)을 따라 지우고, 가구 사이에 갇힌 배경 조각도 지운다
     (이미 투명한 그림은 그대로)
  2. 떨어진 덩어리를 가까운 것끼리 묶어 하나로 보고, 왼쪽부터 SHEETS 의 이름을 붙인다
  3. 큰 그림(AI 고해상도)은 SCALE 의 목표 높이로 줄인다 (가장 가까운 픽셀, 흐림 없음)
  4. "<이름>_open" 이 짝이 있으면 높이를 맞춘다 (아래 맞춤, 게임이 열린 그림을 가운데 맞춤으로 바꿔 끼운다)
출력: assets/chapter1_1980s/map/props_user/<이름>.png + 확인용 build/furniture_user/check.png
종류(가구/벽/깔개/소품)는 catalog.py 의 MINE_KIND 가 정한다.
사용: python tools/house1980/cut_user_furniture.py
"""
from collections import deque
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "build" / "furniture_user" / "src"
OUT = ROOT / "assets" / "chapter1_1980s" / "map" / "props_user"

# 그림 파일(번호) → 왼쪽부터 조각 이름. None 은 쓰지 않는 조각 (시트 가장자리에 잘린 것, 체크무늬만 있는 것 등)
SHEETS = {
    36: [None, "jagae_wardrobe", "wood_cabinet", "lacquer_cabinet", "drawer_chest"],
    37: ["grandfather_clock"],
    38: ["crt_tv", "jagae_low_cabinet", "jagae_tall_cabinet", "jagae_sideboard", "jagae_sideboard_open", "grandfather_clock_wood"],
    39: ["silk_quilt"],
    40: ["folded_quilt"],
    41: ["vanity"],
    43: ["calendar"],
    44: ["barley_tea_bottle", "glass_cup"],
    45: [None],                     # 예전 욕실 수납장 (62 의 새 그림으로 바꿈)
    46: ["shower"],
    47: ["toilet_paper"],
    48: [None, "wash_basin", "slippers"],          # 첫 조각은 체크무늬만 있는 타원
    49: ["toilet"],
    50: ["washbasin"],
    51: ["bolster", "bolster2"],
    52: ["sofa_rose", "armchair_rose", "heater_round", "side_table"],
    53: ["mirror_stand", "drawer_set", "calendar_small", "black_chest", "frame", None, "mini_shelf", "mini_drawer", "fridge_cupboard"],
    54: ["sofa", "armchair", "heater", "long_table"],
    55: ["bandaji", "tv_stand", "vanity_small", "round_table"],
    56: ["plant_big", "plant_flower"],
    57: ["jagae_chest", "jagae_chest_open"],
    # 58: 위 줄 왼쪽부터, 그다음 아래 줄 (ROWS). 귤 바구니를 뒤지면 엎어진 그림(_open)으로 바뀐다
    59: ["toilet2"],
    60: ["rice_cooker", None, None, "dining_set", "fridge_flower"],   # 싱크대·가스레인지는 63~66 새 그림으로   # 다운로드 "주방 (2).png"
    62: ["bath_cabinet", "bath_cabinet_open"],   # 화장실 수납장: 왼쪽 문이 열린다
    61: ["rice_cooker_open", None, None, "fridge_flower_open"],
    63: ["sink_counter"], 66: ["sink_counter_open"],   # 싱크대 (닫힘 / 문·서랍 열림)
    65: ["gas_range"], 64: ["gas_range_open"],         # 가스레인지 (닫힘 / 오븐 문 열림)   # 60 의 열린 그림
    58: ["lacquer_table", "tangerine_basket", "tangerine_basket_open", "cushion_yellow", "cushion_pink", "cushion_red", "cushion_teal"],
}
# 고해상도 그림: 파일 → 조각 크기를 맞출 배율 (조각마다 같은 배율이라 병과 컵 크기 비율이 유지된다)
SCALE = {44: 22 / 1380, 46: 64 / 1830, 47: 20 / 470, 56: 0.1, 57: 0.125, 58: 0.125, 59: 0.05, 60: 1 / 5.25, 61: 115 / 159, 62: 1 / 7.6,
         63: 128 / 1628, 66: 128 / 1628 * 1628 / 1260, 65: 64 / 816, 64: 64 / 816 * 1.05}   # 56: 그림 픽셀 한 칸이 10px → 원래 픽셀 크기
WATERMARK = {"jagae_chest_open": (14, 14)}   # 이름 → 오른쪽 아래에서 지울 칸 (폭, 높이)
FLIP_OPEN = ["cushion_yellow", "cushion_pink", "cushion_red", "cushion_teal"]   # 누르면 뒤집히는 것
# 몸체 위치를 직접 정하는 열린 그림 (자동 찾기가 문짝을 몸체로 잘못 보는 것): 열린 그림에서 몸체 왼쪽 끝 x
ALIGN = {"fridge_flower_open": 0, "jagae_sideboard_open": 5}
ALIGN_TOP = {"bath_cabinet", "sink_counter", "gas_range"}   # 열린 문이 아래로 내려오는 것은 윗선 맞춤
OPEN_FROM = {"folded_quilt": "silk_quilt"}   # 조각 → 열린 그림으로 쓸 다른 조각
MIN_PIXELS = 120
GAP = 1
GAP_OF = {48: 10, 58: 40, 60: 24, 61: 6}    # 48: 슬리퍼 두 짝, 58: 바구니에서 굴러 나온 귤을 한 조각으로
BIG_MIN = {58: 8, 61: 1}             # 큰 그림의 찌꺼기 기준 배율 (58: 굴러 나온 작은 귤도 남긴다)
ROWS = {58: 2}               # 여러 줄로 그린 그림: 줄마다 왼쪽부터 이름을 붙인다
# 배경이 고르지 않은(압축 얼룩) 체크무늬: 채도 낮은 푸르스름한 회색이면 배경
BG_RULE = {37: lambda c: c[3] and max(c[:3]) - min(c[:3]) <= 30 and 95 <= c[0] <= 238 and c[2] >= c[0] - 4}
# 시트 크기로 크게 그려진 조각을 게임 크기에 맞추는 배율 (가구 ~90px, 한 칸 32px 기준)
PIECE_SCALE = {
    "silk_quilt": 0.66, "folded_quilt": 0.42, "vanity": 0.75, "wash_basin": 0.33, "slippers": 0.26,
    "toilet": 0.38, "washbasin": 0.36, "bolster": 0.36, "bolster2": 0.36,
    "sofa_rose": 0.85, "armchair_rose": 0.85,
}


def bg_colors(im):
    w, h = im.size
    px = im.load()
    count = {}
    edge = [(x, y) for x in range(w) for y in (0, 1, h - 2, h - 1)] + [(x, y) for y in range(h) for x in (0, 1, w - 2, w - 1)]
    for p in edge:
        c = px[p]
        if c[3]:
            count[c[:3]] = count.get(c[:3], 0) + 1
    total = len(edge)
    return [c for c, n in count.items() if n > total * 0.03]


def near(c, cols, tol=10):
    return c[3] and any(abs(c[0] - b[0]) <= tol and abs(c[1] - b[1]) <= tol and abs(c[2] - b[2]) <= tol for b in cols)


def flood(px, w, h, start, ok, diag=False):
    seen = set(start)
    q = deque(start)
    out = []
    steps = ((1, 0), (-1, 0), (0, 1), (0, -1)) + (((1, 1), (-1, -1), (1, -1), (-1, 1)) if diag else ())
    while q:
        x, y = q.popleft()
        out.append((x, y))
        for dx, dy in steps:
            n = (x + dx, y + dy)
            if 0 <= n[0] < w and 0 <= n[1] < h and n not in seen and ok(px[n]):
                seen.add(n)
                q.append(n)
    return out


def remove_bg(im, rule=None):
    w, h = im.size
    px = im.load()
    if rule:
        edge = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
        for p in flood(px, w, h, [p for p in edge if rule(px[p])], rule):
            px[p] = (0, 0, 0, 0)
        for y in range(h):             # 그림 둘레에 남은 배경 얼룩 점도 지운다
            for x in range(w):
                if rule(px[x, y]):
                    px[x, y] = (0, 0, 0, 0)
        return
    bgs = bg_colors(im)
    if not bgs:
        return
    edge = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    start = [p for p in edge if near(px[p], bgs)]
    for p in flood(px, w, h, start, lambda c: near(c, bgs)):
        px[p] = (0, 0, 0, 0)
    done = set()
    for y in range(h):
        for x in range(w):
            if (x, y) in done or not near(px[x, y], bgs, 3):
                continue
            comp = flood(px, w, h, [(x, y)], lambda c: near(c, bgs, 3))
            done.update(comp)
            if len(comp) >= 12:
                for p in comp:
                    px[p] = (0, 0, 0, 0)


def pieces(im, min_pixels, gap=GAP, rows=1):
    w, h = im.size
    px = im.load()
    seen, boxes = set(), []
    for y in range(h):
        for x in range(w):
            if (x, y) in seen or not px[x, y][3]:
                continue
            comp = flood(px, w, h, [(x, y)], lambda c: c[3] > 0, diag=True)
            seen.update(comp)
            if len(comp) < min_pixels:
                for p in comp:
                    px[p] = (0, 0, 0, 0)
                continue
            xs, ys = [p[0] for p in comp], [p[1] for p in comp]
            boxes.append([min(xs), min(ys), max(xs) + 1, max(ys) + 1])
    merged = True
    while merged:
        merged = False
        for a in range(len(boxes)):
            for b in range(a + 1, len(boxes)):
                A, B = boxes[a], boxes[b]
                if A[0] - gap < B[2] and B[0] - gap < A[2] and A[1] - gap < B[3] and B[1] - gap < A[3]:
                    boxes[a] = [min(A[0], B[0]), min(A[1], B[1]), max(A[2], B[2]), max(A[3], B[3])]
                    boxes.pop(b)
                    merged = True
                    break
            if merged:
                break
    band = im.height / rows
    return sorted(boxes, key=lambda b: (int((b[1] + b[3]) / 2 // band), b[0]))


def keep_main(im):
    """오려낸 상자 안에서 가장 큰 덩어리와 200칸 이상 덩어리만 남긴다 (옆 가구 끄트머리·찌꺼기 제거)"""
    w, h = im.size
    px = im.load()
    seen, comps = set(), []
    for y in range(h):
        for x in range(w):
            if (x, y) not in seen and px[x, y][3]:
                comp = flood(px, w, h, [(x, y)], lambda c: c[3] > 0, diag=True)
                seen.update(comp)
                comps.append(comp)
    big = max(map(len, comps))
    for comp in comps:
        if len(comp) < 200 and len(comp) != big:
            for p in comp:
                px[p] = (0, 0, 0, 0)
    return im.crop(im.getbbox())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("*.png"):
        f.unlink()
    rows = []
    made = {}
    for num, names in SHEETS.items():
        src = next(SRC.glob(f"{num}.*"))
        im = Image.open(src).convert("RGBA")
        big = num in SCALE
        remove_bg(im, BG_RULE.get(num))
        boxes = pieces(im, MIN_PIXELS * ((BIG_MIN.get(num, 40)) if big else 1), GAP_OF.get(num, GAP), ROWS.get(num, 1))
        print(f"{src.name}: {len(boxes)} pieces, names {len(names)}")
        rows.append((im, boxes, names))
        for k, b in enumerate(boxes):
            name = names[k] if k < len(names) else f"extra_{num}_{k}"
            if name is None:
                continue
            piece = keep_main(im.crop(tuple(b)))
            if big:
                s = SCALE[num]
                piece = piece.resize((max(1, round(piece.width * s)), max(1, round(piece.height * s))), Image.NEAREST)
            if name in PIECE_SCALE:
                s2 = PIECE_SCALE[name]
                piece = piece.resize((max(1, round(piece.width * s2)), max(1, round(piece.height * s2))), Image.NEAREST)
            made[name] = piece
    # 방석: 뒤집힌 그림(아랫면)을 만들어 열린 그림으로. 위아래를 뒤집고 조금 어둡게 (무늬 없는 아랫면 느낌)
    for name in FLIP_OPEN:
        if name in made:
            im = made[name].transpose(Image.FLIP_TOP_BOTTOM)
            px = im.load()
            for y in range(im.height):
                for x in range(im.width):
                    r, g, b, a = px[x, y]
                    if a:
                        m = (r + g + b) // 3
                        px[x, y] = (int((r * 0.6 + m * 0.4) * 0.72), int((g * 0.6 + m * 0.4) * 0.72), int((b * 0.6 + m * 0.4) * 0.72), a)
            made[name + "_open"] = im
    # 다른 조각을 열린 그림으로 쓰는 것: 개킨 이불을 누르면 펼친 이불로
    for name, other in OPEN_FROM.items():
        if name in made and other in made:
            made[name + "_open"] = made[other].copy()
    # 열린 그림 짝: 높이를 같게 (위에 투명 여백), 폭은 각자 (게임이 가운데 맞춤)
    for name in list(made):
        if name.endswith("_open") and name[:-5] in made:
            a, b = made[name[:-5]], made[name]
            H = max(a.height, b.height)
            for key, im in ((name[:-5], a), (name, b)):
                if im.height < H:
                    pad = Image.new("RGBA", (im.width, H), (0, 0, 0, 0))
                    # 보통은 아래 맞춤, 열린 문이 아래로 조금 내려오는 것은 위 맞춤 (몸체 윗선이 같게)
                    pad.alpha_composite(im, (0, 0 if name[:-5] in ALIGN_TOP else H - im.height))
                    made[key] = pad
    # AI 그림 오른쪽 아래 반짝이 표시(회색·흰색 별) 지우기
    for name, (w0, h0) in WATERMARK.items():
        if name in made:
            im = made[name]
            px = im.load()
            for y in range(im.height - h0, im.height):
                for x in range(im.width - w0, im.width):
                    c = px[x, y]
                    if c[3] and max(c[:3]) - min(c[:3]) < 24 and sum(c[:3]) > 330:
                        px[x, y] = (0, 0, 0, 0)
    # 열린 그림 좌우 맞춤: 게임은 넓은 열린 그림을 가운데 맞춤으로 바꿔 끼우므로, 문이 한쪽으로만 열리면 몸체가 옆으로 튄다.
    # 닫힌 그림이 열린 그림의 어디에 겹치는지 찾아(같은 색 칸이 가장 많은 자리) 반대쪽에 투명 여백을 붙인다
    for name in list(made):
        if not name.endswith("_open") or name[:-5] not in made or name[:-5] in OPEN_FROM:
            continue
        closed, opened = made[name[:-5]], made[name]
        extra = opened.width - closed.width
        if extra <= 0 or closed.height != opened.height:
            continue
        cp, op = closed.load(), opened.load()
        best, best_d = -1, extra // 2
        for d in ([] if name in ALIGN else range(extra + 1)):
            score = 0
            for y in range(0, closed.height, 2):
                for x in range(0, closed.width, 2):
                    a, b = cp[x, y], op[x + d, y]
                    if a[3] and b[3] and abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2]) < 40:
                        score += 1
            if score > best:
                best, best_d = score, d
        best_d = ALIGN.get(name, best_d)
        left = max(0, extra - 2 * best_d)
        right = max(0, 2 * best_d - extra)
        if left or right:
            pad = Image.new("RGBA", (opened.width + left + right, opened.height), (0, 0, 0, 0))
            pad.alpha_composite(opened, (left, 0))
            made[name] = pad
        print(f"  {name}: 몸체 위치 {best_d}/{extra} → 왼쪽 여백 {left}, 오른쪽 여백 {right}")
    for name, im in made.items():
        im.save(OUT / f"{name}.png")
    # 확인용 그림: 오린 조각을 이름과 함께 늘어놓기
    cell = 130
    cols = 8
    check = Image.new("RGBA", (cols * cell, ((len(made) + cols - 1) // cols) * (cell + 12)), (70, 60, 70, 255))
    d = ImageDraw.Draw(check)
    for i, (name, im) in enumerate(made.items()):
        x, y = (i % cols) * cell, (i // cols) * (cell + 12)
        show = im if im.width <= cell - 4 and im.height <= cell - 4 else im.resize(
            (max(1, im.width * (cell - 4) // max(im.width, im.height)), max(1, im.height * (cell - 4) // max(im.width, im.height))), Image.NEAREST)
        check.alpha_composite(show, (x + (cell - show.width) // 2, y + 12 + (cell - show.height) // 2))
        d.text((x + 2, y), f"{name} {im.width}x{im.height}", fill=(255, 255, 255, 255))
    check.save(ROOT / "build" / "furniture_user" / "check.png")
    print("saved", len(made))


if __name__ == "__main__":
    main()
