extends Node
## 플레이어 진행 상태 (계획서 §3.5·§3.6): 해바라기씨, 동료, 숙소, 장비, 스테이지 기록.
## 새 게임은 대장 혼자·0해씨·숙소 LV.1 (기획서 §6). user://profile.json 에 저장한다.
## 규칙 숫자는 여기 상수에 모아 둔다 (영입 비용 D32, 숙소 D27, 상점 장비).

signal changed

const SAVE_PATH := "user://profile.json"
const VERSION := 1

## 영입 비용: n번째 동료 (D32). 6번째부터 +100씩
const RECRUIT_COSTS := [300, 400, 500, 600, 700]
## 숙소: 수용 인원(대장 포함, D27) / 확장 비용.
## 영입 후보가 9마리(대장 포함 10)이고 한 작전 최대 10마리라 LV.2 가 끝이다 (D55)
const DORM := [
	{"cap": 5, "cost": 0},
	{"cap": 10, "cost": 1500},
]
## 영입 후보 (고정 목록, D32): 털색 ID → 표시는 I18n recruit.{id}
const RECRUITS := {
	"golden": "golden", "white": "white", "gray": "gray",
	"black": "black", "cream": "cream", "cocoa": "cocoa",
	"orange": "orange", "silver": "silver", "choco": "choco",
}
## 장비 상점: 이름·설명은 I18n shop.{id}.name / .desc
const SHOP := {
	"shoes": {"costs": [150, 350, 700]},
	"gloves": {"costs": [200, 450, 900]},
	"teeth": {"costs": [180, 420]},
	"cart": {"costs": [250]},
	"bundle": {"costs": [350]},
}
const SHOP_ORDER := ["shoes", "gloves", "teeth", "cart", "bundle"]
## 소모품: 이름·설명은 I18n shop.{id}.name / .desc
const CONSUMABLES := {
	"treat": {"cost": 80, "max": 5},
	# 해씨 에너지바: 작전 중 G → 8초 동안 운반 속도 +50% (장갑과 겹쳐 곱해진다)
	"energy_bar": {"cost": 100, "max": 5},
	# 뽁뽁이 갑옷: 고양이가 덮치는 순간 자동으로 한 번 막는다 (그 햄스터는 안 잡히고 고양이는 3초 놀라 멈춤)
	"bubble_wrap": {"cost": 150, "max": 3},
	# 초시계: 작전을 시작할 때 1개가 자동으로 쓰여 그 판 제한 시간 +30초 (캠페인 작전만)
	"stopwatch": {"cost": 120, "max": 5},
	# 손전등: 작전을 시작할 때 1개가 자동으로 쓰여 그 판에서 가장 값진 물건이 숨은 곳 하나가 반짝인다
	# (예전엔 한 번 사면 계속 쓰는 장비 300 → 한 번 쓰는 소모품, 사용자 결정 2026-12-18)
	"flashlight": {"cost": 100, "max": 3},
	# 구출 밧줄: 작전 중 V → 고양이 바구니에 잡힌 동료 하나(가장 최근)를 대장 곁으로 데려온다
	"rescue_rope": {"cost": 180, "max": 3},
}
const STOPWATCH_SECS := 30.0
const STAGES := [
	# 챕터 1: 1980년대 오래된 가정집 (5판, 주방 → 주방+거실 → 안방 → 집 전체, 대장 혼자 → 빨간 돼지 저금통 5마리)
	# 예전 원룸 10판(room_s01~10)은 캠페인에서 빠지고 테스트용으로만 남는다
	"res://data/stages/h80_s01.tres",
	"res://data/stages/h80_s02.tres",
	"res://data/stages/h80_s03.tres",
	"res://data/stages/h80_s04.tres",
	"res://data/stages/h80_s05.tres",
	# 챕터 2: 인간의 집 (빨간 돼지 저금통을 얻으면 열림, 3마리 → 8마리, 황금 저금통 D56)
	"res://data/stages/house_s01.tres",
	"res://data/stages/house_s04.tres",
	"res://data/stages/house_s02.tres",
	"res://data/stages/house_s05.tres",
	"res://data/stages/house_s03.tres",
	"res://data/stages/house_s06.tres",
	"res://data/stages/house_s07.tres",
	# 챕터 3: 동네 마트 (시험 판 하나, 2026-12-09 맵 확인용 — 판 데이터는 나중에)
	"res://data/stages/mart_s01.tres",
	# 챕터 2 1990년대 비디오방 시험 판: 전화기를 열면 수화기를 든 그림으로 바뀐다
	"res://data/stages/v90_s01.tres",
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
## 언어 코드. 게임은 영어만 ("en")
var language := "en"
## 오늘의 해씨 줍기를 마지막으로 받은 날 ("YYYY-MM-DD"). 같은 날엔 연습 판만
var seed_run_day := ""

## 시험 플레이용 (2026-12-09 사용자 요청): 모든 작전을 열고, 인원이 모자라면 그 작전에만 임시 동료를 채운다.
## 저장·정산·영입에는 영향 없음. 출시 전엔 false 로. 테스트(Phase5·6)는 false 로 돌린다
var unlock_all := true

## 테스트는 저장 위치를 바꾸거나 저장을 끌 수 있다
var save_path := SAVE_PATH
var autosave := true


func _ready() -> void:
	load_game()


func reset() -> void:
	seeds = 0
	seed_run_day = ""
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


func recruit_name(look: String) -> String:
	return I18n.t("recruit.%s" % look, null, look)


func shop_name(id: String) -> String:
	return I18n.t("shop.%s.name" % id, null, id)


func shop_desc(id: String) -> String:
	return I18n.t("shop.%s.desc" % id)


func recruit_error(look: String) -> String:
	if not RECRUITS.has(look):
		return I18n.t("err.unknown_candidate")
	if recruits.has(look):
		return I18n.t("err.already_recruited")
	if crew_size() >= capacity():
		return I18n.t("err.dorm_full")
	if seeds < next_recruit_cost():
		return I18n.t("err.not_enough_seeds")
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
		return I18n.t("err.max_level")
	if seeds < dorm_next_cost():
		return I18n.t("err.not_enough_seeds")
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
		return I18n.t("err.unknown_item")
	if shop_cost(id) < 0:
		return I18n.t("err.sold_out")
	if seeds < shop_cost(id):
		return I18n.t("err.not_enough_seeds")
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
		return I18n.t("err.unknown_item")
	if item_count(id) >= int(CONSUMABLES[id]["max"]):
		return I18n.t("err.consumable_max", [int(CONSUMABLES[id]["max"])])
	if seeds < int(CONSUMABLES[id]["cost"]):
		return I18n.t("err.not_enough_seeds")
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
	if unlock_all:
		return true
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

## 금고 칸: 챕터마다 전설 보물 하나 (§30). 표시 문자는 I18n place.* / treasure.*
const VAULT := [
	{"chapter": 1, "place_key": "place.house1980", "item": "red_piggy_bank", "treasure_key": "treasure.red_piggy_bank", "crew": 5},
	{"chapter": 2, "place_key": "place.house_alt", "item": "piggy_bank", "treasure_key": "treasure.piggy_bank", "crew": 10},
	{"chapter": 3, "place_key": "place.mart", "item": "", "treasure_key": "treasure.gold_seed", "crew": 15},
	{"chapter": 4, "place_key": "place.mansion", "item": "", "treasure_key": "treasure.gold_piano", "crew": 25},
	{"chapter": 5, "place_key": "place.palace", "item": "", "treasure_key": "treasure.gold_crown", "crew": 35},
	{"chapter": 6, "place_key": "place.museum", "item": "", "treasure_key": "treasure.gold_statue", "crew": 50},
]
## 도감에 싣는 일반 물건
## 챕터 1 (1980년대 집) 물건 → 예전 원룸·인간의 집 물건 순
const CODEX_ITEMS := ["matchbox", "spoon", "small_ladle", "ladle", "soup_bowl", "yakgwa_plate", "back_scratcher", "check_cushion", "cassette", "cassette2", "toothbrush_cup", "toothpaste", "pot", "kettle", "basket_green", "basket_red", "cutting_board", "gift_set", "photo_frame", "dial_phone", "floral_cushion", "bath_stool", "radio", "mantel_clock", "blanket", "vanity", "lace_box", "basin", "crt_tv", "grandfather_clock", "jagae_cabinet",
	"sock", "hairpin", "coin", "wallet", "phone", "mug", "remote", "snack_box", "small_bag", "ring", "shower_puff", "laptop", "chair"]


func codex_seen() -> Array:
	return codex.keys()


func rank_index() -> int:
	return Settlement.rank_index(legendary_acquired.size())


## [등급, 명칭, 본부 모습]
func rank() -> Array:
	return Settlement.rank_entry(rank_index())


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
	if report.get("claim_bonus", false):
		rec["bonus_claimed"] = true
	if report.get("claim_perfect", false):
		rec["perfect_claimed"] = true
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

func vault_place(v: Dictionary) -> String:
	return I18n.t(str(v.get("place_key", "")), null, str(v.get("place", "")))


func vault_treasure(v: Dictionary) -> String:
	return I18n.t(str(v.get("treasure_key", "")), null, str(v.get("name", "")))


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
		"language": language,
		"seed_run_day": seed_run_day,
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
	# 예전 저장: 장비 손전등(300)을 샀으면 소모품 손전등 3개(100 × 3)로 바꿔 준다
	if upgrades.has("flashlight"):
		if int(upgrades["flashlight"]) > 0:
			items["flashlight"] = mini(int(CONSUMABLES["flashlight"]["max"]), int(items.get("flashlight", 0)) + 3)
		upgrades.erase("flashlight")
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
	language = str(d.get("language", language))
	seed_run_day = str(d.get("seed_run_day", ""))


# --- 오늘의 해씨 줍기 (D65) -------------------------------------------------------

## 하루에 받을 수 있는 해씨 상한
const SEED_RUN_CAP := 600
const SEED_RUN_CREW := 4          # 대장 + 동료 3
const SEED_RUN_HOUSE := "res://data/stages/seed_run_house.tres"
const SEED_RUN_ROOM := "res://data/stages/seed_run_room.tres"


static func today() -> String:
	return Time.get_date_string_from_system()


func seed_run_open_today() -> bool:
	return seed_run_day != today()


## 원룸 손목시계를 얻었으면 인간의 집, 아니면 원룸에서 줍는다
func seed_run_stage() -> StageData:
	return load(SEED_RUN_HOUSE if has_legendary("red_piggy_bank") else SEED_RUN_ROOM)


## 모은 해씨를 받는다 (오늘 처음이면 상한까지, 이미 받았으면 0). 받은 양을 돌려준다
func claim_seed_run(amount: int) -> int:
	if not seed_run_open_today():
		return 0
	var pay := clampi(amount, 0, SEED_RUN_CAP)
	seeds += pay
	seed_run_day = today()
	_commit()
	return pay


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
