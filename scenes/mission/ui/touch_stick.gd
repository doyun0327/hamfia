class_name TouchStick
extends Control
## 떠다니는 가상 조이스틱. 화면 왼쪽 아래 영역을 누른 자리가 중심이 된다.
## PC에서는 마우스가 터치로 흉내 내진다 (project.godot: emulate_touch_from_mouse).

## 0~1 길이의 입력 벡터
var output := Vector2.ZERO

@export var radius := 34.0
@export var dead_zone := 0.12
## 조이스틱을 시작할 수 있는 영역 (화면 비율, 왼쪽 아래 — 모바일 확장용, PC는 키보드 우선)
@export var zone := Rect2(0.0, 0.55, 0.35, 0.45)

var _touch_index := -1
var _center := Vector2.ZERO
var _knob := Vector2.ZERO


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var t := event as InputEventScreenTouch
		if t.pressed and _touch_index == -1 and _in_zone(t.position):
			_touch_index = t.index
			_center = t.position
			_knob = t.position
			_update_output()
			get_viewport().set_input_as_handled()
		elif not t.pressed and t.index == _touch_index:
			_touch_index = -1
			output = Vector2.ZERO
			queue_redraw()
	elif event is InputEventScreenDrag:
		var d := event as InputEventScreenDrag
		if d.index == _touch_index:
			_knob = d.position
			_update_output()
			get_viewport().set_input_as_handled()


func _in_zone(p: Vector2) -> bool:
	var vs := get_viewport_rect().size
	var z := Rect2(zone.position * vs, zone.size * vs)
	return z.has_point(p)


func _update_output() -> void:
	var v := (_knob - _center) / radius
	if v.length() > 1.0:
		v = v.normalized()
		_knob = _center + v * radius
	output = Vector2.ZERO if v.length() < dead_zone else v
	queue_redraw()


func _draw() -> void:
	if _touch_index == -1:
		return
	draw_circle(_center, radius, Color(1, 1, 1, 0.18))
	draw_arc(_center, radius, 0.0, TAU, 32, Color(1, 1, 1, 0.5), 1.5)
	draw_circle(_knob, radius * 0.42, Color(1, 1, 1, 0.55))
