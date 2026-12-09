class_name SeedRun
extends Node2D
## 오늘의 해씨 줍기 (하루 한 번 보너스 판, D65).
## - 바닥 곳곳에 해바라기씨(1해씨)와 황금 해씨(10해씨, 드묾)를 흩어 놓는다
## - 햄스터(대장 + 동료 최대 3)가 지나가면 자동으로 볼주머니에 담는다 (한 마리 30개까지, 황금도 1칸)
## - 출입구 안전구역에 들어가면 볼주머니를 비워 '모은 해씨'로 쌓는다 (이것만 받는다)
## - 고양이에게 잡히면 그 햄스터 볼주머니 속 해씨는 잃는다
## - 하루 상한 600해씨 (Profile.SEED_RUN_CAP). 오늘 이미 받았으면 연습 판 (받지 않음)
## 그림 하나(Node2D)로 해씨 전부를 그린다. Map 의 마지막 자식으로 넣어 바닥 위·가구(World) 아래에 그린다.

## 해씨 그림: 사용자 그림을 줄인 것 (tools/items/seed_from_art.py). 칸 2개 가로: 0 = 보통, 1 = 황금
const SEED_TEX := preload("res://assets/sprites/items/sunflower_seed.png")
const SEED_SIZE := Vector2(12, 17)
const POUCH_CAP := 30
const SEED_VALUE := 1
const GOLD_VALUE := 10
## 해씨 개수: 걸을 수 있는 바닥 넓이에 맞춘다 (16px 칸 SEED_DENSITY 개마다 하나, 원룸처럼 좁으면 적게)
const SEED_DENSITY := 0.32
const SEED_MIN := 120
const SEED_MAX := 340
const GOLD_PER := 25           # 보통 해씨 이만큼마다 황금 해씨 하나
const PICK_RADIUS := 10.0
const CELL := 32.0             # 줍기 검사용 칸

var banked := 0                # 출입구에 비운 해씨 (받는 값)
var _m: Mission
var _seeds: Array = []         # [pos: Vector2, value: int, flip: bool]
var _grid := {}                # Vector2i → Array[int] (seed index)
var _taken := {}               # index → true
var _pouch := {}               # hamster uid → {"n": 개수, "v": 해씨}
var _full_warned := {}


func setup(m: Mission, rng_seed: int) -> SeedRun:
	_m = m
	name = "SeedRun"
	z_index = 0
	_scatter(rng_seed)
	return self


## 걸을 수 있는 바닥 칸(작은 햄스터 기준)에 고루 흩어 놓는다. 출입구 안전구역은 비워 둔다
func _scatter(rng_seed: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = rng_seed
	var free: Array[Vector2] = _m.map.nav.walkable_points("S", _m.map.spawn_point)
	var exit := _m.map.exit_rect.grow(24.0)
	free = free.filter(func(p: Vector2) -> bool: return not exit.has_point(p) and _m.map.is_open(p))
	if free.is_empty():
		return
	var count := clampi(int(free.size() * SEED_DENSITY), SEED_MIN, SEED_MAX)
	var golds := maxi(4, count / GOLD_PER)
	for i in count + golds:
		var p: Vector2 = free[rng.randi_range(0, free.size() - 1)] + Vector2(rng.randf_range(-6, 6), rng.randf_range(-6, 6))
		var gold := i >= count
		_add(p, GOLD_VALUE if gold else SEED_VALUE, rng.randf() < 0.5)
	queue_redraw()


func _add(p: Vector2, value: int, flip: bool) -> void:
	var idx := _seeds.size()
	_seeds.append([p, value, flip])
	var k := Vector2i(floori(p.x / CELL), floori(p.y / CELL))
	if not _grid.has(k):
		_grid[k] = []
	_grid[k].append(idx)


func pouch_of(h: Hamster) -> int:
	return int(_pouch.get(h.uid, {}).get("n", 0))


func pouch_value(h: Hamster) -> int:
	return int(_pouch.get(h.uid, {}).get("v", 0))


## 무리 전체 볼주머니에 든 해씨 (아직 안 비운 것)
func carried_value() -> int:
	var s := 0
	for h in _m.squad.hamsters:
		if h.is_active():
			s += pouch_value(h)
	return s


func remaining() -> int:
	var n := 0
	for i in _seeds.size():
		if not _taken.has(i):
			n += 1
	return n


## 잡힌 햄스터: 볼주머니 속 해씨를 잃는다
func lose_pouch(h: Hamster) -> int:
	var lost := pouch_value(h)
	_pouch.erase(h.uid)
	return lost


func _physics_process(_delta: float) -> void:
	if _m == null or not _m.running:
		return
	var changed := false
	for h in _m.squad.hamsters:
		if not h.is_active():
			continue
		changed = _pick_near(h) or changed
		if _m.map.exit_rect.has_point(h.global_position) and pouch_of(h) > 0:
			_bank(h)
	if changed:
		queue_redraw()


func _pick_near(h: Hamster) -> bool:
	var p := h.global_position
	var bag: Dictionary = _pouch.get(h.uid, {"n": 0, "v": 0})
	if int(bag["n"]) >= POUCH_CAP:
		if h.is_leader() and not _full_warned.get(h.uid, false):
			_full_warned[h.uid] = true
			_m.toast(I18n.t("seedrun.pouch_full", [POUCH_CAP]))
		return false
	var got := false
	var c := Vector2i(floori(p.x / CELL), floori(p.y / CELL))
	for dx in range(-1, 2):
		for dy in range(-1, 2):
			for idx: int in _grid.get(c + Vector2i(dx, dy), []):
				if _taken.has(idx) or int(bag["n"]) >= POUCH_CAP:
					continue
				var s: Array = _seeds[idx]
				if p.distance_to(s[0]) <= PICK_RADIUS:
					_taken[idx] = true
					bag["n"] = int(bag["n"]) + 1
					bag["v"] = int(bag["v"]) + int(s[1])
					got = true
	if got:
		_pouch[h.uid] = bag
	return got


func _bank(h: Hamster) -> void:
	var v := pouch_value(h)
	banked += v
	_pouch.erase(h.uid)
	_full_warned.erase(h.uid)
	if h.is_leader() or v >= 10:
		_m.toast(I18n.t("seedrun.banked", [v, banked]))


func _draw() -> void:
	var size := SEED_SIZE
	for i in _seeds.size():
		if _taken.has(i):
			continue
		var s: Array = _seeds[i]
		var gold := int(s[1]) > SEED_VALUE
		var src := Rect2(Vector2(size.x if gold else 0.0, 0), size)
		var at: Vector2 = s[0] - size * 0.5
		var dst := Rect2(at, size)
		if s[2]:
			dst = Rect2(at + Vector2(size.x, 0), Vector2(-size.x, size.y))
		draw_texture_rect_region(SEED_TEX, dst, src)
