"""1980년대 집 시험 판(house80_s00) 의 뒤질 곳·물건 자리를 맵 가구 위치에서 만든다 (가구를 옮겨도 다시 돌리면 맞는다).

뒤질 곳 front = 가구 발밑 가운데 아래 18px, 가구 위 물건 show = 가구 그림 윗면, pos = front.
사용: python tools/house1980/build_stage.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAP = json.loads((ROOT / "assets" / "chapter1_1980s" / "map" / "map.json").read_text(encoding="utf-8"))
STAGE = ROOT / "data" / "stages" / "house80_s00.tres"
OBJ = {o["id"]: o for o in MAP["objects"]}

# 뒤질 가구: id → (이름, 마리 수, 시간, 열린 그림, 힌트)
SPOTS = {
    "f_wardrobe": ("자개장", 2, 2.5, "jagae_wardrobe_open", "자개장 안 이불 사이에 넣어 뒀어."),
    "f_cabinet": ("나무 수납장", 2, 2.0, "wood_cabinet_open", "나무 수납장 아래 칸."),
    "f_vanity": ("경대", 1, 1.5, "vanity_open", "경대 서랍에 넣었어."),
    "f_tv": ("TV 받침장", 1, 1.5, "tv_stand_open", "TV 밑 받침장 문 안에."),
    "f_bandaji": ("반닫이", 2, 2.0, "bandaji_open", "할머니 반닫이 뚜껑 밑에."),
    "f_display": ("장식장", 2, 2.0, "display_cabinet_open", "장식장 아래 문 안."),
    "f_drawers": ("서랍장", 1, 1.5, "drawer_chest_open", "서랍장 가운데 칸이었던 것 같은데…"),
    "k_cupboard": ("찬장", 1, 1.5, "cupboard_open", "찬장 아래 문 안."),
    "k_fridge": ("냉장고", 2, 2.0, "fridge_open", "냉장고 안에 넣어 뒀지."),
    "k_sink": ("싱크대", 1, 1.5, "sink_open", "싱크대 밑 문 안에."),
}
# 가구 위에 올려 둘 물건 (가구 id, 등급 또는 고정 물건)
ON_TOP = [("d_lowtable", "item:dial_phone"), ("f_tv", "S1"), ("f_display", "S1"), ("f_drawers", "S2"), ("f_bandaji", "S2")]
FLOOR = [((200, 300), "M3")]                      # 바닥 (러그 옆)
HIDDEN = [("S1", ["f_drawers", "f_vanity", "f_tv", "k_sink"]), ("S2", ["k_cupboard", "k_fridge"]),
          ("M3", ["f_wardrobe", "f_cabinet", "f_display"])]
NOTES = [("벽 액자 쪽지", "w_frame", "#2"), ("달력 메모", "w_calendar", "#0")]


def front(oid):
    """가구 앞 서는 자리: 보통 발밑 아래, 아랫벽에 붙은 가구는 충돌 상자 위쪽 (그림 몸통 위는 걸어 다닐 수 있다)"""
    o = OBJ[oid]
    if o["sort_y"] + 18 > 556:
        c = o["collision"][0] if o["collision"] else [0, o["sort_y"] - 20, 0, 20]
        return (o["x"] + o["w"] // 2, c[1] - 12)
    return (o["x"] + o["w"] // 2, o["sort_y"] + 18)


def top(oid):
    o = OBJ[oid]
    return (o["x"] + o["w"] // 2, o["y"] + 10)


V = lambda p: "Vector2(%d, %d)" % p


# 판 가구가 편집기에서 지워졌을 때 그 가구에 있던 물건을 둘 바닥 자리 (출구까지 길이 있는 곳)
FALLBACK = [(200, 420), (450, 450), (430, 186), (120, 330), (700, 440), (250, 300)]


def entry(pairs):
    """판 파일(.tres)의 딕셔너리 한 칸: 값은 이미 문자열로 만든 것 ("..." 또는 Vector2(...))"""
    return "{" + chr(10) + ("," + chr(10)).join('"%s": %s' % kv for kv in pairs) + chr(10) + "}"


Q = lambda v: '"%s"' % v


def main():
    present = set(OBJ)
    spots_ok = {k: v for k, v in SPOTS.items() if k in present}
    orphans = []                       # 가구가 없어져 바닥으로 옮길 물건 ("item:id" 또는 등급)
    loot = []
    for oid, what in ON_TOP:
        if oid not in present:
            orphans.append(what)
            continue
        key, val = ("item", what[5:]) if what.startswith("item:") else ("pool", what)
        loot.append(entry([(key, Q(val)), ("pos", V(front(oid))), ("show", V(top(oid)))]))
    floor = list(FLOOR)
    hidden, remap = [], {}
    for i, (t, sp) in enumerate(HIDDEN):
        sp = [x for x in sp if x in spots_ok]
        if not sp:
            orphans.append(t)
            continue
        remap[i] = len(hidden)
        hidden.append(entry([("pool", Q(t)), ("spots", "[" + ", ".join(Q(x) for x in sp) + "]")]))
    taken = {p for p, _ in floor}
    free = [p for p in FALLBACK if p not in taken]
    for what in orphans:
        floor.append((free.pop(0), what))
    for pos, what in floor:
        key, val = ("item", what[5:]) if what.startswith("item:") else ("pool", what)
        loot.append(entry([(key, Q(val)), ("pos", V(pos)), ("show", V(pos))]))
    spots = [entry([("prop", Q(oid)), ("name", Q(n)), ("crew", str(c)), ("time", "%.1f" % t), ("front", V(front(oid))),
                    ("open", Q(op)), ("hint", Q(h))]) for oid, (n, c, t, op, h) in spots_ok.items()]
    notes = []
    for name, oid, about in NOTES:
        idx = int(about[1:]) if about.startswith("#") else None
        if oid not in present or (idx is not None and idx not in remap):
            continue
        if idx is not None:
            about = "#%d" % remap[idx]
        o = OBJ[oid]
        notes.append(entry([("name", Q(name)), ("pos", V((o["x"] + o["w"] // 2, 200))),
                            ("mark", V((o["x"] + o["w"] // 2, o["y"] + o["h"] // 2))), ("about", Q(about))]))
    if orphans:
        print("가구가 없어져 바닥으로 옮긴 물건:", orphans)
    s = STAGE.read_text(encoding="utf-8")
    for key, items in (("loot", loot), ("spots", spots), ("hidden", hidden), ("notes", notes)):
        s = re.sub(r"^%s = \[(?:\]|.*?^\}\])$" % key, key + " = [" + ", ".join(items) + "]", s, flags=re.M | re.S)
    STAGE.write_text(s, encoding="utf-8")
    print("stage updated:", len(loot), "loot,", len(spots), "spots,", len(hidden), "hidden")


if __name__ == "__main__":
    main()
