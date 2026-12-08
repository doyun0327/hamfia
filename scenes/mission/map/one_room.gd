class_name OneRoomMap
extends Node2D
## 임시 원룸 맵 (자취생의 원룸), 3/4 시점.
## - 이 노드는 바닥·뒷벽·창문 빛·출입구처럼 항상 맨 아래 깔리는 것만 그린다.
## - 가구와 칸막이 벽은 MapProp으로 만들어 World(y-sort)에 넣는다 → 햄스터와 앞뒤가 맞게 그려진다.
## - 충돌은 바닥 면적(footprint)만 쓴다. 경로 격자(Phase 2)도 solid_rects()를 쓴다.
## 정식 그래픽이 나오면 TileMapLayer/스프라이트 장면으로 교체한다.

const SIZE := Vector2(640, 1120)
const WALL := 16.0
## 뒷벽이 화면 위로 솟은 높이 (카메라가 이만큼 위까지 보여 준다)
const WALL_FACE := 72.0
## 방(마루)과 부엌(타일) 경계
const KITCHEN_Y := 776.0

const WOOD_A := Color("d8b98f")
const WOOD_B := Color("d2b186")
const WOOD_SEAM := Color("bf9c72")
const TILE_A := Color("eee8dc")
const TILE_B := Color("e2dacb")
const WALLPAPER := Color("e9dcc6")
const WALL_DARK := Color("4a3a2e")
const EXIT_GLOW := Color(0.35, 0.8, 0.45)

## [종류, 바닥 면적, 높이, 색]
var props := [
	["desk", Rect2(30, 16, 200, 70), 64.0, Color("a0785a")],
	["shelf", Rect2(250, 40, 150, 36), 128.0, Color("8a6248")],  # 뒷벽과 24px 틈: 나중에 작은 물건 전용 통로
	["bed", Rect2(440, 16, 170, 280), 34.0, Color("7f9fd1")],
	["table", Rect2(260, 520, 140, 80), 26.0, Color("b48a64")],
	["wardrobe", Rect2(500, 600, 110, 60), 150.0, Color("7d5a44")],
	["wall", Rect2(WALL, 760, 284, 16), 52.0, WALLPAPER],
	["wall", Rect2(400, 760, 120, 16), 52.0, WALLPAPER],
	["counter", Rect2(30, 776, 260, 56), 54.0, Color("d7d4cf")],
	["fridge", Rect2(548, 900, 62, 60), 140.0, Color("f4f7f9")],
]

var rug := Rect2(225, 470, 210, 170)
var window_rect := Rect2(110, -58, 120, 40)  # 뒷벽에 난 창문
## 출입구 안전구역 (현관)
var exit_rect := Rect2(380, 1040, 90, 64)
var spawn_point := Vector2(425, 1000)


func _ready() -> void:
	_build_collision()
	queue_redraw()


## 가구·벽을 y-sort 노드(World)에 만든다. Mission이 호출한다.
func build_props(world: Node2D) -> void:
	for p: Array in props:
		var prop := MapProp.new().setup(p[0], p[1], p[2], p[3])
		prop.name = "%s_%d_%d" % [p[0], int(p[1].position.x), int(p[1].position.y)]
		world.add_child(prop)


func solid_rects() -> Array[Rect2]:
	var rects: Array[Rect2] = [
		Rect2(0, 0, SIZE.x, WALL),
		Rect2(0, SIZE.y - WALL, SIZE.x, WALL),
		Rect2(0, 0, WALL, SIZE.y),
		Rect2(SIZE.x - WALL, 0, WALL, SIZE.y),
	]
	for p: Array in props:
		rects.append(p[1])
	return rects


func _build_collision() -> void:
	var body := StaticBody2D.new()
	body.name = "Walls"
	body.collision_layer = 1
	body.collision_mask = 0
	for r: Rect2 in solid_rects():
		var cs := CollisionShape2D.new()
		var shape := RectangleShape2D.new()
		shape.size = r.size
		cs.shape = shape
		cs.position = r.get_center()
		body.add_child(cs)
	add_child(body)


# --- 그리기 -------------------------------------------------------------------

func _draw() -> void:
	_draw_wood_floor(Rect2(WALL, WALL, SIZE.x - WALL * 2, KITCHEN_Y - WALL))
	_draw_tile_floor(Rect2(WALL, KITCHEN_Y, SIZE.x - WALL * 2, SIZE.y - WALL - KITCHEN_Y))
	_draw_window_light()
	_draw_rug()
	_draw_back_wall()
	_draw_side_walls()
	_draw_exit()


func _draw_wood_floor(r: Rect2) -> void:
	var plank_h := 16.0
	var row := 0
	var y := r.position.y
	while y < r.end.y:
		var h := minf(plank_h, r.end.y - y)
		draw_rect(Rect2(r.position.x, y, r.size.x, h), WOOD_A if row % 2 == 0 else WOOD_B)
		draw_line(Vector2(r.position.x, y), Vector2(r.end.x, y), WOOD_SEAM, 1.0)
		# 엇갈린 이음매
		var x := r.position.x + (row * 53) % 96
		while x < r.end.x:
			draw_line(Vector2(x, y), Vector2(x, y + h), WOOD_SEAM, 1.0)
			x += 96
		y += plank_h
		row += 1


func _draw_tile_floor(r: Rect2) -> void:
	var t := 32.0
	var y := r.position.y
	var row := 0
	while y < r.end.y:
		var x := r.position.x
		var col := 0
		while x < r.end.x:
			var c := TILE_A if (row + col) % 2 == 0 else TILE_B
			draw_rect(Rect2(x, y, minf(t, r.end.x - x), minf(t, r.end.y - y)), c)
			x += t
			col += 1
		y += t
		row += 1


func _draw_window_light() -> void:
	# 창문에서 바닥으로 비스듬히 떨어지는 빛
	var top_l := Vector2(window_rect.position.x, WALL)
	var top_r := Vector2(window_rect.end.x, WALL)
	var pts := PackedVector2Array([top_l, top_r, top_r + Vector2(70, 230), top_l + Vector2(70, 230)])
	draw_colored_polygon(pts, Color(1.0, 0.96, 0.78, 0.22))


func _draw_rug() -> void:
	draw_rect(rug, Color("b55d4c"))
	draw_rect(rug.grow(-8), Color("c97b5f"))
	draw_rect(rug.grow(-8), Color("e8c9a0"), false, 2.0)
	draw_rect(rug.grow(-20), Color("e8c9a0"), false, 1.0)


func _draw_back_wall() -> void:
	# 벽 윗면 띠 + 벽지 면 + 걸레받이
	draw_rect(Rect2(0, -WALL_FACE - 8, SIZE.x, 8), WALL_DARK)
	draw_rect(Rect2(0, -WALL_FACE, SIZE.x, WALL_FACE + WALL), WALLPAPER)
	var x := 8.0
	while x < SIZE.x:
		draw_line(Vector2(x, -WALL_FACE), Vector2(x, WALL - 8), WALLPAPER.darkened(0.06), 1.0)
		x += 14
	draw_rect(Rect2(0, WALL - 8, SIZE.x, 8), Color("8a6a50"))
	# 창문
	draw_rect(window_rect.grow(4), Color("f7f3ea"))
	draw_rect(window_rect, Color("a9d4ee"))
	draw_rect(Rect2(window_rect.position.x, window_rect.position.y, window_rect.size.x, 12), Color("c9e6f6"))
	draw_line(Vector2(window_rect.get_center().x, window_rect.position.y), Vector2(window_rect.get_center().x, window_rect.end.y), Color("f7f3ea"), 3.0)
	# 액자
	draw_rect(Rect2(300, -56, 40, 30), Color("6b4a35"))
	draw_rect(Rect2(304, -52, 32, 22), Color("8fc29a"))


func _draw_side_walls() -> void:
	draw_rect(Rect2(0, -WALL_FACE - 8, WALL, SIZE.y + WALL_FACE + 8), WALL_DARK)
	draw_rect(Rect2(SIZE.x - WALL, -WALL_FACE - 8, WALL, SIZE.y + WALL_FACE + 8), WALL_DARK)
	draw_rect(Rect2(0, SIZE.y - WALL, SIZE.x, WALL), WALL_DARK)
	# 현관문 (아래 벽에 뚫린 문)
	var door := Rect2(exit_rect.position.x + 10, SIZE.y - WALL, exit_rect.size.x - 20, WALL)
	draw_rect(door, Color("2c2018"))


func _draw_exit() -> void:
	var mat := exit_rect.grow(-6)
	draw_rect(mat, Color("6d5a44"))
	draw_rect(mat.grow(-4), Color("8b7458"))
	draw_rect(exit_rect, Color(EXIT_GLOW, 0.22))
	draw_rect(exit_rect, Color(EXIT_GLOW, 0.9), false, 1.5)
	var font := ThemeDB.fallback_font
	var w := font.get_string_size("EXIT", HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x
	draw_string(font, exit_rect.get_center() + Vector2(-w / 2.0, 4), "EXIT", HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color.WHITE)
