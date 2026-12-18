class_name ChimeNotes
extends Node2D
## 괘종시계가 울릴 때 시계 위로 떠오르는 음표 두 개 (1.6초 동안 올라가며 사라진다)

const LIFE := 1.6
var _t := 0.0


func _ready() -> void:
	z_index = 40


func _process(delta: float) -> void:
	_t += delta
	if _t >= LIFE:
		queue_free()
		return
	queue_redraw()


func _draw() -> void:
	var k := _t / LIFE
	var a := 1.0 - k
	for i in 2:
		var p := Vector2(-8 + i * 14, -k * 22.0 - i * 6.0) + Vector2(sin((_t + i) * 5.0) * 2.0, 0)
		var c := Color(1.0, 0.92, 0.55, a)
		draw_circle(p, 2.6, c)
		draw_line(p + Vector2(2.2, 0), p + Vector2(2.2, -9), c, 1.2)
		draw_line(p + Vector2(2.2, -9), p + Vector2(6, -7), c, 1.2)
