"""인간의 집(Chapter 2 일반 가정집) 내부 맵 빌더.

사용:
  python tools/house_art/build_map.py raw      # 소품 원본 PNG → build/house_raw/ (MCP 외곽선 처리용)
  python tools/house_art/build_map.py map      # 타일셋·map.json·그림자·미리보기 생성

레이어 (아래 → 위):
  floor(타일) → walls(타일: 벽 윗면+앞면) → wall_decor(벽 장식) → rugs(깔개)
  → shadows(가구 그림자, 반투명) → objects(가구+소품, 발밑 y 순 정렬)
충돌: collision_tiles(벽·벽 앞면 = 1) + 각 가구의 collision 사각형(월드 px).
"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import pal  # noqa: E402
import props  # noqa: E402
import tiles16 as tiles  # noqa: E402

# 소품 PNG 둘레 외곽선 여백 (export16.py: 16px 밀도 1도트 → 2px)
SPR_PAD = 2

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "chapter2_house" / "map"
RAW = ROOT / "build" / "house_raw"
TS = 32
MW, MH = 44, 37

# ---------------------------------------------------------------- 방 배치 (타일 좌표, 끝 포함)
ROOMS = {
    "bedroom":  dict(rect=(1, 1, 15, 15),  floor="oak_light",  theme="bed",     label="침실"),
    "bathroom": dict(rect=(17, 1, 25, 15), floor="bath",       theme="bath",    label="화장실"),
    "study":    dict(rect=(27, 1, 42, 15), floor="walnut",     theme="study",   label="서재"),
    "hall":     dict(rect=(1, 17, 42, 22), floor="oak",        theme="hall",    label="복도"),
    "entrance": dict(rect=(1, 24, 9, 35),  floor="terracotta", theme="hall",    label="현관"),
    "living":   dict(rect=(11, 24, 28, 35), floor="oak",       theme="living",  label="거실"),
    "kitchen":  dict(rect=(30, 24, 42, 35), floor="checker",   theme="kitchen", label="주방"),
}
# 문/통로: (x0, y0, x1, y1, 바닥을 따를 방)
DOORS = [
    (7, 16, 8, 16, "hall"), (20, 16, 21, 16, "hall"), (33, 16, 34, 16, "hall"),
    (4, 23, 5, 23, "hall"), (12, 23, 14, 23, "hall"), (35, 23, 36, 23, "hall"),
    (29, 27, 29, 33, "living"), (10, 28, 10, 33, "living"),
]
FRONT_DOOR = (4, 36)  # 2타일 폭, 남쪽 바깥벽

# ---------------------------------------------------------------- 가구·소품 배치 (월드 px, 스프라이트 내용 왼쪽 위)
# (id, 소품, x, y, 옵션) 옵션: on=부모 id (그 가구 위에 올린 소품, 부모 바로 뒤에 그림)
PLACE = [
    # 침실
    ("bed_dresser", "dresser", 40, 92, {}),
    ("bed_perfume", "perfume", 58, 96, {"on": "bed_dresser"}),
    ("bed_frame", "frame_landscape", 66, 48, {}),
    ("bed_portrait", "frame_portrait", 250, 46, {}),
    ("bed_bed", "bed", 200, 100, {}),
    ("bed_bunny", "plush_bunny", 292, 196, {"on": "bed_bed"}),
    ("bed_ns_l", "nightstand", 152, 112, {}),
    ("bed_lamp", "table_lamp", 162, 92, {"on": "bed_ns_l"}),
    ("bed_ns_r", "nightstand", 332, 112, {}),
    ("bed_clock", "alarm_clock", 346, 108, {"on": "bed_ns_r"}),
    ("bed_wardrobe", "wardrobe", 392, 30, {}),
    ("bed_rug", "rug_bedroom", 178, 300, {}),
    ("bed_slippers", "slippers", 172, 306, {}),
    ("bed_laundry", "laundry_basket", 444, 226, {}),
    ("bed_pouf", "pouf_lav", 420, 400, {}),
    ("bed_plant", "plant_small", 44, 446, {}),
    # 화장실
    ("bath_rack", "towel_rack", 566, 56, {}),
    ("bath_tub", "bathtub", 552, 112, {}),
    ("bath_duck", "rubber_duck", 598, 236, {"on": "bath_tub"}),
    ("bath_window", "window_small", 676, 40, {}),
    ("bath_toilet", "toilet", 680, 100, {}),
    ("bath_tp", "toilet_paper", 734, 158, {}),
    ("bath_mirror", "mirror_round", 766, 42, {}),
    ("bath_vanity", "vanity", 752, 96, {}),
    ("bath_mat", "bath_mat", 652, 240, {}),
    ("bath_washer", "washer", 760, 404, {}),
    ("bath_plant", "plant_small", 562, 446, {}),
    # 서재
    ("st_shelf1", "bookshelf", 872, 30, {}),
    ("st_shelf2", "bookshelf", 974, 30, {}),
    ("st_window", "window_big", 1268, 40, {}),
    ("st_desk", "desk", 1090, 110, {}),
    ("st_monitor", "monitor", 1138, 80, {"on": "st_desk"}),
    ("st_lamp", "desk_lamp", 1096, 88, {"on": "st_desk"}),
    ("st_keyboard", "keyboard", 1146, 124, {"on": "st_desk"}),
    ("st_papers", "papers", 1196, 112, {"on": "st_desk"}),
    ("st_mug", "mug", 1226, 104, {"on": "st_desk"}),
    ("st_chair", "office_chair", 1137, 168, {}),
    ("st_plant", "plant_big", 1300, 120, {}),
    ("st_books", "book_stack", 1004, 204, {}),
    ("st_rug", "rug_study", 1180, 330, {}),
    ("st_lampf", "floor_lamp", 1234, 318, {}),
    ("st_arm", "armchair_butter", 1270, 360, {}),
    ("st_globe", "globe", 1052, 360, {}),
    ("st_boxes", "boxes", 876, 430, {}),
    # 복도
    ("h_plant", "plant_big", 40, 604, {}),
    ("h_frame", "frame_landscape", 330, 560, {}),
    ("h_console", "console_table", 312, 608, {}),
    ("h_vase", "vase_flowers", 336, 588, {"on": "h_console"}),
    ("h_runner", "runner_rug", 520, 664, {}),
    ("h_portrait", "frame_portrait", 760, 566, {}),
    ("h_small", "frame_small", 800, 576, {}),
    ("h_clock", "wall_clock", 900, 568, {}),
    ("h_catbed", "cat_bed", 1220, 666, {}),
    ("h_bowl", "pet_bowl", 1290, 706, {}),
    ("h_plant2", "plant_small", 1330, 610, {}),
    # 현관
    ("e_coat", "coat_rack", 50, 772, {}),
    ("e_shoecab", "shoe_cabinet", 208, 816, {}),
    ("e_umbrella", "umbrella_stand", 272, 962, {}),
    ("e_mat", "door_mat", 125, 1100, {}),
    ("e_sneakers", "sneakers", 70, 1084, {}),
    ("e_boots", "boots", 232, 1092, {}),
    ("e_plant", "plant_small", 42, 990, {}),
    # 거실
    ("l_frame", "frame_landscape", 870, 790, {}),
    ("l_clock", "wall_clock", 520, 786, {}),
    ("l_plant", "plant_big", 500, 812, {}),
    ("l_tvcab", "tv_cabinet", 600, 830, {}),
    ("l_tv", "tv", 624, 760, {"on": "l_tvcab"}),
    ("l_rug", "rug_living", 570, 906, {}),
    ("l_table", "coffee_table", 628, 952, {}),
    ("l_tea", "tea_set", 650, 962, {"on": "l_table"}),
    ("l_mag", "magazines", 704, 966, {"on": "l_table"}),
    ("l_remote", "remote", 690, 972, {"on": "l_table"}),
    ("l_sofa", "sofa_back", 580, 1040, {}),
    ("l_arm", "armchair_pink", 392, 918, {}),
    ("l_lampf", "floor_lamp", 366, 1040, {}),
    ("l_side", "side_table", 832, 1072, {}),
    ("l_sidelamp", "table_lamp", 842, 1052, {"on": "l_side"}),
    ("l_pouf", "pouf_pink", 834, 940, {}),
    # 주방
    ("k_fridge", "fridge", 968, 760, {}),
    ("k_spice", "shelf_spices", 1048, 784, {}),
    ("k_counter", "counter_plain", 1044, 808, {}),
    ("k_toaster", "toaster", 1050, 800, {"on": "k_counter"}),
    ("k_board", "cutting_board", 1078, 812, {"on": "k_counter"}),
    ("k_hood", "range_hood", 1187, 770, {}),
    ("k_stove", "stove", 1188, 808, {}),
    ("k_kettle", "kettle", 1194, 800, {"on": "k_stove"}),
    ("k_window", "window_small", 1286, 772, {}),
    ("k_sink", "counter_sink", 1258, 808, {}),
    ("k_mat", "kitchen_mat", 1266, 912, {}),
    ("k_chair_n1", "chair_front", 1138, 922, {}),
    ("k_chair_n2", "chair_front", 1212, 922, {}),
    ("k_table", "dining_table", 1120, 962, {}),
    ("k_fruit", "fruit_bowl", 1144, 972, {"on": "k_table"}),
    ("k_vase", "vase_flowers", 1228, 960, {"on": "k_table"}),
    ("k_chair_s1", "chair_back", 1138, 1032, {}),
    ("k_chair_s2", "chair_back", 1212, 1032, {}),
    ("k_trash", "trash_bin", 1332, 1084, {}),
    ("k_plant", "plant_small", 968, 1092, {}),
]

LAYER_ORDER = {"wall": 0, "rug": 1, "furniture": 2, "decor": 2}


def room_grid():
    g = [["#"] * MW for _ in range(MH)]
    for name, r in ROOMS.items():
        x0, y0, x1, y1 = r["rect"]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = name
    for x0, y0, x1, y1, room in DOORS:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = room
    return g


def is_wall(g, x, y):
    if not (0 <= x < MW and 0 <= y < MH):
        return True
    return g[y][x] == "#"


def face_index(g, x, y):
    for d in range(1, 4):
        if is_wall(g, x, y - d):
            return d - 1
    return None


def build_tileset():
    ts = []
    ids = {}
    for name, fn in tiles.FLOORS.items():
        ids[("floor", name)] = len(ts); ts.append(fn())
    for m in range(16):
        ids[("cap", m)] = len(ts); ts.append(tiles.wall_cap(m))
    for th in tiles.THEMES:
        for end in ("", "l", "r", "lr"):
            for k, t in enumerate(tiles.face_tiles(th, end)):
                ids[("face", th, end, k)] = len(ts); ts.append(t)
    return ts, ids


def save_tileset(ts, path, cols=10):
    rows = (len(ts) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * TS, rows * TS), (0, 0, 0, 0))
    for i, t in enumerate(ts):
        sheet.alpha_composite(t.image().convert("RGBA"), ((i % cols) * TS, (i // cols) * TS))
    sheet.save(path)
    return cols


def build_layers(ids):
    g = room_grid()
    floor = [[-1] * MW for _ in range(MH)]
    walls = [[-1] * MW for _ in range(MH)]
    coll = [[0] * MW for _ in range(MH)]
    for y in range(MH):
        for x in range(MW):
            if is_wall(g, x, y):
                m = 0
                for bit, (dx, dy) in ((1, (0, -1)), (2, (1, 0)), (4, (0, 1)), (8, (-1, 0))):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < MW and 0 <= ny < MH and not is_wall(g, nx, ny):
                        m |= bit
                walls[y][x] = ids[("cap", m)]
                coll[y][x] = 1
                continue
            room = g[y][x]
            floor[y][x] = ids[("floor", ROOMS[room]["floor"])]
            k = face_index(g, x, y)
            if k is not None:
                def is_face(xx):
                    return not is_wall(g, xx, y) and face_index(g, xx, y) is not None
                end = ""
                if not is_wall(g, x - 1, y) and not is_face(x - 1):
                    end += "l"
                if not is_wall(g, x + 1, y) and not is_face(x + 1):
                    end += "r"
                walls[y][x] = ids[("face", ROOMS[room]["theme"], end, k)]
                coll[y][x] = 1
    fx, fy = FRONT_DOOR
    for x in (fx, fx + 1):
        walls[fy][x] = -1
        coll[fy][x] = 1
    return g, floor, walls, coll


def prop_png_path(name, prefer_final=True):
    final = OUT / "props" / f"{name}.png"
    if prefer_final and final.exists():
        return final
    return RAW / f"{name}.png"


def cmd_raw():
    RAW.mkdir(parents=True, exist_ok=True)
    for name, (fn, _, _) in props.PROPS.items():
        fn().save(RAW / f"{name}.png")
    props_front = props.front_door()
    props_front.save(RAW / "front_door.png")
    print("raw props:", len(props.PROPS) + 1, "->", RAW)


def cmd_map():
    OUT.mkdir(parents=True, exist_ok=True)
    ts, ids = build_tileset()
    cols = save_tileset(ts, OUT / "tileset.png")
    g, floor, walls, coll = build_layers(ids)

    objects = []
    by_id = {}
    for oid, name, x, y, opt in PLACE:
        fn, colls, layer = props.PROPS[name]
        under = name in props.WALK_UNDER
        if under:
            colls = props.WALK_UNDER[name]
        im = Image.open(prop_png_path(name)).convert("RGBA")
        pad = SPR_PAD
        o = {
            "id": oid, "sprite": f"props/{name}.png",
            "x": x - pad, "y": y - pad, "w": im.width, "h": im.height,
            "layer": {"wall": "wall_decor", "rug": "rugs", "furniture": "objects", "decor": "objects"}[layer],
            "kind": layer,
            "sort_y": y + im.height - 2 * pad,
            "collision": [[x + c[0], y + c[1], c[2], c[3]] for c in (colls or [])] if layer == "furniture" else [],
            "walk_under": under,
            "room": g[min(MH - 1, max(0, (y + im.height) // TS - 1))][min(MW - 1, max(0, (x + im.width // 2) // TS))],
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
                    "collision": [], "room": "entrance"})

    # 가구 그림자 (반투명 레이어, RGBA)
    W, H = MW * TS, MH * TS
    shadow = Image.new("L", (W, H), 0)
    for o in objects:
        if o["kind"] != "furniture":
            continue
        im = Image.open(OUT / o["sprite"] if (OUT / o["sprite"]).exists() else RAW / Path(o["sprite"]).name).convert("RGBA")
        a = im.getchannel("A").point(lambda v: 255 if v > 0 else 0)
        # 아래쪽 절반만 바닥에 그림자를 드리운다
        cut = Image.new("L", a.size, 0)
        cut.paste(a.crop((0, a.height // 2, a.width, a.height)), (0, a.height // 2))
        shadow.paste(255, (o["x"] + 4, o["y"] + 3), cut)
    sh = Image.new("RGBA", (W, H), pal.rgb(1) + (0,))
    sh.putalpha(shadow.point(lambda v: 70 if v else 0))
    sh.save(OUT / "shadows.png")

    data = {
        "name": "human_house", "label": "인간의 집 (Chapter 2 일반 가정집)",
        "tile_size": TS, "width": MW, "height": MH,
        "tileset": {"image": "tileset.png", "columns": cols, "count": len(ts)},
        "layers": {"floor": floor, "walls": walls},
        "shadows": "shadows.png",
        "collision_tiles": coll,
        "rooms": {k: {"label": v["label"], "rect_tiles": v["rect"], "floor": v["floor"]} for k, v in ROOMS.items()},
        "doors": [{"rect_tiles": [d[0], d[1], d[2], d[3]], "room": d[4]} for d in DOORS] + [{"rect_tiles": [fx, fy, fx + 1, fy], "room": "outside", "front_door": True}],
        "draw_order": ["floor", "walls", "wall_decor", "rugs", "shadows", "objects(sort_y)"],
        "objects": objects,
    }
    (OUT / "map.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("tiles:", len(ts), "objects:", len(objects))
    render_preview(data)


def render_preview(data, path=ROOT / "build" / "screens" / "house_map_preview.png"):
    path.parent.mkdir(parents=True, exist_ok=True)
    W, H = MW * TS, MH * TS
    img = Image.new("RGBA", (W, H), (40, 32, 34, 255))
    tsimg = Image.open(OUT / "tileset.png").convert("RGBA")
    cols = data["tileset"]["columns"]

    def tile(i):
        return tsimg.crop(((i % cols) * TS, (i // cols) * TS, (i % cols + 1) * TS, (i // cols + 1) * TS))
    for name in ("floor", "walls"):
        for y, row in enumerate(data["layers"][name]):
            for x, i in enumerate(row):
                if i >= 0:
                    img.alpha_composite(tile(i), (x * TS, y * TS))

    def sprite(o):
        p = OUT / o["sprite"]
        return Image.open(p if p.exists() else RAW / Path(o["sprite"]).name).convert("RGBA")
    for layer in ("wall_decor", "rugs"):
        for o in data["objects"]:
            if o["layer"] == layer:
                img.alpha_composite(sprite(o), (o["x"], o["y"]))
    img.alpha_composite(Image.open(OUT / "shadows.png").convert("RGBA"))
    for o in sorted((o for o in data["objects"] if o["layer"] == "objects"), key=lambda o: o["sort_y"]):
        img.alpha_composite(sprite(o), (o["x"], o["y"]))
    img.save(path)
    print("preview:", path)


if __name__ == "__main__":
    {"raw": cmd_raw, "map": cmd_map}[sys.argv[1]]()
