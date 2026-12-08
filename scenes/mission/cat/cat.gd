class_name HouseCat
extends CharacterBody2D
## 집 고양이 (Phase 4). 순찰 → 의심 → 추격 → 1마리 포획 → 2초 휴식.
## 소음 감지는 이후. 출입구 안전구역 안은 감지·공격하지 않는다.

signal alert(level: String)

enum Mode { PATROL, SUSPECT, CHASE, RECOVER, DISTRACTED }

const PROXIMITY := 42.0
const VISION := 110.0
const VISION_DOT := 0.45
const POUNCE := 16.0
const PATROL_SPEED := 36.0
const CHASE_SPEED := 118.0
const DANGER_RANGE := 48.0

var mode: Mode = Mode.PATROL
var facing := Vector2.RIGHT
var waypoints: Array[Vector2] = []
var exit_rect := Rect2()
var _wp := 0
var _suspect_t := 0.0
var _lost_t := 0.0
var _recover_t := 0.0
var _last_alert := ""
## 스테이지마다 다른 고양이 빠르기
var speed_mult := 1.0
## 고양이 간식: 간식 자리로 가서 먹는 동안 햄스터를 신경 쓰지 않는다
var _treat_pos := Vector2.ZERO
var _treat_path: Array[Vector2] = []
var _eat_t := 0.0
var _treat_walk_t := 0.0   # 간식까지 가는 데 너무 오래 걸리면 포기


## 그림: 사용자가 준 고양이 그림으로 만든 4방향 시트 (tools/cat_sheet.py)
## 행 down/up/left/right, 열 walk0..3 idle0..3. 칸(88×72) 안의 (44, 71) 이 발밑
const SHEET := preload("res://assets/sprites/cat/cat_4dir.png")
const DIR_ROW := {"down": 0, "up": 1, "left": 2, "right": 3}
const IDLE_SEQ := [[0, 1.6], [3, 0.14], [0, 1.2], [2, 0.18], [0, 0.1], [2, 0.18], [0, 1.0], [1, 0.4]]

## 잡은 햄스터를 담는 등 바구니 + 멜빵 (tools/cat_basket.py). 처음 잡으면 나타난다.
const HARNESS := preload("res://assets/sprites/cat/cat_harness_4dir.png")
const BASKET_BACK := preload("res://assets/sprites/cat/cat_basket_back.png")
const BASKET_FRONT := preload("res://assets/sprites/cat/cat_basket_front.png")
const BASKET_META := "res://assets/sprites/cat/cat_basket.json"
const FOOT := Vector2(44, 69)         # 칸 안 좌표 → 고양이 노드 좌표 (= -_sprite.offset)
const HEAD_ROWS := 21                 # 바구니 안 햄스터 그림에서 보여 줄 윗부분 기본값 (cat_basket.json head_rows)
const MAX_HEADS := 3

## 바구니에 담긴 햄스터 외형 ID (잡힌 순서)
var carried: Array[String] = []

var _sprite: Sprite2D
var _harness: Sprite2D
var _basket: Node2D
var _heads: Node2D
var _basket_anchors: Array = []
var _basket_behind: Array = []
var _ham_y := 8
var _head_rows := HEAD_ROWS
var _head_scale := 1.0
var _last_pos := Vector2.ZERO
var _walk_t := 0.0
var _idle_t := 0.0
var _dir := "down"


func _ready() -> void:
	motion_mode = MOTION_MODE_FLOATING
	collision_layer = 0
	collision_mask = 1
	_sprite = Sprite2D.new()
	_sprite.texture = SHEET
	_sprite.hframes = 8
	_sprite.vframes = 4
	_sprite.centered = false
	_sprite.offset = -FOOT
	add_child(_sprite)
	_build_basket()
	_last_pos = global_position


func _build_basket() -> void:
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(BASKET_META))
	_basket_anchors = meta["anchors"]
	_basket_behind = meta["behind"]
	_ham_y = int(meta["ham_y"])
	_head_rows = int(meta.get("head_rows", HEAD_ROWS))
	_head_scale = float(meta.get("head_scale", 1.0))
	_harness = Sprite2D.new()
	_harness.texture = HARNESS
	_harness.hframes = 8
	_harness.vframes = 4
	_harness.centered = false
	_harness.offset = -FOOT
	_harness.visible = false
	add_child(_harness)
	_basket = Node2D.new()
	_basket.visible = false
	add_child(_basket)
	var back := Sprite2D.new()
	back.texture = BASKET_BACK
	back.centered = false
	back.offset = -Vector2(BASKET_BACK.get_size().x * 0.5, BASKET_BACK.get_size().y)
	_basket.add_child(back)
	_heads = Node2D.new()
	_basket.add_child(_heads)
	var front := Sprite2D.new()
	front.texture = BASKET_FRONT
	front.centered = false
	front.offset = back.offset
	_basket.add_child(front)


## 붙잡은 햄스터를 등 바구니에 담는다 (look_id: 잡힐 때의 외형, 대장은 "leader")
func carry(look_id: String) -> void:
	carried.append(look_id)
	_harness.visible = true
	_basket.visible = true
	for c in _heads.get_children():
		c.queue_free()
	var shown := carried.slice(maxi(0, carried.size() - MAX_HEADS))
	var sp := 5.0 * _head_scale * 2.0 if _head_scale < 1.0 else 5.0
	var xs: Array = [[0.0], [-sp * 0.7, sp * 0.7], [-sp, sp, 0.0]][shown.size() - 1]
	for i in shown.size():
		var head := Sprite2D.new()
		head.texture = HamsterLook.sheet_for(shown[i])
		head.centered = false
		head.region_enabled = true
		head.region_rect = Rect2(4 * 32, 0, 32, _head_rows)   # 정면 대기 프레임 윗부분
		# 햄스터 그림은 16px 도트를 2배로 키운 것이라 0.5배로 줄여도 깨지지 않는다
		head.scale = Vector2(_head_scale, _head_scale)
		head.position = Vector2(roundf(-16.0 * _head_scale + float(xs[i])), _ham_y - BASKET_BACK.get_size().y)
		_heads.add_child(head)
	_place_basket()


## 지금 프레임에 맞춰 멜빵·바구니 위치와 앞뒤 순서를 맞춘다
func _place_basket() -> void:
	if not _basket.visible:
		return
	var f := _sprite.frame
	_harness.frame = f
	var a: Array = _basket_anchors[f]
	_basket.position = Vector2(float(a[0]), float(a[1])) - FOOT
	# 정면을 볼 땐 바구니가 머리 뒤에 있다
	move_child(_basket, 0 if _basket_behind[f / 8] else get_child_count() - 1)


## 실제로 움직인 방향으로 그림 방향을 고르고, 걷기/대기 프레임을 돌린다
func _physics_process(delta: float) -> void:
	if delta <= 0.0 or _sprite == null:
		return
	var v := (global_position - _last_pos) / delta
	_last_pos = global_position
	var moving := v.length() > 6.0
	if moving:
		if absf(v.x) > absf(v.y) * 1.15:
			_dir = "right" if v.x > 0.0 else "left"
		elif absf(v.y) > absf(v.x) * 1.15:
			_dir = "down" if v.y > 0.0 else "up"
		var fps := 12.0 if mode == Mode.CHASE else 7.0
		_walk_t += delta * fps
		_idle_t = 0.0
		_sprite.frame = DIR_ROW[_dir] * 8 + int(_walk_t) % 4
	else:
		_idle_t += delta
		_sprite.frame = DIR_ROW[_dir] * 8 + 4 + _idle_frame()
	_place_basket()


func _idle_frame() -> int:
	var total := 0.0
	for s: Array in IDLE_SEQ:
		total += s[1]
	var t := fmod(_idle_t, total)
	for s: Array in IDLE_SEQ:
		if t < s[1]:
			return s[0]
		t -= s[1]
	return 0


func setup(points: Array[Vector2], safe: Rect2) -> void:
	waypoints = points
	exit_rect = safe
	if not waypoints.is_empty():
		global_position = waypoints[0]


## 고양이 간식을 떨어뜨렸을 때: 그쪽으로 가서 secs 초 동안 먹는다 (추격 중이어도 멈춤)
func distract(pos: Vector2, secs: float, path: Array[Vector2] = []) -> void:
	mode = Mode.DISTRACTED
	_treat_pos = pos
	_treat_path = path.duplicate()
	_treat_walk_t = 12.0
	_eat_t = secs
	_set_alert("treat")


func is_distracted() -> bool:
	return mode == Mode.DISTRACTED


func is_threatening() -> bool:
	return mode == Mode.SUSPECT or mode == Mode.CHASE


func threatens(pos: Vector2) -> bool:
	return is_threatening() and global_position.distance_to(pos) <= DANGER_RANGE


func tick(delta: float, hamsters: Array) -> Hamster:
	"""한 프레임. 포획할 햄스터가 있으면 그 햄스터를 돌려준다."""
	queue_redraw()
	if mode == Mode.DISTRACTED:
		if global_position.distance_to(_treat_pos) > 6.0:
			# 길찾기 경로를 따라 간식으로 (벽을 뚫지 않게)
			while not _treat_path.is_empty() and global_position.distance_to(_treat_path[0]) < 6.0:
				_treat_path.remove_at(0)
			var goal := _treat_path[0] if not _treat_path.is_empty() else _treat_pos
			_step_toward(goal, PATROL_SPEED * 1.6, delta)
			_treat_walk_t -= delta
			if _treat_walk_t <= 0.0:
				_treat_pos = global_position   # 너무 멀면 그 자리에서 냄새만 맡고 쉰다
		else:
			_eat_t -= delta
			if _eat_t <= 0.0:
				mode = Mode.PATROL
				_set_alert("patrol")
		return null
	if mode == Mode.RECOVER:
		_recover_t -= delta
		if _recover_t <= 0.0:
			mode = Mode.PATROL
			_set_alert("patrol")
		return null
	var seen := _nearest_seen(hamsters)
	if seen:
		_lost_t = 0.0
		if mode == Mode.PATROL:
			mode = Mode.SUSPECT
			_suspect_t = 0.7
			_set_alert("suspect")
		elif mode == Mode.SUSPECT:
			_suspect_t -= delta
			_step_toward(seen.global_position, PATROL_SPEED * speed_mult, delta)
			if _suspect_t <= 0.0 or global_position.distance_to(seen.global_position) < PROXIMITY:
				mode = Mode.CHASE
				_set_alert("chase")
		elif mode == Mode.CHASE:
			_step_toward(seen.global_position, CHASE_SPEED * speed_mult, delta)
			if global_position.distance_to(seen.global_position) <= POUNCE:
				mode = Mode.RECOVER
				_recover_t = 2.0
				_set_alert("capture")
				return seen
	else:
		if mode == Mode.CHASE:
			_lost_t += delta
			if _lost_t > 1.4:
				mode = Mode.PATROL
				_set_alert("patrol")
		elif mode == Mode.SUSPECT:
			_suspect_t -= delta
			if _suspect_t <= 0.0:
				mode = Mode.PATROL
				_set_alert("patrol")
		else:
			_patrol(delta)
	return null


func _nearest_seen(hamsters: Array) -> Hamster:
	var best: Hamster = null
	var best_d := INF
	for h in hamsters:
		if h == null or not (h is Hamster):
			continue
		var ham: Hamster = h
		if not ham.is_active():
			continue
		if exit_rect.has_point(ham.global_position):
			continue
		if not _can_see(ham.global_position):
			continue
		var d := global_position.distance_to(ham.global_position)
		if d < best_d:
			best_d = d
			best = ham
	return best


func _can_see(pos: Vector2) -> bool:
	var to := pos - global_position
	var dist := to.length()
	if dist < PROXIMITY:
		return true
	if dist > VISION or dist < 0.01:
		return false
	return facing.dot(to / dist) >= VISION_DOT


func _patrol(delta: float) -> void:
	if waypoints.is_empty():
		return
	var goal := waypoints[_wp % waypoints.size()]
	if global_position.distance_to(goal) < 12.0:
		_wp += 1
		goal = waypoints[_wp % waypoints.size()]
	_step_toward(goal, PATROL_SPEED * speed_mult, delta)


func _step_toward(goal: Vector2, spd: float, delta: float) -> void:
	var to := goal - global_position
	if to.length() < 1.0:
		return
	facing = to.normalized()
	velocity = facing * spd
	move_and_slide()
	if velocity.length() < 1.0 and delta > 0.0:
		global_position = global_position.move_toward(goal, spd * delta)


func _set_alert(level: String) -> void:
	if level == _last_alert:
		return
	_last_alert = level
	alert.emit(level)


func _draw() -> void:
	# 바닥 그림자 + 경계 상태 고리 (그림 아래, 발밑)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.4))
	draw_circle(Vector2(0, 2), 16.0, Color(0.2, 0.12, 0.1, 0.3))
	if mode == Mode.CHASE:
		draw_arc(Vector2(0, 2), 24.0, 0.0, TAU, 28, Color(1, 0.35, 0.3, 0.9), 2.0)
	elif mode == Mode.SUSPECT:
		draw_arc(Vector2(0, 2), 22.0, 0.0, TAU, 24, Color(1, 0.85, 0.3, 0.8), 1.5)
	draw_set_transform(Vector2.ZERO)
	# 머리 위 표시: 의심 "?" / 추격 "!"
	var font := ThemeDB.fallback_font
	if mode == Mode.SUSPECT:
		draw_string(font, Vector2(-4, -74), "?", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("f2c14e"))
	elif mode == Mode.CHASE:
		draw_string(font, Vector2(-3, -74), "!", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("ff6a5a"))
	if mode == Mode.DISTRACTED:
		# 간식 + 먹는 중 하트
		var tp := _treat_pos - global_position
		draw_circle(tp, 3.0, Color("cc7a58"))
		draw_circle(tp + Vector2(-1, -1), 1.0, Color("f7e2a6"))
		if global_position.distance_to(_treat_pos) <= 6.0:
			var bob := sin(Time.get_ticks_msec() / 150.0) * 1.5
			draw_circle(Vector2(-2, -76 + bob), 2.0, Color("f08591"))
			draw_circle(Vector2(2, -76 + bob), 2.0, Color("f08591"))
			draw_colored_polygon(PackedVector2Array([Vector2(-4, -75 + bob), Vector2(4, -75 + bob), Vector2(0, -71 + bob)]), Color("f08591"))
