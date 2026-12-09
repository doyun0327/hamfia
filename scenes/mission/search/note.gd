class_name Note
extends Node2D
## 집사의 쪽지 (단서). 가구 위 자리에 작은 종이가 보이고, 앞(pos)에 서서 E로 읽는다.
## 내용은 판마다 숨긴 곳에 맞춰 만들어진다.

var display_name := ""
var about := ""       # 어느 숨긴 물건에 대한 단서인지 (물건 ID)
var text := ""
var read := false
var mark := Vector2.ZERO   # 종이 그림 위치 (월드)
var _t := 0.0


func setup(d: Dictionary) -> Note:
	display_name = d["name"]
	about = d["about"]
	position = d["pos"]
	mark = d["mark"]
	z_index = 2
	return self


func localized_name() -> String:
	return I18n.t("note.label", null, display_name)


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	var m := mark - position
	var bob := sin(_t * 3.0) * 1.0
	# 종이 한 장
	var r := Rect2(m + Vector2(-5, -7 + bob), Vector2(10, 12))
	draw_rect(r.grow(1), Color("3a2b2e"))
	draw_rect(r, Color("fbf8f0") if not read else Color("d6cbbf"))
	for i in 3:
		draw_line(r.position + Vector2(2, 3 + i * 3), r.position + Vector2(8 - (i % 2) * 2, 3 + i * 3), Color("84a2cf"), 1.0)
	# 아직 안 읽었으면 반짝
	if not read and fmod(_t, 2.2) < 0.5:
		var c := m + Vector2(7, -11 + bob)
		draw_line(c + Vector2(-3, 0), c + Vector2(3, 0), Color("fdf3d4"), 1.0)
		draw_line(c + Vector2(0, -3), c + Vector2(0, 3), Color("fdf3d4"), 1.0)
