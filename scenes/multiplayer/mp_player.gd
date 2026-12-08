class_name MpPlayer
extends CharacterBody2D
## 멀티플레이용 조작 햄스터. 로컬은 입력+예측 이동, 원격은 서버 좌표로 보간한다.

const ANCHOR := Vector2(16, 31)
const DIR_ROW := {"down": 0, "up": 1, "left": 2, "right": 3}
const WALK_FPS := 10.0
const MOVE_EPS := 6.0
const INTERP_SPEED := 14.0

var player_id := ""
var nick := ""
var look_id := "leader"
var is_local := false
var facing := "down"
var speed := 88.0

var _target := Vector2.ZERO
var _has_target := false
var _walk_t := 0.0
var _moving := false
var _last_pos := Vector2.ZERO
var _nick_label: Label

@onready var _sprite: Sprite2D = $Sprite
@onready var _shape: CollisionShape2D = $Shape


func setup(id: String, display_nick: String, look: String, local: bool, pos: Vector2) -> void:
	player_id = id
	nick = display_nick
	look_id = look
	is_local = local
	global_position = pos
	_target = pos
	_has_target = true


func _ready() -> void:
	motion_mode = MOTION_MODE_FLOATING
	collision_layer = 2
	collision_mask = 1
	_last_pos = global_position
	_apply_look()
	_nick_label = Label.new()
	_nick_label.text = nick
	_nick_label.position = Vector2(-24, -42)
	_nick_label.add_theme_font_size_override("font_size", 10)
	_nick_label.add_theme_color_override("font_color", Color("fbf3e6") if is_local else Color("c9b9a6"))
	_nick_label.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.08))
	_nick_label.add_theme_constant_override("outline_size", 3)
	add_child(_nick_label)
	if is_local:
		var ring := Node2D.new()
		ring.name = "Ring"
		ring.z_index = -1
		ring.set_script(load("res://scenes/multiplayer/mp_ring.gd"))
		add_child(ring)


func apply_net(x: float, y: float, face: String, moving: bool) -> void:
	_target = Vector2(x, y)
	_has_target = true
	if face != "":
		facing = face
	_moving = moving
	if not is_local:
		# 원격은 물리 이동하지 않고 목표만 갱신
		pass
	else:
		# 로컬: 서버와 너무 어긋나면 살짝 보정
		if global_position.distance_to(_target) > 48.0:
			global_position = _target


func drive_local(input_v: Vector2, delta: float) -> void:
	if not is_local:
		return
	var v := input_v.limit_length(1.0)
	velocity = v * speed
	move_and_slide()
	if v.length() > 0.05:
		if absf(v.x) > absf(v.y) * 1.15:
			facing = "right" if v.x > 0.0 else "left"
		else:
			facing = "down" if v.y > 0.0 else "up"
	_update_anim(delta)


func _physics_process(delta: float) -> void:
	if is_local:
		return
	if not _has_target:
		return
	global_position = global_position.lerp(_target, 1.0 - exp(-INTERP_SPEED * delta))
	_update_anim(delta)


func _update_anim(delta: float) -> void:
	var v := (global_position - _last_pos) / maxf(delta, 0.0001)
	_last_pos = global_position
	var moving := _moving or v.length() > MOVE_EPS
	if moving:
		_walk_t += delta
	else:
		_walk_t = 0.0
	var row: int = int(DIR_ROW.get(facing, 0))
	var col := int(_walk_t * WALK_FPS) % 4 if moving else 0
	_sprite.frame = row * 8 + col


func _apply_look() -> void:
	_sprite.texture = HamsterLook.sheet_for(look_id)
	_sprite.hframes = 8
	_sprite.vframes = 4
	_sprite.centered = false
	_sprite.offset = -ANCHOR
	var circle := CircleShape2D.new()
	circle.radius = 6.4
	_shape.shape = circle
	_sprite.frame = 0
