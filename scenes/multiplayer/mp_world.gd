extends Node2D
## 2인 협동 월드: 집 맵 + 각자 햄스터. 미션/전리품 없이 이동 동기화만.
## 카메라는 로컬 햄스터만 추적한다.

const PLAYER_SCENE := preload("res://scenes/multiplayer/MpPlayer.tscn")
const MODE_SELECT := preload("res://scenes/menu/ModeSelect.tscn")

@onready var map: HouseMap = $Map
@onready var world: Node2D = $World
@onready var camera: Camera2D = $Camera
@onready var ui: CanvasLayer = $UI

var _players := {} # id -> player node
var _local: Node2D
var _status: Label
var _start_data: Dictionary = {}


func begin(start_msg: Dictionary) -> void:
	_start_data = start_msg
	if not is_node_ready():
		await ready
	map.build_props(world)
	_setup_camera_limits()
	_build_hud()
	for p: Dictionary in start_msg.get("players", []):
		_spawn_player(p)
	if _local:
		camera.global_position = _local.global_position
	NetSession.net_state.connect(_on_state)
	NetSession.peer_left.connect(_on_peer_left)
	NetSession.disconnected.connect(_on_disconnected)
	NetSession.error_msg.connect(_on_error)


func _setup_camera_limits() -> void:
	camera.zoom = Vector2.ONE
	camera.limit_left = 0
	camera.limit_top = 0
	camera.limit_right = int(map.size.x)
	camera.limit_bottom = int(map.size.y)
	camera.make_current()


func _build_hud() -> void:
	var panel := PanelContainer.new()
	panel.position = Vector2(4, 4)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.12, 0.09, 0.10, 0.75)
	sb.set_corner_radius_all(4)
	sb.set_content_margin_all(6)
	panel.add_theme_stylebox_override("panel", sb)
	ui.add_child(panel)
	_status = Label.new()
	_status.add_theme_font_size_override("font_size", 11)
	_status.add_theme_color_override("font_color", Color("fbf3e6"))
	_status.text = I18n.t("mp.hud")
	panel.add_child(_status)


func _spawn_player(info: Dictionary) -> void:
	var id := str(info.get("id", ""))
	if id == "" or _players.has(id):
		return
	var p: Node2D = PLAYER_SCENE.instantiate()
	var local := id == NetSession.player_id
	p.call("setup", id, str(info.get("nick", I18n.t("lobby.nick_default"))), str(info.get("look", "golden")), local, Vector2(float(info.get("x", 160)), float(info.get("y", 1040))))
	p.set("speed", 88.0)
	world.add_child(p)
	_players[id] = p
	if local:
		_local = p


func _physics_process(delta: float) -> void:
	if _local == null:
		return
	var v := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	_local.call("drive_local", v, delta)
	NetSession.send_input(v)
	camera.global_position = _local.global_position + Vector2(0, -8)
	_status.text = I18n.t("mp.room_line", [NetSession.room_code, str(_local.get("nick")), _players.size()])


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("back"):
		_leave()
		get_viewport().set_input_as_handled()


func _on_state(data: Dictionary) -> void:
	for info: Dictionary in data.get("players", []):
		var id := str(info.get("id", ""))
		if not _players.has(id):
			_spawn_player(info)
			continue
		var p: Node2D = _players[id]
		p.call("apply_net", float(info.get("x", p.global_position.x)), float(info.get("y", p.global_position.y)), str(info.get("facing", p.get("facing"))), bool(info.get("moving", false)))


func _on_peer_left(id: String, nick: String) -> void:
	if _players.has(id):
		_players[id].queue_free()
		_players.erase(id)
	_status.text = I18n.t("mp.left", [nick])


func _on_disconnected() -> void:
	_status.text = I18n.t("mp.lost")
	await get_tree().create_timer(1.2).timeout
	_leave()


func _on_error(text: String) -> void:
	_status.text = text


func _leave() -> void:
	NetSession.leave_room()
	NetSession.close()
	var parent := get_parent()
	var select := MODE_SELECT.instantiate()
	parent.add_child(select)
	queue_free()
