class_name Loot
extends CharacterBody2D
## 훔칠 물건 하나. 원점 = 집는 바닥 자리(그리고 y-sort 기준).
## - 가구 위에 올려진 물건: 그림은 show 자리(가구 윗면)에 있고, 운반을 시작하면 바닥으로 끌어내린다.
## - 뒤질 곳에서 나온 물건: 가구 앞에 톡 튀어나온다 (pop_out).
## 직접 운반 중에는 벽 충돌을 하며 움직이고(move_and_slide), 자동 운반 중에는 경로를 따라 옮겨진다.

enum Status { IDLE, CARRIED, CLAIMED }

## 크기 등급별 충돌·경로 반지름 (NavGrid.CLEARANCE 와 같은 값)
const RADIUS := {"S": 7.0, "M": 13.0, "L": 21.0}
const HIGHLIGHT := Color(1.0, 0.92, 0.45)

var item: ItemData
var status: Status = Status.IDLE
var team: CarryTeam
var radius := 7.0
## 어디 있던 물건인지 (안내 문구용): "TV장 위", "옷장 안" …
var where := ""
var highlighted := false:
	set(v):
		if highlighted != v:
			highlighted = v
			queue_redraw()

var _sprite: Sprite2D
var _bob := 0.0
var _rest := Vector2.ZERO     # 그림이 바닥 자리에서 떨어진 정도 (가구 위)
var _lift := 0.0


func setup(p_item: ItemData, pos: Vector2, show_pos := Vector2.INF, p_where := "") -> Loot:
	item = p_item
	position = pos
	radius = RADIUS[item.size_key()]
	where = p_where
	if show_pos != Vector2.INF:
		_rest = show_pos - pos
	return self


func _ready() -> void:
	motion_mode = MOTION_MODE_FLOATING
	collision_layer = 0
	collision_mask = 1   # 벽·가구만
	add_to_group("loot")
	var cs := CollisionShape2D.new()
	var shape := CircleShape2D.new()
	shape.radius = radius
	cs.shape = shape
	add_child(cs)
	_sprite = Sprite2D.new()
	_sprite.texture = item.icon
	_sprite.centered = true
	var h := float(item.icon.get_height())
	_sprite.offset = Vector2(0, -h / 2.0 + radius * 0.5)
	add_child(_sprite)
	_sync_sprite()


func is_free() -> bool:
	return status == Status.IDLE


func on_furniture() -> bool:
	return _rest.length() > 0.5


## 그림이 놓인 자리 (가구 위면 가구 윗면, 아니면 바닥 자리와 같음)
func show_position() -> Vector2:
	return global_position + _rest


## 운반 시작: 가구 위에 있으면 바닥으로 끌어내린다 (짧은 포물선)
func take_down() -> void:
	if not on_furniture():
		return
	var from := _rest
	var tw := create_tween()
	tw.tween_method(func(k: float) -> void:
		_rest = from.lerp(Vector2.ZERO, k) + Vector2(0, -sin(k * PI) * 10.0)
		queue_redraw(), 0.0, 1.0, 0.35)
	tw.tween_callback(func() -> void:
		_rest = Vector2.ZERO
		where = ""
		queue_redraw())


## 뒤질 곳에서 찾았을 때: 가구 쪽에서 앞으로 톡 튀어나온다
func pop_out(from_offset: Vector2) -> void:
	_rest = from_offset
	_sprite.scale = Vector2(0.4, 0.4)
	var tw := create_tween().set_parallel()
	tw.tween_method(func(k: float) -> void:
		_rest = from_offset.lerp(Vector2.ZERO, k) + Vector2(0, -sin(k * PI) * 16.0)
		queue_redraw(), 0.0, 1.0, 0.45)
	tw.tween_property(_sprite, "scale", Vector2.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## 운반 중엔 햄스터들 머리 위로 들려 흔들린다 (무엇을 옮기는지 보이게)
func _process(delta: float) -> void:
	if status == Status.CARRIED and not on_furniture():
		queue_redraw()
		_bob += delta * 9.0
		_lift = -16.0 + sin(_bob) * 1.0
		z_index = 1
	else:
		_lift = 0.0
		z_index = 0
	_sync_sprite()


func _sync_sprite() -> void:
	if _sprite:
		_sprite.position = _rest + Vector2(0, _lift)


func claim() -> void:
	status = Status.CLAIMED
	team = null
	hide()
	set_physics_process(false)


func _uses_cart() -> bool:
	return status == Status.CARRIED and team != null and team.is_direct() and team._mission.has_cart


func _draw() -> void:
	var w := maxf(radius, float(item.icon.get_width()) * 0.45)
	if _uses_cart():
		# 미니 수레: 나무 판 + 바퀴 두 개
		var cw := w * 2.0 + 6.0
		draw_rect(Rect2(-cw / 2.0, -2, cw, 5), Color("8f5f3f"))
		draw_rect(Rect2(-cw / 2.0, -2, cw, 1), Color("cf9e6b"))
		draw_rect(Rect2(-cw / 2.0 - 1, -3, cw + 2, 7), Color("3a2b2e"), false, 1.0)
		for x in [-cw / 2.0 + 3.0, cw / 2.0 - 3.0]:
			draw_circle(Vector2(x, 4), 2.5, Color("3a2b2e"))
			draw_circle(Vector2(x, 4), 1.2, Color("858c9a"))
	draw_set_transform(Vector2(0, radius * 0.4), 0.0, Vector2(1.0, 0.38))
	if not on_furniture():
		draw_circle(Vector2.ZERO, w, Color(0.23, 0.17, 0.18, 0.25))
	if highlighted:
		draw_arc(Vector2.ZERO, w + 4.0, 0.0, TAU, 32, HIGHLIGHT, 2.0)
	draw_set_transform(Vector2.ZERO)
	if highlighted and on_furniture():
		# 가구 위 물건: 위쪽 그림에도 표시
		draw_arc(_rest + Vector2(0, -4), w * 0.8, 0.0, TAU, 28, HIGHLIGHT, 1.5)
