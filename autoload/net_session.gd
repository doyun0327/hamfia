extends Node
## 멀티플레이 WebSocket 세션. 방 생성/입장·로비·월드 상태가 여기를 통과한다.
## 서버: server/index.js (ws://127.0.0.1:9080)

signal connected
signal disconnected
signal error_msg(text: String)
signal welcome(player_id: String)
signal room_info(code: String, link: String, you: String)
signal lobby(data: Dictionary)
signal match_start(data: Dictionary)
signal net_state(data: Dictionary)
signal peer_left(player_id: String, nick: String)

const DEFAULT_URL := "ws://127.0.0.1:9080"

var url := DEFAULT_URL
var player_id := ""
var room_code := ""
var room_link := ""
var nick := "Hammy"
var _ws := WebSocketPeer.new()
var _active := false
var _was_open := false


func _ready() -> void:
	set_process(false)
	if DebugCapture.has_arg("mp"):
		url = DebugCapture.get_arg("mp")
	elif DebugCapture.has_arg("mp-url"):
		url = DebugCapture.get_arg("mp-url")


func is_open() -> bool:
	return _active and _ws.get_ready_state() == WebSocketPeer.STATE_OPEN


func connect_to_server(server_url := "") -> Error:
	if server_url != "":
		url = server_url
	close()
	var err := _ws.connect_to_url(url)
	if err != OK:
		error_msg.emit(I18n.t("lobby.server_fail", [error_string(err)]))
		return err
	_active = true
	_was_open = false
	set_process(true)
	return OK


func close() -> void:
	_active = false
	_was_open = false
	player_id = ""
	room_code = ""
	room_link = ""
	if _ws.get_ready_state() == WebSocketPeer.STATE_OPEN:
		_ws.close()
	_ws = WebSocketPeer.new()
	set_process(false)


func create_room(player_nick: String) -> void:
	nick = player_nick.strip_edges()
	if nick == "":
		nick = I18n.t("lobby.nick_default")
	_send({"t": "create", "nick": nick})


func join_room(code: String, player_nick: String) -> void:
	nick = player_nick.strip_edges()
	if nick == "":
		nick = I18n.t("lobby.nick_default")
	_send({"t": "join", "code": code.strip_edges().to_upper(), "nick": nick})


func set_ready(on: bool) -> void:
	_send({"t": "ready", "on": on})


func send_input(v: Vector2) -> void:
	_send({"t": "input", "x": snappedf(v.x, 0.01), "y": snappedf(v.y, 0.01)})


func leave_room() -> void:
	_send({"t": "leave"})


func query_room_from_os() -> String:
	if DebugCapture.has_arg("room"):
		return DebugCapture.get_arg("room").to_upper()
	if OS.has_feature("web"):
		var v: Variant = JavaScriptBridge.eval("new URLSearchParams(location.search).get('room') || ''")
		return str(v).to_upper()
	return ""


func _process(_delta: float) -> void:
	if not _active:
		return
	_ws.poll()
	var st := _ws.get_ready_state()
	if st == WebSocketPeer.STATE_OPEN:
		if not _was_open:
			_was_open = true
			connected.emit()
		while _ws.get_available_packet_count() > 0:
			var raw := _ws.get_packet().get_string_from_utf8()
			_handle(raw)
	elif st == WebSocketPeer.STATE_CLOSING:
		pass
	elif st == WebSocketPeer.STATE_CLOSED:
		if _was_open or _active:
			_active = false
			_was_open = false
			set_process(false)
			disconnected.emit()


func _send(obj: Dictionary) -> void:
	if not is_open():
		return
	_ws.send_text(JSON.stringify(obj))


func _handle(raw: String) -> void:
	var data: Variant = JSON.parse_string(raw)
	if typeof(data) != TYPE_DICTIONARY:
		return
	var msg: Dictionary = data
	match str(msg.get("t", "")):
		"welcome":
			player_id = str(msg.get("id", ""))
			welcome.emit(player_id)
		"room":
			room_code = str(msg.get("code", ""))
			room_link = str(msg.get("link", ""))
			if msg.has("you"):
				player_id = str(msg["you"])
			room_info.emit(room_code, room_link, player_id)
		"lobby":
			lobby.emit(msg)
		"start":
			match_start.emit(msg)
		"state":
			net_state.emit(msg)
		"peer_left":
			peer_left.emit(str(msg.get("id", "")), str(msg.get("nick", "")))
		"error":
			error_msg.emit(str(msg.get("msg", I18n.t("err.generic"))))
		"left":
			room_code = ""
			room_link = ""
		_:
			pass
