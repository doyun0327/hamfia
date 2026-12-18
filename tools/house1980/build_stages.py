"""챕터 1 (1980년대 오래된 가정집) 작전 5개를 만든다 — 가구 배치(layout.json → map.json)를 읽어 자리를 정한다.

사용: python tools/house1980/build_stages.py   (가구를 옮긴 뒤 build_map.py 다음에 다시 돌리면 자리가 따라간다)
  → data/stages/h80_s01.tres ... h80_s05.tres

자리 정하는 규칙 (가구 배치가 바뀌어도 판이 깨지지 않게):
  - 뒤질 곳: 열린 방에 놓인 가구 중 SPOT_TYPES 에 있는 그림 (자개장·냉장고·밥솥·방석…). 이름·쪽지 단서는 그림 종류별 문구
    (en.json spot.type.<종류>.name / .hint). 열린 그림이 있으면 열 때 바뀐다
  - 숨긴 물건: 열린 방의 뒤질 곳 중 무작위 (뒤질 곳이 없으면 바닥으로 나온다)
  - 가구 위 물건: 열린 방의 탁자·받침장 (SURFACES) 윗면, 없으면 바닥
  - 바닥 물건·쪽지 읽는 자리·고양이 순찰: 열린 방에서 벽·가구를 피한 빈 바닥 (서로 멀리 떨어지게)
경제 (필수 목표만, 재도전 없이 돈이 되면 바로 영입) 은 docs/prototype_plan.md §5.4 표와 tests/phase6_test.gd Q3 가 검증한다.
물건 값은 등급마다 하나 (D73): S1 30 · S2 60 · M3 150 · M5 300.
"""
import copy
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAP = json.loads((ROOT / "assets" / "chapter1_1980s" / "map" / "map.json").read_text(encoding="utf-8"))
TS = 32
TIER_VALUE = {"S1": 30, "S2": 60, "M3": 150, "M5": 300}

# 뒤질 곳이 되는 가구 그림 종류: (필요 인원, 여는 시간, 추가 설정)
#   only_with_item: 물건이 있을 때만 열린 그림으로 (귤 바구니·방석), flip: 뒤집히며 바뀜 (방석)
SPOT_TYPES = {
    "rice_cooker": (1, 1.2, []), "sink_counter": (1, 1.5, []), "gas_range": (1, 1.5, []), "fridge_flower": (2, 2.0, []), "fridge_side": (2, 2.0, []),
    "tangerine_basket": (1, 1.0, ["only_with_item"]), "folded_quilt": (1, 1.5, []),
    "cushion_yellow": (1, 0.8, ["only_with_item", "flip"]), "cushion_pink": (1, 0.8, ["only_with_item", "flip"]),
    "cushion_red": (1, 0.8, ["only_with_item", "flip"]), "cushion_teal": (1, 0.8, ["only_with_item", "flip"]),
    "jagae_chest": (2, 2.5, []), "jagae_sideboard": (2, 2.0, []), "jagae_wardrobe": (2, 2.5, []),
    "wood_cabinet": (1, 2.0, []), "tv_stand": (1, 1.5, []), "vanity": (1, 1.5, []), "vanity_small": (1, 1.5, []),
    "drawer_chest": (1, 1.5, []), "bandaji": (2, 2.0, []), "bath_cabinet": (1, 1.2, []),
    "grandfather_clock_wood": (1, 1.5, []),   # 괘종시계 아래 서랍 (열린 그림 grandfather_clock_wood_open)
    # 화장실: 변기 물탱크·대야·슬리퍼·휴지걸이·샤워기·세면대 (열린 그림 없음 → 열면 흔들리기만)
    "toilet2": (1, 1.5, []), "toilet": (1, 1.5, []), "wash_basin": (1, 1.0, []), "slippers": (1, 0.8, []),
    "toilet_paper": (1, 1.0, []), "shower": (1, 1.0, []), "washbasin": (1, 1.2, []),
}
# 위에 물건을 올려 둘 수 있는 가구 (윗면 높이 = 그림 위에서 이 비율)
SURFACES = {"lacquer_table": 0.25, "round_table": 0.2, "side_table": 0.2, "long_table": 0.25, "tv_stand": 0.3,
            "drawer_chest": 0.15, "dining_set": 0.35, "dining_cloth_set": 0.3}
# 뒤질 수 있는 가구는 언제나 모두 열린다 (사용자 결정 2026-12-18). 0.4 면 빈 가구의 40% 만 (작전마다 바뀜)
SEARCHABLE_SHARE = 0.0
CHASE_SCALE = 0.68
SUSPECT_TIME = 1.2
EVENTS = {60: "남은 시간 1분!", 30: "집사가 집 근처에 도착했어요!", 10: "현관문 밖에서 발소리가 들려요…"}

KITCHEN = ["kitchen"]
LIVING = ["kitchen", "living"]
BEDROOM = ["kitchen", "living", "main"]
ALL = []   # 비면 집 전체 (화장실까지)

# 작전 7개. required: [(물건, 자리 "top"/"floor"/"hidden")], extra: 보이는 무작위 물건 [(등급, 자리)],
# hidden: 숨긴 무작위 물건 등급, notes: 쪽지 수 (숨긴 물건 앞에서부터 하나씩 단서)
# 챕터 1 은 5판 (사용자 요청 2026-12-17): 주방 → 주방+거실 → +안방 → 전체(추격 시작) → 빨간 돼지 저금통.
# 고양이 빠르기: 느리게 0.60 에서 판마다 0.04 씩만 오른다.
# 판마다 물건 4개: 필수 물건은 언제나 가구 안 (열어야 나온다), 바닥에 보이는 물건은 1~2판에만 1개 (무작위)
STAGES = [
    dict(n=1, name="첫 잠입", first=270, time=150, rooms=KITCHEN, cat_speed=0.6, chase=False, tutorial=True,
         required=[("matchbox", (680, 480))], extra=[], hidden=["S1"], notes=0),
    # ↑ 튜토리얼 (사용자 결정 2026-12-18): 필수(TARGET) 성냥갑은 바닥에 보이게, BONUS 는 가구 안 S1 하나 → 합계 60, 별 2 목표 50
    dict(n=2, name="따르릉 다이얼 전화기", first=340, time=160, rooms=LIVING, cat_speed=0.64, chase=False,
         required=[("dial_phone", "hidden")], extra=[("S1", "floor")], hidden=["S2", "S1"], notes=1),
    dict(n=3, name="안방으로", first=350, time=170, rooms=BEDROOM, cat_speed=0.68, chase=False,
         required=[("radio", "hidden")], extra=[], hidden=["S1", "S2", "M3"], notes=1),
    # 4판 「대청소 날」(사용자 요청 2026-12-18: 4·5판이 같은 집·같은 가구라 반복됨): 안방 방석 넷을 거실로 내놓고
    # 앉은뱅이 밥상을 벽 쪽으로 밀었다 → 안방·거실 길이 3판과 달라진다. 괘종시계가 30초마다 울리면 고양이가 보러 간다
    dict(n=4, name="온 집안 대작전", first=450, time=170, rooms=ALL, cat_speed=0.72, chase=True,
         required=[("blanket", "hidden"), ("kettle", "hidden")], extra=[], hidden=["S1", "M3"], notes=2,
         moves={"d_cushionred1": (330, 420), "d_cushionyellow1": (372, 452), "d_cushionpink1": (488, 448),
                "d_cushionyellow2": (330, 470), "d_lacquertable1": (150, 195)},
         clock=30.0),
    # 5판 「정전된 밤」: 어둡고 대장 둘레만 밝다, 고양이는 눈만 반짝·시야 짧음.
    # 큰 물건(저금통)을 숨길 만큼 앞이 넓은 곳은 방석·세면대뿐이라, 방석이 안방에 있는 5판은 안방에서, 거실로 옮긴 4판은 거실에서 찾게 된다
    dict(n=5, name="빨간 돼지 저금통", first=0, time=180, rooms=ALL, cat_speed=0.76, chase=True,
         required=[("red_piggy_bank", "hidden")], extra=[], hidden=["S1", "S2", "M3"], notes=2,
         night=True),
]
# 작전실 한 줄 설명 (카드에서 잘리지 않게 짧게). 챕터 1 은 필수 물건 이름을 그대로 알려 주고, 챕터 2 부터는 힌트만 (사용자 요청 2026-12-17)
DESC = {   # 한국어 원문 (화면에는 en.json stage.h80_sNN.desc 가 나온다)
    1: "주방에서 성냥갑을 찾아요!",
    2: "다이얼 전화기를 찾아요. 쪽지가 단서예요!",
    3: "카세트 라디오를 찾아요. 세 마리가 필요해요!",
    4: "대청소 날! 괘종시계가 울리면 고양이가 보러 가요. 그 틈에 이불과 주전자를!",
    5: "정전된 밤! 손전등 불빛으로 빨간 돼지 저금통을 다섯 마리가 함께!",
}


def sprite_type(o):
    stem = Path(o["sprite"]).stem.split("@")[0]
    return stem.split("__", 1)[1] if "__" in stem else stem


def room_rect(name):
    x0, y0, x1, y1 = MAP["rooms"][name]["rect_tiles"]
    return x0 * TS, y0 * TS, (x1 + 1) * TS, (y1 + 1) * TS


def room_at(p):
    for name in MAP["rooms"]:
        x0, y0, x1, y1 = room_rect(name)
        if x0 <= p[0] < x1 and y0 <= p[1] < y1:
            return name
    return ""


def is_open(rooms, room):
    return not rooms or room in rooms


def blocked(p, margin=12, edges=True):
    """edges=False: 벽·가구만 본다 (출구·문·시작점 근처 제외 규칙은 빼고, 길 찾기용)"""
    tx, ty = int(p[0] // TS), int(p[1] // TS)
    if MAP["collision_tiles"][ty][tx]:
        return True
    for dx, dy in ((-margin, 0), (margin, 0), (0, -margin), (0, margin)):
        qx, qy = int((p[0] + dx) // TS), int((p[1] + dy) // TS)
        if MAP["collision_tiles"][qy][qx]:
            return True
    for o in MAP["objects"]:
        for c in o.get("collision", []):
            if c[0] - margin <= p[0] < c[0] + c[2] + margin and c[1] - margin <= p[1] < c[1] + c[3] + margin:
                return True
    if not edges:
        return False
    ex = MAP["exit_rect"]
    if ex[0] - 8 <= p[0] < ex[0] + ex[2] + 8 and ex[1] - 8 <= p[1] < ex[1] + ex[3] + 8:
        return True
    # 좁은 통로(가로로 트인 칸이 4칸 미만)는 피한다: 문으로 이어지는 틈이라 막힐 수 있다
    row = MAP["collision_tiles"][ty]
    if sum(1 for x in range(tx - 2, tx + 3) if 0 <= x < len(row) and not row[x]) < 4:
        return True
    for d in MAP["doors"]:              # 문 칸 근처 (잠긴 문이 막는 자리)는 피한다
        x0, y0, x1, y1 = d["rect_tiles"]
        if x0 * TS - 24 <= p[0] < (x1 + 1) * TS + 24 and y0 * TS - 24 <= p[1] < (y1 + 1) * TS + 24:
            return True
    sx, sy = MAP["spawn"]
    return math.hypot(p[0] - sx, p[1] - sy) < 28


_REACH = {}


def reachable(rooms, margin):
    """시작점에서 열린 방 안으로 이어진 빈 바닥 (8px 칸, 몸 반지름 margin) — 막힌 구석·가구 사이 틈에 자리를 두지 않게"""
    key = (tuple(rooms), margin)
    if key in _REACH:
        return _REACH[key]
    def in_open(p):
        r = room_at(p)
        if r:
            return is_open(rooms, r)
        for d in MAP["doors"]:   # 문 칸: 문이 붙은 방이 열려 있으면 지나간다 (잠긴 문은 닫힌 방 쪽)
            x0, y0, x1, y1 = d["rect_tiles"]
            if x0 * TS <= p[0] < (x1 + 1) * TS and y0 * TS <= p[1] < (y1 + 1) * TS:
                return d["room"] != "outside" and is_open(rooms, d["room"])
        return False

    ok = lambda p: in_open(p) and not blocked(p, margin, edges=False)
    sx, sy = MAP["spawn"]
    # 시작점이 벽에 붙어 있으면 (탈출구멍 바로 앞) 큰 몸이 설 수 있는 가장 가까운 칸에서 시작
    cells = [(sx // 8 * 8 + 4 + dx * 8, sy // 8 * 8 + 4 + dy * 8) for dy in range(-8, 9) for dx in range(-8, 9)]
    cells.sort(key=lambda c: (c[0] - sx) ** 2 + (c[1] - sy) ** 2)
    start = next((c for c in cells if ok(c)), (sx // 8 * 8 + 4, sy // 8 * 8 + 4))
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for n in ((x + 8, y), (x - 8, y), (x, y + 8), (x, y - 8)):
            if n not in seen and 0 < n[0] < MAP["width"] * TS and 0 < n[1] < MAP["height"] * TS and ok(n):
                seen.add(n)
                todo.append(n)
    _REACH[key] = seen
    return seen


def free_points(rooms):
    reach = reachable(rooms, 10)
    pts = []
    for name in MAP["rooms"]:
        if not is_open(rooms, name):
            continue
        x0, y0, x1, y1 = room_rect(name)
        for y in range(y0 + 8, y1, 16):
            for x in range(x0 + 8, x1, 16):
                cell = (x // 8 * 8 + 4, y // 8 * 8 + 4)
                if not blocked((x, y)) and cell in reach:
                    pts.append((x, y))
    return pts


def patrol_points(rooms, pick):
    """고양이 순찰 지점: 열린 방마다 (큰 방 2곳·작은 방 1곳) 넣고, 가까운 방끼리 이어지게 한 바퀴로 늘어놓는다.
    방이 하나뿐이면 그 방 안에서 4곳."""
    open_rooms = [r for r in MAP["rooms"] if is_open(rooms, r)]
    if len(open_rooms) <= 1:
        return [pick.pick(wide=True) for _ in range(4)]
    big = reachable(rooms, 18)
    per_room = []
    for name in open_rooms:
        x0, y0, x1, y1 = room_rect(name)
        pts = [q for q in pick.pts if x0 <= q[0] < x1 and y0 <= q[1] < y1 and (q[0] // 8 * 8 + 4, q[1] // 8 * 8 + 4) in big]
        if not pts:
            continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if (x1 - x0) * (y1 - y0) < 5 * TS * 5 * TS or len(pts) < 2:
            per_room.append([min(pts, key=lambda q: math.hypot(q[0] - cx, q[1] - cy))])
        else:
            a = max(pts, key=lambda q: math.hypot(q[0] - cx, q[1] - cy))
            b = max(pts, key=lambda q: math.hypot(q[0] - a[0], q[1] - a[1]))
            per_room.append([a, b])
    # 고양이는 첫 지점에서 시작한다: 시작점(출구)에서 가장 먼 방부터, 가까운 방으로 차례로 (방 안 두 지점도 가까운 쪽부터)
    sx, sy = MAP["spawn"]
    far = max((q for ps in per_room for q in ps), key=lambda q: math.hypot(q[0] - sx, q[1] - sy))
    cur, tour = far, []
    while per_room:
        g = min(per_room, key=lambda ps: min(math.hypot(q[0] - cur[0], q[1] - cur[1]) for q in ps))
        per_room.remove(g)
        g.sort(key=lambda q: math.hypot(q[0] - cur[0], q[1] - cur[1]))
        tour += g
        cur = g[-1]
    return tour


class Picker:
    """빈 바닥에서 이미 고른 자리와 가장 멀리 떨어진 곳을 차례로 고른다 (늘 같은 결과)"""

    def __init__(self, rooms, taken=()):
        self.rooms = rooms
        self.pts = free_points(rooms)
        self.taken = list(taken)

    def pick(self, near=None, wide=False):
        # wide: 큰 몸(고양이·M 물건)이 시작점에서 지나갈 수 있는 넓은 곳
        big = reachable(self.rooms, 18) if wide else None
        pts = [q for q in self.pts if not wide or (q[0] // 8 * 8 + 4, q[1] // 8 * 8 + 4) in big]
        if not pts:
            raise SystemExit("빈 바닥이 없어요: 열린 방을 확인하세요")
        if near is not None:
            p = min(pts, key=lambda q: math.hypot(q[0] - near[0], q[1] - near[1]))
        elif not self.taken:
            sx, sy = MAP["spawn"]
            p = max(pts, key=lambda q: -abs(math.hypot(q[0] - sx, q[1] - sy) - 160))
        else:
            p = max(pts, key=lambda q: min(math.hypot(q[0] - t[0], q[1] - t[1]) for t in self.taken))
        self.taken.append(p)
        self.pts = [q for q in self.pts if math.hypot(q[0] - p[0], q[1] - p[1]) >= 40]
        return p


def front(o):
    """가구 앞 서는 자리: 발밑 아래. 아랫벽에 붙은 가구는 충돌 상자 위쪽"""
    cx = o["x"] + o["w"] // 2
    c = o["collision"][0] if o.get("collision") else None
    base = (c[1] + c[3]) if c else o["sort_y"]
    p = (cx, int(base) + 16)
    if blocked(p, 6):
        p = (cx, (c[1] if c else int(o["sort_y"])) - 12)
    # 벽에 거는 것(휴지걸이·샤워기)처럼 앞이 벽이면 아래로 내려가며 처음 나오는 빈 바닥
    y = p[1]
    while blocked((cx, y), 6, edges=False) and y < MAP["height"] * TS - 8:
        y += 8
    return (cx, y)


def open_name(o):
    t = sprite_type(o)
    stem = Path(o["sprite"]).stem
    if not (ROOT / "assets" / "chapter1_1980s" / "map" / "props_user" / f"{t}_open.png").exists():
        return ""
    return stem.replace("@", "_open@") if "@" in stem else stem + "_open"


V = lambda p: "Vector2(%d, %d)" % (round(p[0]), round(p[1]))
Q = lambda s: json.dumps(s, ensure_ascii=False)


def entry(pairs):
    return "{\n" + ",\n".join('"%s": %s' % kv for kv in pairs) + "\n}"


def _apply_moves(moves):
    """이 판만의 가구 배치: 가구(와 그 위 소품)를 옮긴 객체 목록 (게임의 HouseMap.apply_moves 와 같은 규칙)"""
    objs = copy.deepcopy(MAP["objects"])
    by = {o["id"]: o for o in objs}

    def shift(oid, dx, dy):
        o = by[oid]
        o["x"] += dx; o["y"] += dy; o["sort_y"] += dy
        o["collision"] = [[c[0] + dx, c[1] + dy, c[2], c[3]] for c in o["collision"]]
        for q in objs:
            if q.get("on") == oid:
                shift(q["id"], dx, dy)
    for oid, (x, y) in moves.items():
        shift(oid, x - by[oid]["x"], y - by[oid]["y"])
    return objs


def build(st):
    base = MAP["objects"]
    if st.get("moves"):
        MAP["objects"] = _apply_moves(st["moves"])
        _REACH.clear()
    try:
        _build(st)
    finally:
        MAP["objects"] = base
        _REACH.clear()


def _build(st):
    rooms = list(st["rooms"])
    # 출구(탈출구멍·현관)가 있는 방은 언제나 열어 둔다: 닫혀 있으면 들어오지도 나가지도 못한다
    ex = MAP["exit_rect"]
    exit_room = room_at((ex[0] + ex[2] / 2, ex[1] + ex[3] / 2))
    if rooms and exit_room and exit_room not in rooms:
        rooms.insert(0, exit_room)
        print(f"  ! {st['n']}판: 출구가 있는 방 {exit_room} 을 열린 방에 넣음")
    objs = [o for o in MAP["objects"] if is_open(rooms, o["room"])]
    spot_objs = [o for o in objs if sprite_type(o) in SPOT_TYPES]
    surfaces = [o for o in objs if sprite_type(o) in SURFACES]
    pick = Picker(rooms)
    loot, hidden, warn = [], [], []

    def place(key, val, where):
        if where == "top" and surfaces:
            o = surfaces.pop(0)
            show = (o["x"] + o["w"] // 2, o["y"] + o["h"] * SURFACES[sprite_type(o)] + 6)
            loot.append(entry([(key, Q(val)), ("pos", V(front(o))), ("show", V(show))]))
            return
        p = where if isinstance(where, tuple) else pick.pick()   # (x, y): 정해 둔 바닥 자리
        loot.append(entry([(key, Q(val)), ("pos", V(p)), ("show", V(p))]))

    spot_ids = [o["id"] for o in spot_objs]
    # 큰 물건(M)은 앞이 넓게 비어 있는 뒤질 곳에만 숨긴다 (좁은 틈에서는 큰 물건을 못 끌고 나온다)
    # 큰 물건(M)은 그 가구 앞에서 출구까지 큰 몸으로 지나갈 길이 이어진 곳에만 숨긴다 (출구=시작점에서 넓게 퍼진 바닥)
    big = reachable(rooms, 18)
    def near_big(p):   # 가구 앞 자리 둘레 24px 안에 큰 몸이 지나가는 길이 있는가 (앞 자리 자체는 가구에 붙어 있다)
        cx, cy = p[0] // 8 * 8 + 4, p[1] // 8 * 8 + 4
        return any((cx + dx * 8, cy + dy * 8) in big for dy in range(-3, 4) for dx in range(-3, 4))
    wide_ids = [o["id"] for o in spot_objs if not blocked(front(o), 22) and near_big(front(o))]
    # 숨길 곳은 그 판의 인원으로 열 수 있는 가구만 (1판은 대장 혼자: 1마리로 여는 곳, 그다음 판은 필요 인원 + 1까지)
    need = max(item_crew(i) for i, _ in st["required"])
    cap = need if st["n"] == 1 else need + 1
    openable = {o["id"] for o in spot_objs if SPOT_TYPES[sprite_type(o)][0] <= cap}
    spot_ids = [i for i in spot_ids if i in openable]
    wide_ids = [i for i in wide_ids if i in openable]
    cands = lambda size: wide_ids if size == "M" else spot_ids
    types = {o["id"]: sprite_type(o) for o in spot_objs}

    def req_cands(item):   # hide_in 이 있으면 필수 물건은 그 종류의 가구에만 숨긴다
        c = cands(item_size(item))
        if st.get("hide_in"):
            c = [i for i in c if types[i] in st["hide_in"]]
        return c
    for item, where in st["required"]:
        if where == "hidden" and req_cands(item):
            hidden.append(entry([("item", Q(item)), ("spots", "[" + ", ".join(Q(s) for s in req_cands(item)) + "]")]))
        else:
            if where == "hidden":
                warn.append(f"{item}: 뒤질 곳이 없어 바닥에")
            place("item", item, "floor" if where == "hidden" else where)
    for tier, where in st["extra"]:
        place("pool", tier, where)
    for tier in st["hidden"]:
        if cands(tier[0]):
            hidden.append(entry([("pool", Q(tier)), ("spots", "[" + ", ".join(Q(s) for s in cands(tier[0])) + "]")]))
        else:
            warn.append(f"{tier}: 뒤질 곳이 없어 바닥에")
            place("pool", tier, "floor")
    spots = []
    for o in spot_objs:
        t = sprite_type(o)
        crew, sec, flags = SPOT_TYPES[t]
        spots.append(entry([("prop", Q(o["id"])), ("type", Q(t)), ("name", Q(t)), ("crew", str(crew)),
                            ("time", "%.1f" % sec), ("front", V(front(o))), ("open", Q(open_name(o))), ("hint", Q(""))]
                           + [(f, "true") for f in flags]))
    notes = []
    walls = [o for o in objs if o["kind"] == "wall" and o["id"] != "front_door"]
    for i in range(min(st["notes"], len(hidden), len(walls))):
        o = walls[i]
        mark = (o["x"] + o["w"] // 2, o["y"] + o["h"] // 2)
        p = pick.pick(near=(mark[0], o["y"] + o["h"] + 28))
        notes.append(entry([("name", Q("note")), ("pos", V(p)), ("mark", V(mark)), ("about", Q("#%d" % i))]))
    if st["notes"] > len(notes):
        warn.append(f"쪽지 {st['notes']}개 중 {len(notes)}개 (열린 방에 벽 장식·숨긴 물건이 모자람)")
    patrol = patrol_points(rooms, pick)
    req = {}
    for item, _ in st["required"]:
        req[item] = req.get(item, 0) + 1
    total = sum(TIER_VALUE[t] for t, _ in st["extra"]) + sum(TIER_VALUE[t] for t in st["hidden"])
    for item, _ in st["required"]:
        total += item_value(item)
    bonus = int(round(total * 0.85 / 10.0)) * 10
    sid = "h80_s%02d" % st["n"]
    f = {
        "id": Q(sid), "display_name": Q(st["name"]), "place_name": Q("1980년대 오래된 가정집"), "map": Q("house_1980"),
        "chapter": "1", "order": str(st["n"]), "description": Q(DESC[st["n"]]),
        "unlock_after": Q("" if st["n"] == 1 else "h80_s%02d" % (st["n"] - 1)),
        "first_clear_reward": str(st["first"]), "time_limit": "%.1f" % st["time"],
        "time_events": "{\n" + ",\n".join('%d: %s' % (k, Q(v)) for k, v in EVENTS.items()) + "\n}",
        "required": "{\n" + ",\n".join('%s: %d' % (Q(k), v) for k, v in req.items()) + "\n}",
        "bonus_value": str(bonus), "max_participants": "10", "max_concurrent_teams": "3",
        "loot": "[" + ", ".join(loot) + "]", "spots": "[" + ", ".join(spots) + "]",
        "hidden": "[" + ", ".join(hidden) + "]", "notes": "[" + ", ".join(notes) + "]",
        "cat_patrol": "[" + ", ".join(V(p) for p in patrol) + "]", "cat_speed": "%.2f" % st["cat_speed"],
        "cat": "true", "cat_chase": "true" if st["chase"] else "false",
        # 추격 밸런스 (사용자 요청 2026-12-18: 5판에서 고양이가 너무 빨리 쫓아와 진행이 안 됨):
        # 추격 속도 = 118 × 판 속도 × 0.68 ≈ 58~62 px/s (대장 70 보다 느림 → 빈손이면 달아날 수 있다, 운반팀은 잡힌다)
        # 쫓기 시작까지 1.2초 ("?" 를 보고 숨을 틈)
        "cat_chase_scale": "%.2f" % CHASE_SCALE, "cat_suspect_time": "%.1f" % SUSPECT_TIME,
        "tutorial": "true" if st.get("tutorial") else "false",
        "open_rooms": "[" + ", ".join(Q(r) for r in rooms) + "]",
        # SEARCHABLE_SHARE > 0 이면 3판부터 빈 가구 일부만 뒤질 수 있다 (지금은 0: 모두 열림)
        "searchable_share": "%.2f" % (SEARCHABLE_SHARE if st["n"] >= 3 else 0.0),
        # 판마다 다른 집 (4판 대청소 날·5판 정전된 밤)
        "prop_moves": "{\n" + ",\n".join('%s: Vector2(%d, %d)' % (Q(k), v[0], v[1]) for k, v in st.get("moves", {}).items()) + "\n}" if st.get("moves") else "{}",
        "clock_chime": "%.1f" % st.get("clock", 0.0),
        "night": "true" if st.get("night") else "false",
    }
    lines = ['[gd_resource type="Resource" script_class="StageData" format=3]', "",
             '[ext_resource type="Script" path="res://scripts/data/stage_data.gd" id="1"]', "",
             "[resource]", 'script = ExtResource("1")'] + ["%s = %s" % kv for kv in f.items()]
    (ROOT / "data" / "stages" / f"{sid}.tres").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{sid}: 방 {rooms or '전체'} · 보이는 물건 {len(loot)} · 뒤질 곳 {len(spots)} · 숨긴 {len(hidden)} · 쪽지 {len(notes)}"
          f" · 합계 {total} 목표 {bonus}" + ("  ! " + "; ".join(warn) if warn else ""))


def item_crew(iid):
    import re
    s = (ROOT / "data" / "items" / f"{iid}.tres").read_text(encoding="utf-8")
    return int(re.search(r"^min_carriers = (\d+)", s, re.M).group(1))


def item_size(iid):
    import re
    s = (ROOT / "data" / "items" / f"{iid}.tres").read_text(encoding="utf-8")
    return "M" if int(re.search(r"^size_class = (\d+)", s, re.M).group(1)) >= 1 else "S"


def item_value(iid):
    import re
    s = (ROOT / "data" / "items" / f"{iid}.tres").read_text(encoding="utf-8")
    return int(re.search(r"^value = (\d+)", s, re.M).group(1))


if __name__ == "__main__":
    for st in STAGES:
        build(st)
