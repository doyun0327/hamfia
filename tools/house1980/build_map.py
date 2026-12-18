"""1980년대 오래된 가정집 (새 챕터 1) 맵: 바닥·벽 타일 + 가구 배치 (tools/house1980/layout.json, 그림 목록은 catalog.py).

방 배치는 원룸(assets/chapter1_oneroom/map/map.json, 26×19칸)과 같은 크기·자리, 구역 3개:
  거실 겸 안방(main) · 주방(kitchen, 현관문이 있는 쪽) · 화장실(bath)
그림 느낌(사용자 사진): 아래 진한 호두색 나무 판넬(징두리) + 위 크림색 세로 홈 판넬, 꿀색 나무 마루, 진한 나무 몰딩.
사용: python tools/house1980/build_map.py  → assets/chapter1_1980s/map/
"""
import json
import random
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "mart"))
import art as A  # noqa: E402  (rect, put, img, hexc 도우미)
sys.path.insert(0, str(Path(__file__).resolve().parent))

# 가구 배치: tools/house1980/layout.json ([{id, sprite, x, y}], 그림 왼쪽 위 px).
# 직접 고치거나 배치 편집기(python tools/map_editor/server.py)로 옮긴다.
# 뒤질 곳·물건 자리는 build_stages.py 가 가구 그림 종류로 정한다 (id 와 무관). w_ 는 벽 장식, r_ 는 깔개.
LAYOUT = Path(__file__).resolve().parent / "layout.json"
# "scale" (선택, 기본 1): 그림 크기 배율. 1 이 아니면 props/<그림>@<퍼센트>.png 로 줄이거나 키운 복사본을 쓴다 (가장 가까운 픽셀)
PLACE = [(o["id"], o["sprite"], o["x"], o["y"], float(o.get("scale", 1))) for o in json.loads(LAYOUT.read_text(encoding="utf-8"))]

SRC = ROOT / "assets" / "chapter1_oneroom" / "map" / "map.json"
OUT = ROOT / "assets" / "chapter1_1980s" / "map"
TS = 32
H = A.hexc

# 방 → 구역
ZONE = {"main": "bedroom", "living": "living", "kitchen": "kitchen", "bath": "bathroom"}
ZONE_LABEL = {"bedroom": "안방", "living": "거실", "kitchen": "주방", "bathroom": "화장실"}
# 바닥 (사용자 사진 2026-12-18): 안방·거실·주방은 노란 장판(128px 큰 칸, 얼룩), 화장실은 민트 타일
FLOOR_OF = {"main": "jang", "living": "jang", "kitchen": "jang", "bath": "bath"}
JANG = 4   # 장판 한 칸 = 4×4 타일 (128px): 타일 16종을 칸 안 자리별로 쓴다
THEME_OF = {"bedroom": "panel", "living": "panel", "kitchen": "kitchen", "bathroom": "bath"}
# 원룸의 큰 방(1~16칸)을 9번 칸 벽으로 나눈다: 왼쪽 안방(main), 오른쪽 거실(living), 벽 11~16줄에 문
SPLIT_X = 9
SPLIT_DOOR = [SPLIT_X, 11, SPLIT_X, 16]  # 위 3칸은 벽면 그림, 아래 3칸(14~16줄)으로 지나간다
HIDE = [[736, 534], [200, 420], [460, 440], [676, 214]]
PATROL = [[200, 420], [450, 450], [430, 186], [740, 440]]

FLOORS = ["maru", "stone", "checker", "bath"] + ["jang_%d_%d" % (i, j) for j in range(JANG) for i in range(JANG)]
THEMES = ["panel", "kitchen", "bath"]
ENDS = ["", "l", "r", "lr"]

WALNUT = (H("4a2c1c"), H("6b4128"), H("3a2014"))     # 진한 호두색 (기본, 밝은, 어두운)
CREAM = (H("efe4c8"), H("f8f0dc"), H("d8ccb0"))
HONEY = (H("c98d4e"), H("dba566"), H("a86f38"))
# 노란 장판: 밝은 → 어두운 4단 + 이음매(어두운 줄·밝은 줄)
YELLOW = (H("e9ba5b"), H("e4b04b"), H("dfa845"), H("d9a03f"))
SEAM = (H("bd8a34"), H("f2cb72"))
WALLPAPER = (H("eedfbf"), H("e6d2ad"), H("d2b07a"))   # 크림 바탕 · 옅은 그늘 · 문양
WAINSCOT = (H("643820"), H("7a4729"), H("4e2a16"))   # 징두리: 기본 · 밝은 홈 · 어두운 홈
MINT = (H("a7d8cc"), H("bfe6dc"), H("7fb6ab"), H("92c7bb"))   # 화장실: 타일 · 하이라이트 · 줄눈 · 얼룩


def tile_ids():
    ids, n = {}, 0
    for f in FLOORS:
        ids[("floor", f)] = n; n += 1
    for m in range(16):
        ids[("cap", m)] = n; n += 1
    for th in THEMES:
        for e in ENDS:
            for k in range(3):
                ids[("face", th, e, k)] = n; n += 1
    return ids, n


_JANG_TEX = None


def jang_texture():
    """노란 장판 한 칸(128px): 부드러운 얼룩을 4단 색으로 나누고 2×2 디더로 섞는다. 위·왼쪽 가장자리가 이음매"""
    global _JANG_TEX
    if _JANG_TEX is not None:
        return _JANG_TEX
    N = TS * JANG
    rnd = random.Random("jang")
    blobs = [(rnd.uniform(0, N), rnd.uniform(0, N), rnd.uniform(14, 40), rnd.uniform(-1.0, 1.0)) for _ in range(16)]
    t = A.img(N, N)
    bayer = ((0.0, 0.5), (0.75, 0.25))
    for y in range(N):
        for x in range(N):
            v = 0.15 * (x + y) / N                   # 오른쪽 아래로 살짝 어두워짐
            for bx, by, r, k in blobs:
                for ox in (-N, 0, N):                # 칸끼리 이어지게 감싸서 잰다
                    for oy in (-N, 0, N):
                        d2 = ((x - bx - ox) ** 2 + (y - by - oy) ** 2) / (r * r)
                        if d2 < 4:
                            v += k * 0.28 * (2.718 ** -d2)
            lv = v * 2.2 + 1.2 + (bayer[y % 2][x % 2] - 0.375) * 0.6
            A.put(t, x, y, YELLOW[max(0, min(3, int(lv)))])
    A.rect(t, 0, 0, N, 1, SEAM[0]); A.rect(t, 0, 1, N, 1, SEAM[1])
    A.rect(t, 0, 0, 1, N, SEAM[0]); A.rect(t, 1, 1, 1, N - 1, SEAM[1])
    _JANG_TEX = t
    return t


def floor_tile(kind):
    t = A.img(TS, TS)
    rnd = random.Random(kind)
    if kind.startswith("jang_"):
        i, j = (int(v) for v in kind.split("_")[1:])
        return jang_texture().crop((i * TS, j * TS, (i + 1) * TS, (j + 1) * TS))
    if kind == "maru":          # 꿀색 나무 마루: 가로 판 8px, 이음매 엇갈림, 결
        A.rect(t, 0, 0, TS, TS, HONEY[0])
        for i, y in enumerate(range(0, TS, 8)):
            A.rect(t, 0, y, TS, 1, HONEY[2])
            j = (i * 13) % TS
            A.rect(t, j, y, 1, 8, HONEY[2])
            for _ in range(3):
                x = rnd.randrange(TS)
                A.rect(t, x, y + 3 + rnd.randrange(3), rnd.randrange(4, 9), 1, HONEY[1])
    elif kind == "stone":       # 현관 돌 타일
        A.rect(t, 0, 0, TS, TS, H("a89c8c"))
        A.rect(t, 0, 0, TS, 1, H("847a6c")); A.rect(t, 0, 0, 1, TS, H("847a6c"))
        A.rect(t, 0, 16, TS, 1, H("847a6c")); A.rect(t, 16, 0, 1, 16, H("847a6c"))
        for _ in range(14):
            A.put(t, rnd.randrange(TS), rnd.randrange(TS), H("bdb2a2"))
    elif kind == "checker":     # 주방 체크무늬 장판 (아이보리·연두)
        for y in range(0, TS, 8):
            for x in range(0, TS, 8):
                A.rect(t, x, y, 8, 8, H("eee6c8") if (x // 8 + y // 8) % 2 == 0 else H("a9c27a"))
    elif kind == "bath":        # 화장실 민트 타일 16px (사용자 사진): 줄눈 + 위·왼쪽 하이라이트 + 군데군데 물때
        A.rect(t, 0, 0, TS, TS, MINT[0])
        for i in range(0, TS, 16):
            A.rect(t, i, 0, 1, TS, MINT[2]); A.rect(t, 0, i, TS, 1, MINT[2])
            A.rect(t, i + 1, 1, 1, TS - 1, MINT[1]); A.rect(t, 1, i + 1, TS - 1, 1, MINT[1])
        for _ in range(5):
            A.put(t, rnd.randrange(2, TS), rnd.randrange(2, TS), MINT[3])
    return t


def cap_tile(mask):
    """벽 윗면: 진한 호두색 + 바닥 쪽 가장자리 몰딩"""
    t = A.img(TS, TS)
    A.rect(t, 0, 0, TS, TS, WALNUT[2])
    for y in range(2, TS, 6):
        A.rect(t, 0, y, TS, 1, WALNUT[0])
    for bit, r in ((1, (0, 0, TS, 3)), (4, (0, TS - 3, TS, 3)), (8, (0, 0, 3, TS)), (2, (TS - 3, 0, 3, TS))):
        if mask & bit:
            A.rect(t, *r, WALNUT[1])
    return t


def face_strip(theme):
    s = A.img(TS, 96)
    if theme == "panel":        # 크림 세로 홈 판넬 + 몰딩 띠 + 진한 나무 징두리
        A.rect(s, 0, 0, TS, 6, WALNUT[1]); A.rect(s, 0, 5, TS, 1, WALNUT[2])      # 천장 몰딩
        A.rect(s, 0, 6, TS, 52, WALLPAPER[0])                                      # 크림 벽지 (사용자 사진)
        A.rect(s, 0, 6, TS, 2, WALLPAPER[1])                                       # 몰딩 아래 그늘
        motif = ((2, 0), (1, 1), (2, 1), (3, 1), (0, 2), (2, 2), (4, 2), (2, 3), (1, 4), (3, 4))   # 작은 꽃 문양 5×5
        for row, y0 in enumerate(range(9, 56, 8)):
            for x0 in range(0 if row % 2 == 0 else 8, TS, 16):
                for dx, dy in motif:
                    if y0 + dy < 57:
                        A.put(s, (x0 + 1 + dx) % TS, y0 + dy, WALLPAPER[2])
        A.rect(s, 0, 58, TS, 4, WALNUT[1]); A.rect(s, 0, 61, TS, 1, WALNUT[2])     # 몰딩 띠
        A.rect(s, 0, 62, TS, 28, WAINSCOT[0])                                      # 징두리: 세로 홈 판넬
        for x in range(0, TS, 8):
            A.rect(s, x, 62, 1, 28, WAINSCOT[2]); A.rect(s, x + 1, 62, 1, 28, WAINSCOT[1])
        A.rect(s, 0, 62, TS, 1, WAINSCOT[1])
        A.rect(s, 0, 90, TS, 6, WALNUT[2])                                         # 걸레받이
    elif theme == "kitchen":    # 아이보리 벽 + 연두 타일 (싱크대 쪽 벽)
        A.rect(s, 0, 0, TS, 6, WALNUT[1])
        A.rect(s, 0, 6, TS, 36, H("efe7cf"))
        for y in range(42, 90, 8):
            for x in range(0, TS, 8):
                A.rect(s, x, y, 8, 8, H("b9d08e") if (x // 8 + y // 8) % 2 else H("cfe0a8"))
            A.rect(s, 0, y, TS, 1, H("eef2e0"))
        A.rect(s, 0, 90, TS, 6, WALNUT[2])
    else:                       # 화장실: 하늘색 타일 벽 + 짙은 띠
        A.rect(s, 0, 0, TS, 6, H("7a9aa6"))
        for y in range(6, 90, 8):                                                  # 민트 작은 타일 (사용자 사진)
            A.rect(s, 0, y, TS, 8, MINT[1])
            A.rect(s, 0, y, TS, 1, MINT[2])
            for x in range(0, TS, 8):
                A.rect(s, x, y, 1, 8, MINT[2])
        A.rect(s, 0, 54, TS, 4, MINT[2])
        A.rect(s, 0, 90, TS, 6, H("7a9aa6"))
    return s


def face_tiles(theme, end):
    s = face_strip(theme)
    if "l" in end:
        A.rect(s, 0, 0, 2, 96, WALNUT[2])
    if "r" in end:
        A.rect(s, TS - 2, 0, 2, 96, WALNUT[2])
    return [s.crop((0, k * TS, TS, (k + 1) * TS)) for k in range(3)]


HIRES = ROOT / "build" / "furniture_user" / "hires"


def draw_at(src, size, colors=48):
    """그림을 최종 크기로 다시 그리기: 알파를 곱한 면적 평균으로 줄이고 → 색 수 제한 → 반투명 없이 딱 끊기.
    모든 가구가 화면에서 1픽셀 = 1픽셀이 되어 선명함이 고르게 된다"""
    r, g, b, a = src.split()
    pre = Image.composite(Image.merge("RGB", (r, g, b)), Image.new("RGB", src.size, (0, 0, 0)), a).resize(size, Image.BOX)
    al = a.resize(size, Image.BOX)
    pp, pa = pre.load(), al.load()
    rgb = Image.new("RGB", size, (0, 0, 0))
    pr = rgb.load()
    for y in range(size[1]):
        for x in range(size[0]):
            av = pa[x, y]
            if av:
                c = pp[x, y]
                pr[x, y] = (min(255, c[0] * 255 // av), min(255, c[1] * 255 // av), min(255, c[2] * 255 // av))
    mask = al.point(lambda v: 255 if v >= 128 else 0)
    # 색 줄이기는 보이는 칸의 색으로만 (투명 칸의 검정이 팔레트를 차지하지 않게)
    opaque = [pr[x, y] for y in range(size[1]) for x in range(size[0]) if mask.getpixel((x, y))]
    if opaque:
        sample = Image.new("RGB", (len(opaque), 1))
        sample.putdata(opaque)
        pal = sample.quantize(min(colors, len(set(opaque))), method=Image.Quantize.MEDIANCUT)
        rgb = rgb.quantize(palette=pal, dither=Image.Dither.NONE).convert("RGB")
    out = rgb.convert("RGBA")
    out.putalpha(mask)
    return out


def front_door():
    im = A.img(64, 32)
    A.rect(im, 0, 0, 64, 32, WALNUT[2])
    for i in range(2):
        A.rect(im, 2 + i * 31, 2, 29, 28, WALNUT[0])
        A.rect(im, 6 + i * 31, 6, 21, 8, WALNUT[1]); A.rect(im, 6 + i * 31, 18, 21, 8, WALNUT[1])
    A.rect(im, 29, 14, 2, 4, H("d8b45a")); A.rect(im, 34, 14, 2, 4, H("d8b45a"))
    return im


def main():
    src = json.loads(SRC.read_text(encoding="utf-8"))
    MW, MH = src["width"], src["height"]
    rooms = {k: v["rect_tiles"] for k, v in src["rooms"].items()}
    x0, y0, x1, y1 = rooms["main"]
    rooms["main"] = [x0, y0, SPLIT_X - 1, y1]
    rooms["living"] = [SPLIT_X + 1, y0, x1, y1]
    for d in src["doors"]:
        if d["room"] == "main":
            d["room"] = "living"          # 주방으로 가는 문은 이제 거실에 붙는다
    src["doors"].insert(0, {"rect_tiles": SPLIT_DOOR, "room": "main"})
    src["hide_spots"], src["patrol"] = HIDE, PATROL
    doors = [d for d in src["doors"] if not d.get("front_door")]
    fd = [d for d in src["doors"] if d.get("front_door")][0]["rect_tiles"]
    ids, count = tile_ids()
    OUT.mkdir(parents=True, exist_ok=True)
    cols = 10
    sheet = A.img(cols * TS, ((count + cols - 1) // cols) * TS)
    tiles = {ids[("floor", f)]: floor_tile(f) for f in FLOORS}
    tiles.update({ids[("cap", m)]: cap_tile(m) for m in range(16)})
    for th in THEMES:
        for e in ENDS:
            for k, t in enumerate(face_tiles(th, e)):
                tiles[ids[("face", th, e, k)]] = t
    for i, t in tiles.items():
        sheet.alpha_composite(t, ((i % cols) * TS, (i // cols) * TS))
    sheet.save(OUT / "tileset.png")
    (OUT / "props").mkdir(exist_ok=True)
    front_door().save(OUT / "props" / "front_door.png")

    # 타일 층: 인간의 집과 같은 규칙 (방 이름 대신 구역 테마)
    g = [["#"] * MW for _ in range(MH)]
    for name, (x0, y0, x1, y1) in rooms.items():
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = name
    for d in doors:
        x0, y0, x1, y1 = d["rect_tiles"]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = d["room"]

    def wall(x, y):
        return not (0 <= x < MW and 0 <= y < MH) or g[y][x] == "#"

    def face_index(x, y):
        for k in range(1, 4):
            if wall(x, y - k):
                return k - 1
        return None

    floor = [[-1] * MW for _ in range(MH)]
    walls = [[-1] * MW for _ in range(MH)]
    coll = [[0] * MW for _ in range(MH)]
    for y in range(MH):
        for x in range(MW):
            if wall(x, y):
                m = 0
                for bit, (dx, dy) in ((1, (0, -1)), (2, (1, 0)), (4, (0, 1)), (8, (-1, 0))):
                    if 0 <= x + dx < MW and 0 <= y + dy < MH and not wall(x + dx, y + dy):
                        m |= bit
                walls[y][x] = ids[("cap", m)]
                coll[y][x] = 1
                continue
            room = g[y][x]
            fk = FLOOR_OF[room]
            floor[y][x] = ids[("floor", "jang_%d_%d" % (x % JANG, y % JANG) if fk == "jang" else fk)]
            k = face_index(x, y)
            if k is not None:
                def is_face(xx):
                    return not wall(xx, y) and face_index(xx, y) is not None
                end = ("l" if not wall(x - 1, y) and not is_face(x - 1) else "") + ("r" if not wall(x + 1, y) and not is_face(x + 1) else "")
                walls[y][x] = ids[("face", THEME_OF[ZONE[room]], end, k)]
                coll[y][x] = 1
    for x in (fd[0], fd[0] + 1):
        walls[fd[1]][x] = -1
        coll[fd[1]][x] = 1

    import shutil
    import catalog as CAT
    cat = CAT.catalog()
    # 다른 챕터·사용자 그림은 props/챕터__이름.png 로 복사 (열린 그림도), 크기를 바꾼 것은 @퍼센트 복사본.
    # 안 쓰게 된 복사본은 지운다
    used = set()

    def sized(src, dst_name, scale):
        """편집기 크기 배율대로 그림을 만든다. 픽셀째 늘이지 않고 최종 크기로 다시 그린다 (draw_at):
        큰 AI 그림은 고해상도 사본(build/furniture_user/hires)에서, 없으면 원래 그림에서 (줄일 때만 깨끗하다)"""
        im = Image.open(src).convert("RGBA")
        if scale != 1:
            size = (max(1, round(im.width * scale)), max(1, round(im.height * scale)))
            hi = HIRES / Path(src).name
            if hi.exists() and Path(src).parent.name == "props_user":
                im = draw_at(Image.open(hi).convert("RGBA"), size)
            elif scale < 1:
                im = draw_at(im, size)
            else:   # 작은 원본을 키울 때는 어쩔 수 없이 픽셀째 (편집기에서 100% 이하를 권한다)
                im = im.resize(size, Image.NEAREST)
        im.save(OUT / "props" / dst_name)
        used.add(dst_name)
        return im.size

    objects = []
    for oid, name, x, y, scale in PLACE:
        p = cat[name]
        pct = round(scale * 100)
        scale = pct / 100
        stem = p["file"][:-4]
        fname = p["file"] if pct == 100 else f"{stem}@{pct}.png"
        if p["chapter"] != "chapter1_1980s" or pct != 100:
            w, h = sized(p["path"], fname, scale)
            op = p["path"].with_name(p["path"].stem + "_open.png")
            if op.exists():
                sized(op, fname.replace(".png", "_open.png") if pct == 100 else f"{stem}_open@{pct}.png", scale)
        else:
            w, h = p["w"], p["h"]
        base = y + h - 2
        kind = p["kind"]
        tx, ty = min(MW - 1, max(0, (x + w // 2) // TS)), min(MH - 1, max(0, base // TS))
        room = g[ty][tx] if g[ty][tx] != "#" else "main"
        boxes = [[round(c[0] * scale), round(c[1] * scale), max(1, round(c[2] * scale)), max(1, round(c[3] * scale))] for c in p["coll"]]
        objects.append({
            "id": oid, "sprite": f"props/{fname}", "x": x, "y": y, "w": w, "h": h, "scale": scale,
            "layer": "wall_decor" if kind == "wall" else ("rugs" if kind == "rug" else "objects"), "kind": kind, "sort_y": base,
            "collision": [[x + c[0], y + c[1], c[2], c[3]] for c in boxes] if kind == "furniture" else [],
            "walk_under": p["walk_under"], "room": room,
        })
    for f in set((OUT / "props").glob("*__*.png")) | set((OUT / "props").glob("*@*.png")):   # 둘 다 맞는 이름은 한 번만
        if f.name not in used:
            f.unlink()
            imp = f.with_name(f.name + ".import")
            if imp.exists():
                imp.unlink()
    # 가구 위 소품(decor): 발밑이 어떤 가구 그림 안에 있으면 그 가구 바로 앞에 그린다 (인간의 집과 같은 규칙)
    for o in objects:
        if o["kind"] != "decor":
            continue
        fx, fy = o["x"] + o["w"] / 2, o["y"] + o["h"] - 2
        under = [q for q in objects if q["kind"] == "furniture" and q["x"] <= fx < q["x"] + q["w"] and q["y"] <= fy < q["sort_y"]]
        if under:
            host = max(under, key=lambda q: q["sort_y"])
            o["sort_y"] = host["sort_y"] + 0.01
            o["on"] = host["id"]
    objects.append({"id": "front_door", "sprite": "props/front_door.png", "x": fd[0] * TS, "y": fd[1] * TS,
                    "w": 64, "h": 32, "layer": "wall_decor", "kind": "wall", "sort_y": fd[1] * TS + 32,
                    "collision": [], "room": "kitchen"})
    # 가구 그림자 (아래쪽 절반 실루엣을 (+4, +3), 원룸·마트와 같은 규칙)
    sh = Image.new("RGBA", (MW * TS, MH * TS), (0, 0, 0, 0))
    sp = sh.load()
    for o in objects:
        if o["kind"] != "furniture":
            continue
        im = Image.open(OUT / o["sprite"]).convert("RGBA")
        ip = im.load()
        for yy in range(im.size[1] // 2, im.size[1]):
            for xx in range(im.size[0]):
                X, Y = o["x"] + 4 + xx, o["y"] + 3 + yy
                if ip[xx, yy][3] and 0 <= X < MW * TS and 0 <= Y < MH * TS:
                    sp[X, Y] = (40, 24, 18, 70)
    sh.save(OUT / "shadows.png")
    # 탈출구: 편집기에 탈출구멍(escape_hole)을 놓으면 그 구멍 앞 바닥이 출구(안전구역)이고 햄스터도 거기서 시작한다.
    # 없으면 원래 현관 매트 (사용자 요청 2026-12-18)
    exit_rect, spawn = src.get("exit_rect", [112, 1064, 96, 84]), src.get("spawn", [160, 1040])
    hole = next((o for o in objects if "escape_hole" in o["sprite"]), None)
    if hole:
        bottom = hole["y"] + hole["h"]
        ex0 = max(TS, hole["x"] - 8)
        ex1 = min((MW - 1) * TS, hole["x"] + hole["w"] + 8)
        cx = (hole["x"] + hole["w"] // 2) // TS
        below = min(MH - 1, (bottom + 16) // TS)
        if coll[below][cx] == 0:
            # 윗벽(또는 옆벽)의 구멍: 구멍 아래 바닥이 출구
            ey0, ey1 = max(TS, bottom - 6), min((MH - 1) * TS, bottom + 40)
            spawn = [(ex0 + ex1) // 2, min(ey1 - 8, bottom + 22)]
        else:
            # 아랫벽 쪽 구멍 (아래가 벽): 구멍 자리와 그 위 바닥이 출구, 구멍 바로 위에서 시작
            ey1 = min((MH - 1) * TS, bottom)
            ey0 = max(TS, ey1 - 48)
            spawn = [(ex0 + ex1) // 2, ey0 + 12]
        exit_rect = [ex0, ey0, ex1 - ex0, ey1 - ey0]
        print("탈출구:", hole["id"], "출구", exit_rect, "시작", spawn)
    data = {
        "name": "house_1980", "label": "1980년대 오래된 가정집 (Chapter 1, 빈 집)",
        "asset_dir": "res://assets/chapter1_1980s/map/",
        "tile_size": TS, "width": MW, "height": MH,
        "tileset": {"image": "tileset.png", "columns": cols, "count": count},
        "layers": {"floor": floor, "walls": walls},
        "shadows": "shadows.png",
        "collision_tiles": coll,
        # 구역 4개: 안방·거실·주방·화장실
        "rooms": {k: {"label": ZONE_LABEL[ZONE[k]], "zone": ZONE[k], "rect_tiles": list(v), "floor": FLOOR_OF[k]} for k, v in rooms.items()},
        "zones": ZONE_LABEL,
        "doors": src["doors"],
        "cap_tiles": {"h": ids[("cap", 1 | 4)], "v": ids[("cap", 2 | 8)]},
        "exit_rect": exit_rect, "spawn": spawn,
        "hide_spots": src.get("hide_spots", []), "patrol": src.get("patrol", []),
        "draw_order": ["floor", "walls", "wall_decor", "rugs", "shadows", "objects(sort_y)"],
        "objects": objects,
    }
    (OUT / "map.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("house_1980 empty map:", MW, "x", MH, "tiles", count)


if __name__ == "__main__":
    main()
