"""챕터 2 '인간의 집' 7판 스테이지 데이터 생성 (D56).

챕터 1(원룸)을 5마리로 끝낸 다음이라 첫 판부터 3마리가 필요하고, 판마다 열린 방이 늘어난다.
필요 인원 3 → 3 → 3 → 3 → 5 → 7 → 8, 마지막 판은 전설 보물 '황금 저금통'.
뒤질 곳(spots) 12군데는 모든 판이 같은 목록을 쓴다 (house_s03 에서 그대로 가져온다).

사용: python tools/stages/house_chapter2.py   → data/stages/house_s01..s07.tres
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STAGES = ROOT / "data" / "stages"

SPOTS = re.search(r"^spots = \[.*?^\}\]$", (STAGES / "house_s03.tres").read_text(encoding="utf-8"), re.S | re.M).group(0)

# 물건을 놓을 자리: (바닥 위치, 보이는 위치 = 가구 위)
BED = ((240, 302), (228, 252))
POUF = ((441, 452), (441, 406))
TUB = ((600, 298), (604, 252))
TV = ((757, 912), (757, 842))
KITCHEN_FLOOR = ((1050, 1010), (1050, 1010))
# 쪽지: (이름, 위치, 종이 그림 위치)
FRIDGE = ("냉장고 메모", (1004, 918), (1013, 826))
DESK = ("책상 위 서류", (1150, 214), (1208, 118))
CONSOLE = ("복도 콘솔 쪽지", (360, 684), (372, 616))
PORTRAIT = ("복도 액자 쪽지", (774, 650), (774, 606))
# 고양이 순찰
P_BED = [(300, 420), (240, 690), (900, 690)]
P_BATH = [(300, 420), (240, 690), (720, 690), (690, 400)]
P_LIVING = [(760, 1000), (520, 700), (300, 420), (690, 400)]
P_KITCHEN = [(1000, 960), (1300, 1000), (760, 1000), (1000, 690)]

EVENTS = '{\n10: "현관문 밖에서 발소리가 들려요…",\n30: "집사가 집 근처에 도착했어요!",\n60: "남은 시간 1분!"\n}'
R1 = ["entrance", "hall", "bedroom"]

LINEUP = [
    dict(id="house_s01", name="집사의 침실", unlock="room_s10", first=150, time=160, speed=1.0, patrol=P_BED, rooms=R1,
         desc="인간의 집 첫 작전! 작은 가방은 세 마리가 들어야 해요. 침실 곳곳을 뒤져 봐요",
         required={"small_bag": 1}, bonus=560,
         loot=[("small_bag", POUF), ("sock", BED)],
         hidden=[("ring", ["bed_dresser", "bed_ns_l", "bed_ns_r"]), ("wallet", ["bed_wardrobe", "e_shoecab"]), ("shower_puff", ["bed_laundry"])],
         notes=[(CONSOLE, "ring"), (PORTRAIT, "wallet")]),
    dict(id="house_s04", name="빨래하는 날", unlock="house_s01", first=160, time=160, speed=1.0, patrol=P_BATH, rooms=R1 + ["bathroom"],
         desc="욕조 위 머그컵과 샤워볼 두 개! 고양이가 침실과 화장실을 오가요",
         required={"mug": 1, "shower_puff": 2}, bonus=430,
         loot=[("mug", TUB), ("shower_puff", POUF)],
         hidden=[("shower_puff", ["bath_vanity", "bed_laundry"]), ("ring", ["bath_vanity", "bed_dresser", "bed_ns_l"]),
                 ("sock", ["bed_laundry", "e_shoecab"]), ("coin", ["bed_ns_r", "e_shoecab"])],
         notes=[(CONSOLE, "shower_puff"), (PORTRAIT, "ring")]),
    dict(id="house_s02", name="거실 소파 작전", unlock="house_s04", first=180, time=180, speed=1.05, patrol=P_LIVING, rooms=R1 + ["bathroom", "living"],
         desc="TV 위 휴대폰과 거실 어딘가의 간식 상자. 두 팀으로 나눠 움직여요",
         required={"phone": 1, "snack_box": 1}, bonus=690,
         loot=[("phone", TV), ("sock", BED)],
         hidden=[("snack_box", ["l_sofa", "l_tvcab"]), ("remote", ["l_tvcab", "l_sofa"]), ("ring", ["bed_dresser", "bath_vanity", "bed_ns_l"])],
         notes=[(PORTRAIT, "snack_box"), (CONSOLE, "ring")]),
    dict(id="house_s05", name="부엌 털이", unlock="house_s02", first=200, time=170, speed=1.15, patrol=P_KITCHEN, rooms=R1 + ["bathroom", "living", "kitchen"],
         desc="빠른 고양이가 부엌과 거실을 지켜요. 가방과 휴대폰을 함께 빼내요",
         required={"small_bag": 1, "phone": 1}, bonus=880,
         loot=[("small_bag", KITCHEN_FLOOR), ("mug", TV)],
         hidden=[("phone", ["k_counter", "l_tvcab", "bed_ns_r"]), ("ring", ["bath_vanity", "bed_dresser", "k_counter"]), ("wallet", ["e_shoecab", "bed_wardrobe"])],
         notes=[(FRIDGE, "phone"), (CONSOLE, "ring")]),
    dict(id="house_s03", name="노트북 대작전", unlock="house_s05", first=250, time=180, speed=1.1, patrol=None, rooms=[],
         desc="서재까지 열렸어요. 노트북은 다섯 마리가 힘을 합쳐야 들 수 있어요",
         required={"laptop": 1}, bonus=1300,
         loot=[("phone", TV), ("sock", BED)],
         hidden=[("laptop", ["bed_wardrobe", "l_tvcab", "l_sofa", "st_boxes"]), ("ring", ["bed_dresser", "bed_ns_l", "bed_ns_r", "bath_vanity", "st_desk"]),
                 ("phone", ["l_sofa", "bed_ns_l", "bed_ns_r", "st_desk", "k_counter"]), ("snack_box", ["st_boxes", "l_sofa", "bed_wardrobe"])],
         notes=[(FRIDGE, "laptop"), (DESK, "ring"), (CONSOLE, "phone")]),
    dict(id="house_s06", name="의자째로", unlock="house_s03", first=300, time=180, speed=1.15, patrol=P_KITCHEN, rooms=[],
         desc="부엌 의자를 통째로! 일곱 마리가 필요해요 (숙소를 넓혀 동료를 더 모아요)",
         required={"chair": 1}, bonus=1550,
         loot=[("chair", KITCHEN_FLOOR), ("phone", TV), ("mug", TUB)],
         hidden=[("laptop", ["st_boxes", "bed_wardrobe", "l_sofa"]), ("ring", ["bed_dresser", "bath_vanity", "st_desk", "k_counter"])],
         notes=[(DESK, "laptop"), (PORTRAIT, "ring")]),
    dict(id="house_s07", name="황금 저금통", unlock="house_s06", first=0, time=200, speed=1.2, patrol=None, rooms=[],
         desc="챕터 2 최종 작전! 여덟 마리가 함께 집사의 황금 저금통을 옮겨요",
         required={"piggy_bank": 1}, bonus=1000,
         loot=[("phone", TV), ("small_bag", POUF)],
         hidden=[("piggy_bank", ["l_sofa", "st_boxes", "bed_wardrobe"]), ("laptop", ["l_tvcab", "st_boxes", "bed_wardrobe"]),
                 ("ring", ["bed_dresser", "bed_ns_l", "bath_vanity", "st_desk"])],
         notes=[(FRIDGE, "piggy_bank"), (DESK, "laptop"), (CONSOLE, "ring")]),
]
ORDER0 = 11   # 챕터 1(원룸 10판) 다음


def v(p):
    return "Vector2(%d, %d)" % p


def arr(items):
    return "[" + ", ".join(items) + "]"


def stage_text(i, s):
    req = "{\n" + ",\n".join('"%s": %d' % kv for kv in s["required"].items()) + "\n}"
    loot = arr('{\n"item": "%s",\n"pos": %s,\n"show": %s\n}' % (it, v(p[0]), v(p[1])) for it, p in s["loot"])
    hidden = arr('{\n"item": "%s",\n"spots": %s\n}' % (it, arr('"%s"' % x for x in sp)) for it, sp in s["hidden"])
    notes = arr('{\n"name": "%s",\n"pos": %s,\n"mark": %s,\n"about": "%s"\n}' % (n[0], v(n[1]), v(n[2]), about) for n, about in s["notes"])
    lines = [
        '[gd_resource type="Resource" script_class="StageData" format=3]', "",
        '[ext_resource type="Script" path="res://scripts/data/stage_data.gd" id="1"]', "",
        "[resource]", 'script = ExtResource("1")',
        'id = "%s"' % s["id"], 'display_name = "%s"' % s["name"], 'place_name = "인간의 집"',
        'map = "human_house"', "chapter = 2", "order = %d" % (ORDER0 + i),
        'description = "%s"' % s["desc"], 'unlock_after = "%s"' % s["unlock"],
        "first_clear_reward = %d" % s["first"], "time_limit = %.1f" % s["time"],
        "time_events = " + EVENTS, "required = " + req, "bonus_value = %d" % s["bonus"],
        "max_participants = 10", "max_concurrent_teams = 3",
        "loot = " + loot, SPOTS, "hidden = " + hidden, "notes = " + notes,
    ]
    if s["patrol"]:
        lines.append("cat_patrol = " + arr(v(p) for p in s["patrol"]))
    lines.append("cat_speed = %s" % s["speed"])
    lines.append("open_rooms = " + arr('"%s"' % r for r in s["rooms"]))
    return "\n".join(lines) + "\n"


def main():
    for i, s in enumerate(LINEUP):
        (STAGES / (s["id"] + ".tres")).write_text(stage_text(i, s), encoding="utf-8")
        print(s["id"], s["name"])


if __name__ == "__main__":
    main()
