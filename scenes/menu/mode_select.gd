extends Control
## 출동 모드 선택: 혼자 / 친구와. 기존 싱글 미션은 그대로 유지한다.

const MISSION := preload("res://scenes/mission/Mission.tscn")
const LOBBY := preload("res://scenes/multiplayer/Lobby.tscn")

const BG := Color(0.165, 0.11, 0.09)
const TXT := Color("fbf3e6")
const DIM := Color("c9b9a6")
const BTN := Color("6b4232")

var _box: VBoxContainer


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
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
	_box.custom_minimum_size = Vector2(280, 0)
	_box.add_theme_constant_override("separation", 10)
	_box.alignment = BoxContainer.ALIGNMENT_CENTER
	center.add_child(_box)
	I18n.language_changed.connect(func(_l: String) -> void: _rebuild())
	_rebuild()


func _rebuild() -> void:
	for c in _box.get_children():
		c.queue_free()
	# 게임 이름: 로고 "HAMFIA" 는 고정, 부제는 언어에 따라 (햄찌도적단 / Hamster Heist Gang)
	_box.add_child(_title(I18n.t("menu.title")))
	var subtitle := _sub(I18n.t("menu.subtitle"))
	subtitle.add_theme_font_size_override("font_size", 15)
	subtitle.add_theme_color_override("font_color", TXT)
	_box.add_child(subtitle)
	_box.add_child(_sub(I18n.t("menu.tagline")))
	_box.add_child(_gap(8))
	_box.add_child(_btn(I18n.t("menu.solo"), _solo))
	_box.add_child(_btn(I18n.t("menu.coop"), _coop))
	_box.add_child(_btn(I18n.t("menu.settings"), _settings))
	var hint := _sub(I18n.t("menu.coop_hint"))
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_box.add_child(hint)


func _title(t: String) -> Label:
	var l := Label.new()
	l.text = t
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", 28)
	l.add_theme_color_override("font_color", TXT)
	return l


func _sub(t: String) -> Label:
	var l := Label.new()
	l.text = t
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", 11)
	l.add_theme_color_override("font_color", DIM)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l


func _gap(h: float) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(0, h)
	return c


func _btn(text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(240, 40)
	b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	b.focus_mode = Control.FOCUS_NONE
	var sb := StyleBoxFlat.new()
	sb.bg_color = BTN
	sb.set_corner_radius_all(6)
	sb.set_content_margin_all(8)
	b.add_theme_stylebox_override("normal", sb)
	var hover := sb.duplicate()
	hover.bg_color = Color("8a5a40")
	b.add_theme_stylebox_override("hover", hover)
	b.add_theme_stylebox_override("pressed", hover)
	b.add_theme_color_override("font_color", TXT)
	b.pressed.connect(cb)
	return b


func _solo() -> void:
	var parent := get_parent()
	if parent.has_method("show_hq"):
		parent.show_hq()
		return
	var mission := MISSION.instantiate()
	parent.add_child(mission)
	queue_free()


func _coop() -> void:
	var parent := get_parent()
	var lobby := LOBBY.instantiate()
	parent.add_child(lobby)
	queue_free()


func _settings() -> void:
	var parent := get_parent()
	if parent.has_method("show_hq"):
		parent.show_hq()
		# HQ 가 붙은 다음 프레임에 설정 탭
		await get_tree().process_frame
		var hq = parent.get_child(parent.get_child_count() - 1)
		if hq and hq.has_method("_set_tab"):
			hq._set_tab("settings")
