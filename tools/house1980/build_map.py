"""1980년대 오래된 가정집 (새 챕터 1) 맵: 바닥·벽 타일 + 사용자 가구 그림 배치 (tools/house1980/furniture.py).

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
import furniture as F  # noqa: E402

# (id, 가구 그림, x, y) — 그림 왼쪽 위 (px). id 가 f_/k_ 로 시작하면 뒤질 수 있는 가구 (판의 spots)
PLACE = [
    # 거실 겸 안방 — 인간의 집처럼 묶어서: 왼쪽은 안방(윗벽 자개장·이불장·경대, 왼쪽 벽 이부자리·반닫이·장식장),
    # 오른쪽은 거실(윗벽 TV 받침장 → 그 아래 러그·밥상·방석 → 러그 아래 TV 를 보는 소파)
    ("f_wardrobe", "jagae_wardrobe", 40, 34), ("f_cabinet", "wood_cabinet", 142, 70), ("w_calendar", "calendar", 172, 32),
    ("f_vanity", "vanity", 238, 62),
    ("w_clock", "wall_clock", 330, 50), ("f_tv", "tv_stand", 369, 94), ("w_frame", "wall_frame", 478, 52),
    ("d_plant", "plant", 480, 116),
    ("d_bedding", "bedding", 40, 190), ("f_bandaji", "bandaji", 36, 262), ("f_display", "display_cabinet", 40, 350),
    ("f_drawers", "drawer_chest", 130, 496), ("d_fan", "fan", 240, 512),
    ("r_rug", "rug_floral", 316, 196), ("d_lowtable", "low_table", 381, 236),
    ("r_cushion1", "cushion_red", 340, 250), ("r_cushion2", "cushion_blue", 468, 250), ("r_cushion3", "cushion_red", 404, 282),
    ("d_sofa", "sofa_back", 349, 334),
    # 주방: 윗벽 찬장·냉장고, 아랫벽 싱크대 (현관·화장실 통로는 비움)
    ("k_cupboard", "cupboard", 580, 272), ("k_fridge", "fridge", 666, 278), ("k_sink", "sink", 580, 496),
    # 화장실: 윗벽에 욕조, 세면대, 변기
    ("b_tub", "bathtub", 580, 100), ("b_basin", "washbasin", 714, 110), ("b_toilet", "toilet", 752, 108),
]

SRC = ROOT / "assets" / "chapter1_oneroom" / "map" / "map.json"
OUT = ROOT / "assets" / "chapter1_1980s" / "map"
TS = 32
H = A.hexc

# 방 → 구역
ZONE = {"main": "home", "kitchen": "kitchen", "bath": "bathroom"}
ZONE_LABEL = {"home": "거실 겸 안방", "kitchen": "주방", "bathroom": "화장실"}
FLOOR_OF = {"main": "maru", "kitchen": "checker", "bath": "bath"}
THEME_OF = {"home": "panel", "kitchen": "kitchen", "bathroom": "bath"}

FLOORS = ["maru", "stone", "checker", "bath"]
THEMES = ["panel", "kitchen", "bath"]
ENDS = ["", "l", "r", "lr"]

WALNUT = (H("4a2c1c"), H("6b4128"), H("3a2014"))     # 진한 호두색 (기본, 밝은, 어두운)
CREAM = (H("efe4c8"), H("f8f0dc"), H("d8ccb0"))
HONEY = (H("c98d4e"), H("dba566"), H("a86f38"))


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


def floor_tile(kind):
    t = A.img(TS, TS)
    rnd = random.Random(kind)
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
    elif kind == "bath":        # 화장실 작은 하늘색 타일
        A.rect(t, 0, 0, TS, TS, H("bfe0ea"))
        for i in range(0, TS, 8):
            A.rect(t, i, 0, 1, TS, H("f2f6f4")); A.rect(t, 0, i, TS, 1, H("f2f6f4"))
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
        A.rect(s, 0, 6, TS, 52, CREAM[0])
        for x in range(0, TS, 8):
            A.rect(s, x, 6, 1, 52, CREAM[2]); A.rect(s, x + 1, 6, 1, 52, CREAM[1])
        A.rect(s, 0, 58, TS, 4, WALNUT[1]); A.rect(s, 0, 61, TS, 1, WALNUT[2])     # 몰딩 띠
        A.rect(s, 0, 62, TS, 28, WALNUT[0])                                        # 징두리 판넬
        for x in range(0, TS, 16):
            A.rect(s, x, 62, 1, 28, WALNUT[2]); A.rect(s, x + 1, 62, 1, 28, WALNUT[1])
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
        for y in range(6, 90, 8):
            A.rect(s, 0, y, TS, 8, H("cfe8ef"))
            A.rect(s, 0, y, TS, 1, H("f2f6f4"))
            for x in range(0, TS, 8):
                A.rect(s, x, y, 1, 8, H("f2f6f4"))
        A.rect(s, 0, 54, TS, 4, H("5f8fa6"))
        A.rect(s, 0, 90, TS, 6, H("7a9aa6"))
    return s


def face_tiles(theme, end):
    s = face_strip(theme)
    if "l" in end:
        A.rect(s, 0, 0, 2, 96, WALNUT[2])
    if "r" in end:
        A.rect(s, TS - 2, 0, 2, 96, WALNUT[2])
    return [s.crop((0, k * TS, TS, (k + 1) * TS)) for k in range(3)]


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
            floor[y][x] = ids[("floor", FLOOR_OF[room])]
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

    info = F.build()
    objects = []
    for oid, name, x, y in PLACE:
        p = info[name]
        w, h = p["w"], p["h"]
        base = y + h - 2
        wall_obj = p["kind"] == "wall"
        tx, ty = min(MW - 1, (x + w // 2) // TS), min(MH - 1, base // TS)
        room = g[ty][tx] if g[ty][tx] != "#" else "main"
        objects.append({
            "id": oid, "sprite": f"props/{name}.png", "x": x, "y": y, "w": w, "h": h,
            "layer": "wall_decor" if wall_obj else ("rugs" if p["kind"] == "rug" else "objects"), "kind": p["kind"], "sort_y": base,
            "collision": [] if (wall_obj or p["kind"] == "rug") else [[x + 2, y + h - p["coll_h"] - 2, w - 4, p["coll_h"]]],
            "walk_under": False, "room": room,
        })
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
    data = {
        "name": "house_1980", "label": "1980년대 오래된 가정집 (Chapter 1, 빈 집)",
        "asset_dir": "res://assets/chapter1_1980s/map/",
        "tile_size": TS, "width": MW, "height": MH,
        "tileset": {"image": "tileset.png", "columns": cols, "count": count},
        "layers": {"floor": floor, "walls": walls},
        "shadows": "shadows.png",
        "collision_tiles": coll,
        # 방은 인간의 집 그대로(문 잠금 단위), 구역(zone)은 3개: 집·주방·화장실
        "rooms": {k: {"label": ZONE_LABEL[ZONE[k]], "zone": ZONE[k], "rect_tiles": list(v), "floor": FLOOR_OF[k]} for k, v in rooms.items()},
        "zones": ZONE_LABEL,
        "doors": src["doors"],
        "cap_tiles": {"h": ids[("cap", 1 | 4)], "v": ids[("cap", 2 | 8)]},
        "exit_rect": src.get("exit_rect", [112, 1064, 96, 84]), "spawn": src.get("spawn", [160, 1040]),
        "hide_spots": src.get("hide_spots", []), "patrol": src.get("patrol", []),
        "draw_order": ["floor", "walls", "wall_decor", "rugs", "shadows", "objects(sort_y)"],
        "objects": objects,
    }
    (OUT / "map.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("house_1980 empty map:", MW, "x", MH, "tiles", count)


if __name__ == "__main__":
    main()
