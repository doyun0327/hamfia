class_name HouseMap
extends Node2D
## 작전 맵. 챕터 폴더의 map/map.json 을 읽어 만든다 (MAP_DIRS: assets/chapterN_*/map/).
## 인간의 집(human_house, Chapter 2)과 자취생의 원룸(one_room, Chapter 1)이 같은 형식을 쓴다.
## 원룸은 인간의 집 타일셋·가구 그림을 빌려 쓴다 (map.json "asset_dir").
## - 이 노드: 바닥·벽 타일, 벽 장식, 깔개, 가구 그림자, 출입구 표시 (항상 맨 아래)
## - 가구·소품: HouseProp 으로 World(y-sort)에 넣는다 (build_props)
## - 충돌: 벽 타일 + 가구 발밑 상자 (밑으로 지나갈 수 있는 가구는 다리만)
## - 경로: NavGrid (S/M/L)
## 맵 그림·배치는 tools/house_art/build_map.py, tools/one_room/build_map.py 가 만든다. 여기서는 읽기만 한다.

## 맵 이름 → 폴더 (그림은 챕터별로 나눠 둔다, tools/asset_paths.py)
const MAP_DIRS := {
	"one_room": "res://assets/chapter1_oneroom/map/",
	"house_1980": "res://assets/chapter1_1980s/map/",
	"human_house": "res://assets/chapter2_house/map/",
	"video_1990": "res://assets/chapter2_1990s/map/",
	"mart": "res://assets/chapter3_mart/map/",
}
const DIR := "res://assets/chapter2_house/map/"
const EXIT_COLOR := Color(0.45, 0.95, 0.55)

## 맵 폴더 이름 (Mission 은 스테이지의 map 으로 use_map() 을 부른다)
@export var map_name := "human_house"

var data: Dictionary
var dir := DIR
## 타일셋·가구 그림이 있는 폴더 (원룸은 인간의 집 그림을 빌려 쓴다)
var asset_dir := DIR
var tile_size := 32
var size := Vector2.ZERO
## 출입구 안전구역: 현관 매트 (현관문 바로 안쪽). map.json "exit_rect" 가 없으면 인간의 집 값
var exit_rect := Rect2(112, 1064, 96, 84)
var spawn_point := Vector2(160, 1040)
## 고양이에게 들켰을 때 숨는 곳 (첫 번째는 출입구)
var hide_spots: Array[Vector2] = []
## 스테이지에 순찰 지점이 없을 때 고양이 기본 순찰
var patrol: Array[Vector2] = []
var nav := NavGrid.new()

var _tileset: Texture2D
var _shadows: Texture2D
var _tex := {}
var _solids: Array[Rect2] = []
var props := {}   # 가구 id → HouseProp
var _pulse := 0.0


func _ready() -> void:
	_setup()


## 다른 맵으로 바꾼다 (작전 시작 때 한 번, 가구를 World 에 넣기 전에)
func use_map(p_name: String) -> void:
	if p_name == "" or p_name == map_name:
		return
	map_name = p_name
	if has_node("Walls"):
		var w := get_node("Walls")
		remove_child(w)
		w.free()
	_tex.clear()
	_setup()
	queue_redraw()


func _setup() -> void:
	_load()
	_build_collision()
	nav.build(size, _solids)


## 이 작전만의 가구 배치를 적용한다 (가구 id → 새 왼쪽 위). 충돌·길찾기·그림자를 다시 만든다.
## Mission 이 use_map 바로 뒤, 가구를 World 에 넣기 전에 부른다
func apply_moves(moves: Dictionary) -> void:
	if moves.is_empty():
		return
	for id in moves:
		var o := _object(str(id))
		if o.is_empty():
			push_warning("HouseMap: prop_moves 에 없는 가구 %s" % id)
			continue
		var to: Vector2 = moves[id]
		_shift(str(id), to - Vector2(float(o["x"]), float(o["y"])))
	if has_node("Walls"):
		var w := get_node("Walls")
		remove_child(w)
		w.free()
	_build_collision()
	nav.build(size, _solids)
	_shadows = _bake_shadows()
	queue_redraw()


func _object(id: String) -> Dictionary:
	for o: Dictionary in data["objects"]:
		if o["id"] == id:
			return o
	return {}


## 가구 하나와 그 위에 올린 소품(on)을 함께 옮긴다
func _shift(id: String, d: Vector2) -> void:
	for o: Dictionary in data["objects"]:
		if o["id"] != id:
			continue
		o["x"] = float(o["x"]) + d.x
		o["y"] = float(o["y"]) + d.y
		o["sort_y"] = float(o["sort_y"]) + d.y
		var moved: Array = []
		for c: Array in o["collision"]:
			moved.append([float(c[0]) + d.x, float(c[1]) + d.y, c[2], c[3]])
		o["collision"] = moved
	for o: Dictionary in data["objects"]:
		if str(o.get("on", "")) == id:
			_shift(o["id"], d)


## 가구 그림자를 다시 굽는다 (맵 빌더와 같은 규칙: 아래쪽 절반 실루엣을 (+4, +3), 반투명)
func _bake_shadows() -> Texture2D:
	var img := Image.create_empty(int(size.x), int(size.y), false, Image.FORMAT_RGBA8)
	var c := Color8(40, 24, 18, 70)
	for o: Dictionary in data["objects"]:
		if o["kind"] != "furniture":
			continue
		var src := texture_of(o).get_image()
		if src == null:
			continue
		if src.is_compressed():
			src.decompress()
		var ox := int(o["x"]) + 4
		var oy := int(o["y"]) + 3
		for y in range(src.get_height() / 2, src.get_height()):
			for x in src.get_width():
				if src.get_pixel(x, y).a > 0.0:
					var px := ox + x
					var py := oy + y
					if px >= 0 and py >= 0 and px < img.get_width() and py < img.get_height():
						img.set_pixel(px, py, c)
	return ImageTexture.create_from_image(img)


## 이름 종류가 kind 로 시작하는 첫 가구 (예: "d_grandfatherclock")
func find_prop(prefix: String) -> Dictionary:
	for o: Dictionary in data["objects"]:
		if str(o["id"]).begins_with(prefix):
			return o
	return {}


func _load() -> void:
	dir = map_dir(map_name)
	var f := FileAccess.open(dir + "map.json", FileAccess.READ)
	if f == null:
		push_error("HouseMap: cannot open %smap.json (%s)" % [dir, error_string(FileAccess.get_open_error())])
		return
	data = JSON.parse_string(f.get_as_text())
	asset_dir = data.get("asset_dir", dir)
	tile_size = int(data["tile_size"])
	size = Vector2(float(data["width"]) * tile_size, float(data["height"]) * tile_size)
	_tileset = load(asset_dir + data["tileset"]["image"])
	_shadows = load(dir + data["shadows"])
	for o: Dictionary in data["objects"]:
		var path: String = asset_dir + o["sprite"]
		if not _tex.has(path):
			_tex[path] = load(path)
	if data.has("exit_rect"):
		var e: Array = data["exit_rect"]
		exit_rect = Rect2(float(e[0]), float(e[1]), float(e[2]), float(e[3]))
	if data.has("spawn"):
		spawn_point = Vector2(float(data["spawn"][0]), float(data["spawn"][1]))
	hide_spots = [exit_rect.get_center()]
	for p: Array in data.get("hide_spots", [[220, 250], [640, 980], [1080, 980], [900, 280]]):
		var v := Vector2(float(p[0]), float(p[1]))
		if not exit_rect.has_point(v):
			hide_spots.append(v)
	patrol.clear()
	for p: Array in data.get("patrol", [[420, 980], [760, 900], [520, 700], [1000, 940], [340, 540]]):
		patrol.append(Vector2(float(p[0]), float(p[1])))


func texture_of(o: Dictionary) -> Texture2D:
	return _tex[asset_dir + o["sprite"]]


## 가구 그림 (열린 그림 등): props/<name>.png
func prop_texture(p_name: String) -> Texture2D:
	return load(asset_dir + "props/%s.png" % p_name)


## 맵 방 이름 → 표시 이름 (본부 작전실이 맵을 띄우지 않고 읽는다)
static func map_dir(p_map: String) -> String:
	return MAP_DIRS.get(p_map, "res://assets/%s/map/" % p_map)


static func room_labels_of(p_map: String) -> Dictionary:
	var out := {}
	var text := FileAccess.get_file_as_string(map_dir(p_map) + "map.json")
	if text == "":
		return out
	var d: Dictionary = JSON.parse_string(text)
	for k: String in d.get("rooms", {}):
		out[k] = d["rooms"][k]["label"]
	return out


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

const DOOR_TEX := {2: "res://assets/common/doors/door_closed_2.png", 3: "res://assets/common/doors/door_closed_3.png"}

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
	var caps: Dictionary = data.get("cap_tiles", {})
	var cap_h := int(caps["h"]) if caps.has("h") else int(walls[16][3])
	var cap_v := int(caps["v"]) if caps.has("v") else int(walls[5][16])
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
