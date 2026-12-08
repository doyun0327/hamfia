class_name Glint
extends Node2D
## 손전등 효과: 숨긴 곳 위에서 반짝이는 표시. 그 곳을 열면 사라진다.

var _t := 0.0


func _ready() -> void:
	z_index = 3


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	var k := 0.5 + 0.5 * sin(_t * 5.0)
	var c := Color(1.0, 0.95, 0.6, 0.5 + 0.5 * k)
	var r := 3.0 + 3.0 * k
	draw_line(Vector2(-r, 0), Vector2(r, 0), c, 1.0)
	draw_line(Vector2(0, -r - 1.0), Vector2(0, r + 1.0), c, 1.0)
	draw_circle(Vector2.ZERO, 1.5, Color(1, 1, 1, 0.9))
	for i in 3:
		var a := _t * 2.0 + i * TAU / 3.0
		draw_circle(Vector2(cos(a), sin(a) * 0.6) * (9.0 + 2.0 * k), 1.0, Color(1.0, 0.9, 0.5, 0.7))
