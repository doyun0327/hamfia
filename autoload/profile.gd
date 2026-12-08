extends Node
## 플레이어 진행 상태 (계획서 §3.5·§3.6): 해바라기씨, 동료, 숙소, 장비, 스테이지 기록.
## 새 게임은 대장 혼자·0해씨·숙소 LV.1 (기획서 §6). user://profile.json 에 저장한다.
## 규칙 숫자는 여기 상수에 모아 둔다 (영입 비용 D32, 숙소 D27, 상점 장비).

signal changed

const SAVE_PATH := "user://profile.json"
const VERSION := 1

## 영입 비용: n번째 동료 (D32). 6번째부터 +100씩
const RECRUIT_COSTS := [300, 400, 500, 600, 700]
## 숙소: 수용 인원(대장 포함, D27) / 확장 비용
const DORM := [
	{"cap": 5, "cost": 0},
	{"cap": 10, "cost": 1500},
	{"cap": 20, "cost": 5000},
	{"cap": 35, "cost": 15000},
	{"cap": 50, "cost": 40000},
]
## 영입 후보 (고정 목록, D32): 털색 ID → 이름
const RECRUITS := {
	"golden": "골디", "white": "솜뭉치", "gray": "잿빛이",
	"black": "까망이", "cream": "크림이", "cocoa": "코코아",
	"orange": "귤이", "silver": "은방울", "choco": "초코",
}
## 장비 상점: 단계마다 값이 오른다
const SHOP := {
	"shoes": {"name": "햄찌 운동화", "desc": "도적단 이동 속도 +12%", "costs": [150, 350, 700]},
	"gloves": {"name": "미끄럼 방지 장갑", "desc": "물건 운반 속도 +15%", "costs": [200, 450, 900]},
	"teeth": {"name": "튼튼 앞니", "desc": "서랍·문 여는 시간 -20%", "costs": [180, 420]},
	"flashlight": {"name": "손전등", "desc": "작전 시작 때 가장 값진 물건을 숨긴 곳이 반짝여요", "costs": [300]},
	"cart": {"name": "미니 수레", "desc": "직접 운반 때 수레가 한 마리 몫을 들어요 (혼자서 휴대폰도!)", "costs": [400]},
	"bundle": {"name": "도둑 보따리", "desc": "직접 운반 중 작은 물건 하나를 E로 더 담아 함께 반출해요", "costs": [350]},
}
const SHOP_ORDER := ["shoes", "gloves", "teeth", "flashlight", "cart", "bundle"]
## 소모품: 작전에 들고 가서 쓰면 없어진다
const CONSUMABLES := {
	"treat": {"name": "고양이 간식", "desc": "작전 중 T로 떨어뜨리면 고양이가 6초 동안 먹느라 멈춰요", "cost": 80, "max": 5},
}
const STAGES := [
	# 챕터 1: 자취생의 원룸 (계획서 §27, 대장 혼자 → 황금 손목시계 5마리)
	"res://data/stages/room_s01.tres",
	"res://data/stages/room_s02.tres",
	"res://data/stages/room_s03.tres",
	"res://data/stages/room_s04.tres",
	"res://data/stages/room_s05.tres",
	"res://data/stages/room_s06.tres",
	"res://data/stages/room_s07.tres",
	"res://data/stages/room_s08.tres",
	"res://data/stages/room_s09.tres",
	"res://data/stages/room_s10.tres",
	# 챕터 2: 인간의 집 (손목시계를 얻으면 열림)
	"res://data/stages/house_s01.tres",
	"res://data/stages/house_s04.tres",
	"res://data/stages/house_s02.tres",
	"res://data/stages/house_s05.tres",
	"res://data/stages/house_s03.tres",
]

var seeds := 0
var recruits: Array[String] = []   # 영입한 동료 털색 ID (영입 순서)
var dorm_level := 1
var upgrades := {}                 # 장비 ID → 단계
var items := {}                    # 소모품 ID → 개수
var stage_records := {}            # 스테이지 ID → {first_cleared, best_stars, clears}
var legendary_acquired: Array[String] = []   # 금고에 넣은 전설 보물 ID (D29·D30)
var codex := {}                    # 도감: 반출한 일반 물건 ID → 반출 횟수
var applied_results: Array[String] = []

## 테스트는 저장 위치를 바꾸거나 저장을 끌 수 있다
var save_path := SAVE_PATH
var autosave := true


func _ready() -> void:
	load_game()


func reset() -> void:
	seeds = 0
	recruits.clear()
	dorm_level = 1
	upgrades.clear()
	items.clear()
	stage_records.clear()
	legendary_acquired.clear()
	codex.clear()
	applied_results.clear()
	_commit()


# --- 인원·숙소 -------------------------------------------------------------------

## 대장 포함 보유 인원
func crew_size() -> int:
	return 1 + recruits.size()


func capacity() -> int:
	return int(DORM[dorm_level - 1]["cap"])


func next_recruit_cost() -> int:
	var i := recruits.size()
	return RECRUIT_COSTS[i] if i < RECRUIT_COSTS.size() else RECRUIT_COSTS[-1] + 100 * (i - RECRUIT_COSTS.size() + 1)


func recruit_error(look: String) -> String:
	if not RECRUITS.has(look):
		return "없는 후보예요"
	if recruits.has(look):
		return "이미 영입했어요"
	if crew_size() >= capacity():
		return "숙소가 꽉 찼어요 (숙소 확장 필요)"
	if seeds < next_recruit_cost():
		return "해바라기씨가 부족해요"
	return ""


func recruit(look: String) -> bool:
	if recruit_error(look) != "":
		return false
	seeds -= next_recruit_cost()
	recruits.append(look)
	_commit()
	return true


func dorm_next_cost() -> int:
	return int(DORM[dorm_level]["cost"]) if dorm_level < DORM.size() else -1


func dorm_error() -> String:
	if dorm_level >= DORM.size():
		return "최고 단계예요"
	if seeds < dorm_next_cost():
		return "해바라기씨가 부족해요"
	return ""


func upgrade_dorm() -> bool:
	if dorm_error() != "":
		return false
	seeds -= dorm_next_cost()
	dorm_level += 1
	_commit()
	return true


# --- 장비 상점 -------------------------------------------------------------------

func level(id: String) -> int:
	return int(upgrades.get(id, 0))


func max_level(id: String) -> int:
	return (SHOP[id]["costs"] as Array).size()


## 다음 단계 값 (-1 = 다 샀음)
func shop_cost(id: String) -> int:
	var costs: Array = SHOP[id]["costs"]
	var lv := level(id)
	return int(costs[lv]) if lv < costs.size() else -1


func shop_error(id: String) -> String:
	if not SHOP.has(id):
		return "없는 물건이에요"
	if shop_cost(id) < 0:
		return "다 샀어요"
	if seeds < shop_cost(id):
		return "해바라기씨가 부족해요"
	return ""


func buy(id: String) -> bool:
	if shop_error(id) != "":
		return false
	seeds -= shop_cost(id)
	upgrades[id] = level(id) + 1
	_commit()
	return true


func has_gear(id: String) -> bool:
	return level(id) > 0


# --- 소모품 -------------------------------------------------------------------

func item_count(id: String) -> int:
	return int(items.get(id, 0))


func consumable_error(id: String) -> String:
	if not CONSUMABLES.has(id):
		return "없는 물건이에요"
	if item_count(id) >= int(CONSUMABLES[id]["max"]):
		return "더 들고 갈 수 없어요 (최대 %d개)" % int(CONSUMABLES[id]["max"])
	if seeds < int(CONSUMABLES[id]["cost"]):
		return "해바라기씨가 부족해요"
	return ""


func buy_consumable(id: String) -> bool:
	if consumable_error(id) != "":
		return false
	seeds -= int(CONSUMABLES[id]["cost"])
	items[id] = item_count(id) + 1
	_commit()
	return true


## 작전 중에 하나 쓴다
func use_item(id: String) -> bool:
	if item_count(id) <= 0:
		return false
	items[id] = item_count(id) - 1
	_commit()
	return true


func speed_mult() -> float:
	return 1.0 + 0.12 * level("shoes")


func carry_mult() -> float:
	return 1.0 + 0.15 * level("gloves")


func search_mult() -> float:
	return maxf(0.3, 1.0 - 0.2 * level("teeth"))


# --- 스테이지 -------------------------------------------------------------------

func stage_list() -> Array[StageData]:
	var out: Array[StageData] = []
	for p: String in STAGES:
		out.append(load(p))
	out.sort_custom(func(a: StageData, b: StageData) -> bool: return a.order < b.order)
	return out


func record(stage_id: String) -> Dictionary:
	return stage_records.get(stage_id, {"first_cleared": false, "best_stars": 0, "clears": 0})


func is_unlocked(stage: StageData) -> bool:
	return stage.unlock_after == "" or bool(record(stage.unlock_after)["first_cleared"])


## 필수 목표를 직접 운반으로 들 수 있는 최소 인원 (대장 포함)
func needed_crew(stage: StageData) -> int:
	var need := 1
	for id: String in stage.required:
		var it: ItemData = load("res://data/items/%s.tres" % id)
		need = maxi(need, it.min_carriers)
	return need


func has_legendary(id: String) -> bool:
	return legendary_acquired.has(id)


# --- 금고·도감·등급 -------------------------------------------------------------------

## 금고 칸: 챕터마다 전설 보물 하나 (§30). item 이 비면 아직 만들지 않은 챕터
const VAULT := [
	{"chapter": 1, "place": "자취생의 원룸", "item": "gold_watch", "name": "황금 손목시계", "crew": 5},
	{"chapter": 2, "place": "일반 가정집", "item": "", "name": "황금 텔레비전", "crew": 10},
	{"chapter": 3, "place": "대형 마트", "item": "", "name": "황금 해바라기씨", "crew": 15},
	{"chapter": 4, "place": "부잣집 저택", "item": "", "name": "황금 피아노", "crew": 25},
	{"chapter": 5, "place": "왕실 보물관", "item": "", "name": "왕실의 황금 왕관", "crew": 35},
	{"chapter": 6, "place": "박물관", "item": "", "name": "황금 햄스터상", "crew": 50},
]
## 도감에 싣는 일반 물건 (챕터 1 → 프로토타입 물건 순)
const CODEX_ITEMS := ["sock", "hairpin", "coin", "wallet", "phone", "mug", "remote", "snack_box", "small_bag", "ring", "shower_puff", "laptop", "chair"]


func codex_seen() -> Array:
	return codex.keys()


func rank_index() -> int:
	return Settlement.rank_index(legendary_acquired.size())


## [등급, 명칭, 본부 모습]
func rank() -> Array:
	return Settlement.RANKS[rank_index()]


## 정산 보고서를 한 번만 반영한다 (같은 result_id 는 무시, 계획서 §3.4)
func apply(report: Dictionary) -> bool:
	var rid: String = report["result_id"]
	if applied_results.has(rid):
		return false
	applied_results.append(rid)
	seeds += int(report["total"])
	var rec := record(report["stage_id"])
	rec["clears"] = int(rec["clears"]) + (1 if report["success"] else 0)
	if report["success"]:
		rec["first_cleared"] = true
	rec["best_stars"] = maxi(int(rec["best_stars"]), int(report["stars"]))
	stage_records[report["stage_id"]] = rec
	for id: String in report.get("legendary_new", []):
		if not legendary_acquired.has(id):
			legendary_acquired.append(id)
	for id: String in report.get("claimed_normal", []):
		codex[id] = int(codex.get(id, 0)) + 1
	_commit()
	return true


# --- 저장 -------------------------------------------------------------------

func to_dict() -> Dictionary:
	return {
		"version": VERSION,
		"seeds": seeds,
		"recruits": recruits.duplicate(),
		"dorm_level": dorm_level,
		"upgrades": upgrades.duplicate(),
		"items": items.duplicate(),
		"stage_records": stage_records.duplicate(true),
		"legendary_acquired": legendary_acquired.duplicate(),
		"codex": codex.duplicate(),
		"applied_results": applied_results.slice(-50),
	}


func from_dict(d: Dictionary) -> void:
	seeds = int(d.get("seeds", 0))
	recruits.clear()
	for r in d.get("recruits", []):
		recruits.append(str(r))
	dorm_level = clampi(int(d.get("dorm_level", 1)), 1, DORM.size())
	upgrades = {}
	for k in d.get("upgrades", {}):
		upgrades[str(k)] = int(d["upgrades"][k])
	items = {}
	for k in d.get("items", {}):
		items[str(k)] = int(d["items"][k])
	stage_records = d.get("stage_records", {})
	legendary_acquired.clear()
	for id in d.get("legendary_acquired", []):
		legendary_acquired.append(str(id))
	codex = {}
	for k in d.get("codex", {}):
		codex[str(k)] = int(d["codex"][k])
	applied_results.clear()
	for r in d.get("applied_results", []):
		applied_results.append(str(r))


func save_game() -> void:
	var f := FileAccess.open(save_path, FileAccess.WRITE)
	if f == null:
		push_warning("Profile: cannot save (%s)" % error_string(FileAccess.get_open_error()))
		return
	f.store_string(JSON.stringify(to_dict(), "  "))


func load_game() -> void:
	if not FileAccess.file_exists(save_path):
		return
	var f := FileAccess.open(save_path, FileAccess.READ)
	var d = JSON.parse_string(f.get_as_text()) if f else null
	if d is Dictionary:
		from_dict(d)


func _commit() -> void:
	if autosave:
		save_game()
	changed.emit()
