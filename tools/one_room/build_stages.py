"""챕터 1 (자취생의 원룸) 물건 8종과 스테이지 10개 데이터를 만든다.

사용: python3 tools/one_room/build_stages.py
  → data/items/<id>.tres, data/stages/room_s01.tres ... room_s10.tres

수치는 계획서 §5.3 (챕터 1 경제 1차 계산)을 따른다. 만든 뒤에는 .tres 를 직접 고쳐도 되지만,
다시 돌리면 덮어쓰므로 수치를 바꿀 때는 이 파일을 고치는 쪽을 권한다.
뒤질 곳의 서는 자리(front)는 원룸 map.json 의 가구 위치에서 계산한다 (가구를 옮겨도 따라간다).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import sys  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
import asset_paths  # noqa: E402

MAP = json.loads((ROOT / "assets" / "chapter1_oneroom" / "map" / "map.json").read_text(encoding="utf-8"))
OBJ = {o["id"]: o for o in MAP["objects"]}

# ---------------------------------------------------------------- 물건 (계획서 §5.3 가안)
# id: (이름, 가치, 최소, 최대, 크기 0=S 1=M 2=L, 기본 속도, 최대 속도, 전설 최초, 전설 반복)
ITEMS = {
    "hairpin":    ("머리핀", 60, 1, 2, 0, 44, 60, 0, 0),
    "coin":       ("동전", 50, 1, 2, 0, 44, 60, 0, 0),
    "wallet":     ("지갑", 150, 2, 4, 0, 30, 48, 0, 0),
    "mug":        ("머그컵", 150, 3, 5, 1, 26, 42, 0, 0),
    "remote":     ("리모컨", 80, 1, 2, 0, 40, 55, 0, 0),
    "snack_box":  ("간식 상자", 200, 3, 5, 1, 26, 42, 0, 0),
    "small_bag":  ("작은 가방", 250, 3, 5, 1, 24, 40, 0, 0),
    "gold_watch": ("황금 손목시계", 0, 5, 8, 1, 22, 38, 1500, 500),
}

# ---------------------------------------------------------------- 뒤질 곳
# 가구 id: (이름, 필요 인원, 시간, 열린 그림, 쪽지 단서, 서는 자리 = 그림 왼쪽 위 + 오프셋)
FRONT = {   # 인간의 집 stages 의 front 와 같은 오프셋
    "dresser": (47, 84), "nightstand": (24, 76), "wardrobe": (54, 168), "laundry_basket": (21, 58),
    "vanity": (39, 96), "desk": (127, 104), "boxes": (70, 44), "counter_plain": (35, 112),
    "shoe_cabinet": (52, 86),
}
SPOTS = {
    "r_dresser": ("분홍 서랍장", 1, 1.5, "dresser_open", "분홍 서랍장 맨 윗칸에 있어."),
    "r_ns": ("알람시계 협탁", 1, 1.2, "nightstand_open", "침대 옆 알람시계 있는 협탁 서랍에."),
    "r_wardrobe": ("옷장", 2, 2.5, "wardrobe_open", "큰 옷장 안, 옷 사이에 숨겨 뒀어."),
    "r_laundry": ("빨래 바구니", 1, 1.5, "laundry_basket_open", "빨래 바구니에 섞여 들어간 것 같아…"),
    "r_desk": ("책상 서랍", 1, 1.5, "desk_open", "책상 서랍 깊숙이."),
    "r_boxes": ("이사 상자", 2, 2.0, "boxes_open", "이사 상자, 아직 열지도 않았는데…"),
    "b_vanity": ("세면대 수납장", 1, 1.5, "vanity_open", "세면대 밑 수납장에 뒀던가?"),
    "k_counter": ("싱크대 서랍", 1, 1.5, "counter_plain_open", "부엌 서랍장 아래 칸에."),
    "k_shoecab": ("신발장", 1, 2.0, "shoe_cabinet_open", "냄새나는 신발들 틈에 끼워 뒀지 아마…"),
}


def spot(pid):
    o = OBJ[pid]
    name, crew, t, open_tex, hint = SPOTS[pid]
    fx, fy = FRONT[Path(o["sprite"]).stem]
    return {"prop": pid, "name": name, "crew": crew, "time": t,
            "front": V(o["x"] + fx, o["y"] + fy), "open": open_tex, "hint": hint}


class V(tuple):
    def __new__(cls, x, y):
        return super().__new__(cls, (x, y))


# 바닥·가구 위 물건 자리: (집는 바닥 자리, 그림이 놓인 자리)
FLOOR = {
    "rug": (V(290, 440), None), "under_bed": (V(100, 240), None), "by_ns": (V(260, 250), None),
    "left": (V(120, 420), None), "mid": (V(400, 420), None), "bath": (V(620, 220), None),
    "kitchen": (V(740, 440), None),
    "bed": (V(110, 292), V(110, 200)), "desk": (V(360, 214), V(360, 122)),
    "table": (V(270, 404), V(270, 352)), "dresser": (V(100, 540), V(100, 458)),
}
# 집사의 쪽지 자리: (읽는 자리, 그림 자리, 이름)
NOTES = {
    "fridge": (V(690, 446), V(620, 398), "냉장고 메모"),
    "desk": (V(404, 214), V(372, 126), "책상 위 메모"),
    "bed": (V(240, 200), V(208, 112), "협탁 위 쪽지"),
}
ALL_ROOMS = []                    # 비면 원룸 전체 (화장실까지)
NO_BATH = ["main", "kitchen"]
EVENTS = {10: "현관문 밖에서 발소리가 들려요…", 30: "자취생이 편의점에서 나왔어요!", 60: "남은 시간 1분!"}


def loot(item, where):
    pos, show = FLOOR[where]
    d = {"item": item, "pos": pos}
    d["show"] = show or pos
    return d


def note(about, where):
    pos, mark, name = NOTES[where]
    return {"name": name, "pos": pos, "mark": mark, "about": about}


STAGES = [
    dict(n=1, name="첫 잠입", desc="느릿느릿 고양이가 돌아다녀요. 들키지 않게 바닥의 양말을 들고 현관으로!",
         first=270, time=150, required={"sock": 1}, bonus=60, cat_speed=0.7, rooms=NO_BATH,
         loot=[loot("sock", "rug")], hidden=[("sock", ["r_laundry"])], notes=[note("sock", "fridge")]),
    dict(n=2, name="고양이를 피해서", desc="고양이가 조금 더 부지런해졌어요. 눈에 띄지 않게 머리핀을 찾아요",
         first=60, time=150, required={"hairpin": 1}, bonus=90, cat_speed=0.8, rooms=NO_BATH,
         loot=[loot("sock", "left")], hidden=[("hairpin", ["r_dresser", "r_ns", "k_counter"])],
         notes=[note("hairpin", "fridge")]),
    dict(n=3, name="동전 세 닢", desc="방 여기저기 굴러다니는 동전을 모아요. 하나는 어딘가 숨어 있대요",
         first=60, time=150, required={"coin": 3}, bonus=200, cat_speed=0.85, rooms=NO_BATH,
         loot=[loot("coin", "under_bed"), loot("coin", "mid"), loot("coin", "by_ns")],
         hidden=[("coin", ["r_desk", "r_laundry"])], notes=[note("coin", "bed")]),
    dict(n=4, name="지갑 털기", desc="지갑은 혼자 못 들어요. 동료와 함께 옮겨요",
         first=80, time=160, required={"wallet": 1}, bonus=200, cat_speed=0.9, rooms=ALL_ROOMS,
         loot=[loot("coin", "left"), loot("shower_puff", "bath")],
         hidden=[("wallet", ["k_shoecab", "r_desk", "b_vanity"])],
         notes=[note("wallet", "fridge"), note("wallet", "desk")]),
    dict(n=5, name="휴대폰 협동 운반", desc="침대 위 휴대폰은 2마리가 필요해요. Q로 자동 운반팀을 보내 봐요",
         first=100, time=160, required={"phone": 1}, bonus=360, cat_speed=0.9, rooms=ALL_ROOMS,
         loot=[loot("phone", "bed"), loot("sock", "rug")],
         hidden=[("coin", ["r_laundry", "r_dresser"])], notes=[note("coin", "fridge")]),
    dict(n=6, name="머그컵 대작전", desc="책상 위 머그컵은 크고 무거워요. 가구 사이 넓은 길을 찾아요",
         first=100, time=160, required={"mug": 1}, bonus=300, cat_speed=1.0, rooms=ALL_ROOMS,
         loot=[loot("mug", "desk"), loot("coin", "under_bed")],
         hidden=[("ring", ["r_dresser", "r_ns", "b_vanity"])], notes=[note("ring", "bed")]),
    dict(n=7, name="리모컨과 지갑", desc="두 가지를 동시에! 한 팀은 리모컨, 한 팀은 지갑",
         first=100, time=170, required={"remote": 1, "wallet": 1}, bonus=280, cat_speed=1.0, rooms=ALL_ROOMS,
         loot=[loot("remote", "table"), loot("coin", "kitchen")],
         hidden=[("wallet", ["k_shoecab", "r_wardrobe", "r_boxes"])],
         notes=[note("wallet", "fridge"), note("wallet", "desk")]),
    dict(n=8, name="간식 상자", desc="고양이가 예민해졌어요. 추격을 피해 간식 상자를 빼내요",
         first=120, time=170, required={"snack_box": 1}, bonus=280, cat_speed=1.2, rooms=ALL_ROOMS,
         patrol=[V(300, 450), V(480, 330), V(120, 340), V(740, 440), V(760, 220)],
         loot=[loot("sock", "mid"), loot("coin", "by_ns")],
         hidden=[("snack_box", ["k_counter", "r_wardrobe"])], notes=[note("snack_box", "bed")]),
    dict(n=9, name="작은 가방", desc="시간이 빠듯해요. 운반 뒤 흩어진 동료를 R로 불러 모아요",
         first=150, time=140, required={"small_bag": 1}, bonus=450, cat_speed=1.1, rooms=ALL_ROOMS,
         loot=[loot("ring", "dresser"), loot("coin", "kitchen")],
         hidden=[("small_bag", ["r_wardrobe", "r_boxes"])], notes=[note("small_bag", "desk")]),
    dict(n=10, name="황금 손목시계", desc="챕터 1 최종 작전! 다섯 마리 전원이 함께 들어야 해요",
         first=0, time=180, required={"gold_watch": 1}, bonus=200, cat_speed=1.15, rooms=ALL_ROOMS,
         loot=[loot("coin", "under_bed"), loot("ring", "dresser")],
         hidden=[("gold_watch", ["r_boxes", "r_wardrobe"])],
         notes=[note("gold_watch", "fridge"), note("gold_watch", "bed")]),
]


# ---------------------------------------------------------------- .tres 쓰기
def val(v, ind=0):
    if isinstance(v, V):
        return "Vector2(%s, %s)" % (num(v[0]), num(v[1]))
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return num(v)
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list):
        return "[" + ", ".join(val(x) for x in v) + "]"
    if isinstance(v, dict):
        if not v:
            return "{}"
        return "{\n" + ",\n".join("%s: %s" % (val(k), val(x)) for k, x in v.items()) + "\n}"
    raise TypeError(v)


def num(x):
    return str(int(x)) if float(x).is_integer() and not isinstance(x, float) else repr(float(x))


def write_item(iid, spec):
    name, value, mn, mx, size, base, top, first, rep = spec
    legendary = first > 0
    lines = [
        '[gd_resource type="Resource" script_class="ItemData" format=3]', "",
        '[ext_resource type="Script" path="res://scripts/data/item_data.gd" id="1"]',
        '[ext_resource type="Texture2D" path="%s" id="2"]' % asset_paths.item_res(iid), "",
        "[resource]", 'script = ExtResource("1")',
        "id = %s" % val(iid), "display_name = %s" % val(name), 'icon = ExtResource("2")',
    ]
    if legendary:
        lines.append("category = 1")
    lines += ["value = %d" % value, "min_carriers = %d" % mn, "max_carriers = %d" % mx,
              "base_speed = %s" % repr(float(base)), "max_speed = %s" % repr(float(top)), "size_class = %d" % size]
    if legendary:
        lines += ["first_acquire_reward = %d" % first, "repeat_reward = %d" % rep]
    (ROOT / "data" / "items" / f"{iid}.tres").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_stage(st):
    sid = "room_s%02d" % st["n"]
    spot_ids = []
    for _, cands in st["hidden"]:
        for c in cands:
            if c not in spot_ids:
                spot_ids.append(c)
    # 숨긴 물건이 없는 빈 뒤질 곳도 몇 군데 열어 둔다 (빈 곳이 더 많다, D41)
    for c in SPOTS:
        if c not in spot_ids and (c[0] != "b" or not st["rooms"]):
            spot_ids.append(c)
    fields = {
        "id": sid, "display_name": st["name"], "place_name": "자취생의 원룸", "map": "one_room", "chapter": 1,
        "order": st["n"], "description": st["desc"],
        "unlock_after": "" if st["n"] == 1 else "room_s%02d" % (st["n"] - 1),
        "first_clear_reward": st["first"], "time_limit": float(st["time"]),
        "time_events": EVENTS, "required": st["required"], "bonus_value": st["bonus"],
        "max_participants": 10, "max_concurrent_teams": 3,
        "loot": st["loot"], "spots": [spot(s) for s in spot_ids],
        "hidden": [{"item": i, "spots": c} for i, c in st["hidden"]],
        "notes": st["notes"], "open_rooms": st["rooms"],
        "cat_patrol": st.get("patrol", []), "cat_speed": float(st.get("cat_speed", 1.0)),
        "cat": st.get("cat", True),
        "tutorial": st["n"] == 1,
        # 1~5: 고양이가 쫓아오지 않음 (멈춰서 쳐다보기만, 사용자 요청 2026-12-08)
        "cat_chase": st["n"] > 5,
    }
    lines = [
        '[gd_resource type="Resource" script_class="StageData" format=3]', "",
        '[ext_resource type="Script" path="res://scripts/data/stage_data.gd" id="1"]', "",
        "[resource]", 'script = ExtResource("1")',
    ]
    for k, v in fields.items():
        lines.append("%s = %s" % (k, val(v)))
    (ROOT / "data" / "stages" / f"{sid}.tres").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return sid


if __name__ == "__main__":
    for iid, spec in ITEMS.items():
        write_item(iid, spec)
    print("items:", ", ".join(ITEMS))
    print("stages:", ", ".join(write_stage(s) for s in STAGES))
