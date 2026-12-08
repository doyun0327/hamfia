class_name HouseMap
extends Node2D
## 인간의 집 맵 (Chapter 2 일반 가정집). assets/maps/human_house/map.json 을 읽어 만든다.
## - 이 노드: 바닥·벽 타일, 벽 장식, 깔개, 가구 그림자, 출입구 표시 (항상 맨 아래)
## - 가구·소품: HouseProp 으로 World(y-sort)에 넣는다 (build_props)
## - 충돌: 벽 타일 + 가구 발밑 상자 (밑으로 지나갈 수 있는 가구는 다리만)
## - 경로: NavGrid (S/M/L)
## 맵 그림·배치는 tools/house_art/build_map.py 가 만든다. 여기서는 읽기만 한다.

const DIR := "res://assets/maps/human_house/"
const EXIT_COLOR := Color(0.45, 0.95, 0.55)

var data: Dictionary
var tile_size := 32
var size := Vector2.ZERO
## 출입구 안전구역: 현관 매트 (현관문 바로 안쪽)
var exit_rect := Rect2(112, 1064, 96, 84)
var spawn_point := Vector2(160, 1040)
var nav := NavGrid.new()

var _tileset: Texture2D
var _shadows: Texture2D
var _tex := {}
var _solids: Array[Rect2] = []
var props := {}   # 가구 id → HouseProp
var _pulse := 0.0


func _ready() -> void:
	_load()
	_build_collision()
	nav.build(size, _solids)


func _load() -> void:
	var f := FileAccess.open(DIR + "map.json", FileAccess.READ)
	if f == null:
		push_error("HouseMap: cannot open map.json (%s)" % error_string(FileAccess.get_open_error()))
		return
	data = JSON.parse_string(f.get_as_text())
	tile_size = int(data["tile_size"])
	size = Vector2(float(data["width"]) * tile_size, float(data["height"]) * tile_size)
	_tileset = load(DIR + data["tileset"]["image"])
	_shadows = load(DIR + data["shadows"])
	for o: Dictionary in data["objects"]:
		var path: String = DIR + o["sprite"]
		if not _tex.has(path):
			_tex[path] = load(path)


func texture_of(o: Dictionary) -> Texture2D:
	return _tex[DIR + o["sprite"]]


## 가구·소품을 y-sort 노드(World)에 만든다. Mission 이 호출한다.
func build_props(world: Node2D) -> void:
	for o: Dictionary in data["objects"]:
		if o["layer"] != "objects":
			continue
		var prop := HouseProp.new().setup(o, texture_of(o))
		prop.name = o["id"]
		world.add_child(prop)
		props[o["id"]] = prop


func solid_rects() -> Array[Rect2]:
	return _solids + _blockers


# --- 구역 잠금 (작전마다 열린 방이 다르다) ---------------------------------------------

const DOOR_TEX := {2: "res://assets/sprites/doors/door_closed_2.png", 3: "res://assets/sprites/doors/door_closed_3.png"}

var _blockers: Array[Rect2] = []
## 닫힌 문: {rect(막는 영역), face(문 그림 영역, 없으면 Rect2()), caps(벽 윗면 칸 목록), vertical}
var closed_doors: Array[Dictionary] = []
var _open_rooms: Array = []


## 타일 좌표가 속한 방 이름 ("" = 문틈·벽)
func room_at_tile(tx: int, ty: int) -> String:
	for name: String in data["rooms"]:
		var r: Array = data["rooms"][name]["rect_tiles"]
		if tx >= int(r[0]) and tx <= int(r[2]) and ty >= int(r[1]) and ty <= int(r[3]):
			return name
	return ""


func room_at(p: Vector2) -> String:
	return room_at_tile(int(p.x / tile_size), int(p.y / tile_size))


func room_label(name: String) -> String:
	return data["rooms"][name]["label"] if data["rooms"].has(name) else name


## 이 자리가 이번 작전에서 열린 구역인지 (문틈은 열린 것으로 본다)
func is_open(p: Vector2) -> bool:
	if _open_rooms.is_empty():
		return true
	var r := room_at(p)
	return r == "" or _open_rooms.has(r)


## 열린 방 목록을 받아, 열린 방과 닫힌 방 사이 문을 잠근다 (충돌 + 경로 + 그림)
func close_doors(open_rooms: Array) -> void:
	_open_rooms = open_rooms.duplicate()
	closed_doors.clear()
	_blockers.clear()
	if open_rooms.is_empty():
		return
	var T := float(tile_size)
	for d: Dictionary in data["doors"]:
		if d.get("front_door", false):
			continue
		var rt: Array = d["rect_tiles"]
		var x0 := int(rt[0])
		var y0 := int(rt[1])
		var x1 := int(rt[2])
		var y1 := int(rt[3])
		var vertical := x0 == x1 and y1 > y0
		var a := ""
		var b := ""
		if vertical:
			a = room_at_tile(x0 - 1, y0)
			b = room_at_tile(x1 + 1, y0)
		else:
			a = room_at_tile(x0, y0 - 1)
			b = room_at_tile(x0, y0 + 1)
		if open_rooms.has(a) and open_rooms.has(b):
			continue
		var door := {"vertical": vertical, "caps": [], "face": Rect2(), "rooms": [a, b]}
		if vertical:
			door["rect"] = Rect2(x0 * T, y0 * T, T, (y1 - y0 + 1) * T)
			for y in range(y0, y1 + 1):
				door["caps"].append(Vector2i(x0, y))
		else:
			# 벽 윗면(y0) + 그 아래 3칸에 문 그림 (남쪽 방의 벽 앞면 자리)
			var w := (x1 - x0 + 1) * T
			door["rect"] = Rect2(x0 * T, y0 * T, w, 4 * T)
			door["face"] = Rect2(x0 * T, (y0 + 1) * T, w, 3 * T)
			door["tiles"] = x1 - x0 + 1
			for x in range(x0, x1 + 1):
				door["caps"].append(Vector2i(x, y0))
		closed_doors.append(door)
		_blockers.append(door["rect"])
	# 충돌
	var body := StaticBody2D.new()
	body.name = "ClosedDoors"
	body.collision_layer = 1
	body.collision_mask = 0
	for r in _blockers:
		var cs := CollisionShape2D.new()
		var shape := RectangleShape2D.new()
		shape.size = r.size
		cs.shape = shape
		cs.position = r.get_center()
		body.add_child(cs)
	add_child(body)
	# 경로 다시 만들기 (같은 NavGrid 객체를 다시 채운다)
	nav.build(size, _solids + _blockers)
	# 그림
	var art := Node2D.new()
	art.name = "ClosedDoorArt"
	art.draw.connect(_draw_closed_doors.bind(art))
	add_child(art)
	# 문 그림은 스프라이트로 (벽 윗면 칸은 위 그리기에서)
	for d in closed_doors:
		if d["vertical"]:
			continue
		var tex: Texture2D = load(DOOR_TEX[3 if int(d["tiles"]) >= 3 else 2])
		var sp := Sprite2D.new()
		sp.texture = tex
		sp.centered = false
		var face: Rect2 = d["face"]
		sp.position = face.position
		sp.scale = face.size / tex.get_size()
		art.add_child(sp)


func _draw_closed_doors(art: Node2D) -> void:
	var T := tile_size
	var cols := int(data["tileset"]["columns"])
	var walls: Array = data["layers"]["walls"]
	# 벽 윗면 그림은 이웃 벽과 같은 모양 타일을 빌려 쓴다
	var cap_h := int(walls[16][3])
	var cap_v := int(walls[5][16])
	for d in closed_doors:
		var cap_id := cap_v if d["vertical"] else cap_h
		for c: Vector2i in d["caps"]:
			art.draw_texture_rect_region(_tileset, Rect2(c.x * T, c.y * T, T, T), Rect2((cap_id % cols) * T, (cap_id / cols) * T, T, T))



func _build_collision() -> void:
	_solids.clear()
	var coll: Array = data["collision_tiles"]
	var T := float(tile_size)
	# 벽: 가로로 이어진 칸을 한 상자로 합친다
	for y in coll.size():
		var row: Array = coll[y]
		var x := 0
		while x < row.size():
			if int(row[x]) == 1:
				var x0 := x
				while x < row.size() and int(row[x]) == 1:
					x += 1
				_solids.append(Rect2(x0 * T, y * T, (x - x0) * T, T))
			else:
				x += 1
	for o: Dictionary in data["objects"]:
		for c: Array in o["collision"]:
			_solids.append(Rect2(float(c[0]), float(c[1]), float(c[2]), float(c[3])))
	var body := StaticBody2D.new()
	body.name = "Walls"
	body.collision_layer = 1
	body.collision_mask = 0
	for r in _solids:
		var cs := CollisionShape2D.new()
		var shape := RectangleShape2D.new()
		shape.size = r.size
		cs.shape = shape
		cs.position = r.get_center()
		body.add_child(cs)
	add_child(body)


func _enter_tree() -> void:
	# 출입구 깜빡임은 작은 자식 노드만 다시 그린다 (타일 3천여 개는 한 번만 그림)
	var marker := Node2D.new()
	marker.name = "ExitMarker"
	marker.draw.connect(func() -> void:
		var a := 0.10 + 0.08 * absf(sin(_pulse * PI))
		marker.draw_rect(exit_rect, Color(EXIT_COLOR, a))
		marker.draw_rect(exit_rect, Color(EXIT_COLOR, 0.75), false, 1.0))
	add_child(marker)


func _process(delta: float) -> void:
	_pulse = fmod(_pulse + delta, 2.0)
	$ExitMarker.queue_redraw()


func _draw() -> void:
	if data.is_empty():
		return
	var T := tile_size
	var cols := int(data["tileset"]["columns"])
	for layer: String in ["floor", "walls"]:
		var rows: Array = data["layers"][layer]
		for y in rows.size():
			var row: Array = rows[y]
			for x in row.size():
				var id := int(row[x])
				if id >= 0:
					draw_texture_rect_region(_tileset, Rect2(x * T, y * T, T, T), Rect2((id % cols) * T, (id / cols) * T, T, T))
	for layer: String in ["wall_decor", "rugs"]:
		for o: Dictionary in data["objects"]:
			if o["layer"] == layer:
				draw_texture(texture_of(o), Vector2(float(o["x"]), float(o["y"])))
	draw_texture(_shadows, Vector2.ZERO)
