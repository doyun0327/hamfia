"""자취생의 원룸 (Chapter 1) 맵 빌더. 표준 라이브러리만 쓴다 (Pillow 없이).

사용:
  python3 tools/one_room/build_map.py check   # 같은 규칙으로 인간의 집 타일을 다시 만들어 map.json 과 같은지 검사
  python3 tools/one_room/build_map.py map     # assets/chapter1_oneroom/map/map.json 생성

그림은 새로 그리지 않는다. 인간의 집 타일셋(tileset.png)과 가구 그림(props/*.png)을 그대로 쓰고
(map.json 의 "asset_dir"), 가구 충돌 상자·밑으로 지나가기 정보도 인간의 집 map.json 에서 가져온다.
가구 그림자(shadows.png)는 Godot 로 굽는다:
  Godot --headless --path . -s res://tools/one_room/bake_shadows.gd
"""
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOUSE = ROOT / "assets" / "chapter2_house" / "map"
OUT = ROOT / "assets" / "chapter1_oneroom" / "map"
TS = 32
SPR_PAD = 2

# 인간의 집 타일셋 순서 (tools/house_art/build_map.py build_tileset 과 같아야 한다)
FLOORS = ["oak", "oak_light", "walnut", "checker", "bath", "terracotta"]
THEMES = ["bed", "bath", "study", "living", "kitchen", "hall"]
ENDS = ["", "l", "r", "lr"]


def tile_ids():
    ids = {}
    n = 0
    for f in FLOORS:
        ids[("floor", f)] = n; n += 1
    for m in range(16):
        ids[("cap", m)] = n; n += 1
    for th in THEMES:
        for end in ENDS:
            for k in range(3):
                ids[("face", th, end, k)] = n; n += 1
    return ids, n


# ---------------------------------------------------------------- 타일 층 (인간의 집 빌더와 같은 규칙)
def build_layers(rooms, doors, front_door, mw, mh):
    ids, _ = tile_ids()
    g = [["#"] * mw for _ in range(mh)]
    for name, r in rooms.items():
        x0, y0, x1, y1 = r["rect"]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = name
    for x0, y0, x1, y1, room in doors:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = room

    def is_wall(x, y):
        return not (0 <= x < mw and 0 <= y < mh) or g[y][x] == "#"

    def face_index(x, y):
        for d in range(1, 4):
            if is_wall(x, y - d):
                return d - 1
        return None

    floor = [[-1] * mw for _ in range(mh)]
    walls = [[-1] * mw for _ in range(mh)]
    coll = [[0] * mw for _ in range(mh)]
    for y in range(mh):
        for x in range(mw):
            if is_wall(x, y):
                m = 0
                for bit, (dx, dy) in ((1, (0, -1)), (2, (1, 0)), (4, (0, 1)), (8, (-1, 0))):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < mw and 0 <= ny < mh and not is_wall(nx, ny):
                        m |= bit
                walls[y][x] = ids[("cap", m)]
                coll[y][x] = 1
                continue
            room = g[y][x]
            floor[y][x] = ids[("floor", rooms[room]["floor"])]
            k = face_index(x, y)
            if k is not None:
                def is_face(xx):
                    return not is_wall(xx, y) and face_index(xx, y) is not None
                end = ""
                if not is_wall(x - 1, y) and not is_face(x - 1):
                    end += "l"
                if not is_wall(x + 1, y) and not is_face(x + 1):
                    end += "r"
                walls[y][x] = ids[("face", rooms[room]["theme"], end, k)]
                coll[y][x] = 1
    fx, fy = front_door
    for x in (fx, fx + 1):
        walls[fy][x] = -1
        coll[fy][x] = 1
    return g, floor, walls, coll


def cmd_check():
    """인간의 집 방 배치로 타일을 다시 만들어, 저장된 map.json 과 한 칸도 다르지 않은지 본다."""
    d = json.loads((HOUSE / "map.json").read_text(encoding="utf-8"))
    themes = {"bedroom": "bed", "bathroom": "bath", "study": "study", "hall": "hall",
              "entrance": "hall", "living": "living", "kitchen": "kitchen"}
    rooms = {k: {"rect": v["rect_tiles"], "floor": v["floor"], "theme": themes[k]} for k, v in d["rooms"].items()}
    doors = [tuple(x["rect_tiles"]) + (x["room"],) for x in d["doors"] if not x.get("front_door")]
    fd = [x for x in d["doors"] if x.get("front_door")][0]["rect_tiles"]
    _, floor, walls, coll = build_layers(rooms, doors, (fd[0], fd[1]), d["width"], d["height"])
    ok = floor == d["layers"]["floor"] and walls == d["layers"]["walls"] and coll == d["collision_tiles"]
    print("house layers reproduced:", ok)
    _, count = tile_ids()
    print("tileset count:", count, "==", d["tileset"]["count"])
    return 0 if ok and count == d["tileset"]["count"] else 1


# ---------------------------------------------------------------- 원룸 배치
MW, MH = 26, 19
ROOMS = {
    "main":    dict(rect=(1, 1, 16, 17),  floor="oak_light", theme="bed",     label="원룸"),
    "bath":    dict(rect=(18, 1, 24, 7),  floor="bath",      theme="bath",    label="화장실"),
    "kitchen": dict(rect=(18, 9, 24, 17), floor="checker",   theme="kitchen", label="현관·부엌"),
}
DOORS = [
    (23, 8, 24, 8, "kitchen"),    # 화장실 ↔ 현관·부엌 (가로 문, 2칸. 냉장고·싱크대 옆 빈 벽)
    (17, 12, 17, 17, "main"),     # 현관·부엌 ↔ 원룸 (세로 통로. 위 3칸은 벽 앞면이라 실제 길은 아래 3칸)
]
FRONT_DOOR = (22, 18)
EXIT_RECT = [688, 492, 96, 84]    # 현관 매트 (현관문 바로 안쪽)
SPAWN = [736, 470]
# 고양이에게 들켰을 때 숨는 곳 (출입구 + 침대 밑 + 책상 밑 + 화장실)
HIDE = [[736, 534], [114, 230], [326, 190], [676, 214]]
# 기본 고양이 순찰 (스테이지에 cat_patrol 이 없을 때)
PATROL = [[300, 450], [480, 330], [120, 340], [740, 440]]

# (id, 소품, x, y, 옵션) — x, y 는 그림 내용의 왼쪽 위 (인간의 집 PLACE 와 같은 기준)
PLACE = [
    # 원룸
    ("r_window", "window_big", 330, 40, {}),
    ("r_frame", "frame_landscape", 96, 48, {}),
    ("r_bed", "bed", 50, 100, {}),
    ("r_bunny", "plush_bunny", 142, 196, {"on": "r_bed"}),
    ("r_ns", "nightstand", 186, 112, {}),
    ("r_clock", "alarm_clock", 200, 108, {"on": "r_ns"}),
    ("r_desk", "desk", 250, 110, {}),
    ("r_monitor", "monitor", 298, 80, {"on": "r_desk"}),
    ("r_lamp", "desk_lamp", 256, 88, {"on": "r_desk"}),
    ("r_keyboard", "keyboard", 306, 124, {"on": "r_desk"}),
    ("r_papers", "papers", 356, 112, {"on": "r_desk"}),
    ("r_chair", "office_chair", 297, 168, {}),
    ("r_wardrobe", "wardrobe", 420, 30, {}),
    ("r_laundry", "laundry_basket", 470, 230, {}),
    ("r_rug", "rug_bedroom", 190, 300, {}),
    ("r_table", "coffee_table", 210, 330, {}),
    ("r_tea", "tea_set", 232, 340, {"on": "r_table"}),
    ("r_mag", "magazines", 286, 344, {"on": "r_table"}),
    ("r_lampf", "floor_lamp", 150, 300, {}),
    ("r_dresser", "dresser", 40, 452, {}),
    ("r_perfume", "perfume", 58, 456, {"on": "r_dresser"}),
    ("r_pouf", "pouf_lav", 330, 470, {}),
    ("r_boxes", "boxes", 430, 470, {}),
    ("r_plant", "plant_small", 500, 400, {}),
    ("r_catbed", "cat_bed", 180, 500, {}),
    ("r_bowl", "pet_bowl", 260, 530, {}),
    # 화장실
    ("b_rack", "towel_rack", 600, 56, {}),
    ("b_toilet", "toilet", 590, 100, {}),
    ("b_tp", "toilet_paper", 644, 158, {}),
    ("b_mirror", "mirror_round", 724, 42, {}),
    ("b_vanity", "vanity", 712, 96, {}),
    ("b_mat", "bath_mat", 650, 196, {}),
    # 현관·부엌
    ("k_fridge", "fridge", 580, 280, {}),
    ("k_counter", "counter_plain", 656, 328, {}),
    ("k_toaster", "toaster", 662, 320, {"on": "k_counter"}),
    ("k_shoecab", "shoe_cabinet", 584, 430, {}),
    ("k_mat", "door_mat", 701, 524, {}),
]


def png_size(path):
    b = path.read_bytes()[:24]
    return struct.unpack(">II", b[16:24])


def house_prop_info():
    """소품 이름 → {layer, kind, colls(그림 내용 왼쪽 위 기준), walk_under} (인간의 집에서 첫 사용 예)"""
    d = json.loads((HOUSE / "map.json").read_text(encoding="utf-8"))
    info = {}
    for o in d["objects"]:
        name = Path(o["sprite"]).stem
        if name in info:
            continue
        cx, cy = o["x"] + SPR_PAD, o["y"] + SPR_PAD
        info[name] = {
            "layer": o["layer"], "kind": o["kind"], "walk_under": bool(o.get("walk_under", False)),
            "colls": [[c[0] - cx, c[1] - cy, c[2], c[3]] for c in o["collision"]],
        }
    return info


def cmd_map():
    OUT.mkdir(parents=True, exist_ok=True)
    g, floor, walls, coll = build_layers(ROOMS, DOORS, FRONT_DOOR, MW, MH)
    info = house_prop_info()
    objects, by_id = [], {}
    for oid, name, x, y, opt in PLACE:
        pi = info[name]
        w, h = png_size(HOUSE / "props" / f"{name}.png")
        o = {
            "id": oid, "sprite": f"props/{name}.png",
            "x": x - SPR_PAD, "y": y - SPR_PAD, "w": w, "h": h,
            "layer": pi["layer"], "kind": pi["kind"],
            "sort_y": y + h - 2 * SPR_PAD,
            "collision": [[x + c[0], y + c[1], c[2], c[3]] for c in pi["colls"]],
            "walk_under": pi["walk_under"],
            "room": g[min(MH - 1, max(0, (y + h) // TS - 1))][min(MW - 1, max(0, (x + w // 2) // TS))],
        }
        if "on" in opt:
            parent = by_id[opt["on"]]
            o["on"] = opt["on"]
            o["sort_y"] = parent["sort_y"] + 0.01 * (1 + sum(1 for q in objects if q.get("on") == opt["on"]))
        objects.append(o)
        by_id[oid] = o
    fx, fy = FRONT_DOOR
    objects.append({"id": "front_door", "sprite": "props/front_door.png", "x": fx * TS, "y": fy * TS,
                    "w": 64, "h": 32, "layer": "wall_decor", "kind": "wall", "sort_y": fy * TS + 32,
                    "collision": [], "room": "kitchen"})
    ids, count = tile_ids()
    data = {
        "name": "one_room", "label": "자취생의 원룸 (Chapter 1)",
        "asset_dir": "res://assets/chapter2_house/map/",
        "tile_size": TS, "width": MW, "height": MH,
        "tileset": {"image": "tileset.png", "columns": 10, "count": count},
        "layers": {"floor": floor, "walls": walls},
        "shadows": "shadows.png",
        "collision_tiles": coll,
        "rooms": {k: {"label": v["label"], "rect_tiles": list(v["rect"]), "floor": v["floor"]} for k, v in ROOMS.items()},
        "doors": [{"rect_tiles": [d[0], d[1], d[2], d[3]], "room": d[4]} for d in DOORS]
                 + [{"rect_tiles": [fx, fy, fx + 1, fy], "room": "outside", "front_door": True}],
        # 닫힌 문 자리 벽 윗면 그림 (가로 벽 = 위아래가 바닥, 세로 벽 = 좌우가 바닥)
        "cap_tiles": {"h": ids[("cap", 1 | 4)], "v": ids[("cap", 2 | 8)]},
        "exit_rect": EXIT_RECT, "spawn": SPAWN, "hide_spots": HIDE, "patrol": PATROL,
        "draw_order": ["floor", "walls", "wall_decor", "rugs", "shadows", "objects(sort_y)"],
        "objects": objects,
    }
    (OUT / "map.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("one_room map.json: objects", len(objects))


if __name__ == "__main__":
    sys.exit({"check": cmd_check, "map": cmd_map}[sys.argv[1]]() or 0)
