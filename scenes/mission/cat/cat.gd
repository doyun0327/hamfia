class_name HouseCat
extends CharacterBody2D
## 집 고양이 (Phase 4). 순찰 → 의심 → 추격 → 1마리 포획 → 잠깐 멈춤 → 물고 가기(햄스터 무시) → 순찰.
## 포획 뒤 곧바로 다시 덮치면 모여 있던 무리가 줄줄이 잡히므로, 남은 햄스터가 흩어질 시간을 준다.
## 소음 감지는 이후. 출입구 안전구역 안은 감지·공격하지 않는다.

signal alert(level: String)

enum Mode { PATROL, SUSPECT, CHASE, RECOVER, CARRYING, DISTRACTED, STARTLED }

const PROXIMITY := 42.0
const VISION := 110.0
const VISION_DOT := 0.45
const POUNCE := 16.0
const PATROL_SPEED := 36.0
const CHASE_SPEED := 118.0
const DANGER_RANGE := 48.0
## 포획 뒤: 제자리에서 물고 있는 시간 → 순찰 길을 따라 물고 가는 시간 (이 동안 햄스터를 보지 않는다)
const CAPTURE_PAUSE := 1.2
const CARRY_AWAY_TIME := 2.0
const CARRY_AWAY_SPEED := 1.4     # 순찰 속도의 배수
## 물고 간 뒤 한동안은 눈치채는 데 더 오래 걸린다
const CALM_TIME := 4.0
const SUSPECT_TIME := 0.7
const SUSPECT_TIME_CALM := 1.0

var mode: Mode = Mode.PATROL
var facing := Vector2.RIGHT
var waypoints: Array[Vector2] = []
var exit_rect := Rect2()
var _wp := 0
var _suspect_t := 0.0
var _lost_t := 0.0
var _recover_t := 0.0
var _carry_t := 0.0
var _calm_t := 0.0
var _last_alert := ""
## 스테이지마다 다른 고양이 빠르기
var speed_mult := 1.0
## 추격 속도만 따로 줄이는 배율 (판마다, StageData.cat_chase_scale)
var chase_scale := 1.0
## 눈치채고 쫓기 시작하기까지 (StageData.cat_suspect_time)
var suspect_time := SUSPECT_TIME
## false 면 쫓아오지 않는다 (챕터 1 앞 작전): 햄스터를 봐도 멈추지 않고 순찰을 계속하며,
## 햄스터가 바로 앞(POUNCE)까지 와야 잡는다
var can_chase := true
## 시야 거리 배율 (정전된 밤 < 1)
var vision_mult := 1.0
## 무엇에 정신이 팔렸는지: "treat" 간식(먹는다) / "sound" 소리(괘종시계를 쳐다본다)
var distract_kind := "treat"
## 고양이 간식: 간식 자리로 가서 먹는 동안 햄스터를 신경 쓰지 않는다
var _treat_pos := Vector2.ZERO
var _treat_path: Array[Vector2] = []
var _eat_t := 0.0
var _treat_walk_t := 0.0   # 간식까지 가는 데 너무 오래 걸리면 포기


## 그림: 사용자가 준 걷기 그림 한 장(정면·앞 비스듬히·옆·뒤 비스듬히·뒷모습 × 5칸)으로 만든 8방향 시트 (tools/cat_walk8.py)
## 행 down/up/left/right/down_left/down_right/up_left/up_right, 열 walk0..9 idle0..3. 칸(128×72) 안의 (64, 71) 이 발밑
const SHEET := preload("res://assets/common/cat/cat_8dir.png")
## 열: 걷기 0~9 (원본 25칸 모두: 정면·뒤는 왼발 5칸 + 반전 오른발 5칸, 옆·비스듬히는 1→5→1 왕복, tools/cat_walk8.py walk_cycle) + 대기 10~13
const WALK_N := 10
const COLS := WALK_N + 4
const DIR_ROW := {"down": 0, "up": 1, "left": 2, "right": 3, "down_left": 4, "down_right": 5, "up_left": 6, "up_right": 7}
## 각도(오른쪽 0°, 아래 90°) 45°마다 방향. 경계에서 떨지 않게 지금 방향은 이만큼 더 넓게 본다
const DIR_BY_SECTOR := ["right", "down_right", "down", "down_left", "left", "up_left", "up", "up_right"]
const DIR_STICKY_DEG := 12.0
const IDLE_SEQ := [[0, 1.6], [3, 0.14], [0, 1.2], [2, 0.18], [0, 0.1], [2, 0.18], [0, 1.0], [1, 0.4]]

## 햄스터를 잡으면 「바구니 멘 고양이」 8방향 시트로 바뀐다 (사용자 바구니 걷기 그림 한 장 → tools/cat_carry8.py).
## 그림 속 바구니는 비어 있고, 실제 잡힌 햄스터 머리(반 크기)를 고양이 그림과 앞 가림 그림 사이에 그린다
## (옆·뒤: 바구니 테두리 위로 얼굴, 정면: 바구니가 머리 뒤라 고양이 머리 위로 빼꼼). 칸 128×96, 발밑 (64, 93).
## 행·열 구성은 보통 시트와 같다 (걷기 0~7, 대기 8~11). 머리 자리는 칸마다 json "heads"[행][열]
const CARRY_SHEET := preload("res://assets/common/cat/cat_carry_8dir.png")
const CARRY_FRONT := preload("res://assets/common/cat/cat_carry_front_8dir.png")
const CARRY_META := "res://assets/common/cat/cat_carry.json"
const FOOT := Vector2(64, 69)         # 보통 시트: 칸 안 좌표 → 고양이 노드 좌표 (= -_sprite.offset)
const MAX_HEADS := 3

## 바구니에 담긴 햄스터 외형 ID (잡힌 순서)
var carried: Array[String] = []

var _sprite: Sprite2D
var _front: Sprite2D
var _heads: Node2D
var _carry := {}
var _last_pos := Vector2.ZERO
var _walk_t := 0.0
var _idle_t := 0.0
var _dir := "down"
## 지금 시트의 걷기 칸 수·열 수 (바구니 시트로 바뀌면 json 값으로)
var _walk_n := WALK_N
var _cols := COLS


func _ready() -> void:
	motion_mode = MOTION_MODE_FLOATING
	collision_layer = 0
	collision_mask = 1
	_sprite = Sprite2D.new()
	_sprite.texture = SHEET
	_sprite.hframes = _cols
	_sprite.vframes = DIR_ROW.size()
	_sprite.centered = false
	_sprite.offset = -FOOT
	add_child(_sprite)
	_build_basket()
	_last_pos = global_position


func _build_basket() -> void:
	_carry = JSON.parse_string(FileAccess.get_file_as_string(CARRY_META))
	_heads = Node2D.new()
	_heads.visible = false
	add_child(_heads)
	_front = Sprite2D.new()
	_front.texture = CARRY_FRONT
	_front.hframes = int(_carry["cols"])
	_front.vframes = DIR_ROW.size()
	_front.centered = false
	_front.offset = -Vector2(float(_carry["foot"][0]), float(_carry["foot"][1]))
	_front.visible = false
	add_child(_front)


## 붙잡은 햄스터를 등 바구니에 담는다 (look_id: 잡힐 때의 외형, 대장은 "leader")
func carry(look_id: String) -> void:
	carried.append(look_id)
	if not _front.visible:
		_sprite.texture = CARRY_SHEET
		# 바구니 시트는 걷기 칸 수가 다르다 (json "walk_n", "cols")
		_walk_n = int(_carry["walk_n"])
		_cols = int(_carry["cols"])
		_sprite.frame = 0   # 열 수를 바꾸기 전에 (옛 칸 번호가 새 시트 범위를 넘지 않게)
		_sprite.hframes = _cols
		_sprite.offset = _front.offset
		_front.visible = true
		_heads.visible = true
	_rebuild_heads()


## 구출 밧줄: 바구니에서 그 햄스터(외형)를 하나 꺼낸다. 바구니가 비면 보통 그림으로 돌아간다
func release(look_id: String) -> void:
	var i := carried.rfind(look_id)
	if i < 0:
		return
	carried.remove_at(i)
	if carried.is_empty():
		_sprite.texture = SHEET
		_walk_n = WALK_N
		_cols = COLS
		_sprite.frame = 0
		_sprite.hframes = _cols
		_sprite.offset = -FOOT
		_front.visible = false
		_heads.visible = false
	_rebuild_heads()


func _rebuild_heads() -> void:
	for c in _heads.get_children():
		_heads.remove_child(c)   # queue_free 만 하면 이번 프레임엔 아직 남아 개수가 틀린다
		c.queue_free()
	var scale_k := float(_carry["head_scale"])
	for look in carried.slice(maxi(0, carried.size() - MAX_HEADS)):
		var head := Sprite2D.new()
		head.texture = HamsterLook.sheet_for(look)
		head.centered = false
		head.region_enabled = true
		# 햄스터 그림은 16px 도트를 2배로 키운 것이라 0.5배로 줄여도 깨지지 않는다
		head.scale = Vector2(scale_k, scale_k)
		_heads.add_child(head)
	_place_basket()


## 지금 프레임에 맞춰 바구니 안 머리의 방향·위치를 맞춘다 (몸이 통통 튀면 같이)
func _place_basket() -> void:
	if not _front.visible:
		return
	var f := _sprite.frame
	_front.frame = f
	var row := f / _cols
	var col := f % _cols
	var base: Array = _carry["heads"][row][col]
	var heads := _heads.get_children()
	var xs: Array = [[0.0], [-3.0, 3.0], [-5.0, 5.0, 0.0]][heads.size() - 1] if not heads.is_empty() else []
	for i in heads.size():
		var h: Sprite2D = heads[i]
		h.region_rect = Rect2(4 * 32, int(_carry["head_dir_row"][row]) * 32, 32, int(_carry["head_rows"]))
		h.position = Vector2(float(base[0]) + float(xs[i]), float(base[1]))


## 실제로 움직인 방향으로 그림 방향을 고르고, 걷기/대기 프레임을 돌린다
func _physics_process(delta: float) -> void:
	if delta <= 0.0 or _sprite == null:
		return
	var v := (global_position - _last_pos) / delta
	_last_pos = global_position
	var moving := v.length() > 6.0
	if moving:
		_dir = _pick_dir(v)
		# 한 걸음 주기(왼발+오른발) 시간은 시트가 달라도 같게: 8칸 기준 초당 11칸 (쫓을 때 20칸)
		var fps := (20.0 if mode == Mode.CHASE else 11.0) * _walk_n / 8.0
		_walk_t += delta * fps
		_idle_t = 0.0
		_sprite.frame = _row() * _cols + int(_walk_t) % _walk_n
	else:
		_idle_t += delta
		_sprite.frame = _row() * _cols + _walk_n + _idle_frame()
	_place_basket()


## 움직인 방향 → 8방향 이름. 지금 방향에서 조금 벗어난 정도면 그대로 둔다
func _pick_dir(v: Vector2) -> String:
	var deg := fposmod(rad_to_deg(v.angle()), 360.0)
	var cur := DIR_BY_SECTOR.find(_dir) * 45.0
	var off := absf(fposmod(deg - cur + 180.0, 360.0) - 180.0)
	if off <= 22.5 + DIR_STICKY_DEG:
		return _dir
	return DIR_BY_SECTOR[int(roundf(deg / 45.0)) % 8]


func _row() -> int:
	return DIR_ROW[_dir]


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


func setup(points: Array[Vector2], safe: Rect2, start := 0) -> void:
	waypoints = points
	exit_rect = safe
	if not waypoints.is_empty():
		_wp = clampi(start, 0, waypoints.size() - 1)
		global_position = waypoints[_wp]


## 고양이 간식을 떨어뜨렸을 때: 그쪽으로 가서 secs 초 동안 먹는다 (추격 중이어도 멈춤)
func distract(pos: Vector2, secs: float, path: Array[Vector2] = [], kind := "treat") -> void:
	mode = Mode.DISTRACTED
	distract_kind = kind
	_treat_pos = pos
	_treat_path = path.duplicate()
	_treat_walk_t = 12.0
	_eat_t = secs
	_set_alert(kind)


## 뽁뽁이 갑옷에 막혔다: 덮친 자리에서 뒤로 튕겨 나고 secs 초 동안 멈춘다
func startle(from: Vector2, secs: float) -> void:
	mode = Mode.STARTLED
	_recover_t = secs
	var away := global_position - from
	if away.length() < 0.01:
		away = -facing
	move_and_collide(away.normalized() * 14.0)   # 벽은 뚫지 않게
	_set_alert("startle")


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
	if mode == Mode.STARTLED:
		# 뽁뽁이에 놀라 멈춤 → 끝나면 순찰 (잠시 눈치가 둔하다)
		_recover_t -= delta
		if _recover_t <= 0.0:
			mode = Mode.PATROL
			_calm_t = CALM_TIME
			_set_alert("patrol")
		return null
	if mode == Mode.RECOVER:
		_recover_t -= delta
		if _recover_t <= 0.0:
			mode = Mode.CARRYING
			_carry_t = CARRY_AWAY_TIME
			_set_alert("carry")
		return null
	if mode == Mode.CARRYING:
		_carry_t -= delta
		_patrol(delta, CARRY_AWAY_SPEED)
		if _carry_t <= 0.0:
			mode = Mode.PATROL
			_calm_t = CALM_TIME
			_set_alert("patrol")
		return null
	_calm_t = maxf(0.0, _calm_t - delta)
	var seen := _nearest_seen(hamsters)
	if seen:
		_lost_t = 0.0
		if mode == Mode.PATROL:
			mode = Mode.SUSPECT
			_suspect_t = maxf(SUSPECT_TIME_CALM, suspect_time) if _calm_t > 0.0 else suspect_time
			_set_alert("suspect")
		elif mode == Mode.SUSPECT and not can_chase:
			# 쫓지 않는 판: 눈치는 채지만("?") 멈추지 않고 순찰을 계속한다 (고양이는 아이템 없이는 서지 않는다).
			# 순찰 길에서 부딪칠 만큼 가까워지면 잡는다
			var to := seen.global_position - global_position
			_suspect_t = 0.7
			_patrol(delta)
			if to.length() <= POUNCE:
				mode = Mode.RECOVER
				_recover_t = CAPTURE_PAUSE
				_set_alert("capture")
				return seen
		elif mode == Mode.SUSPECT:
			_suspect_t -= delta
			_step_toward(seen.global_position, PATROL_SPEED * speed_mult, delta)
			if _suspect_t <= 0.0 or global_position.distance_to(seen.global_position) < PROXIMITY:
				mode = Mode.CHASE
				_set_alert("chase")
		elif mode == Mode.CHASE:
			_step_toward(seen.global_position, CHASE_SPEED * speed_mult * chase_scale, delta)
			if global_position.distance_to(seen.global_position) <= POUNCE:
				mode = Mode.RECOVER
				_recover_t = CAPTURE_PAUSE
				_set_alert("capture")
				return seen
	else:
		# 놓쳤을 때도 그 자리에 서 있지 않고 순찰 길로 걸어간다 (멈추는 건 간식·뽁뽁이 같은 아이템 때문일 때만)
		if mode == Mode.CHASE:
			_lost_t += delta
			if _lost_t > 1.4:
				mode = Mode.PATROL
				_rejoin_patrol()
				_set_alert("patrol")
		elif mode == Mode.SUSPECT:
			_suspect_t -= delta
			if _suspect_t <= 0.0:
				mode = Mode.PATROL
				_rejoin_patrol()
				_set_alert("patrol")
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
	if dist > VISION * vision_mult or dist < 0.01:
		return false
	return facing.dot(to / dist) >= VISION_DOT


## 쫓다가 놓치면 가장 가까운 순찰 길 지점부터 다시 돈다 (멀리 있는 다음 지점으로 벽을 향해 곧장 가지 않게)
func _rejoin_patrol() -> void:
	if waypoints.is_empty():
		return
	var best := 0
	for i in waypoints.size():
		if global_position.distance_squared_to(waypoints[i]) < global_position.distance_squared_to(waypoints[best]):
			best = i
	_wp = best


func _patrol(delta: float, mult := 1.0) -> void:
	if waypoints.is_empty():
		return
	var goal := waypoints[_wp % waypoints.size()]
	if global_position.distance_to(goal) < 12.0:
		_wp += 1
		goal = waypoints[_wp % waypoints.size()]
	_step_toward(goal, PATROL_SPEED * speed_mult * mult, delta)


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
	if mode == Mode.DISTRACTED and distract_kind == "treat":
		# 간식 + 먹는 중 하트
		var tp := _treat_pos - global_position
		draw_circle(tp, 3.0, Color("cc7a58"))
		draw_circle(tp + Vector2(-1, -1), 1.0, Color("f7e2a6"))
		if global_position.distance_to(_treat_pos) <= 6.0:
			var bob := sin(Time.get_ticks_msec() / 150.0) * 1.5
			draw_circle(Vector2(-2, -76 + bob), 2.0, Color("f08591"))
			draw_circle(Vector2(2, -76 + bob), 2.0, Color("f08591"))
			draw_colored_polygon(PackedVector2Array([Vector2(-4, -75 + bob), Vector2(4, -75 + bob), Vector2(0, -71 + bob)]), Color("f08591"))
