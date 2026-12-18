class_name Tutorial
extends Node2D
## 첫 작전 튜토리얼: 이동 → 바닥 Target → 운반·반출 → 가구 열어 BONUS → 탈출.
## 단계마다 오른쪽에 안내 글을 띄우고, 가야 할 곳 위에 통통 튀는 화살표를 그린다.

const ARROW := Color("f7d26a")
const KEY_YELLOW := "#f7d26a"
const KEY_SIZE := 18

var steps: Array[Dictionary] = []
var step := 0
var _m: Mission
var _start := Vector2.ZERO
var _panel: PanelContainer
var _title: Label
var _text: RichTextLabel
var _t := 0.0
var _cat_warned := false
var _key_re: RegEx
var _bonus_toasted := false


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
		{"title": I18n.t("tutorial.s2.title"), "text": I18n.t("tutorial.s2.text", [_target_name()]), "target": _must_pos, "done": _at_must},
		{"title": I18n.t("tutorial.s3.title"), "text": I18n.t("tutorial.s3.text", [_target_name()]), "target": _must_pos, "done": _carrying_must},
		{"title": I18n.t("tutorial.s4.title"), "text": I18n.t("tutorial.s4.text"), "target": _exit_pos, "done": _delivered},
		# BONUS: 가구를 열어 챙길 때까지 절대 스킵하지 않음
		{"title": I18n.t("tutorial.s5.title"), "text": I18n.t("tutorial.s5.text"), "target": _bonus_pos, "done": _bonus_secured},
		{"title": I18n.t("tutorial.s6.title"), "text": I18n.t("tutorial.s6.text"), "target": _exit_pos, "done": func() -> bool: return false},
	]


func _ready() -> void:
	var hud := _m.hud
	_panel = hud._panel(Color(0.2, 0.13, 0.1, 0.92))
	_panel.position = Vector2(8, 140)
	_panel.custom_minimum_size = Vector2(210, 0)
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(_panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 2)
	_panel.add_child(v)
	_title = hud._label("", 12, ARROW)
	v.add_child(_title)
	_text = RichTextLabel.new()
	_text.bbcode_enabled = true
	_text.fit_content = true
	_text.scroll_active = false
	_text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_text.custom_minimum_size = Vector2(198, 0)
	_text.add_theme_font_size_override("normal_font_size", 11)
	_text.add_theme_color_override("default_color", Color("fbf3e6"))
	if hud.theme and hud.theme.default_font:
		_text.add_theme_font_override("normal_font", hud.theme.default_font)
	v.add_child(_text)
	_key_re = RegEx.new()
	_key_re.compile("\\[([EQFG])\\]|\\b([EQFG])\\b")
	_m.ended.connect(func(_r: MissionResult) -> void: _panel.visible = false; visible = false)
	I18n.language_changed.connect(func(_l: String) -> void:
		_rebuild_steps()
		_show())
	_show()


func _key_bb(key: String) -> String:
	return "[color=%s][font_size=%d]%s[/font_size][/color]" % [KEY_YELLOW, KEY_SIZE, key]


func _style_keys(text: String) -> String:
	var styled := text.replace("[BONUS]", "[color=%s][font_size=15]BONUS[/font_size][/color]" % KEY_YELLOW)
	styled = styled.replace("[TARGET]", "[color=%s][font_size=15]TARGET[/font_size][/color]" % KEY_YELLOW)
	if _key_re == null:
		return styled
	var out := ""
	var pos := 0
	for m: RegExMatch in _key_re.search_all(styled):
		out += styled.substr(pos, m.get_start() - pos)
		var key := m.get_string(1)
		if key.is_empty():
			key = m.get_string(2)
		out += _key_bb(key)
		pos = m.get_end()
	out += styled.substr(pos)
	return out


func _show() -> void:
	_title.text = I18n.t("tutorial.prefix") + steps[step]["title"]
	_text.text = _style_keys(steps[step]["text"])
	_panel.reset_size()


func _process(delta: float) -> void:
	_t += delta
	if not _m.running:
		return
	if not _cat_warned and _m.cat and _m.cat.call("is_threatening"):
		_cat_warned = true
		_m.toast(I18n.t("tutorial.cat_warn"))
	# BONUS 단계 진입 시 토스트로 한 번 더 유도
	if step == 4 and not _bonus_toasted:
		_bonus_toasted = true
		_m.toast(I18n.t("tutorial.bonus_toast"))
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


func _target_id() -> String:
	return str(_m.stage.required.keys()[0]) if not _m.stage.required.is_empty() else "sock"


func _target_name() -> String:
	var it := _m.item(_target_id())
	return it.localized_name() if it else _target_id()


func _must_loot() -> Loot:
	for l in _m.loots:
		if l.item.id == _target_id() and l.is_free():
			return l
	return null


func _must_pos() -> Vector2:
	var l := _must_loot()
	if l:
		return l.global_position
	if _m.direct_team() and _m.direct_team().loot.item.id == _target_id():
		return _m.direct_team().loot.global_position
	return Vector2.INF


func _exit_pos() -> Vector2:
	return _m.exit_target()


## BONUS: 아직 안 연 가구(숨은 보너스) → 꺼내 둔 보너스 물건
func _bonus_pos() -> Vector2:
	var leader_p := _m.squad.leader.global_position
	var best := Vector2.INF
	var best_d := INF
	for sp in _m.spots:
		if sp == null or sp.opened or sp.has_meta("locked"):
			continue
		if sp.content == "" or sp.content == _target_id():
			continue
		var d := leader_p.distance_to(sp.front)
		if d < best_d:
			best_d = d
			best = sp.front
	if best != Vector2.INF:
		return best
	for l in _m.loots:
		if l == null or not l.is_free():
			continue
		if l.item.id == _target_id():
			continue
		var d2 := leader_p.distance_to(l.global_position)
		if d2 < best_d:
			best_d = d2
			best = l.global_position
	if best != Vector2.INF:
		return best
	# 보너스를 들고 있으면 출구로
	if _carrying_bonus():
		return _exit_pos()
	return Vector2.INF


func _moved() -> bool:
	return _m.squad.leader.global_position.distance_to(_start) > 24.0


func _at_must() -> bool:
	var l := _m.nearby_loot()
	return (l != null and l.item.id == _target_id()) or _carrying_must()


func _carrying_must() -> bool:
	var t := _m.direct_team()
	if t and t.loot.item.id == _target_id():
		return true
	return _delivered()


func _delivered() -> bool:
	return _m.required_met()


func _carrying_bonus() -> bool:
	var t := _m.direct_team()
	return t != null and t.loot.item.id != _target_id()


func _claimed_bonus() -> bool:
	for it in _m.claimed:
		if it.id != _target_id():
			return true
	return false


## 가구에서 BONUS를 꺼내 반출(또는 최소 집기)해야 다음으로
func _bonus_secured() -> bool:
	return _claimed_bonus() or _carrying_bonus()
