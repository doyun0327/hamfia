extends Node2D
## 로컬 플레이어 발밑 링


func _draw() -> void:
	draw_arc(Vector2(0, -2), 10.0, 0.0, TAU, 24, Color(1.0, 0.85, 0.2, 0.85), 1.5, true)
