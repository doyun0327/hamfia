class_name Hamster
extends CharacterBody2D
## 작전 중 햄스터 한 마리. 이동 계산은 Squad/CarryTeam 이 하고, 여기서는 외형·역할·상태·애니메이션만 맡는다.
## 역할(대장/동료)과 상태를 분리한다 (계획서 §3.3). 상태는 Squad.set_state() 로만 바꾼다.
## 그림: 4방향 시트 (행 down/up/left/right, 열 walk0..3 idle0..3). 실제로 움직인 방향을 보고 고른다.

enum Role { LEADER, MEMBER }
enum State {
	FREE,          # 대장 조작 / 대장 추종
	DIRECT_PREP,   # 직접 운반 준비
	DIRECT_CARRY,  # 직접 운반
	AUTO_PREP,     # 자동 운반 준비
	AUTO_CARRY,    # 자동 운반
	WAITING_EXIT,  # 출입구 대기
	RETURNING,     # 위험 없는 취소 후 대장에게 복귀 중
	FLEEING,       # 도주
	HIDING,        # 안전 위치 대기
	SEARCHING,     # 가구를 여는 중 (서랍·문·방석)
	CAPTURED,      # 포획
}

const CELL := 32
const ANCHOR := Vector2(16, 31)   # 시트 칸 안의 발밑
const DIR_ROW := {"down": 0, "up": 1, "left": 2, "right": 3}
const WALK_FPS := 10.0
const MOVE_EPS := 6.0             # 이보다 느리면 멈춘 것으로 본다 (px/s)
## 정지 애니메이션: [idle 프레임(0 기본, 1 숨, 2 귀, 3 깜빡), 초]
const IDLE_SEQ := [[0, 1.4], [1, 0.35], [0, 1.1], [2, 0.15], [0, 0.1], [2, 0.15], [0, 1.2], [3, 0.12], [0, 0.9], [1, 0.35]]
const LEADER_RING_COLOR := Color(1.0, 0.85, 0.2, 0.85)
const SHADOW_COLOR := Color(0.23, 0.17, 0.18, 0.28)

var uid := ""
var role: Role = Role.MEMBER
var state: State = State.FREE
var look_id := "golden"
var sprite_size := 32
var tuning: TuningData
var facing := "down"

var _last_pos := Vector2.ZERO
var _walk_t := 0.0
var _idle_t := 0.0
var _moving := false
## 가구를 뒤지는 중: 바라보는 방향은 그대로 두고 제자리에서 발을 움직인다
var busy := false

@onready var _sprite: Sprite2D = $Sprite
@onready var _shape: CollisionShape2D = $Shape


func _ready() -> void:
	motion_mode = MOTION_MODE_FLOATING
	collision_layer = 2   # hamsters
	collision_mask = 1    # walls only: 햄스터끼리는 물리 충돌 없이 분리 조향만 쓴다
	add_to_group("hamsters")
	_idle_t = randf() * 3.0   # 여러 마리가 똑같이 깜빡이지 않게
	_last_pos = global_position
	apply_look()


func is_leader() -> bool:
	return role == Role.LEADER


func is_active() -> bool:
	return state != State.CAPTURED


func body_radius(t: TuningData) -> float:
	return sprite_size * t.body_radius_ratio


## 캐릭터 크기는 32px 로 확정 (계획서 §1). 예전 API 호환용으로 남겨 둔다.
func set_sprite_size(size: int) -> void:
	sprite_size = size
	if is_inside_tree():
		apply_look()


func apply_look() -> void:
	_sprite.texture = HamsterLook.sheet_for("leader" if is_leader() else look_id)
	_sprite.hframes = 8
	_sprite.vframes = 4
	_sprite.centered = false
	_sprite.offset = -ANCHOR
	var circle := CircleShape2D.new()
	circle.radius = body_radius(tuning) if tuning else sprite_size * 0.2
	_shape.shape = circle
	_update_frame()
	queue_redraw()


## 예전 API 호환 (4방향 시트는 움직임으로 방향을 정한다)
func face(_dir_x: float) -> void:
	pass


func face_toward(dir: Vector2) -> void:
	if dir.length() < 0.01:
		return
	if absf(dir.x) > absf(dir.y):
		facing = "right" if dir.x > 0.0 else "left"
	else:
		facing = "down" if dir.y > 0.0 else "up"
	_update_frame()


func _physics_process(delta: float) -> void:
	if delta <= 0.0:
		return
	var v := (global_position - _last_pos) / delta
	_last_pos = global_position
	_moving = v.length() > MOVE_EPS or busy
	if busy:
		_walk_t += delta * 1.4
		_idle_t = 0.0
	elif _moving:
		# 대각선 근처에서 방향이 떨리지 않도록 한쪽이 확실히 클 때만 바꾼다
		if absf(v.x) > absf(v.y) * 1.15:
			facing = "right" if v.x > 0.0 else "left"
		elif absf(v.y) > absf(v.x) * 1.15:
			facing = "down" if v.y > 0.0 else "up"
		_walk_t += delta
		_idle_t = 0.0
	else:
		_walk_t = 0.0
		_idle_t += delta
	_update_frame()


func _update_frame() -> void:
	if _sprite == null:
		return
	var col := 0
	if _moving:
		col = int(_walk_t * WALK_FPS) % 4
	else:
		col = 4 + _idle_frame()
	_sprite.frame = DIR_ROW[facing] * 8 + col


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


func _draw() -> void:
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.36))
	draw_circle(Vector2(0, -1), 9.0, SHADOW_COLOR)
	if is_leader():
		draw_arc(Vector2(0, -1), 12.0, 0.0, TAU, 28, LEADER_RING_COLOR, 1.5)
	draw_set_transform(Vector2.ZERO)


func refresh_marks() -> void:
	if is_inside_tree():
		apply_look()
