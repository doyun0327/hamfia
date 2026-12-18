"""사용자가 그린 1980년대 집 가구·소품 그림을 하나씩 오려 챕터 1 폴더와 배치 편집기 목록에 넣는다.

입력: build/furniture_user/src/<번호>.png|webp (대화에 올린 그림을 그대로 복사한 것)
과정:
  1. 배경 지우기: 가장자리 배경색(체크무늬 회색·흰색)을 따라 지우고, 가구 사이에 갇힌 배경 조각도 지운다
     (이미 투명한 그림은 그대로)
  2. 떨어진 덩어리를 가까운 것끼리 묶어 하나로 보고, 왼쪽부터 SHEETS 의 이름을 붙인다
  3. 큰 그림(AI 고해상도)은 proper-pixel-art 로 픽셀 격자를 찾아 진짜 픽셀 크기로 만든다 (true_pixels).
     SCALE 은 예전 목표 크기: 이보다 훨씬 크면 정수배로 줄이고, 열린 그림은 닫힌 그림과 예전 비율을 맞춘다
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
# 큰 AI 그림 조각의 고해상도 사본 (그림 칸 x4). 맵을 만들 때 편집기 크기 배율로 늘이지 않고 이 사본에서 최종 크기로 다시 그린다
HIRES = ROOT / "build" / "furniture_user" / "hires"
HIRES_K = 4

# 그림 파일(번호) → 왼쪽부터 조각 이름. None 은 쓰지 않는 조각 (시트 가장자리에 잘린 것, 체크무늬만 있는 것 등)
SHEETS = {
    36: [None, "jagae_wardrobe", None, "lacquer_cabinet", "drawer_chest"],   # 나무 수납장은 71 새 그림으로
    37: ["grandfather_clock"],
    38: ["crt_tv", "jagae_low_cabinet", "jagae_tall_cabinet", "jagae_sideboard", "jagae_sideboard_open", "grandfather_clock_wood"],
    39: [None],                 # 예전 펼친 이불 (72 새 그림으로)
    40: [None],                 # 예전 개킨 이불 (72 새 그림으로)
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
    59: [None],                 # 예전 변기 (74 새 그림으로)
    74: ["toilet2", "toilet2_open"],                    # 변기: 왼쪽 닫힘(기본) / 오른쪽 뚜껑 열림
    76: ["escape_hole"],                                # 탈출구멍 (벽 아래 쥐구멍, 맵 꾸미기용)
    60: ["rice_cooker", None, None, "dining_set", "fridge_flower"],   # 다운로드 "주방 (2).png" (싱크대·가스레인지는 63~66 새 그림으로)
    62: ["bath_cabinet", "bath_cabinet_open"],   # 화장실 수납장: 왼쪽 문이 열린다
    61: ["rice_cooker_open", None, None, "fridge_flower_open"],   # 60 의 열린 그림
    63: ["sink_counter"], 66: ["sink_counter_open"],   # 싱크대 (닫힘 / 문·서랍 열림)
    72: ["folded_quilt", "silk_quilt"],                 # 비단 이불: 왼쪽 개킴(기본) / 오른쪽 펼침(누르면)
    71: ["wood_cabinet", "wood_cabinet_open"],          # 나무 수납장: 왼쪽 닫힘 / 오른쪽 서랍·문 열림
    65: ["gas_range"], 64: ["gas_range_open"],         # 가스레인지 (닫힘 / 오븐 문 열림)
    80: ["family_motto_sign"],                         # 가화만사성 현판 (벽에 거는 것)
    81: ["persian_rug"],                               # 빨간 페르시아풍 깔개
    82: ["fridge_side", "fridge_side_open"],           # 옆에서 본 크림색 냉장고: 왼쪽 닫힘 / 오른쪽 두 문 열림
    83: ["dining_cloth_set"],                          # 꽃무늬 식탁보 식탁 + 의자 4개
    58: ["lacquer_table", "tangerine_basket", "tangerine_basket_open", "cushion_yellow", "cushion_pink", "cushion_red", "cushion_teal"],
}
# 고해상도 그림: 파일 → 조각 크기를 맞출 배율 (조각마다 같은 배율이라 병과 컵 크기 비율이 유지된다)
SCALE = {44: 22 / 1380, 46: 64 / 1830, 47: 20 / 470, 56: 0.1, 57: 0.125, 58: 0.125, 59: 0.05, 60: 1 / 5.25, 61: 115 / 159, 62: 1 / 7.6,
         63: 128 / 1628, 66: 128 / 1628 * 1628 / 1260, 65: 64 / 816, 64: 64 / 816 * 1.05,
         71: 114 / 752, 72: 93 / 720, 74: 72 / 730, 76: 1 / 19,
         80: 88 / 1640, 81: 128 / 1880, 82: 105 / 975, 83: 111 / 1220}   # 82 냉장고: 꽃무늬 냉장고와 같은 높이 105   # 80 현판: 벽지 띠(52px)에 들어가게 폭 88 / 81 깔개: 폭 128   # 71 나무 수납장: 예전 폭 114 에 맞춤 (한 장에 같이 그려져 두 그림이 같은 크기)
WATERMARK = {"jagae_chest_open": (14, 14), "wood_cabinet": (10, 10), "wood_cabinet_open": (10, 10)}   # 이름 → 오른쪽 아래에서 지울 칸 (폭, 높이)
FLIP_OPEN = ["cushion_yellow", "cushion_pink", "cushion_red", "cushion_teal"]   # 누르면 뒤집히는 것
# 몸체 위치를 직접 정하는 열린 그림 (자동 찾기가 문짝을 몸체로 잘못 보는 것): 열린 그림에서 몸체 왼쪽 끝 x
ALIGN = {"fridge_flower_open": 0, "jagae_sideboard_open": 5}
ALIGN_TOP = {"bath_cabinet", "sink_counter", "gas_range", "wood_cabinet"}   # 열린 문이 아래로 내려오는 것은 윗선 맞춤
DEFRINGE = {55, 80, 81, 82, 83}   # 흰 배경 시트: 둘레의 흰 찌꺼기를 벗겨 낸다 (반닫이·TV 받침장·작은 경대·둥근 탁자)
OPEN_SCALE = {"folded_quilt_open": 0.8}   # 열린 그림 크기 배율 (사용자 요청 2026-12-17: 펼친 이불 80%)
OPEN_FROM = {"folded_quilt": "silk_quilt"}   # 조각 → 열린 그림으로 쓸 다른 조각
MIN_PIXELS = 120
GAP = 1
# 무늬 있는 배경(벽지·마루) 그림: 가구를 둘러싼 사각형 (원본 px) → GrabCut
GRABCUT = {}   # {그림 번호: ((x0, y0, x1, y1), [확실한 배경 사각형…])}
GAP_OF = {48: 10, 58: 40, 60: 24, 61: 6, 80: 30, 81: 40, 83: 40}   # 80: 현판 고리, 81: 깔개 술    # 48: 슬리퍼 두 짝, 58: 바구니에서 굴러 나온 귤을 한 조각으로
BIG_MIN = {58: 8, 61: 1}             # 큰 그림의 찌꺼기 기준 배율 (58: 굴러 나온 작은 귤도 남긴다)
ROWS = {58: 2}               # 여러 줄로 그린 그림: 줄마다 왼쪽부터 이름을 붙인다
# 배경이 고르지 않은(압축 얼룩) 체크무늬: 채도 낮은 푸르스름한 회색이면 배경
BG_RULE = {37: lambda c: c[3] and max(c[:3]) - min(c[:3]) <= 30 and 95 <= c[0] <= 238 and c[2] >= c[0] - 4}
# 시트 크기로 크게 그려진 조각을 게임 크기에 맞추는 배율 (가구 ~90px, 한 칸 32px 기준)
PIECE_SCALE = {
    "vanity": 0.75, "wash_basin": 0.33, "slippers": 0.26,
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


def grabcut(im, rect, bg_boxes=()):
    """벽지·마루처럼 무늬 있는 배경 위에 그려진 그림: 가구를 둘러싼 사각형(x0, y0, x1, y1)을 주고 OpenCV GrabCut 으로 가구만 남긴다"""
    import cv2
    import numpy as np
    arr = np.array(im.convert("RGB"))[:, :, ::-1].copy()
    x0, y0, x1, y1 = rect
    mask = np.full(arr.shape[:2], cv2.GC_BGD, np.uint8)
    mask[y0:y1, x0:x1] = cv2.GC_PR_FGD
    for bx0, by0, bx1, by1 in bg_boxes:           # 확실한 배경 (가구 옆 벽 판넬, 다리 사이 마루 등)
        mask[by0:by1, bx0:bx1] = cv2.GC_BGD
    bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(arr, mask, None, bgd, fgd, 8, cv2.GC_INIT_WITH_MASK)
    keep = ((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)).astype(np.uint8)
    # 가구 안쪽에 생긴 구멍(금속 손잡이처럼 배경과 비슷한 색)은 다시 채운다: 그림 가장자리와 이어지지 않은 빈칸
    n, lab = cv2.connectedComponents((1 - keep).astype(np.uint8), connectivity=4)
    h, w = keep.shape
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    for k in range(1, n):
        if k not in border and (lab == k).sum() < 0.02 * h * w:
            keep[lab == k] = 1
    keep = keep * 255
    out = im.convert("RGBA")
    out.putalpha(Image.fromarray(keep))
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


def defringe(im, passes=3, min_blob=12):
    """흰 배경 시트에서 오린 조각 둘레의 흰·밝은 회색 찌꺼기를 지운다:
    투명한 칸에 닿은 밝고 채도 낮은 칸을 몇 번 벗겨 내고, 본체와 떨어진 작은 점도 지운다"""
    w, h = im.size
    px = im.load()
    light = lambda c: min(c[:3]) > 150 and max(c[:3]) - min(c[:3]) < 45
    for _ in range(passes):
        kill = []
        for y in range(h):
            for x in range(w):
                c = px[x, y]
                if c[3] and light(c) and any(not (0 <= x + dx < w and 0 <= y + dy < h) or not px[x + dx, y + dy][3]
                                             for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    kill.append((x, y))
        for p in kill:
            px[p] = (0, 0, 0, 0)
    seen = set()
    for y in range(h):
        for x in range(w):
            if (x, y) in seen or not px[x, y][3]:
                continue
            comp = flood(px, w, h, [(x, y)], lambda c: c[3] > 0, diag=True)
            seen.update(comp)
            if len(comp) < min_blob:
                for p in comp:
                    px[p] = (0, 0, 0, 0)
    return im.crop(im.getbbox()) if im.getbbox() else im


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


def premul_resize(im, size):
    """투명 가장자리의 색이 번지지 않게 (알파를 곱한 채로) 면적 평균으로 줄인다"""
    r, g, b, a = im.split()
    rgb = Image.merge("RGB", (r, g, b))
    black = Image.new("RGB", im.size, (0, 0, 0))
    pre = Image.composite(rgb, black, a).resize(size, Image.BOX)
    al = a.resize(size, Image.BOX)
    px, pa = pre.load(), al.load()
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    po = out.load()
    for y in range(size[1]):
        for x in range(size[0]):
            av = pa[x, y]
            if av:
                c = px[x, y]
                po[x, y] = (min(255, c[0] * 255 // av), min(255, c[1] * 255 // av), min(255, c[2] * 255 // av), av)
    return out


def true_pixels(piece, want):
    """AI 고해상도 '픽셀아트풍' 그림 → 진짜 픽셀 크기 (proper-pixel-art 가 격자를 찾아 한 칸 = 1px 로).
    예전 목표 크기(want)보다 훨씬 크면(작은 소품·물건 아이콘) 정수배로만 줄여 격자가 흐트러지지 않게 한다."""
    try:
        from proper_pixel_art import pixelate
    except ImportError:   # 설치 전: 예전처럼 가장 가까운 픽셀로 줄인다 (pip install proper-pixel-art)
        return piece.resize(want, Image.NEAREST)
    native = pixelate(piece).image
    k = round(native.height / want[1]) if want[1] < native.height * 0.75 else 1
    if k > 1:
        native = native.resize((max(1, round(native.width / k)), max(1, round(native.height / k))), Image.NEAREST)
    return native.crop(native.getbbox()) if native.getbbox() else native


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("*.png"):
        f.unlink()
    rows = []
    made = {}
    hires = {}    # 큰 그림 조각의 원본 해상도 그림 (배경 지운 것)
    wanted = {}   # 큰 그림 조각: 예전 목표 크기 (열린 그림을 닫힌 그림 비율에 맞출 때 쓴다)
    for num, names in SHEETS.items():
        src = next(SRC.glob(f"{num}.*"))
        im = Image.open(src).convert("RGBA")
        big = num in SCALE
        if num in GRABCUT:
            im = grabcut(im, GRABCUT[num][0], GRABCUT[num][1])
        else:
            remove_bg(im, BG_RULE.get(num))
        boxes = pieces(im, MIN_PIXELS * ((BIG_MIN.get(num, 40)) if big else 1), GAP_OF.get(num, GAP), ROWS.get(num, 1))
        print(f"{src.name}: {len(boxes)} pieces, names {len(names)}")
        rows.append((im, boxes, names))
        for k, b in enumerate(boxes):
            name = names[k] if k < len(names) else f"extra_{num}_{k}"
            if name is None:
                continue
            piece = keep_main(im.crop(tuple(b)))
            piece_full = piece
            if big:
                s = SCALE[num]
                want = (max(1, round(piece.width * s)), max(1, round(piece.height * s)))   # 예전 방식의 목표 크기
                piece = true_pixels(piece, want)
                wanted[name] = want
                hires[name] = piece_full
            if num in DEFRINGE:
                piece = defringe(piece)
            if name in PIECE_SCALE:
                s2 = PIECE_SCALE[name]
                piece = piece.resize((max(1, round(piece.width * s2)), max(1, round(piece.height * s2))), Image.NEAREST)
            made[name] = piece
    # 큰 그림의 열린 짝: 원본마다 픽셀 크기가 달라, 닫힌 그림과 예전과 같은 비율이 되게 맞춘다
    for name in list(made):
        base = name[:-5]
        if name.endswith("_open") and name in wanted and base in wanted and base in made:
            k = made[base].height / wanted[base][1]
            w, h = round(wanted[name][0] * k), round(wanted[name][1] * k)
            if (w, h) != made[name].size:
                made[name] = made[name].resize((w, h), Image.NEAREST)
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
            k = OPEN_SCALE.get(name + "_open", 1)
            if k != 1:   # 열린 그림만 작게 (예: 펼친 이불이 너무 커 보이지 않게)
                o = made[name + "_open"]
                made[name + "_open"] = o.resize((round(o.width * k), round(o.height * k)), Image.NEAREST)
            if other in hires:
                hires[name + "_open"] = hires[other]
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
    # 손으로 그린 그림 (tools/house1980/hand/*.png): 오린 그림이 아니라 그대로 넣는다 (예: 괘종시계 서랍 열린 그림)
    for f in sorted((Path(__file__).resolve().parent / "hand").glob("*.png")):
        made[f.stem] = Image.open(f).convert("RGBA")
    HIRES.mkdir(parents=True, exist_ok=True)
    for f in HIRES.glob("*.png"):
        f.unlink()
    for name, im in made.items():
        im.save(OUT / f"{name}.png")
        # 고해상도 사본: 최종 그림과 같은 캔버스(x4)에, 그림이 놓인 자리 그대로 원본을 줄여 넣는다 (여백·맞춤이 같게)
        bb = im.getbbox()
        if name in hires and bb:
            src = hires[name]
            if bb[2] - bb[0] and src.getbbox():
                src = src.crop(src.getbbox())
            canvas = Image.new("RGBA", (im.width * HIRES_K, im.height * HIRES_K), (0, 0, 0, 0))
            size = ((bb[2] - bb[0]) * HIRES_K, (bb[3] - bb[1]) * HIRES_K)
            canvas.alpha_composite(premul_resize(src, size), (bb[0] * HIRES_K, bb[1] * HIRES_K))
            canvas.save(HIRES / f"{name}.png")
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
