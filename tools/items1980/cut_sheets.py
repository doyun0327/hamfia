"""1980년대 물건 그림 오려내기 (사용자 그림 두 장, 2026-12-09).

입력: build/items_1980/m_sheet.png (M 크기 9개), s_sheet.png (S 크기 22개) — 128×128, 회색(체크무늬) 배경이 그려져 있음
과정: 가장자리에서 회색 배경을 따라 채워 지우고(검은 테두리에서 멈춤), 떨어진 덩어리 = 물건 하나
출력: build/items_1980/cut/{m,s}_NN.png (그림 그대로, 여백 없이) + 번호 붙은 확인용 그림
사용: python tools/items1980/cut_sheets.py
"""
from collections import deque
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "build" / "items_1980"
OUT = SRC / "cut"


def is_bg(c):
    r, g, b = c[:3]
    return max(r, g, b) - min(r, g, b) <= 5 and 90 <= r <= 150


def cut(name):
    im = Image.open(SRC / f"{name}_sheet.png").convert("RGBA")
    w, h = im.size
    px = im.load()
    bg = set()
    q = deque([(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)])
    while q:
        x, y = q.popleft()
        if (x, y) in bg or not (0 <= x < w and 0 <= y < h) or not is_bg(px[x, y]):
            continue
        bg.add((x, y))
        q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    for p in bg:
        px[p] = (0, 0, 0, 0)
    seen, items = set(), []
    for y in range(h):
        for x in range(w):
            if (x, y) in seen or not px[x, y][3]:
                continue
            comp, dq = [], deque([(x, y)])
            seen.add((x, y))
            while dq:
                cx, cy = dq.popleft()
                comp.append((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        n = (cx + dx, cy + dy)
                        if 0 <= n[0] < w and 0 <= n[1] < h and n not in seen and px[n][3]:
                            seen.add(n)
                            dq.append(n)
            if len(comp) >= 20:
                xs = [p[0] for p in comp]; ys = [p[1] for p in comp]
                items.append((min(ys), min(xs), max(xs), max(ys), comp))
    # 서로 닿아 붙은 물건(가로로 긴 덩어리, 예: 카세트테이프 두 개)은 가운데 가장 빈 열에서 나눈다
    split = []
    for (y0, x0, x1, y1, comp) in items:
        if x1 - x0 + 1 >= 2 * (y1 - y0 + 1):
            cols = {}
            for (x, y) in comp:
                cols[x] = cols.get(x, 0) + 1
            mid = (x0 + x1) // 2
            cut_x = min(range(mid - 8, mid + 9), key=lambda x: cols.get(x, 0))
            for part in ([p for p in comp if p[0] < cut_x], [p for p in comp if p[0] >= cut_x]):
                xs = [p[0] for p in part]; ys = [p[1] for p in part]
                split.append((min(ys), min(xs), max(xs), max(ys), part))
        else:
            split.append((y0, x0, x1, y1, comp))
    items = split
    # 위 줄부터, 같은 줄은 왼쪽부터
    items.sort(key=lambda t: (round(t[0] / 12), t[1]))
    OUT.mkdir(parents=True, exist_ok=True)
    out = []
    for i, (y0, x0, x1, y1, comp) in enumerate(items, 1):
        piece = Image.new("RGBA", (x1 - x0 + 1, y1 - y0 + 1), (0, 0, 0, 0))
        pp = piece.load()
        for (x, y) in comp:
            pp[x - x0, y - y0] = px[x, y]
        piece.save(OUT / f"{name}_{i:02d}.png")
        out.append(piece)
    return out


if __name__ == "__main__":
    for n in ("m", "s"):
        pieces = cut(n)
        print(n, len(pieces), [p.size for p in pieces])
