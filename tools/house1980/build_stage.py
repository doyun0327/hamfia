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


def main():
    loot = []
    for oid, what in ON_TOP:
        key, val = ("item", what[5:]) if what.startswith("item:") else ("pool", what)
        loot.append('{\n"%s": "%s",\n"pos": %s,\n"show": %s\n}' % (key, val, V(front(oid)), V(top(oid))))
    for pos, tier in FLOOR:
        loot.append('{\n"pool": "%s",\n"pos": %s,\n"show": %s\n}' % (tier, V(pos), V(pos)))
    spots = ['{\n"prop": "%s",\n"name": "%s",\n"crew": %d,\n"time": %.1f,\n"front": %s,\n"open": "%s",\n"hint": "%s"\n}'
             % (oid, n, c, t, V(front(oid)), op, h) for oid, (n, c, t, op, h) in SPOTS.items()]
    hidden = ['{\n"pool": "%s",\n"spots": [%s]\n}' % (t, ", ".join('"%s"' % x for x in sp)) for t, sp in HIDDEN]
    notes = []
    for name, oid, about in NOTES:
        o = OBJ[oid]
        notes.append('{\n"name": "%s",\n"pos": %s,\n"mark": %s,\n"about": "%s"\n}' % (name, V((o["x"] + o["w"] // 2, 200)), V((o["x"] + o["w"] // 2, o["y"] + o["h"] // 2)), about))
    s = STAGE.read_text(encoding="utf-8")
    for key, items in (("loot", loot), ("spots", spots), ("hidden", hidden), ("notes", notes)):
        s = re.sub(r"^%s = \[.*?^\}\]$" % key, key + " = [" + ", ".join(items) + "]", s, flags=re.M | re.S)
    STAGE.write_text(s, encoding="utf-8")
    print("stage updated:", len(loot), "loot,", len(spots), "spots,", len(hidden), "hidden")


if __name__ == "__main__":
    main()
