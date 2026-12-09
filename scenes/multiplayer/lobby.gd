extends Control
## 친구와 출동 대기실: 닉네임, 방 만들기/코드 입장, 준비, 시작 대기.

const WORLD := preload("res://scenes/multiplayer/MpWorld.tscn")
const MODE_SELECT := preload("res://scenes/menu/ModeSelect.tscn")

const BG := Color(0.165, 0.11, 0.09)
const TXT := Color("fbf3e6")
const DIM := Color("c9b9a6")
const BTN := Color("6b4232")
const GOOD := Color("9be08a")
const BAD := Color("ff7a6b")

var _nick: LineEdit
var _code: LineEdit
var _url: LineEdit
var _status: Label
var _roster: Label
var _ready_btn: Button
var _code_label: Label
var _link_label: Label
var _im_ready := false
var _box: VBoxContainer


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_build()
	NetSession.connected.connect(_on_connected)
	NetSession.disconnected.connect(_on_disconnected)
	NetSession.error_msg.connect(_on_error)
	NetSession.room_info.connect(_on_room)
	NetSession.lobby.connect(_on_lobby)
	NetSession.match_start.connect(_on_start)
	I18n.language_changed.connect(func(_l: String) -> void: _rebuild_labels())
	_status.text = I18n.t("lobby.connecting")
	var err := NetSession.connect_to_server()
	if err != OK:
		_status.text = I18n.t("lobby.connect_fail")
	var pre := NetSession.query_room_from_os()
	if pre != "":
		_code.text = pre


func _build() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.color = BG
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	_box = VBoxContainer.new()
	_box.custom_minimum_size = Vector2(360, 0)
	_box.add_theme_constant_override("separation", 6)
	center.add_child(_box)
	_box.add_child(_h(I18n.t("lobby.title"), 22))
	_box.add_child(_p(I18n.t("lobby.blurb"), DIM))
	_nick = _edit(I18n.t("lobby.nick_default"))
	_box.add_child(_labeled(I18n.t("lobby.nick"), _nick))
	_url = _edit(NetSession.DEFAULT_URL)
	_box.add_child(_labeled(I18n.t("lobby.server"), _url))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	row.add_child(_btn(I18n.t("lobby.create"), _create, 140))
	_code = _edit("")
	_code.placeholder_text = I18n.t("lobby.code_ph")
	_code.custom_minimum_size = Vector2(100, 28)
	row.add_child(_code)
	row.add_child(_btn(I18n.t("lobby.join"), _join, 100))
	_box.add_child(row)
	_code_label = _p(I18n.t("lobby.code_none"), TXT)
	_box.add_child(_code_label)
	_link_label = _p(I18n.t("lobby.link_none"), DIM)
	_link_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_box.add_child(_link_label)
	_roster = _p(I18n.t("lobby.waiting"), TXT)
	_box.add_child(_roster)
	_ready_btn = _btn(I18n.t("lobby.ready"), _toggle_ready, 160)
	_ready_btn.disabled = true
	_box.add_child(_ready_btn)
	_box.add_child(_btn(I18n.t("ui.back"), _back, 100))
	_status = _p("", DIM)
	_box.add_child(_status)


func _rebuild_labels() -> void:
	# 정적 문구만 다시 맞춤 (입력값은 유지)
	if _code:
		_code.placeholder_text = I18n.t("lobby.code_ph")
	if _ready_btn:
		_ready_btn.text = I18n.t("lobby.unready") if _im_ready else I18n.t("lobby.ready")


func _h(t: String, size: int) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", TXT)
	return l


func _p(t: String, color: Color) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_size_override("font_size", 11)
	l.add_theme_color_override("font_color", color)
	return l


func _edit(text: String) -> LineEdit:
	var e := LineEdit.new()
	e.text = text
	e.custom_minimum_size = Vector2(200, 28)
	return e


func _labeled(title: String, control: Control) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	var l := _p(title, DIM)
	l.custom_minimum_size = Vector2(72, 0)
	row.add_child(l)
	row.add_child(control)
	return row


func _btn(text: String, cb: Callable, w := 120.0) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(w, 32)
	b.focus_mode = Control.FOCUS_NONE
	var sb := StyleBoxFlat.new()
	sb.bg_color = BTN
	sb.set_corner_radius_all(5)
	sb.set_content_margin_all(6)
	b.add_theme_stylebox_override("normal", sb)
	var hover := sb.duplicate()
	hover.bg_color = Color("8a5a40")
	b.add_theme_stylebox_override("hover", hover)
	b.add_theme_stylebox_override("pressed", hover)
	b.add_theme_color_override("font_color", TXT)
	b.pressed.connect(cb)
	return b


func _ensure_conn() -> bool:
	if NetSession.is_open():
		return true
	NetSession.url = _url.text.strip_edges()
	var err := NetSession.connect_to_server(NetSession.url)
	if err != OK:
		_status.text = I18n.t("lobby.server_fail", [err])
		return false
	_status.text = I18n.t("lobby.connecting")
	return true


func _create() -> void:
	if not _ensure_conn():
		return
	if not NetSession.is_open():
		await NetSession.connected
	_im_ready = false
	_ready_btn.text = I18n.t("lobby.ready")
	NetSession.create_room(_nick.text)


func _join() -> void:
	if _code.text.strip_edges() == "":
		_status.text = I18n.t("lobby.need_code")
		return
	if not _ensure_conn():
		return
	if not NetSession.is_open():
		await NetSession.connected
	_im_ready = false
	_ready_btn.text = I18n.t("lobby.ready")
	NetSession.join_room(_code.text, _nick.text)


func _toggle_ready() -> void:
	if NetSession.room_code == "":
		return
	_im_ready = not _im_ready
	_ready_btn.text = I18n.t("lobby.unready") if _im_ready else I18n.t("lobby.ready")
	NetSession.set_ready(_im_ready)


func _on_connected() -> void:
	_status.text = I18n.t("lobby.connected")
	var pre := _code.text.strip_edges()
	if pre != "" and NetSession.room_code == "":
		NetSession.join_room(pre, _nick.text)


func _on_disconnected() -> void:
	_status.text = I18n.t("lobby.disconnected")
	_ready_btn.disabled = true


func _on_error(text: String) -> void:
	_status.text = text
	_status.add_theme_color_override("font_color", BAD)


func _on_room(code: String, link: String, _you: String) -> void:
	_code_label.text = I18n.t("lobby.code_fmt", [code])
	_link_label.text = I18n.t("lobby.link_fmt", [link])
	_ready_btn.disabled = false
	_status.text = I18n.t("lobby.wait_friend")
	_status.add_theme_color_override("font_color", DIM)


func _on_lobby(data: Dictionary) -> void:
	var lines: PackedStringArray = []
	for p: Dictionary in data.get("players", []):
		var mark := "✓" if bool(p.get("ready", false)) else "…"
		var me := I18n.t("lobby.me_suffix") if str(p.get("id", "")) == NetSession.player_id else ""
		lines.append("[%s] %s%s" % [mark, str(p.get("nick", "?")), me])
	var n: int = data.get("players", []).size()
	_roster.text = I18n.t("lobby.roster", [n, "\n".join(lines) if lines.size() else I18n.t("lobby.empty")])
	var all_ready := n >= 2
	for p2: Dictionary in data.get("players", []):
		if not bool(p2.get("ready", false)):
			all_ready = false
			break
	if n < 2:
		_status.text = I18n.t("lobby.wait_friend_enter")
	elif all_ready:
		_status.text = I18n.t("lobby.starting")
	else:
		_status.text = I18n.t("lobby.wait_both")


func _on_start(data: Dictionary) -> void:
	var world = WORLD.instantiate()
	world.call("setup", data)
	get_parent().add_child(world)
	queue_free()


func _back() -> void:
	NetSession.leave_room()
	get_parent().add_child(MODE_SELECT.instantiate())
	queue_free()
