class_name MapProp
extends Node2D
## 3/4 시점 가구·벽 하나 (임시 그래픽).
## - 충돌은 바닥 면적(footprint)만 쓴다.
## - 그림은 바닥 면적에서 height만큼 위로 솟은 "윗면 + 앞면"으로 그린다.
## - 원점 = 바닥 면적의 왼쪽 아래 모서리. World(y-sort)에 넣으면 앞뒤가 자동으로 정렬된다.
## - 햄스터가 뒤에 가려지면 반투명해진다.

const FADE_ALPHA := 0.45
const BOOK_COLORS := [
	Color("c0504d"), Color("4f81bd"), Color("9bbb59"), Color("f2c14e"),
	Color("8064a2"), Color("4bacc6"), Color("e07b39"), Color("d9d9d9"),
]

var kind := "box"
var footprint := Rect2()
var height := 32.0
var color := Color("a0785a")

var _w := 0.0
var _d := 0.0
var _check_t := 0.0


func setup(p_kind: String, p_footprint: Rect2, p_height: float, p_color: Color) -> MapProp:
	kind = p_kind
	footprint = p_footprint
	height = p_height
	color = p_color
	_w = footprint.size.x
	_d = footprint.size.y
	position = Vector2(footprint.position.x, footprint.end.y)
	return self


## 화면에 그려지는 전체 영역 (월드 좌표)
func visual_rect() -> Rect2:
	var extra := 18.0 if kind == "bed" else 0.0
	return Rect2(footprint.position.x, footprint.position.y - height - extra, _w, _d + height + extra)


func _process(delta: float) -> void:
	_check_t -= delta
	if _check_t > 0.0:
		return
	_check_t = 0.1
	var target := FADE_ALPHA if _hides_hamster() else 1.0
	if not is_equal_approx(modulate.a, target):
		var tw := create_tween()
		tw.tween_property(self, "modulate:a", target, 0.15)


func _hides_hamster() -> bool:
	var vr := visual_rect()
	for h: Hamster in get_tree().get_nodes_in_group("hamsters"):
		var feet := h.global_position
		if feet.y >= position.y:
			continue  # 앞쪽에 있으면 가리지 않는다
		var body := Rect2(feet.x - h.sprite_size * 0.35, feet.y - h.sprite_size, h.sprite_size * 0.7, h.sprite_size)
		if vr.intersects(body):
			return true
	return false


# --- 그리기 -------------------------------------------------------------------

func _top() -> Rect2:
	return Rect2(0, -_d - height, _w, _d)


func _front() -> Rect2:
	return Rect2(0, -height, _w, height)


func _draw() -> void:
	# 바닥 그림자
	draw_rect(Rect2(3, -2, _w, 6), Color(0, 0, 0, 0.18))
	match kind:
		"bed": _draw_bed()
		"desk": _draw_desk()
		"shelf": _draw_shelf()
		"table": _draw_table()
		"wardrobe": _draw_wardrobe()
		"counter": _draw_counter()
		"fridge": _draw_fridge()
		"wall": _draw_wall()
		_: _draw_box(color)


func _draw_box(c: Color) -> void:
	draw_rect(_top(), c.lightened(0.08))
	draw_rect(_front(), c.darkened(0.28))
	draw_line(Vector2(0, -height), Vector2(_w, -height), c.lightened(0.25), 1.0)
	_outline()


func _outline() -> void:
	draw_rect(Rect2(0, -_d - height, _w, _d + height), Color(0, 0, 0, 0.35), false, 1.0)


func _draw_bed() -> void:
	var wood := Color("8a5a3c")
	var t := _top()
	# 머리판
	draw_rect(Rect2(0, t.position.y - 18, _w, 22), wood.darkened(0.15))
	draw_rect(Rect2(0, t.position.y - 18, _w, 3), wood.lightened(0.2))
	draw_rect(t, wood)
	var mattress := t.grow(-6)
	draw_rect(mattress, Color("f3f1ea"))
	# 베개
	draw_rect(Rect2(mattress.position.x + 10, mattress.position.y + 8, mattress.size.x - 20, 34), Color("ffffff"))
	draw_rect(Rect2(mattress.position.x + 10, mattress.position.y + 8, mattress.size.x - 20, 34), Color(0, 0, 0, 0.1), false, 1.0)
	# 이불
	var quilt := Rect2(mattress.position.x - 2, mattress.position.y + mattress.size.y * 0.32, mattress.size.x + 4, mattress.size.y * 0.68 + 6)
	draw_rect(quilt, color)
	draw_rect(Rect2(quilt.position, Vector2(quilt.size.x, 6)), color.lightened(0.25))
	var y := quilt.position.y + 22
	while y < quilt.end.y - 6:
		draw_line(Vector2(quilt.position.x + 4, y), Vector2(quilt.end.x - 4, y), color.darkened(0.12), 1.0)
		y += 22
	# 앞면: 이불이 흘러내린 부분 + 나무 틀
	draw_rect(_front(), wood.darkened(0.25))
	draw_rect(Rect2(0, -height, _w, height * 0.55), color.darkened(0.2))
	_outline()


func _draw_desk() -> void:
	var t := _top()
	draw_rect(t, color.lightened(0.1))
	draw_rect(Rect2(t.position.x + 2, t.position.y + 2, t.size.x - 4, 3), color.lightened(0.3))
	var f := _front()
	draw_rect(f, color.darkened(0.25))
	# 다리 사이 빈 공간 (의자가 들어가는 자리)
	var knee := Rect2(_w * 0.08, -height + 14, _w * 0.5, height - 14)
	draw_rect(knee, Color(0.12, 0.08, 0.06, 0.85))
	# 서랍
	var dx := _w * 0.62
	var dw := _w * 0.34
	for i in 3:
		var dr := Rect2(dx, -height + 6 + i * (height - 8) / 3.0, dw, (height - 8) / 3.0 - 3)
		draw_rect(dr, color.darkened(0.12))
		draw_rect(Rect2(dr.get_center() - Vector2(4, 1), Vector2(8, 2)), Color("e6d3a3"))
	_outline()


func _draw_shelf() -> void:
	draw_rect(_top(), color.lightened(0.1))
	var f := _front()
	draw_rect(f, color.darkened(0.35))
	var shelves := 4
	var sh := (height - 8) / shelves
	for s in shelves:
		var y0 := -height + 4 + s * sh
		draw_rect(Rect2(4, y0, _w - 8, sh - 4), Color(0.16, 0.1, 0.07))
		var x := 6.0
		var i := s * 7
		while x < _w - 10:
			var bw := 5.0 + float((i * 13) % 5)
			var bh := sh - 8 - float((i * 7) % 6)
			draw_rect(Rect2(x, y0 + (sh - 4) - bh, bw, bh), BOOK_COLORS[i % BOOK_COLORS.size()])
			x += bw + 1
			i += 1
		draw_rect(Rect2(2, y0 + sh - 4, _w - 4, 4), color)
	_outline()


func _draw_table() -> void:
	var t := _top()
	draw_rect(t, color.lightened(0.08))
	draw_rect(t.grow(-5), color.lightened(0.15))
	var f := _front()
	draw_rect(Rect2(0, f.position.y, _w, 6), color.darkened(0.2))
	# 다리
	draw_rect(Rect2(4, f.position.y + 6, 6, height - 6), color.darkened(0.35))
	draw_rect(Rect2(_w - 10, f.position.y + 6, 6, height - 6), color.darkened(0.35))
	draw_rect(Rect2(0, -_d - height, _w, _d + 6), Color(0, 0, 0, 0.35), false, 1.0)


func _draw_wardrobe() -> void:
	draw_rect(_top(), color.lightened(0.05))
	var f := _front()
	draw_rect(f, color.darkened(0.18))
	draw_line(Vector2(_w / 2.0, -height + 4), Vector2(_w / 2.0, -6), color.darkened(0.45), 2.0)
	draw_rect(Rect2(4, -height + 4, _w - 8, height - 12), color.darkened(0.4), false, 1.0)
	draw_rect(Rect2(_w / 2.0 - 7, -height * 0.55, 3, 14), Color("e6d3a3"))
	draw_rect(Rect2(_w / 2.0 + 4, -height * 0.55, 3, 14), Color("e6d3a3"))
	draw_rect(Rect2(0, -6, _w, 6), color.darkened(0.5))
	_outline()


func _draw_counter() -> void:
	var t := _top()
	draw_rect(t, Color("d7d4cf"))
	# 싱크대
	draw_rect(Rect2(_w * 0.55, t.position.y + 8, _w * 0.3, _d - 16), Color("9aa7ad"))
	draw_rect(Rect2(_w * 0.55 + 3, t.position.y + 11, _w * 0.3 - 6, _d - 22), Color("7d8b92"))
	# 가스레인지
	draw_rect(Rect2(_w * 0.1, t.position.y + 8, _w * 0.3, _d - 16), Color("3a3a3a"))
	draw_circle(Vector2(_w * 0.18, t.position.y + _d * 0.5), 6, Color("555555"))
	draw_circle(Vector2(_w * 0.32, t.position.y + _d * 0.5), 6, Color("555555"))
	var f := _front()
	draw_rect(f, Color("f2efe9"))
	var n := 4
	for i in n:
		var cw := _w / n
		draw_rect(Rect2(i * cw + 2, -height + 4, cw - 4, height - 10), Color("c8c2b8"), false, 1.0)
		draw_rect(Rect2(i * cw + cw / 2.0 - 5, -height + 10, 10, 2), Color("8a8a8a"))
	draw_rect(Rect2(0, -6, _w, 6), Color("6b6560"))
	_outline()


func _draw_fridge() -> void:
	draw_rect(_top(), Color("dfe6ea"))
	var f := _front()
	draw_rect(f, Color("f4f7f9"))
	var split := -height + height * 0.36
	draw_line(Vector2(2, split), Vector2(_w - 2, split), Color("b9c3c9"), 1.0)
	draw_rect(Rect2(_w - 10, -height + 10, 3, 20), Color("9aa5ab"))
	draw_rect(Rect2(_w - 10, split + 10, 3, 30), Color("9aa5ab"))
	draw_rect(Rect2(0, -4, _w, 4), Color("7c868c"))
	_outline()


func _draw_wall() -> void:
	draw_rect(_top(), Color("4a3a2e"))
	var f := _front()
	draw_rect(f, color)
	# 벽지 세로 줄
	var x := 6.0
	while x < _w:
		draw_line(Vector2(x, -height + 2), Vector2(x, -8), color.darkened(0.06), 1.0)
		x += 12
	draw_rect(Rect2(0, -8, _w, 8), Color("8a6a50"))  # 걸레받이
	_outline()
