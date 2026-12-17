class_name Tutorial
extends Node2D
## 첫 작전 튜토리얼 (기획서 §6: 이동 → 물건 선택 → 직접 운반 → 출입구 반출).
## 단계마다 오른쪽에 안내 글을 띄우고, 가야 할 곳 위에 통통 튀는 화살표를 그린다.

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
	_rebuild_steps()
	return self


func _rebuild_steps() -> void:
	steps = [
		{"title": I18n.t("tutorial.s1.title"), "text": I18n.t("tutorial.s1.text"), "done": _moved},
		{"title": I18n.t("tutorial.s2.title"), "text": I18n.t("tutorial.s2.text", [_target_name()]), "target": _sock_pos, "done": _at_sock},
		{"title": I18n.t("tutorial.s3.title"), "text": I18n.t("tutorial.s3.text", [_target_name()]), "target": _sock_pos, "done": _carrying},
		{"title": I18n.t("tutorial.s4.title"), "text": I18n.t("tutorial.s4.text"), "target": _exit_pos, "done": _delivered},
		{"title": I18n.t("tutorial.s5.title"), "text": I18n.t("tutorial.s5.text"), "target": _exit_pos, "done": func() -> bool: return false},
	]


func _ready() -> void:
	var hud := _m.hud
	_panel = hud._panel(Color(0.2, 0.13, 0.1, 0.92))
	_panel.position = Vector2(8, 150)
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
	I18n.language_changed.connect(func(_l: String) -> void:
		_rebuild_steps()
		_show())
	_show()


func _show() -> void:
	_title.text = I18n.t("tutorial.prefix") + steps[step]["title"]
	_text.text = steps[step]["text"]
	_panel.reset_size()


func _process(delta: float) -> void:
	_t += delta
	if not _m.running:
		return
	if not _cat_warned and _m.cat and _m.cat.call("is_threatening"):
		_cat_warned = true
		_m.toast(I18n.t("tutorial.cat_warn"))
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


## 튜토리얼이 가리키는 물건: 판의 첫 필수 목표 (1980년대 집 1 = 성냥갑, 예전 원룸 1 = 양말)
func _target_id() -> String:
	return str(_m.stage.required.keys()[0]) if not _m.stage.required.is_empty() else "sock"


func _target_name() -> String:
	var it := _m.item(_target_id())
	return it.localized_name() if it else _target_id()


func _sock() -> Loot:
	for l in _m.loots:
		if l.item.id == _target_id() and l.is_free():
			return l
	return null


func _sock_pos() -> Vector2:
	var l := _sock()
	if l == null and _m.direct_team():
		return _m.direct_team().loot.global_position
	if l == null:
		# 필수 물건은 가구 안에 숨어 있다: 아직 안 열었으면 그 가구 앞을 가리킨다
		var sp := _m.spot_with(_target_id())
		if sp and not sp.opened:
			return sp.front
	return l.global_position if l else Vector2.INF


func _exit_pos() -> Vector2:
	return _m.exit_target()


func _moved() -> bool:
	return _m.squad.leader.global_position.distance_to(_start) > 24.0


func _at_sock() -> bool:
	var l := _m.nearby_loot()
	return (l != null and l.item.id == _target_id()) or _carrying()


func _carrying() -> bool:
	return _m.direct_team() != null or _delivered()


func _delivered() -> bool:
	return _m.required_met()
