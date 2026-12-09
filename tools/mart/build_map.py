"""동네 마트 (Chapter 3) 맵 빌더.

사용: python tools/mart/build_map.py
  → assets/chapter3_mart/map/ (tileset.png, props/*.png, shadows.png, map.json)

구역 10개 (단계마다 열리는 순서는 docs/prototype_plan.md 마트 계획 참고):
  ⑧ office 직원실      ⑦ storage 창고 (물류)         ⑨ freezer 냉동창고
  ⑥ meat 정육·수산 (매장 뒤 가로 통로)
  ② produce 과일·채소 | ③ snack 과자·간식 | ④ drinks 음료·냉장 | ⑤ household 생활용품 | ⑩ pet 반려동물
  ① front 입구·계산대 (자동문 = 출입구)
매장 구역(②~⑤⑩)은 정육 통로(위)와 입구(아래) 양쪽으로 문이 있어, 닫힌 구역은 문으로 잠근다 (HouseMap.close_doors).
"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import art  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "chapter3_mart" / "map"
TS = art.TS
MW, MH = 50, 43

ROOMS = {
    "office":    dict(rect=(1, 1, 10, 9),    floor="carpet",    theme="office",    label="직원실"),
    "storage":   dict(rect=(12, 1, 37, 9),   floor="concrete",  theme="storage",   label="창고"),
    "freezer":   dict(rect=(39, 1, 48, 9),   floor="freezer",   theme="freezer",   label="냉동창고"),
    "meat":      dict(rect=(1, 11, 48, 17),  floor="meat_tile", theme="meat",      label="정육·수산"),
    "produce":   dict(rect=(1, 19, 9, 31),   floor="mart",      theme="produce",   label="과일·채소"),
    "snack":     dict(rect=(11, 19, 19, 31), floor="mart",      theme="snack",     label="과자·간식"),
    "drinks":    dict(rect=(21, 19, 29, 31), floor="mart",      theme="drinks",    label="음료·냉장"),
    "household": dict(rect=(31, 19, 39, 31), floor="mart",      theme="household", label="생활용품"),
    "pet":       dict(rect=(41, 19, 48, 31), floor="mart",      theme="pet",       label="반려동물"),
    "front":     dict(rect=(1, 33, 48, 41),  floor="entrance",  theme="front",     label="입구·계산대"),
}
# (x0, y0, x1, y1, 문 칸이 속한 방)
DOORS = [
    (4, 10, 6, 10, "meat"),          # 직원실 ↔ 정육 통로
    (23, 10, 25, 10, "meat"),        # 창고 ↔ 정육 통로 (직원 문)
    (38, 4, 38, 8, "storage"),       # 냉동창고 ↔ 창고 (세로 문)
    # 매장 구역 ↔ 정육 통로 (구역 왼쪽)
    (1, 18, 3, 18, "produce"), (11, 18, 13, 18, "snack"), (21, 18, 23, 18, "drinks"),
    (31, 18, 33, 18, "household"), (41, 18, 43, 18, "pet"),
    # 매장 구역 ↔ 입구·계산대 (구역 가운데)
    (4, 32, 6, 32, "front"), (14, 32, 16, 32, "front"), (24, 32, 26, 32, "front"),
    (34, 32, 36, 32, "front"), (43, 32, 45, 32, "front"),
]
FRONT_DOOR = (24, 42)
EXIT_RECT = [752, 1262, 96, 80]       # 자동문 바로 안쪽 매트
SPAWN = [800, 1240]
HIDE = [[800, 1290], [150, 760], [1460, 960], [600, 500]]
PATROL = [[200, 1200], [800, 1180], [1400, 1200], [500, 1000], [1100, 1000]]

# (id, 그림, x, y) — x, y 는 그림 왼쪽 위 (px)
PLACE = [
    # ⑧ 직원실
    ("o_locker1", "locker", 40, 74), ("o_locker2", "locker", 110, 74),
    ("o_desk", "desk_cctv", 200, 140), ("o_safe", "safe", 300, 112),
    ("o_cooler", "water_cooler", 44, 232), ("o_clock", "clock", 186, 50),
    # ⑦ 창고
    ("s_rack1", "storage_rack", 400, 60), ("s_rack2", "storage_rack", 510, 60), ("s_rack3", "storage_rack", 980, 60),
    ("s_pallet1", "pallet", 420, 210), ("s_boxes1", "boxes_stack", 580, 200), ("s_forklift", "forklift", 860, 200),
    ("s_boxes2", "boxes_stack2", 640, 64), ("s_pallet2", "pallet", 1090, 210), ("s_boxes3", "boxes_stack", 1110, 64),
    ("s_line", "safety_line_h", 400, 300),
    # ⑨ 냉동창고
    ("f_rack1", "freezer_rack", 1262, 60), ("f_rack2", "freezer_rack2", 1372, 60), ("f_rack3", "freezer_rack", 1330, 200),
    # ⑥ 정육·수산
    ("m_sign1", "sign_meat", 40, 368), ("m_sign2", "sign_meat", 1470, 368),
    ("m_counter1", "meat_counter", 250, 384), ("m_counter2", "meat_counter", 390, 384), ("m_counter3", "meat_counter", 540, 384),
    ("m_counter4", "meat_counter", 880, 384), ("m_counter5", "meat_counter", 1020, 384), ("m_counter6", "meat_counter", 1160, 384),
    ("m_counter7", "meat_counter", 1300, 384),
    # ② 과일·채소
    ("p_sign", "sign_produce", 150, 630),
    ("p_apple", "bin_apple", 80, 720), ("p_orange", "bin_orange", 210, 720),
    ("p_banana", "bin_banana", 80, 830), ("p_grape", "bin_grape", 210, 830),
    ("p_melon", "bin_melon", 80, 940), ("p_cabbage", "bin_cabbage", 210, 940),
    ("p_cart", "cart", 40, 900),
    # ③ 과자·간식
    ("c_sign", "sign_snack", 470, 630),
    # 양쪽 벽을 따라 진열대 2줄 → 가운데 통로 (마트 느낌)
    ("c_shelf1", "shelf_snack", 360, 712), ("c_shelf2", "shelf_snack2", 534, 712),
    ("c_shelf3", "shelf_snack2", 360, 880), ("c_shelf4", "shelf_snack", 534, 880),
    # ④ 음료·냉장
    ("d_sign", "sign_drinks", 690, 630),
    ("d_fridge1", "fridge", 780, 622), ("d_fridge2", "fridge2", 848, 622),
    ("d_shelf1", "shelf_drinks", 700, 830), ("d_shelf2", "shelf_drinks", 840, 830),
    # ⑤ 생활용품
    ("h_sign", "sign_household", 1110, 630),
    ("h_shelf1", "shelf_household", 1000, 712), ("h_shelf2", "shelf_household2", 1174, 712),
    ("h_shelf3", "shelf_household2", 1000, 880), ("h_shelf4", "shelf_household", 1174, 880),
    # ⑩ 반려동물
    ("t_sign", "sign_pet", 1460, 630),
    ("t_shelf", "shelf_pet", 1391, 712), ("t_bags", "petfood_bags", 1330, 900), ("t_bags2", "petfood_bags", 1322, 760),
    ("t_sack1", "seed_sack", 1500, 890), ("t_sack2", "seed_sack", 1452, 950),
    # ① 입구·계산대
    ("e_sign", "sign_front", 60, 1076), ("e_clock", "clock", 900, 1080),
    ("e_check1", "checkout", 360, 1180), ("e_check2", "checkout", 520, 1180),
    ("e_check3", "checkout", 960, 1180), ("e_check4", "checkout", 1120, 1180),
    ("e_carts", "cart_rack", 60, 1250), ("e_baskets", "basket_stack", 240, 1290),
    ("e_cart1", "cart", 1300, 1262), ("e_cart2", "cart", 1352, 1282),
    ("e_mat", "entrance_mat", 752, 1276),
]


# ---------------------------------------------------------------- 타일 층 (원룸·집 빌더와 같은 규칙)
def build_layers(ids):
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

    def is_wall(x, y):
        return not (0 <= x < MW and 0 <= y < MH) or g[y][x] == "#"

    def face_index(x, y):
        for d in range(1, 4):
            if is_wall(x, y - d):
                return d - 1
        return None

    floor = [[-1] * MW for _ in range(MH)]
    walls = [[-1] * MW for _ in range(MH)]
    coll = [[0] * MW for _ in range(MH)]
    for y in range(MH):
        for x in range(MW):
            if is_wall(x, y):
                m = 0
                for bit, (dx, dy) in ((1, (0, -1)), (2, (1, 0)), (4, (0, 1)), (8, (-1, 0))):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < MW and 0 <= ny < MH and not is_wall(nx, ny):
                        m |= bit
                walls[y][x] = ids[("cap", m)]
                coll[y][x] = 1
                continue
            room = g[y][x]
            floor[y][x] = ids[("floor", ROOMS[room]["floor"])]
            k = face_index(x, y)
            if k is not None:
                def is_face(xx):
                    return not is_wall(xx, y) and face_index(xx, y) is not None
                end = ""
                if not is_wall(x - 1, y) and not is_face(x - 1):
                    end += "l"
                if not is_wall(x + 1, y) and not is_face(x + 1):
                    end += "r"
                walls[y][x] = ids[("face", ROOMS[room]["theme"], end, k)]
                coll[y][x] = 1
    fx, fy = FRONT_DOOR
    for x in (fx, fx + 1):
        walls[fy][x] = -1
        coll[fy][x] = 1
    return g, floor, walls, coll


def bake_shadows(objects, props_dir):
    """가구 그림 아래쪽 절반 실루엣을 (+4, +3) 옮겨 반투명으로 (원룸 bake_shadows.gd 와 같은 규칙)"""
    W, H = MW * TS, MH * TS
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = out.load()
    color = (34, 30, 44, 70)
    for o in objects:
        if o["kind"] != "furniture":
            continue
        im = Image.open(props_dir / Path(o["sprite"]).name).convert("RGBA")
        ip = im.load()
        ox, oy = o["x"] + 4, o["y"] + 3
        for y in range(im.size[1] // 2, im.size[1]):
            for x in range(im.size[0]):
                if ip[x, y][3]:
                    X, Y = ox + x, oy + y
                    if 0 <= X < W and 0 <= Y < H:
                        px[X, Y] = color
    out.save(OUT / "shadows.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ids, count, cols = art.build_tileset(OUT / "tileset.png")
    made = art.build_props(OUT / "props")
    g, floor, walls, coll = build_layers(ids)
    objects = []
    for oid, name, x, y in PLACE:
        p = made[name]
        base_y = y + p["h"] - 2
        tx = min(MW - 1, max(0, (x + p["w"] // 2) // TS))
        ty = min(MH - 1, max(0, base_y // TS))
        room = g[ty][tx] if g[ty][tx] != "#" else g[min(MH - 1, ty + 1)][tx]
        objects.append({
            "id": oid, "sprite": f"props/{name}.png", "x": x, "y": y, "w": p["w"], "h": p["h"],
            "layer": p["layer"], "kind": p["kind"], "sort_y": base_y,
            "collision": [[x + c[0], y + c[1], c[2], c[3]] for c in p["colls"]],
            "walk_under": p["walk_under"], "room": room,
        })
    fx, fy = FRONT_DOOR
    objects.append({"id": "front_door", "sprite": "props/front_door.png", "x": fx * TS, "y": fy * TS,
                    "w": 64, "h": 32, "layer": "wall_decor", "kind": "wall", "sort_y": fy * TS + 32,
                    "collision": [], "room": "front"})
    bake_shadows(objects, OUT / "props")
    data = {
        "name": "mart", "label": "동네 마트 (Chapter 3)",
        "asset_dir": "res://assets/chapter3_mart/map/",
        "tile_size": TS, "width": MW, "height": MH,
        "tileset": {"image": "tileset.png", "columns": cols, "count": count},
        "layers": {"floor": floor, "walls": walls},
        "shadows": "shadows.png",
        "collision_tiles": coll,
        "rooms": {k: {"label": v["label"], "rect_tiles": list(v["rect"]), "floor": v["floor"]} for k, v in ROOMS.items()},
        "doors": [{"rect_tiles": [d[0], d[1], d[2], d[3]], "room": d[4]} for d in DOORS]
                 + [{"rect_tiles": [fx, fy, fx + 1, fy], "room": "outside", "front_door": True}],
        "cap_tiles": {"h": ids[("cap", 1 | 4)], "v": ids[("cap", 2 | 8)]},
        "exit_rect": EXIT_RECT, "spawn": SPAWN, "hide_spots": HIDE, "patrol": PATROL,
        "draw_order": ["floor", "walls", "wall_decor", "rugs", "shadows", "objects(sort_y)"],
        "objects": objects,
    }
    (OUT / "map.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("mart map.json: objects", len(objects), "tiles", count)


if __name__ == "__main__":
    main()
