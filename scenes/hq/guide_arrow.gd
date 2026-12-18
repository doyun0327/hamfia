class_name GuideArrow
extends Control
## 본부 안내 화살표: 위치(position)가 화살표 끝. 아래를 가리키는 노란 화살표 (튜토리얼 화살표와 같은 모양)

var color := Color("f7d26a")


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	var pts := PackedVector2Array([Vector2(0, 0), Vector2(-8, -10), Vector2(-3, -10), Vector2(-3, -20), Vector2(3, -20), Vector2(3, -10), Vector2(8, -10)])
	draw_colored_polygon(pts, color)
	pts.append(Vector2(0, 0))
	draw_polyline(pts, Color("3a2b2e"), 1.5)
