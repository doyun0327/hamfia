class_name Mission
extends Node2D
## 작전 장면 (Phase 2~3): 인간의 집에서 물건을 찾아 운반하고, 제한시간 안에 출입구로 반출한 뒤 탈출한다.
## - 대장: 방향키 이동. 물건 앞에서 E = 직접 운반(대장 + 따라오는 동료 전원, D26), Q = 자동 운반팀 배정
## - 물건은 대부분 숨어 있다: 가구 앞에서 E = 열어 보기(무거운 곳은 여러 마리 필요), 쪽지 앞에서 E = 단서 읽기
## - R 호출(출입구 대기 동료), C 마지막 자동팀 취소, F 탈출(출입구 안에서만)
## 규칙 로직은 여기와 CarryTeam·Squad 에 있고, 화면 표시는 MissionHud 가 맡는다.

signal autopilot_finished
signal message(text: String)
signal ended(result: MissionResult)
signal teams_changed
signal note_read(title: String, text: String)
## 캠페인 모드에서 작전을 떠날 때: "hq" 본부로, "retry" 같은 작전 다시
signal leave(action: String)

const HAMSTER_SCENE := preload("res://scenes/mission/hamster/Hamster.tscn")
const CAT_SCRIPT := preload("res://scenes/mission/cat/cat.gd")
const ITEM_DIR := "res://data/items/"
const TREAT_TIME := 6.0
## 해씨 에너지바: 운반 속도 배수와 지속 시간 (작전 중 G)
const ENERGY_MULT := 1.5
const ENERGY_TIME := 8.0
## 뽁뽁이 갑옷: 막았을 때 고양이가 놀라 멈추는 시간
const STARTLE_TIME := 3.0
const PICK_RANGE := 18.0   # 물건 가장자리에서 이 거리 안이면 집을 수 있다

@export var tuning: TuningData = preload("res://data/tuning.tres")
@export var stage: StageData = preload("res://data/stages/house_s01.tres")
## 프로토타입 검증용 동료 수 (계획서: Phase 1~4는 디버그용 10마리)
@export var follower_count := 9
@export var sprite_size := 32
## 숨기는 자리 난수 씨앗 (-1 = 판마다 다르게)
@export var loot_seed := -1
## 고양이 순찰·추격 (Phase 4). 헤드리스 테스트는 끈다.
@export var cat_enabled := true

## 캠페인(본부에서 출동): 정산을 Profile 에 반영하고, 끝나면 본부로 돌아간다
var campaign := false
## 동료 털색 목록 (비어 있으면 follower_count 만큼 기본 털색)
var follower_looks: Array[String] = []
## 상점 장비 효과
var speed_mult := 1.0
var carry_mult := 1.0
var search_mult := 1.0
## 플레이를 바꾸는 장비
var has_cart := false        # 미니 수레: 직접 운반 때 한 마리 몫
var has_flashlight := false  # 손전등(소모품)을 가지고 들어왔는가: 시작할 때 하나 써서 가장 값진 숨긴 곳이 반짝
var has_bundle := false      # 도둑 보따리: 직접 운반 중 작은 물건(S) 하나를 더 담는다
## 보따리에 담긴 물건 (직접 운반이 반출되면 함께 반출, 끊기면 그 자리에 떨어짐)
var bundle: Loot = null
var treats := 0              # 고양이 간식 개수
var energy_bars := 0         # 해씨 에너지바 개수
var energy_t := 0.0          # 에너지바 남은 시간 (0 이면 효과 없음)
var bubbles := 0             # 뽁뽁이 갑옷 개수 (고양이가 덮치면 자동으로 하나 쓴다)
var ropes := 0               # 구출 밧줄 개수 (V: 잡힌 동료 하나 데려오기)
var rope_used := false       # 구출 밧줄은 한 판에 한 번만 (남은 밧줄은 다음 판으로)
var _caught: Array = []      # 고양이 바구니에 들어간 순서: [햄스터, 바구니에 그린 외형]
var seed_run: SeedRun = null  # 오늘의 해씨 줍기 판이면 바닥 해씨·볼주머니 (D65)
## 정산 보고서 (캠페인에서 작전이 끝나면)
var report: Dictionary = {}


## 본부에서 출동할 때: 스테이지·동료·장비를 Profile 에서 가져온다
func setup_campaign(p_stage: StageData) -> void:
	campaign = true
	stage = p_stage
	follower_looks = Profile.recruits.duplicate()
	follower_count = follower_looks.size()
	# 해씨 줍기 판: 대장 + 동료 최대 3 (D65)
	if stage.seed_run:
		follower_looks = follower_looks.slice(0, Profile.SEED_RUN_CREW - 1)
		follower_count = follower_looks.size()
	# 시험 플레이(모든 작전 열기): 필요한 인원보다 적으면 이번 작전에만 임시 동료를 채운다
	elif Profile.unlock_all:
		for look: String in Profile.RECRUITS:
			if follower_count + 1 >= Profile.needed_crew(stage):
				break
			if not follower_looks.has(look):
				follower_looks.append(look)
				follower_count += 1
	speed_mult = Profile.speed_mult()
	carry_mult = Profile.carry_mult()
	search_mult = Profile.search_mult()
	has_cart = Profile.has_gear("cart")
	has_flashlight = Profile.item_count("flashlight") > 0
	has_bundle = Profile.has_gear("bundle")
	treats = Profile.item_count("treat")
	energy_bars = Profile.item_count("energy_bar")
	bubbles = Profile.item_count("bubble_wrap")
	ropes = Profile.item_count("rescue_rope")


func search_time(sp: SearchSpot) -> float:
	return sp.time * search_mult

var cat

@onready var map: HouseMap = $Map
@onready var world: Node2D = $World
@onready var camera: Camera2D = $Camera
@onready var squad: Squad = $Squad
@onready var leader_input: LeaderInput = $LeaderInput
@onready var joystick: TouchStick = $UI/Joystick
@onready var hud: MissionHud = $UI/Hud

var teams: Array[CarryTeam] = []
var loots: Array[Loot] = []
var claimed: Array[ItemData] = []
var spots: Array[SearchSpot] = []
var notes: Array[Note] = []
var search: Dictionary = {}   # 지금 여는 중: {spot, members, from, t}
var time_left := 0.0
var running := false
var result: MissionResult
var input_locked := false   # 배정 창·결과 화면이 열려 있으면 이동을 멈춘다

var _items := {}
var _fired := {}
var _frame := 0
var _autopilot: Array[Vector2] = []
var _autopilot_i := 0


func _ready() -> void:
	# 개발용: --stage=house_s02 로 스테이지 고르기, --demo 는 노트북 작전(스테이지 3)
	if not campaign:
		if DebugCapture.has_arg("stage"):
			stage = load("res://data/stages/%s.tres" % DebugCapture.get_arg("stage"))
			# 실제 게임처럼 저장된 도적단 인원으로 (새 게임이면 대장 혼자). --crew=N 으로 바꿀 수 있다
			follower_looks = Profile.recruits.duplicate()
			follower_count = follower_looks.size()
			if DebugCapture.has_arg("crew"):
				follower_count = maxi(0, int(DebugCapture.get_arg("crew")) - 1)
		elif DebugCapture.has_arg("demo"):
			stage = load("res://data/stages/house_s03.tres")
	if DebugCapture.has_arg("time"):
		stage = stage.duplicate()
		stage.time_limit = float(DebugCapture.get_arg("time"))
	map.use_map(stage.map)   # 원룸/인간의 집 (가구를 World 에 넣기 전에)
	map.apply_moves(stage.prop_moves)   # 이 작전만의 가구 배치 (대청소 날 등)
	leader_input.joystick = joystick
	if speed_mult != 1.0:
		tuning = tuning.duplicate()
		tuning.leader_speed *= speed_mult
		tuning.follower_max_speed *= speed_mult
	squad.tuning = tuning
	squad.input = leader_input
	map.close_doors(stage.open_rooms)   # 이번 작전에서 닫힌 방의 문을 잠근다
	squad.nav = map.nav
	squad.exit_rect = map.exit_rect
	map.build_props(world)
	_spawn_loot()
	_spawn_squad()
	_setup_camera()
	_spawn_cat()
	_setup_clock()
	_setup_night()
	if stage.seed_run:
		var rs := loot_seed if loot_seed >= 0 else hash(Profile.today())
		seed_run = SeedRun.new().setup(self, rs)
		map.add_child(seed_run)   # 바닥 그림 위, 가구(World) 아래에 그려지도록
	time_left = stage.time_limit
	var stopwatch_used := false
	if campaign and Profile.use_item("stopwatch"):
		time_left += Profile.STOPWATCH_SECS
		stopwatch_used = true
	running = true
	hud.bind(self)
	if stage.tutorial:
		world.add_child(Tutorial.new().setup(self))
	if seed_run:
		toast(I18n.t("seedrun.start", [SeedRun.POUCH_CAP]) if Profile.seed_run_open_today() or not campaign else I18n.t("seedrun.start_practice"))
	else:
		# 목표 물건 이름은 말하지 않는다: 왼쪽 위 목표 칸의 실루엣을 보고 추리 (사용자 요청 2026-12-17)
		toast(I18n.t("mission.start"))
	if flashlight_used:
		toast(I18n.t("mission.flashlight_used"))
	if stopwatch_used:
		toast(I18n.t("mission.stopwatch_used", [int(Profile.STOPWATCH_SECS)]))
	if DebugCapture.has_arg("autopilot"):
		start_autopilot(demo_path())
	elif DebugCapture.has_arg("demo"):
		_run_demo()


## 개발용 시연 (--demo): 노트북 숨긴 곳을 열어 찾고 → 자동 운반팀 5마리 → TV장 위 휴대폰을 직접 운반해 출입구로
func _run_demo() -> void:
	await get_tree().create_timer(0.5).timeout
	var sp := spot_with("laptop")
	if sp == null:
		return
	autopilot_to(sp.front)
	await autopilot_finished
	await get_tree().create_timer(1.0).timeout
	if not start_search(sp):
		return
	while not sp.opened:
		await get_tree().physics_frame
	await get_tree().create_timer(1.0).timeout
	var laptop := nearby_loot()
	if laptop and laptop.item.id == "laptop":
		assign_auto(laptop, 5)
	autopilot_to(Vector2(757, 928))   # TV장 위 휴대폰 앞
	await autopilot_finished
	await get_tree().create_timer(1.0).timeout
	var phone := nearby_loot()
	if phone == null or not start_direct(phone):
		return
	await get_tree().create_timer(0.6).timeout
	autopilot_to(exit_target())


# --- 준비 -------------------------------------------------------------------

func item(id: String) -> ItemData:
	if not _items.has(id):
		_items[id] = load(ITEM_DIR + id + ".tres")
	return _items[id]


## 무작위 물건 (D70): 판의 loot/hidden 항목에 "pool": "S"/"M" 이 있으면 작전마다 챕터 목록에서 뽑는다.
## 필수 목표는 "item" 으로 고정. 뽑힌 결과 (항목 순서대로 물건 ID)
var loot_ids: Array[String] = []
var hidden_ids: Array[String] = []
var _pick_rng: RandomNumberGenerator
var _picked := {}


func _resolve_items() -> void:
	_pick_rng = RandomNumberGenerator.new()
	if loot_seed >= 0:
		_pick_rng.seed = loot_seed + 101
	else:
		_pick_rng.randomize()
	_picked.clear()
	for id: String in stage.required:
		_picked[id] = true   # 필수 물건은 무작위 칸에서 또 나오지 않게
	loot_ids.clear()
	hidden_ids.clear()
	for d: Dictionary in stage.loot:
		loot_ids.append(_item_id_of(d))
	for h: Dictionary in stage.hidden:
		hidden_ids.append(_item_id_of(h))


func _item_id_of(d: Dictionary) -> String:
	if d.has("item"):
		return str(d["item"])
	# 튜토리얼: 혼자 나를 수 있는 가장 작은 등급(S1)만
	var pool_key := "S1" if stage.tutorial else str(d.get("pool", "S"))
	var pool := ItemPools.pool(stage.chapter, pool_key)
	if pool.is_empty():
		push_error("Mission: empty item pool %s for chapter %d" % [pool_key, stage.chapter])
		return "sock"
	# 한 판 안에서는 겹치지 않게 (다 쓰면 다시 섞어서)
	var left := pool.filter(func(x: String) -> bool: return not _picked.has(x))
	if left.is_empty():
		left = pool
	var id: String = left[_pick_rng.randi_range(0, left.size() - 1)]
	_picked[id] = true
	return id


func _spawn_loot() -> void:
	_resolve_items()
	for i in stage.loot.size():
		var d: Dictionary = stage.loot[i]
		if not map.is_open(d["pos"]):
			continue   # 닫힌 방의 물건은 이번 작전에 없다
		var show_pos: Vector2 = d.get("show", d["pos"])
		_add_loot(item(loot_ids[i]), d["pos"], show_pos, I18n.t("mission.on_furniture") if show_pos.distance_to(d["pos"]) > 1.0 else "")
	_hide_loot()
	_spawn_notes()
	if has_flashlight and campaign and _light_best_spot():
		Profile.use_item("flashlight")
		flashlight_used = true


func _add_loot(it: ItemData, pos: Vector2, show_pos: Vector2, where: String) -> Loot:
	var l := Loot.new().setup(it, pos, show_pos, where)
	l.name = "loot_%s_%d" % [it.id, loots.size()]
	world.add_child(l)
	loots.append(l)
	return l


## 숨길 물건을 후보 뒤질 곳 중 하나에 무작위로 넣는다 (한 곳에 하나씩)
func _hide_loot() -> void:
	for d: Dictionary in stage.spots:
		var sp := SearchSpot.from_dict(d, map.props.get(d["prop"]))
		if not map.is_open(sp.front):
			sp.set_meta("locked", true)   # 닫힌 방: 뒤질 수 없다
		spots.append(sp)
	var rng := RandomNumberGenerator.new()
	if loot_seed >= 0:
		rng.seed = loot_seed
	else:
		rng.randomize()
	for hi in stage.hidden.size():
		var h: Dictionary = stage.hidden[hi]
		var free: Array[SearchSpot] = []
		for id: String in h["spots"]:
			var sp := spot(id)
			if sp and sp.content == "" and not sp.has_meta("locked"):
				free.append(sp)
		if free.is_empty():
			# 후보가 모두 닫힌 방이면 열린 곳 중 아무 데나 (힘이 덜 드는 곳 먼저)
			var crew_need := 1
			while free.is_empty() and crew_need <= 3:
				for sp in spots:
					if sp.content == "" and not sp.has_meta("locked") and sp.crew <= crew_need:
						free.append(sp)
				crew_need += 1
		if free.is_empty():
			continue
		free[rng.randi_range(0, free.size() - 1)].content = hidden_ids[hi]
	_pick_searchable(rng)


## 작전마다 뒤질 수 있는 가구를 다르게: 물건이 숨은 곳은 모두 남기고, 빈 곳은 searchable_share 만큼만 무작위로 남긴다.
## 빠진 가구는 맵에 그대로 있지만 뒤질 수 없다 (안내·반짝임 없음)
func _pick_searchable(rng: RandomNumberGenerator) -> void:
	if stage.searchable_share <= 0.0:
		return
	var empty: Array[SearchSpot] = []
	for sp in spots:
		if sp.content == "" and not sp.has_meta("locked"):
			empty.append(sp)
	var keep := clampi(roundi(empty.size() * stage.searchable_share), mini(2, empty.size()), empty.size())
	for i in range(empty.size() - 1, 0, -1):   # 섞기 (같은 rng: 시드가 같으면 같은 결과)
		var j := rng.randi_range(0, i)
		var t := empty[i]
		empty[i] = empty[j]
		empty[j] = t
	for sp in empty.slice(keep):
		spots.erase(sp)


## 쪽지: 지금 판에서 그 물건을 숨긴 곳을 돌려 말한다
func _spawn_notes() -> void:
	for d: Dictionary in stage.notes:
		if not map.is_open(d["pos"]):
			continue
		var n := Note.new().setup(d)
		# 무작위 숨긴 물건을 가리키는 쪽지: about = "#0" (hidden 항목 번호) → 이번에 뽑힌 물건
		if n.about.begins_with("#"):
			n.about = hidden_ids[int(n.about.substr(1))]
		var sp := spot_with(n.about)
		var it := item(n.about)
		n.text = I18n.t("mission.note_body", [it.localized_name(), sp.localized_hint() if sp else I18n.t("note.somewhere")])
		world.add_child(n)
		notes.append(n)


var flashlight_used := false

## 손전등: 가장 값진 물건이 숨은 곳 하나를 반짝이게 한다 (숨긴 물건이 없으면 false: 손전등을 쓰지 않는다)
func _light_best_spot() -> bool:
	var best: SearchSpot = null
	for sp in spots:
		if sp.content != "" and (best == null or item(sp.content).value > item(best.content).value):
			best = sp
	if best == null:
		return false
	var g := Glint.new()
	g.name = "Glint_" + best.id
	g.position = Vector2(best.center().x, best.prop.rect.position.y + 6.0) if best.prop else best.front
	world.add_child(g)
	best.set_meta("glint", g)
	return true


func glinting_spot() -> SearchSpot:
	for sp in spots:
		if sp.has_meta("glint") and not sp.opened:
			return sp
	return null


func spot(id: String) -> SearchSpot:
	for sp in spots:
		if sp.id == id:
			return sp
	return null


## 그 물건이 숨겨진 (아직 안 연) 곳
func spot_with(item_id: String) -> SearchSpot:
	for sp in spots:
		if sp.content == item_id and not sp.opened:
			return sp
	return null


func _spawn_squad() -> void:
	var start := map.spawn_point
	squad.add_hamster(_make_hamster("leader", "leader", start), true)
	for i in mini(follower_count, stage.max_participants - 1):
		var look: String = follower_looks[i] if i < follower_looks.size() else HamsterLook.FOLLOWER_LOOKS[i % HamsterLook.FOLLOWER_LOOKS.size()]
		var offset := Vector2(((i % 3) - 1) * 12, 14 + (i / 3) * 11)
		squad.add_hamster(_make_hamster("m%d" % i, look, start + offset))
	squad.seed_trail(Vector2.UP)


func _make_hamster(uid: String, look: String, pos: Vector2) -> Hamster:
	var h: Hamster = HAMSTER_SCENE.instantiate()
	h.uid = uid
	h.look_id = look
	h.sprite_size = sprite_size
	h.tuning = tuning
	h.position = pos
	world.add_child(h)
	return h


func _setup_camera() -> void:
	## 내부 해상도 640×360(줌 1) 고정 → 브라우저 크기와 관계없이 보이는 맵 범위가 같다.
	camera.zoom = Vector2.ONE
	camera.limit_left = 0
	camera.limit_top = 0
	camera.limit_right = int(map.size.x)
	camera.limit_bottom = int(map.size.y)
	camera.global_position = squad.leader.global_position
	camera.reset_smoothing()
	camera.make_current()


func _process(_delta: float) -> void:
	if squad.leader:
		camera.global_position = squad.leader.global_position + Vector2(0, -8)
		if _lantern:
			_lantern.global_position = squad.leader.global_position + Vector2(0, -6)
	if _eyes:
		_eyes.queue_redraw()


# --- 괘종시계 (대청소 날) ---------------------------------------------------------

var _clock_pos := Vector2.INF


func _setup_clock() -> void:
	if stage.clock_chime <= 0.0:
		return
	var o := map.find_prop("d_grandfatherclock")
	if o.is_empty():
		return
	_clock_pos = Vector2(float(o["x"]) + float(o["w"]) / 2.0, float(o["y"]) + float(o["h"]) + 8.0)
	var t := Timer.new()
	t.name = "ClockChime"
	t.wait_time = stage.clock_chime
	t.autostart = true
	t.timeout.connect(chime)
	add_child(t)


## 괘종시계가 울린다: 고양이가 시계 앞으로 가서 잠깐 쳐다본다 (그 틈에 반대쪽에서 옮긴다)
func chime() -> void:
	if not running or _clock_pos == Vector2.INF:
		return
	var top := _clock_pos + Vector2(0, -60)
	var fx := ChimeNotes.new()
	fx.position = top
	world.add_child(fx)
	toast(I18n.t("mission.clock_chime"))
	if cat == null:
		return
	var path: Array[Vector2] = []
	for q in map.nav.find_path("M", cat.global_position, _clock_pos):
		path.append(q)
	cat.call("distract", _clock_pos, 3.5, path, "sound")


# --- 정전된 밤 ---------------------------------------------------------------

var _lantern: PointLight2D
var _eyes: Node2D


func _setup_night() -> void:
	if not stage.night:
		return
	var dark := CanvasModulate.new()
	dark.name = "Night"
	dark.color = Color(0.17, 0.16, 0.28)
	add_child(dark)
	# 대장 둘레만 밝은 손전등 불빛
	var grad := Gradient.new()
	grad.set_color(0, Color(1, 1, 1, 1))
	grad.set_color(1, Color(1, 1, 1, 0))
	grad.add_point(0.55, Color(1, 1, 1, 0.85))
	var tex := GradientTexture2D.new()
	tex.gradient = grad
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	tex.width = 256
	tex.height = 256
	_lantern = PointLight2D.new()
	_lantern.name = "Lantern"
	_lantern.texture = tex
	_lantern.color = Color(1.0, 0.92, 0.72)
	_lantern.energy = 1.15
	world.add_child(_lantern)
	if cat:
		cat.set("vision_mult", 0.7)
	# 고양이 눈: 어둠(CanvasModulate)이 닿지 않는 층에 따로 그린다
	var layer := CanvasLayer.new()
	layer.name = "NightEyes"
	layer.follow_viewport_enabled = true
	layer.layer = 1
	add_child(layer)
	move_child(layer, $UI.get_index())
	_eyes = Node2D.new()
	_eyes.draw.connect(_draw_cat_eyes)
	layer.add_child(_eyes)
	toast(I18n.t("mission.night_start"))


func _draw_cat_eyes() -> void:
	if cat == null or not is_instance_valid(cat):
		return
	var p: Vector2 = cat.global_position
	var d := str(cat.get("_dir"))
	var eyes: Array[Vector2] = []
	match d:
		"down":
			eyes = [Vector2(-7, -44), Vector2(7, -44)]
		"left":
			eyes = [Vector2(-30, -38)]
		"right":
			eyes = [Vector2(30, -38)]
		_:
			eyes = []   # 뒷모습: 눈이 안 보인다
	var blink := fmod(Time.get_ticks_msec() / 1000.0, 3.2) < 0.12
	for e in eyes:
		if blink:
			_eyes.draw_line(p + e + Vector2(-2, 0), p + e + Vector2(2, 0), Color(1.0, 0.9, 0.35), 1.0)
			continue
		_eyes.draw_circle(p + e, 4.0, Color(1.0, 0.85, 0.3, 0.18))
		_eyes.draw_circle(p + e, 1.6, Color(1.0, 0.95, 0.45))


# --- 매 프레임 규칙 ---------------------------------------------------------------

func _physics_process(delta: float) -> void:
	if not running:
		return
	_tick_timer(delta)
	if not running:
		return
	var v := Vector2.ZERO if input_locked else leader_input.get_vector()
	for t in teams.duplicate():
		t.update(delta, v if t.is_direct() else Vector2.ZERO)
	_update_search(delta)
	_tick_cat(delta)
	if energy_t > 0.0:
		energy_t = maxf(0.0, energy_t - delta)
		if energy_t <= 0.0:
			toast(I18n.t("mission.energy_gone"))
	squad.auto_join_enabled = direct_team() == null
	if input_locked:
		leader_input.override_active = true
		leader_input.override_vector = Vector2.ZERO
	elif not is_autopiloting():
		leader_input.override_active = false
	_update_highlight()
	_step_autopilot()
	_frame += 1
	if OS.is_debug_build() and _frame % 30 == 0:
		for e in check_invariants():
			push_error("Mission invariant: " + e)


func _tick_timer(delta: float) -> void:
	time_left = maxf(0.0, time_left - delta)
	for sec: int in stage.time_events:
		if time_left <= sec and not _fired.has(sec):
			_fired[sec] = true
			toast(stage.localized_event(str(stage.time_events[sec])))
	if time_left <= 0.0:
		finish(false)


func _update_highlight() -> void:
	var near := nearby_loot()
	for l in loots:
		l.highlighted = l == near


# --- 조회 -------------------------------------------------------------------

func exit_target() -> Vector2:
	return map.exit_rect.get_center()


func leader_in_exit() -> bool:
	return map.exit_rect.has_point(squad.leader.global_position)


func direct_team() -> CarryTeam:
	for t in teams:
		if t.is_direct():
			return t
	return null


func auto_team_count() -> int:
	return teams.filter(func(t: CarryTeam) -> bool: return not t.is_direct()).size()


## 대장 바로 앞의 집을 수 있는 물건 (대장이 자유롭게 움직일 때만)
func nearby_loot() -> Loot:
	if squad.leader == null or squad.leader.state != Hamster.State.FREE:
		return null
	var best: Loot = null
	var best_d := INF
	for l in loots:
		if not l.is_free():
			continue
		var d := l.global_position.distance_to(squad.leader.global_position) - l.radius
		# 가구 위 물건은 그림 앞(침대·책상 밑 등)에 서 있어도 집을 수 있다
		if l.on_furniture():
			d = minf(d, l.show_position().distance_to(squad.leader.global_position) - l.radius - 6.0)
		if d < PICK_RANGE and d < best_d:
			best_d = d
			best = l
	return best


## 대장 바로 앞의 아직 안 연 뒤질 곳
func nearby_spot() -> SearchSpot:
	if squad.leader == null or squad.leader.state != Hamster.State.FREE or not search.is_empty():
		return null
	var best: SearchSpot = null
	var best_d := INF
	for sp in spots:
		if sp.opened or sp.has_meta("locked"):
			continue
		var d := sp.front.distance_to(squad.leader.global_position)
		if d < 20.0 and d < best_d:
			best_d = d
			best = sp
	return best


func nearby_note() -> Note:
	if squad.leader == null or squad.leader.state != Hamster.State.FREE:
		return null
	for n in notes:
		if n.position.distance_to(squad.leader.global_position) < 20.0:
			return n
	return null


func claimed_count(id: String) -> int:
	return claimed.filter(func(it: ItemData) -> bool: return it.id == id).size()


func required_met() -> bool:
	return MissionResult.required_done(stage, claimed)


## 아직 반출하지 못한 필수 물건 이름 (모자란 개수가 있으면 "이불 ×2")
func missing_required() -> PackedStringArray:
	var out: PackedStringArray = []
	for id: String in stage.required:
		var left := int(stage.required[id]) - claimed_count(id)
		if left > 0:
			out.append(item(id).localized_name() if left == 1 else I18n.t("mission.required_count", [item(id).localized_name(), left]))
	return out


func required_text() -> String:
	var parts: PackedStringArray = []
	for id: String in stage.required:
		parts.append(I18n.t("mission.required_count", [item(id).localized_name(), int(stage.required[id])]))
	return ", ".join(parts)


func total_value() -> int:
	var v := 0
	for it in claimed:
		if it.category == ItemData.Category.NORMAL:
			v += it.value
	return v


## 필수 목표 물건 (개수만큼 반복 — HUD 누끼 칸)
func required_item_plan() -> Array[ItemData]:
	var plan: Array[ItemData] = []
	for id: String in stage.required:
		var it := item(id)
		for _i in int(stage.required[id]):
			plan.append(it)
	return plan


## 추가 목표로 HUD에 보여줄 물건 목록 (필수 목표 개수만큼 뺀 나머지: 보이는 것 + 숨은 것)
func bonus_item_plan() -> Array[ItemData]:
	var plan: Array[ItemData] = []
	var req_left := {}
	for id: String in stage.required:
		req_left[id] = int(stage.required[id])
	var sources: Array[String] = []
	sources.append_array(loot_ids)
	sources.append_array(hidden_ids)
	for id in sources:
		var it := item(id)
		var left: int = int(req_left.get(it.id, 0))
		if left > 0:
			req_left[it.id] = left - 1
			continue
		plan.append(it)
	return plan


## 직접 운반에 참여할 인원 (대장 + 따라오는 동료 전원)
## 직접 운반할 수 있는 힘: 무리 인원 + 미니 수레(한 마리 몫)
func direct_power() -> int:
	return direct_crew().size() + (1 if has_cart else 0)


func direct_crew() -> Array[Hamster]:
	var crew: Array[Hamster] = [squad.leader]
	var rest := squad.free_followers()
	rest.sort_custom(func(a: Hamster, b: Hamster) -> bool:
		return a.global_position.distance_squared_to(squad.leader.global_position) < b.global_position.distance_squared_to(squad.leader.global_position))
	crew.append_array(rest)
	return crew


# --- 행동 (키보드·버튼·테스트가 같이 쓴다) ---------------------------------------------

## E: 직접 운반 중이면 내려놓기(D34), 아니면 앞의 물건을 직접 운반
func action() -> void:
	if not running:
		return
	var d := direct_team()
	if d:
		var extra := bundle_candidate()
		if extra:
			stash_in_bundle(extra)
			return
		d.cancel()
		toast(I18n.t("mission.drop", [d.loot.item.localized_name()]))
		return
	var l := nearby_loot()
	if l:
		start_direct(l)
		return
	var sp := nearby_spot()
	if sp:
		start_search(sp)
		return
	var n := nearby_note()
	if n:
		read_note(n)
		return
	if leader_in_exit():
		toast(I18n.t("hud.escape_prompt"))


## 가구 열기: 필요한 인원(대장 + 따라오는 동료)이 모여 시간을 들여 연다
func start_search(sp: SearchSpot) -> bool:
	if sp.opened or not search.is_empty():
		return false
	var crew := direct_crew()
	if crew.size() < sp.crew:
		toast(I18n.t("mission.search_need", [sp.crew, sp.localized_name(), crew.size()]))
		return false
	var members: Array[Hamster] = crew.slice(0, sp.crew)
	var from: Array[Vector2] = []
	for h in members:
		squad.set_state(h, Hamster.State.SEARCHING)
		h.busy = true
		from.append(h.global_position)
	search = {"spot": sp, "members": members, "from": from, "t": 0.0}
	toast(I18n.t("mission.searching", [sp.localized_name()]) if sp.crew == 1 else I18n.t("mission.searching_team", [sp.crew, sp.localized_name()]))
	return true


## 0~1 (여는 진행도)
func search_progress() -> float:
	if search.is_empty():
		return 0.0
	var sp: SearchSpot = search["spot"]
	return clampf((float(search["t"]) - 0.3) / search_time(sp), 0.0, 1.0)


func _update_search(delta: float) -> void:
	if search.is_empty():
		return
	search["t"] = float(search["t"]) + delta
	var sp: SearchSpot = search["spot"]
	var members: Array[Hamster] = search["members"]
	var from: Array[Vector2] = search["from"]
	var k := minf(1.0, float(search["t"]) / 0.3)
	for i in members.size():
		members[i].global_position = from[i].lerp(sp.slot(i, members.size()), k)
		if k >= 1.0:
			members[i].face_toward(Vector2.UP)
	if float(search["t"]) >= 0.3 + search_time(sp):
		_open_spot()


func _open_spot() -> void:
	var sp: SearchSpot = search["spot"]
	var members: Array[Hamster] = search["members"]
	search = {}
	sp.opened = true
	if sp.has_meta("glint"):
		(sp.get_meta("glint") as Node).queue_free()
		sp.remove_meta("glint")
	if sp.prop and sp.open_texture != "" and (not sp.only_with_item or sp.content != ""):
		var tex: Texture2D = map.prop_texture(sp.open_texture)
		if tex:
			sp.prop.set_open_texture(tex, sp.flip)
	for h in members:
		h.busy = false
		squad.set_state(h, Hamster.State.FREE)
	squad.seed_trail(Vector2.UP, 30.0)
	if sp.content == "":
		toast(I18n.t("mission.empty", [sp.localized_name()]))
		return
	var it := item(sp.content)
	var drop := sp.front + Vector2(0, 8)
	var l := _add_loot(it, drop, drop, I18n.t("mission.inside", [sp.localized_name()]))
	l.pop_out(sp.center() - drop)
	sp.content = ""
	toast(I18n.t("mission.found_in", [it.localized_name(), sp.localized_name()]))


func read_note(n: Note) -> String:
	n.read = true
	note_read.emit(n.localized_name(), n.text)
	return n.text


func start_direct(l: Loot) -> bool:
	var crew := direct_crew()
	if direct_power() < l.item.min_carriers:
		toast(I18n.t("mission.crew_short", [direct_power(), l.item.min_carriers, "" if has_cart else I18n.t("mission.cart_help")]))
		return false
	var t := CarryTeam.new(self, CarryTeam.Mode.DIRECT, l, crew)
	teams.append(t)
	teams_changed.emit()
	toast(I18n.t("mission.direct_carry", [l.item.localized_name()]))
	return true


## 자동 운반 배정이 가능한지. 안 되면 이유 문구, 되면 "".
func assign_error(l: Loot, n: int) -> String:
	if l == null or not l.is_free():
		return I18n.t("mission.no_loot")
	if direct_team():
		return I18n.t("mission.no_assign_direct")
	if auto_team_count() >= stage.max_concurrent_teams:
		return I18n.t("mission.team_cap", [stage.max_concurrent_teams])
	var avail := squad.free_followers().size()
	if avail < l.item.min_carriers:
		return I18n.t("mission.followers_short", [avail, l.item.min_carriers])
	if n < l.item.min_carriers or n > mini(l.item.max_carriers, avail):
		return I18n.t("mission.assign_range", [l.item.min_carriers, mini(l.item.max_carriers, avail)])
	if map.nav.find_path(l.item.size_key(), l.global_position, exit_target()).is_empty():
		return I18n.t("mission.no_path")
	return ""


## 예상 도착 시간 (초)
func eta_for(l: Loot, n: int) -> float:
	var p := map.nav.find_path(l.item.size_key(), l.global_position, exit_target())
	var sp := l.item.speed_for(n) * carry_mult
	return NavGrid.path_length(p) / sp + 1.5 if sp > 0.0 and not p.is_empty() else INF


func assign_auto(l: Loot, n: int) -> bool:
	var err := assign_error(l, n)
	if err != "":
		toast(err)
		return false
	var pool := squad.free_followers()
	pool.sort_custom(func(a: Hamster, b: Hamster) -> bool:
		return a.global_position.distance_squared_to(l.global_position) < b.global_position.distance_squared_to(l.global_position))
	var members: Array[Hamster] = pool.slice(0, n)
	var t := CarryTeam.new(self, CarryTeam.Mode.AUTO, l, members)
	teams.append(t)
	teams_changed.emit()
	toast(I18n.t("mission.assign_start", [l.item.localized_name(), n]))
	return true


## R: 출입구에서 기다리는 동료를 부른다
func recall() -> void:
	var n := squad.recall()
	toast(I18n.t("mission.called", [n]) if n > 0 else I18n.t("mission.nobody_to_call"))


## C: 가장 최근 자동 운반팀 취소
func cancel_last_team() -> void:
	for i in range(teams.size() - 1, -1, -1):
		if not teams[i].is_direct():
			cancel_team(teams[i])
			return
	toast(I18n.t("mission.no_cancel_team"))


func cancel_team(t: CarryTeam) -> void:
	var name := t.loot.item.localized_name()
	var danger := _team_in_danger(t)
	t.cancel(danger)
	if danger and not t.is_direct():
		toast(I18n.t("mission.cancel_danger", [name]))
	elif danger:
		toast(I18n.t("mission.drop_flee", [name]))
	else:
		toast(I18n.t("mission.cancel_safe", [name]) if not t.is_direct() else I18n.t("mission.drop", [name]))


## F: 출입구 안에서만 탈출
## 필수 목표 없이 탈출하려 하면 한 번 묻는다: 3초 안에 F 를 한 번 더 누르면 탈출 (실수로 실패하지 않게)
var _escape_armed_until := 0.0


func try_escape(force := false) -> void:
	if not running:
		return
	if direct_team():
		toast(I18n.t("mission.need_drop_to_escape"))
		return
	if not leader_in_exit():
		toast(I18n.t("mission.escape_zone_only"))
		return
	var now := Time.get_ticks_msec() / 1000.0
	if not required_met() and not force and now > _escape_armed_until:
		_escape_armed_until = now + 3.0
		toast(I18n.t("mission.escape_confirm", [", ".join(missing_required())]))
		return
	finish(true)


func on_team_finished(t: CarryTeam, it: ItemData, delivered: bool) -> void:
	teams.erase(t)
	teams_changed.emit()
	var extra: Loot = null
	if t.is_direct() and bundle:
		extra = bundle
		bundle = null
		if not delivered:
			_drop_bundle(extra, t.loot.global_position)
			extra = null
	if not delivered:
		return
	var was_met := required_met()
	claimed.append(it)
	toast(I18n.t("mission.loot_out", [it.localized_name(), it.value]))
	if extra:
		extra.claim()
		claimed.append(extra.item)
		toast(I18n.t("mission.bundle_out", [extra.item.localized_name(), extra.item.value]))
	if not was_met and required_met():
		toast(I18n.t("mission.required_met"))


# --- 도둑 보따리 -------------------------------------------------------------------

## 직접 운반 중 대장(또는 들고 있는 물건) 가까이의 작은 물건 — 보따리가 비었을 때만
func bundle_candidate() -> Loot:
	var d := direct_team()
	if not has_bundle or bundle != null or d == null or squad.leader == null:
		return null
	var best: Loot = null
	var best_d := INF
	for l in loots:
		if l == d.loot or not l.is_free() or l.item.size_class != ItemData.SizeClass.S or l.item.is_legendary():
			continue
		var p := squad.leader.global_position
		var dd := minf(l.global_position.distance_to(p), l.global_position.distance_to(d.loot.global_position)) - l.radius
		if l.on_furniture():
			dd = minf(dd, l.show_position().distance_to(p) - l.radius - 6.0)
		if dd < PICK_RANGE + 6.0 and dd < best_d:
			best_d = dd
			best = l
	return best


func stash_in_bundle(l: Loot) -> void:
	bundle = l
	l.status = Loot.Status.CARRIED
	l.team = null
	l.hide()
	l.set_physics_process(false)
	toast(I18n.t("mission.bundle_pack", [l.item.localized_name()]))


## 운반이 끊기면 보따리 물건은 그 자리 옆에 떨어진다
func _drop_bundle(l: Loot, at: Vector2) -> void:
	l.global_position = at + Vector2(10, 4)
	l.status = Loot.Status.IDLE
	l.show()
	l.set_physics_process(true)
	l.queue_redraw()
	toast(I18n.t("mission.bundle_drop", [l.item.localized_name()]))


func _spawn_cat() -> void:
	if not cat_enabled or not stage.cat:
		return
	cat = CAT_SCRIPT.new()
	cat.name = "Cat"
	world.add_child(cat)   # 가구·햄스터와 발밑 y 순서로 겹친다
	var points: Array[Vector2] = []
	for p: Vector2 in (stage.cat_patrol if not stage.cat_patrol.is_empty() else map.patrol):
		points.append(p)
	points = _patrol_loop(points)
	cat.call("setup", points, map.exit_rect, _cat_start(points))
	cat.set("speed_mult", stage.cat_speed)
	cat.set("can_chase", stage.cat_chase)
	cat.set("chase_scale", stage.cat_chase_scale)
	cat.set("suspect_time", stage.cat_suspect_time)
	cat.connect("alert", _on_cat_alert)


## 고양이 출발 자리: 순찰 길 위 아무 곳 (판마다 랜덤). 햄스터 출발점에서 CAT_START_MIN px 안쪽은 피한다
const CAT_START_MIN := 160.0

func _cat_start(points: Array[Vector2]) -> int:
	if points.is_empty():
		return 0
	var rng := RandomNumberGenerator.new()
	if loot_seed >= 0:
		rng.seed = loot_seed + 202
	else:
		rng.randomize()
	var far: Array[int] = []
	for i in points.size():
		if points[i].distance_to(map.spawn_point) >= CAT_START_MIN:
			far.append(i)
	if far.is_empty():
		return rng.randi_range(0, points.size() - 1)
	return far[rng.randi_range(0, far.size() - 1)]


## 순찰 지점 사이를 길찾기로 이어 붙인다 (벽을 뚫고 가지 않게)
func _patrol_loop(points: Array[Vector2]) -> Array[Vector2]:
	var out: Array[Vector2] = []
	for i in points.size():
		var a := points[i]
		var b := points[(i + 1) % points.size()]
		var path := map.nav.find_path("M", a, b)
		if path.is_empty():
			out.append(a)
			continue
		for j in path.size() - 1:
			out.append(path[j])
	return out


## 지금 운반 속도에 곱할 에너지바 배수 (효과 중이면 1.5)
func energy_mult() -> float:
	return ENERGY_MULT if energy_t > 0.0 else 1.0


## G: 해씨 에너지바를 먹는다 → 8초 동안 모든 운반팀(직접·자동) 운반 속도 +50%. 효과 중에 또 먹으면 시간이 다시 8초로
func use_energy_bar() -> bool:
	if not running:
		return false
	if energy_bars <= 0:
		toast(I18n.t("mission.no_energy"))
		return false
	energy_bars -= 1
	if campaign:
		Profile.use_item("energy_bar")
	energy_t = ENERGY_TIME
	toast(I18n.t("mission.energy_used", [int(ENERGY_TIME), int(round((ENERGY_MULT - 1.0) * 100.0)), energy_bars]))
	return true


## V: 구출 밧줄 → 고양이 바구니에 가장 최근에 잡힌 동료를 대장 곁으로 데려온다
func use_rescue_rope() -> bool:
	if not running:
		return false
	if ropes <= 0:
		toast(I18n.t("mission.no_rope"))
		return false
	if rope_used:
		toast(I18n.t("mission.rope_once"))
		return false
	var got := rescuable()
	if got == null:
		toast(I18n.t("mission.no_one_caught"))
		return false
	ropes -= 1
	rope_used = true
	if campaign:
		Profile.use_item("rescue_rope")
	for i in range(_caught.size() - 1, -1, -1):
		if _caught[i][0] == got:
			if cat:
				cat.call("release", _caught[i][1])
			_caught.remove_at(i)
			break
	var at := squad.leader.global_position + Vector2(0, 12)
	if map.nav.find_path("S", squad.leader.global_position, at).is_empty():
		at = squad.leader.global_position
	got.global_position = at
	got.velocity = Vector2.ZERO
	got.visible = true
	squad.set_state(got, Hamster.State.FREE)
	toast(I18n.t("mission.rope_used"))
	return true


## 구출 밧줄로 데려올 수 있는 동료 (바구니에 가장 최근에 들어간 햄스터, 없으면 null)
func rescuable() -> Hamster:
	for i in range(_caught.size() - 1, -1, -1):
		var h: Hamster = _caught[i][0]
		if is_instance_valid(h) and h.state == Hamster.State.CAPTURED:
			return h
	return null


## T: 고양이 간식을 대장 앞에 떨어뜨린다 → 고양이가 6초 동안 먹는다
func use_treat() -> bool:
	if not running:
		return false
	if treats <= 0:
		toast(I18n.t("mission.no_treat"))
		return false
	if cat == null:
		toast(I18n.t("mission.no_cat"))
		return false
	treats -= 1
	if campaign:
		Profile.use_item("treat")
	var pos := squad.leader.global_position + Vector2(0, 10)
	var path: Array[Vector2] = []
	for q in map.nav.find_path("M", cat.global_position, pos):
		path.append(q)
	cat.call("distract", pos, TREAT_TIME, path)
	toast(I18n.t("mission.treat_used", [int(TREAT_TIME), treats]))
	return true


func _tick_cat(delta: float) -> void:
	if cat == null or not running:
		return
	var victim = cat.call("tick", delta, squad.hamsters)
	if victim is Hamster:
		cat_pounce(victim)


## 고양이가 덮쳤다: 뽁뽁이 갑옷이 있으면 자동으로 하나 써서 막고, 없으면 잡힌다
func cat_pounce(h: Hamster) -> void:
	if bubbles <= 0:
		capture_hamster(h)
		return
	bubbles -= 1
	if campaign:
		Profile.use_item("bubble_wrap")
	if cat:
		cat.call("startle", h.global_position, STARTLE_TIME)
	_pop_fx(h.global_position)
	toast(I18n.t("mission.bubble_block", [bubbles]))


## "뽁!" 글자가 위로 떠오르며 사라진다
func _pop_fx(at: Vector2) -> void:
	var l := Label.new()
	l.text = I18n.t("fx.pop")
	l.add_theme_font_size_override("font_size", 14)
	l.add_theme_color_override("font_color", Color("fdf3d4"))
	l.add_theme_color_override("font_outline_color", Color("3a2b2e"))
	l.add_theme_constant_override("outline_size", 4)
	l.position = at + Vector2(-12, -44)
	l.z_index = 50
	world.add_child(l)
	var tw := l.create_tween()
	tw.tween_property(l, "position:y", l.position.y - 18.0, 0.8)
	tw.parallel().tween_property(l, "modulate:a", 0.0, 0.8).set_delay(0.3)
	tw.tween_callback(l.queue_free)


func _on_cat_alert(level: String) -> void:
	match level:
		"suspect":
			toast(I18n.t("mission.cat_suspect"))
		"chase":
			toast(I18n.t("mission.cat_chase"))


func nearest_hide(from: Vector2) -> Vector2:
	var spots := map.hide_spots
	var best := spots[0]
	var best_d := from.distance_squared_to(best)
	for s in spots:
		var d := from.distance_squared_to(s)
		if d < best_d:
			best_d = d
			best = s
	return best


func _team_in_danger(t: CarryTeam) -> bool:
	if cat == null:
		return false
	for h in t.members:
		if cat.call("threatens", h.global_position):
			return true
	return false


func capture_hamster(h: Hamster) -> void:
	if not running or h == null or not h.is_active():
		return
	# 해씨 줍기: 잡힌 햄스터 볼주머니 속 해씨는 잃는다
	if seed_run:
		var lost := seed_run.lose_pouch(h)
		if lost > 0:
			toast(I18n.t("seedrun.pouch_lost", [lost]))
	# 고양이 등 바구니에 담긴다 (대장 자리를 넘기기 전 외형으로)
	if cat:
		var look := "leader" if h.is_leader() else h.look_id
		cat.call("carry", look)
		_caught.append([h, look])
	h.visible = false
	if h.is_leader():
		var next := _pick_successor(h)
		if next == null:
			squad.set_state(h, Hamster.State.CAPTURED)
			toast(I18n.t("mission.leader_caught"))
			finish(false)
			return
		_remove_from_teams(next)
		squad.promote(next)
		toast(I18n.t("mission.leader_passed"))
	_remove_from_teams(h)
	squad.set_state(h, Hamster.State.CAPTURED)
	h.velocity = Vector2.ZERO
	toast(I18n.t("mission.cat_caught_one"))
	_drop_short_teams()
	if _living_count() <= 0:
		finish(false)


func _living_count() -> int:
	var n := 0
	for h in squad.hamsters:
		if h.is_active():
			n += 1
	return n


func _pick_successor(old: Hamster) -> Hamster:
	var best: Hamster = null
	var best_rank := 99
	var best_d := INF
	for h in squad.hamsters:
		if h == old or not h.is_active():
			continue
		var rank := 9
		if h.state == Hamster.State.FREE or h.state == Hamster.State.DIRECT_PREP or h.state == Hamster.State.DIRECT_CARRY:
			rank = 0
		elif h.state == Hamster.State.FLEEING or h.state == Hamster.State.HIDING:
			rank = 1
		elif h.state == Hamster.State.WAITING_EXIT:
			rank = 2
		elif h.state == Hamster.State.AUTO_PREP or h.state == Hamster.State.AUTO_CARRY:
			rank = 3
		else:
			continue
		var d := h.global_position.distance_squared_to(old.global_position)
		if rank < best_rank or (rank == best_rank and d < best_d):
			best = h
			best_rank = rank
			best_d = d
	return best


func _remove_from_teams(h: Hamster) -> void:
	for t in teams:
		t.members.erase(h)


func _drop_short_teams() -> void:
	for t in teams.duplicate():
		var alive: Array[Hamster] = []
		for h in t.members:
			if h.is_active():
				alive.append(h)
		t.members = alive
		if t.carrier_count() < t.loot.item.min_carriers:
			var danger := _team_in_danger(t)
			var it: ItemData = t.loot.item
			t.cancel(danger)
			# 남은 도적단 전원으로도 못 드는 필수 물건이면, 이번 판은 그걸 반출할 수 없다고 분명히 알린다
			var left := 0
			for h in squad.hamsters:
				if h.is_active():
					left += 1
			if stage.required.has(it.id) and left + (1 if has_cart else 0) < it.min_carriers:
				toast(I18n.t("mission.drop_stuck", [it.localized_name(), it.min_carriers, left]))
			else:
				toast(I18n.t("mission.drop_short", [it.localized_name()]))


## 작전 중에 게임을 끄면 실패로 정산한다: 이미 현관까지 옮긴 물건만 실패 비율(40%)로, 첫 클리어·별 보상 없음 (사용자 요청 2026-12-17).
## 들고 있던 물건과 집 안에 남은 물건은 0. 연습(캠페인 밖)·해씨 줍기 판은 그대로 (정산 없음 / 해씨 규칙)
func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and running and campaign and not seed_run:
		finish(false)


func finish(escaped: bool) -> void:
	if not running:
		return
	running = false
	squad.paused = true
	input_locked = true
	result = MissionResult.build(stage, claimed, escaped, squad.hamsters, map.exit_rect, time_left)
	if seed_run:
		# 해씨 줍기: 출입구에서 비운 해씨만, 오늘 처음이면 상한까지 받는다 (정산·별 없음)
		var first := Profile.seed_run_open_today()
		var paid := Profile.claim_seed_run(seed_run.banked) if campaign else 0
		report = {"seed_run": true, "banked": seed_run.banked, "total": paid,
			"practice": campaign and not first, "capped": seed_run.banked > Profile.SEED_RUN_CAP, "carried_lost": seed_run.carried_value()}
		ended.emit(result)
		return
	if campaign:
		report = Settlement.compute(result, stage, Profile.record(stage.id), Profile.legendary_acquired, Profile.codex_seen())
		Profile.apply(report)
	ended.emit(result)


func restart() -> void:
	if campaign:
		leave.emit("retry")
	else:
		get_tree().reload_current_scene()


func to_hq() -> void:
	if campaign:
		leave.emit("hq")
	else:
		restart()


## 이번 작전 다음 순서의 작전 (캠페인, 열려 있을 때만). 없으면 null
func next_stage() -> StageData:
	if not campaign:
		return null
	var list := Profile.stage_list()
	for i in list.size():
		if list[i].id == stage.id and i + 1 < list.size():
			var nx := list[i + 1]
			return nx if Profile.is_unlocked(nx) else null
	return null


## 다음 작전으로 바로 (인원이 모자라면 본부로 가서 영입부터)
func to_next() -> void:
	var nx := next_stage()
	if nx == null:
		return
	if Profile.crew_size() < Profile.needed_crew(nx):
		leave.emit("hq")
	else:
		leave.emit("next")


func toast(text: String) -> void:
	message.emit(text)


# --- 입력 -------------------------------------------------------------------

func _unhandled_input(event: InputEvent) -> void:
	if hud.handle_input(event):
		get_viewport().set_input_as_handled()
		return
	if not running or input_locked:
		return
	if event.is_action_pressed("act"):
		action()
	elif event.is_action_pressed("assign"):
		hud.open_assign(nearby_loot())
	elif event.is_action_pressed("call"):
		recall()
	elif event.is_action_pressed("cancel_team"):
		cancel_last_team()
	elif event.is_action_pressed("treat"):
		use_treat()
	elif event.is_action_pressed("energy"):
		use_energy_bar()
	elif event.is_action_pressed("rescue"):
		use_rescue_rope()
	elif event.is_action_pressed("escape"):
		try_escape()
	else:
		return
	get_viewport().set_input_as_handled()


# --- 검사 -------------------------------------------------------------------

## 인원 장부 + 운반팀 구성 검사 (계획서 §3.3 디버그 검사)
func check_invariants() -> Array[String]:
	var errors := squad.check_invariants()
	var seen := {}
	for t in teams:
		for h in t.members:
			if seen.has(h):
				errors.append("%s is in two teams" % h.uid)
			seen[h] = true
			var ok := false
			if t.is_direct():
				ok = h.state == Hamster.State.DIRECT_PREP or h.state == Hamster.State.DIRECT_CARRY
			else:
				ok = h.state == Hamster.State.AUTO_PREP or h.state == Hamster.State.AUTO_CARRY
			if not ok:
				errors.append("%s state %s does not match its team" % [h.uid, Hamster.State.keys()[h.state]])
	for h in squad.hamsters:
		var carrying := h.state in [Hamster.State.DIRECT_PREP, Hamster.State.DIRECT_CARRY, Hamster.State.AUTO_PREP, Hamster.State.AUTO_CARRY]
		if carrying and not seen.has(h):
			errors.append("%s is carrying without a team" % h.uid)
	if auto_team_count() > stage.max_concurrent_teams:
		errors.append("too many auto teams")
	var searching: Array = search.get("members", [])
	for h in squad.hamsters:
		if (h.state == Hamster.State.SEARCHING) != searching.has(h):
			errors.append("%s searching state mismatch" % h.uid)
	return errors


# --- 자동 조종 (테스트·캡처) ------------------------------------------------

## 시연·테스트 경로: 현관 → 복도 → 화장실 → 복도 → 거실
func demo_path() -> Array[Vector2]:
	var stops: Array[Vector2] = [map.spawn_point, Vector2(160, 690), Vector2(680, 690), Vector2(690, 330), Vector2(680, 690), Vector2(540, 1000)]
	return path_through(stops)


func path_through(stops: Array[Vector2], size_key := "S") -> Array[Vector2]:
	var out: Array[Vector2] = []
	for i in range(1, stops.size()):
		for p in map.nav.find_path(size_key, stops[i - 1], stops[i]):
			out.append(p)
	return out


func start_autopilot(path: Array[Vector2]) -> void:
	_autopilot = path.duplicate()
	_autopilot_i = 0
	leader_input.override_active = true


func autopilot_to(target: Vector2, size_key := "S") -> void:
	var from := squad.leader.global_position
	var d := direct_team()
	if d:
		from = d.loot.global_position
	start_autopilot(path_through([from, target], size_key))


func is_autopiloting() -> bool:
	return not _autopilot.is_empty()


## 직접 운반 중이면 물건 위치를, 아니면 대장 위치를 경로에 맞춘다
func _step_autopilot() -> void:
	if _autopilot.is_empty():
		return
	var d := direct_team()
	var pos := d.loot.global_position if d else squad.leader.global_position
	var to := _autopilot[_autopilot_i] - pos
	if to.length() < 4.0:
		_autopilot_i += 1
		if _autopilot_i >= _autopilot.size():
			_autopilot.clear()
			leader_input.override_vector = Vector2.ZERO
			autopilot_finished.emit()
			return
		to = _autopilot[_autopilot_i] - pos
	leader_input.override_vector = to.normalized()
