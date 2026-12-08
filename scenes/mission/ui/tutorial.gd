class_name Tutorial
extends Node2D
## 첫 작전 튜토리얼 (기획서 §6: 이동 → 물건 선택 → 직접 운반 → 출입구 반출).
## 단계마다 오른쪽에 안내 글을 띄우고, 가야 할 곳 위에 통통 튀는 화살표를 그린다.
## 조건을 채우면 다음 단계로 넘어간다. 스테이지의 tutorial = true 일 때 Mission 이 붙인다.

const ARROW := Color("f7d26a")

var steps: Array[Dictionary] = []
var step := 0
var _m: Mission
var _start := Vector2.ZERO
var _panel: PanelContainer
var _title: Label
var _text: Label
var _t := 0.0
var _cat_warned := false


func setup(m: Mission) -> Tutorial:
	_m = m
	name = "Tutorial"
	z_index = 50
	_start = m.squad.leader.global_position
	steps = [
		{"title": "1. 움직이기", "text": "방향키(WASD)로 대장을 움직여요.", "done": _moved},
		{"title": "2. 물건 고르기", "text": "화살표가 가리키는 양말 앞까지 가요.", "target": _sock_pos, "done": _at_sock},
		{"title": "3. 직접 운반", "text": "E를 눌러 양말을 들어요. 혼자서도 들 수 있는 가벼운 물건이에요.", "target": _sock_pos, "done": _carrying},
		{"title": "4. 반출", "text": "초록색 출입구(현관 매트)까지 옮기면 반출돼요. 고양이 앞쪽 시야는 피해서!", "target": _exit_pos, "done": _delivered},
		{"title": "5. 탈출", "text": "필수 목표 달성! 출입구 안에서 F를 누르면 탈출해요.\n더 훔치려면 냉장고 쪽지를 E로 읽어 숨긴 물건을 찾아봐요.", "target": _exit_pos, "done": func() -> bool: return false},
	]
	return self


func _ready() -> void:
	var hud := _m.hud
	_panel = hud._panel(Color(0.2, 0.13, 0.1, 0.92))
	_panel.position = Vector2(8, 150)   # 왼쪽 목표창 아래 (시작 자리의 대장을 가리지 않게)
	_panel.custom_minimum_size = Vector2(176, 0)
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(_panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 2)
	_panel.add_child(v)
	_title = hud._label("", 12, ARROW)
	v.add_child(_title)
	_text = hud._label("", 11)
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.custom_minimum_size = Vector2(164, 0)
	v.add_child(_text)
	_m.ended.connect(func(_r: MissionResult) -> void: _panel.visible = false; visible = false)
	_show()


func _show() -> void:
	_title.text = "튜토리얼  " + steps[step]["title"]
	_text.text = steps[step]["text"]
	_panel.reset_size()


func _process(delta: float) -> void:
	_t += delta
	if not _m.running:
		return
	if not _cat_warned and _m.cat and _m.cat.call("is_threatening"):
		_cat_warned = true
		_m.toast("고양이가 눈치챘어요! 가구 뒤나 침대 밑으로 피하면 놓쳐요")
	while step < steps.size() - 1 and (steps[step]["done"] as Callable).call():
		step += 1
		_show()
	queue_redraw()


func current_target() -> Vector2:
	var t = steps[step].get("target")
	return (t as Callable).call() if t != null else Vector2.INF


func _draw() -> void:
	var p := current_target()
	if p == Vector2.INF:
		return
	var y := -26.0 - 3.0 * absf(sin(_t * 4.0))
	var tip := p + Vector2(0, y)
	draw_colored_polygon(PackedVector2Array([tip, tip + Vector2(-6, -8), tip + Vector2(-2, -8), tip + Vector2(-2, -15), tip + Vector2(2, -15), tip + Vector2(2, -8), tip + Vector2(6, -8)]), ARROW)
	draw_polyline(PackedVector2Array([tip, tip + Vector2(-6, -8), tip + Vector2(-2, -8), tip + Vector2(-2, -15), tip + Vector2(2, -15), tip + Vector2(2, -8), tip + Vector2(6, -8), tip]), Color("3a2b2e"), 1.0)


# --- 단계 조건 -------------------------------------------------------------------

func _sock() -> Loot:
	for l in _m.loots:
		if l.item.id == "sock" and l.is_free():
			return l
	return null


func _sock_pos() -> Vector2:
	var l := _sock()
	if l == null and _m.direct_team():
		return _m.direct_team().loot.global_position
	return l.global_position if l else Vector2.INF


func _exit_pos() -> Vector2:
	return _m.exit_target()


func _moved() -> bool:
	return _m.squad.leader.global_position.distance_to(_start) > 24.0


func _at_sock() -> bool:
	var l := _m.nearby_loot()
	return (l != null and l.item.id == "sock") or _carrying()


func _carrying() -> bool:
	return _m.direct_team() != null or _delivered()


func _delivered() -> bool:
	return _m.required_met()
