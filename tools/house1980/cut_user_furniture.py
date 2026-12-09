"""사용자가 그린 1980년대 가구 그림(512×128 시트 6장)을 하나씩 오려 배치 편집기 목록에 넣는다.

입력: build/furniture_user/src/sheet1..6.png (다운로드 폴더의 시트를 복사한 것)
  1 거실 겸 안방 (큰 수납) · 2 거실 겸 안방 (낮은 가구) · 3 거실 (앉는 가구) · 4 주방 · 5 주방 화장실 · 6 벽에 거는 것
과정: 시트 가장자리의 배경색(체크무늬 회색·흰색)을 따라 지우고, 가구 사이에 갇힌 배경 조각도 지운 뒤,
     떨어진 덩어리를 가까운 것끼리 묶어 가구 하나로 본다 (왼쪽에서 오른쪽 순서).
출력: assets/chapter1_1980s/map/props_user/<이름>.png (그림 크기 그대로) + 확인용 build/furniture_user/check.png
사용: python tools/house1980/cut_user_furniture.py
"""
from collections import deque
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "build" / "furniture_user" / "src"
OUT = ROOT / "assets" / "chapter1_1980s" / "map" / "props_user"

# 시트마다 왼쪽부터 가구 이름 (None = 쓰지 않음: 시트 가장자리에 잘린 조각 등)
NAMES = {
    1: ["cut_edge", "jagae_wardrobe", "wood_cabinet", "lacquer_cabinet", "drawer_chest"],
    2: ["bandaji", "tv_stand", "vanity", "round_table"],
    3: ["sofa", "armchair", "heater", "long_table"],
    4: ["glass_cupboard", "cupboard", "fridge", "sink", "fridge_small"],
    5: ["lamp_stand", "bathtub", "washbasin", "toilet"],
    6: ["mirror_stand", "drawer_set", "calendar", "black_chest", "frame", "bottom_bar", "mini_shelf", "mini_drawer",
        "fridge_cupboard"],
}
SKIP = {"cut_edge", "bottom_bar"}
MIN_PIXELS = 120
GAP = 1          # 이만큼 붙은 덩어리는 한 가구


def bg_colors(im):
    w, h = im.size
    px = im.load()
    count = {}
    for x in range(w):
        for y in (0, 1, h - 2, h - 1):
            count[px[x, y][:3]] = count.get(px[x, y][:3], 0) + 1
    for y in range(h):
        for x in (0, 1, w - 2, w - 1):
            count[px[x, y][:3]] = count.get(px[x, y][:3], 0) + 1
    total = sum(count.values())
    return [c for c, n in count.items() if n > total * 0.03]


def near(c, cols, tol=10):
    return any(abs(c[0] - b[0]) <= tol and abs(c[1] - b[1]) <= tol and abs(c[2] - b[2]) <= tol for b in cols)


def cut(i):
    im = Image.open(SRC / f"sheet{i}.png").convert("RGBA")
    w, h = im.size
    px = im.load()
    bgs = bg_colors(im)
    # 1) 가장자리에서 배경 따라 지우기
    seen = set()
    q = deque([(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)])
    while q:
        x, y = q.popleft()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h) or not near(px[x, y], bgs):
            continue
        seen.add((x, y))
        q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    for p in seen:
        px[p] = (0, 0, 0, 0)
    # 2) 갇힌 배경 조각 (다리 사이 등): 배경색과 같은 덩어리 중 12칸 이상
    done = set()
    for y in range(h):
        for x in range(w):
            if (x, y) in done or not px[x, y][3] or not near(px[x, y], bgs, 3):
                continue
            comp, q = [], deque([(x, y)])
            done.add((x, y))
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for n in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= n[0] < w and 0 <= n[1] < h and n not in done and px[n][3] and near(px[n], bgs, 3):
                        done.add(n)
                        q.append(n)
            if len(comp) >= 12:
                for p in comp:
                    px[p] = (0, 0, 0, 0)
    # 3) 떨어진 덩어리 → 상자, 가까운 상자끼리 묶기
    seen = set()
    boxes = []
    for y in range(h):
        for x in range(w):
            if (x, y) in seen or not px[x, y][3]:
                continue
            comp, q = [], deque([(x, y)])
            seen.add((x, y))
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for n in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1), (cx + 1, cy + 1), (cx - 1, cy - 1), (cx + 1, cy - 1), (cx - 1, cy + 1)):
                    if 0 <= n[0] < w and 0 <= n[1] < h and n not in seen and px[n][3]:
                        seen.add(n)
                        q.append(n)
            if len(comp) < MIN_PIXELS:          # 배경 찌꺼기 점: 지운다
                for p in comp:
                    px[p] = (0, 0, 0, 0)
                continue
            xs, ys = [p[0] for p in comp], [p[1] for p in comp]
            boxes.append([min(xs), min(ys), max(xs) + 1, max(ys) + 1, len(comp)])
    merged = True
    while merged:
        merged = False
        for a in range(len(boxes)):
            for b in range(a + 1, len(boxes)):
                A, B = boxes[a], boxes[b]
                if A[0] - GAP < B[2] and B[0] - GAP < A[2] and A[1] - GAP < B[3] and B[1] - GAP < A[3]:
                    boxes[a] = [min(A[0], B[0]), min(A[1], B[1]), max(A[2], B[2]), max(A[3], B[3]), A[4] + B[4]]
                    boxes.pop(b)
                    merged = True
                    break
            if merged:
                break
    boxes = sorted([b for b in boxes if b[4] >= MIN_PIXELS], key=lambda b: b[0])
    return im, boxes


def keep_main(im):
    """오려낸 상자 안에서 가장 큰 덩어리에 붙지 않은 작은 조각(200칸 미만)은 지운다"""
    w, h = im.size
    px = im.load()
    seen, comps = set(), []
    for y in range(h):
        for x in range(w):
            if (x, y) in seen or not px[x, y][3]:
                continue
            comp, q = [], deque([(x, y)])
            seen.add((x, y))
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        n = (cx + dx, cy + dy)
                        if 0 <= n[0] < w and 0 <= n[1] < h and n not in seen and px[n][3]:
                            seen.add(n)
                            q.append(n)
            comps.append(comp)
    for comp in comps:
        if len(comp) < 200 and len(comp) != max(map(len, comps)):
            for p in comp:
                px[p] = (0, 0, 0, 0)
    return im.crop(im.getbbox())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("*.png"):
        f.unlink()
    check = Image.new("RGBA", (512, 128 * 6), (60, 50, 60, 255))
    d = ImageDraw.Draw(check)
    for i in range(1, 7):
        im, boxes = cut(i)
        names = NAMES[i]
        check.alpha_composite(im, (0, 128 * (i - 1)))
        print(f"sheet{i}: {len(boxes)} pieces (names {len(names)})")
        for k, b in enumerate(boxes):
            name = names[k] if k < len(names) else f"s{i}_{k}"
            d.rectangle([b[0], 128 * (i - 1) + b[1], b[2] - 1, 128 * (i - 1) + b[3] - 1], outline=(255, 210, 60, 255))
            d.text((b[0] + 2, 128 * (i - 1) + b[1]), name, fill=(255, 255, 255, 255))
            if name in SKIP or b[0] == 0:
                continue
            keep_main(im.crop(tuple(b[:4]))).save(OUT / f"{name}.png")
    check.save(ROOT / "build" / "furniture_user" / "check.png")


if __name__ == "__main__":
    main()
