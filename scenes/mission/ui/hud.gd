class_name MissionHud
extends Control
## 작전 HUD (Phase 2~3). 640×360 가로(16:9) 화면 기준.
## 위(얇게): 스테이지·획득·타이머·인원 / 왼쪽: 필수(이름+누끼)·추가(누끼) / 아래: 안내·버튼
## 배정 창·결과 화면은 여기서 그린다. 규칙은 Mission 에 묻고 Mission 에 시킨다.

const W := 640.0
const H := 360.0
const BG := Color(0.12, 0.09, 0.10, 0.78)
const BG_SOFT := Color(0.12, 0.09, 0.10, 0.6)
const TXT := Color("fbf3e6")
const DIM := Color("c9b9a6")
const GOOD := Color("9be08a")
const WARN := Color("ffb35c")
const BAD := Color("ff7a6b")
const GOLD := Color("f7d26a")

var _m: Mission
var _font: Font

var _timer: Label
var _top_right: PanelContainer   # 오른쪽 위: 해씨 아이콘 + 모은 값/목표, 초시계 + 남은 시간, 아래 줄에 동료 얼굴
var _crew_row: HBoxContainer      # 동료 한 마리에 얼굴 하나: 지금 부릴 수 있으면 밝게, 운반·대기·잡힘이면 흐리게 (숫자 없음)
var _crew_faces: Array[TextureRect] = []
## 타이머 글자 칸 (분 : 초초 : 1/100 두 자리). 글자마다 폭을 고정해 숫자가 바뀌어도 좌우로 튀지 않는다
var _stage: Label
var _value: Label
var _crew: Label
var _toast: Label
var _toast_panel: PanelContainer
var _toast_t := 0.0
var _toast_queue: Array[String] = []
var _teams: VBoxContainer
var _prompt: Label
var _prompt_panel: PanelContainer
var _buttons := {}
## 아래 행동 버튼 (아이콘 버튼): 이름 → {box(버튼+이름 묶음), name(이름 글), count(개수 글)}
var _bar := {}
const BAR_ICONS := {"assign": "assign", "act": "action", "call": "call", "escape": "escape", "treat": "treat", "energy": "energy", "rescue": "rescue"}

var _assign: PanelContainer
var _assign_loot: Loot
var _assign_n := 1
var _assign_labels := {}

var _result: Control
var _refresh_t := 0.0

const NOTE_TIME := 5.0
var _note: PanelContainer
var _note_title: Label
var _note_text: Label
var _note_t := 0.0

## 왼쪽 목표 패널: 필수(이름+누끼) / 추가(누끼만) — 반출하면 컬러로 채움
var _obj_panel: PanelContainer
var _req_box: HBoxContainer
var _bonus_flow: HFlowContainer
var _req_plan: Array[ItemData] = []
var _bonus_plan: Array[ItemData] = []
var _req_icons: Array[TextureRect] = []
var _req_labels: Array[Label] = []
var _bonus_icons: Array[TextureRect] = []
var _sil_cache := {}
var _must_label: Label
var _bonus_label: Label
const SIL_COLOR := Color(0.14, 0.09, 0.08, 0.92)
const ICON_SLOT := Vector2(24, 24)


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_font = _make_font()
	var th := Theme.new()
	th.default_font = _font
	th.default_font_size = 11
	theme = th
	_build_top()
	_build_objectives()
	_build_toast()
	_build_teams()
	_build_prompt()
	_build_buttons()
	_build_assign()
	_build_note()


## 한글 글꼴: 나눔고딕 (assets/fonts, OFL). 없으면 시스템 글꼴 (데스크톱만 한글이 보임)
func _make_font() -> Font:
	for p in ["res://assets/common/fonts/NanumGothic-Regular.ttf"]:
		if ResourceLoader.exists(p):
			return load(p)
	var sf := SystemFont.new()
	sf.font_names = PackedStringArray(["Malgun Gothic", "Apple SD Gothic Neo", "Noto Sans CJK KR", "NanumGothic", "sans-serif"])
	sf.antialiasing = TextServer.FONT_ANTIALIASING_GRAY
	return sf


func bind(m: Mission) -> void:
	_m = m
	_m.message.connect(_on_message)
	_m.teams_changed.connect(_rebuild_teams)
	_m.ended.connect(_show_result)
	_m.note_read.connect(_show_note)
	_stage.text = "%s | %s" % [m.stage.localized_place(), m.stage.localized_name()]
	I18n.language_changed.connect(func(_l: String) -> void: _on_lang())
	_rebuild_objective_icons()
	_refresh()


# --- 만들기 -------------------------------------------------------------------

func _label(text: String, size: int, color := TXT) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.08))
	l.add_theme_constant_override("outline_size", 3)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


func _panel(color := BG) -> PanelContainer:
	var p := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = color
	sb.set_corner_radius_all(4)
	sb.set_content_margin_all(5)
	sb.border_color = Color(1, 1, 1, 0.12)
	sb.set_border_width_all(1)
	p.add_theme_stylebox_override("panel", sb)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p


func _button(text: String, cb: Callable, w := 84.0, h := 40.0) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(w, h)
	b.focus_mode = Control.FOCUS_NONE   # 방향키가 버튼 포커스로 새지 않게
	b.add_theme_font_size_override("font_size", 11)
	var normal := StyleBoxFlat.new()
	normal.bg_color = Color("6b4232")
	normal.set_corner_radius_all(5)
	normal.border_color = Color("2b1a18")
	normal.set_border_width_all(2)
	var hover := normal.duplicate()
	hover.bg_color = Color("8a5a40")
	var dis := normal.duplicate()
	dis.bg_color = Color(0.25, 0.2, 0.2, 0.75)
	b.add_theme_stylebox_override("normal", normal)
	b.add_theme_stylebox_override("hover", hover)
	b.add_theme_stylebox_override("pressed", hover)
	b.add_theme_stylebox_override("disabled", dis)
	b.add_theme_color_override("font_color", TXT)
	b.add_theme_color_override("font_disabled_color", Color(1, 1, 1, 0.35))
	b.pressed.connect(cb)
	return b


## 위쪽은 작게 (사용자 시안 2026-12-17): 왼쪽 위 목표 칸(_build_objectives), 오른쪽 위 [해씨] 모은 값 / 목표 · [초시계] 남은 시간.
## 판 이름과 동료 수 줄은 화면에 두지 않는다 (판 이름은 시작 안내에 나온다)
func _build_top() -> void:
	_stage = _label("", 10, DIM)     # 다른 곳에서 쓰는 글자라 만들어 두되 화면에는 안 붙인다
	_crew = _label("", 10, DIM)
	_top_right = _panel(BG_SOFT)
	add_child(_top_right)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 2)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_top_right.add_child(col)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 5)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(row)
	_crew_row = HBoxContainer.new()
	_crew_row.add_theme_constant_override("separation", 1)
	_crew_row.alignment = BoxContainer.ALIGNMENT_END
	_crew_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(_crew_row)
	var seed := AtlasTexture.new()   # 해씨 그림(두 알) 중 앞의 한 알만
	seed.atlas = load("res://assets/common/items/sunflower_seed.png")
	seed.region = Rect2(0, 0, 11, 17)
	row.add_child(_hud_icon(seed))
	_value = _label("", 13)
	_value.custom_minimum_size = Vector2(62, 0)
	_value.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(_value)
	row.add_child(_hud_icon(load("res://assets/common/ui/hud/stopwatch.png")))
	_timer = _label("", 14)
	_timer.custom_minimum_size = Vector2(40, 0)
	_timer.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(_timer)
	_place_top_right()


## 동료 얼굴 줄: 대장 포함 모든 햄스터, 각자의 털색 그림 (정면 대기 프레임을 16px 로)
func _refresh_crew_faces() -> void:
	var hs: Array = _m.squad.hamsters
	if _crew_faces.size() != hs.size():
		for c in _crew_row.get_children():
			_crew_row.remove_child(c)
			c.queue_free()
		_crew_faces.clear()
		for h in hs:
			var at := AtlasTexture.new()
			at.atlas = HamsterLook.sheet_for((h as Hamster).look_id)
			at.region = Rect2(4 * 32, 0, 32, 32)
			var tr := TextureRect.new()
			tr.texture = at
			tr.custom_minimum_size = Vector2(16, 16)
			tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
			_crew_row.add_child(tr)
			_crew_faces.append(tr)
	for i in hs.size():
		var h: Hamster = hs[i]
		var free := h.state == Hamster.State.FREE
		var caught := h.state == Hamster.State.CAPTURED
		_crew_faces[i].modulate = Color.WHITE if free else (Color(0.6, 0.35, 0.35, 0.5) if caught else Color(1, 1, 1, 0.35))


func _place_top_right() -> void:
	_top_right.reset_size()
	_top_right.position = Vector2(W - _top_right.size.x - 4, 4)


func _hud_icon(tex: Texture2D) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	t.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


func _build_objectives() -> void:
	_obj_panel = _panel(BG_SOFT)
	_obj_panel.position = Vector2(4, 4)
	_obj_panel.custom_minimum_size = Vector2(118, 0)
	add_child(_obj_panel)
	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 4)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_obj_panel.add_child(root)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 4)
	head.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(head)
	head.add_child(_hud_icon(load("res://assets/common/ui/hud/star.png")))
	_must_label = _label(I18n.t("hud.target"), 11, TXT)
	head.add_child(_must_label)
	_req_box = HBoxContainer.new()
	_req_box.add_theme_constant_override("separation", 3)
	_req_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	head.add_child(_req_box)
	_bonus_label = _label(I18n.t("hud.bonus"), 10, DIM)
	root.add_child(_bonus_label)
	_bonus_flow = HFlowContainer.new()
	_bonus_flow.add_theme_constant_override("h_separation", 3)
	_bonus_flow.add_theme_constant_override("v_separation", 3)
	_bonus_flow.custom_minimum_size = Vector2(104, 0)
	_bonus_flow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_bonus_flow)


func _build_toast() -> void:
	_toast_panel = _panel(BG)
	_toast_panel.position = Vector2(140, 36)
	_toast_panel.size = Vector2(W - 280, 22)
	_toast_panel.visible = false
	add_child(_toast_panel)
	_toast = _label("", 11, GOLD)
	_toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_toast.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_toast.custom_minimum_size = Vector2(W - 292, 0)
	_toast_panel.add_child(_toast)


func _build_teams() -> void:
	_teams = VBoxContainer.new()
	_teams.position = Vector2(130, 62)
	_teams.add_theme_constant_override("separation", 3)
	_teams.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_teams)


func _build_prompt() -> void:
	_prompt_panel = _panel(BG)
	_prompt_panel.position = Vector2(8, H - 92)
	_prompt_panel.size = Vector2(W - 200, 42)
	_prompt_panel.visible = false
	add_child(_prompt_panel)
	_prompt = _label("", 11)
	_prompt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_prompt.custom_minimum_size = Vector2(W - 212, 0)
	_prompt_panel.add_child(_prompt)


## 집사의 쪽지 (단서) 팝업
func _build_note() -> void:
	_note = _panel(Color("f4ecd8"))
	var sb: StyleBoxFlat = _note.get_theme_stylebox("panel")
	sb.border_color = Color("6b4232")
	sb.set_border_width_all(2)
	sb.set_content_margin_all(8)
	_note.size = Vector2(320, 88)
	_note.position = Vector2((W - _note.size.x) * 0.5, 90)
	_note.visible = false
	add_child(_note)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 4)
	_note.add_child(v)
	_note_title = Label.new()
	_note_title.add_theme_font_size_override("font_size", 12)
	_note_title.add_theme_color_override("font_color", Color("8a4a38"))
	v.add_child(_note_title)
	_note_text = Label.new()
	_note_text.add_theme_font_size_override("font_size", 12)
	_note_text.add_theme_color_override("font_color", Color("3a2b2e"))
	_note_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_note_text.custom_minimum_size = Vector2(300, 0)
	v.add_child(_note_text)


func _show_note(title: String, text: String) -> void:
	_note_title.text = "[%s]" % title
	_note_text.text = "\"%s\"" % text
	_note.visible = true
	_note.reset_size()
	_note_t = NOTE_TIME


## 아래 행동 버튼 줄: 정사각 버튼에 픽셀 아이콘, 왼쪽 위에 키 배지, 오른쪽 아래에 개수, 아래에 이름 (사용자 시안 2026-12-17).
## 쓸 수 없을 때는 흐리게. 터치 화면에서는 키 배지를 숨긴다
func _build_buttons() -> void:
	var back := _panel(Color(0.17, 0.12, 0.11, 0.9))
	add_child(back)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	back.add_child(row)
	var acts := {
		"assign": func() -> void: open_assign(_m.nearby_loot()),
		"act": func() -> void: _m.action(),
		"call": func() -> void: _m.recall(),
		"escape": func() -> void: _m.try_escape(),
		"treat": func() -> void: _m.use_treat(),
		"energy": func() -> void: _m.use_energy_bar(),
		"rescue": func() -> void: _m.use_rescue_rope(),
	}
	for k: String in ["assign", "act", "call", "escape", "treat", "energy", "rescue"]:
		row.add_child(_icon_button(k, acts[k]))
	back.reset_size()
	back.position = Vector2(roundf((W - back.size.x) * 0.5), H - back.size.y - 4)   # 화면 아래 가운데


func _icon_button(k: String, cb: Callable) -> Control:
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 1)
	var b := Button.new()
	b.custom_minimum_size = Vector2(30, 30)
	b.focus_mode = Control.FOCUS_NONE
	var normal := StyleBoxFlat.new()
	normal.bg_color = Color("4a3029")
	normal.set_corner_radius_all(3)
	normal.border_color = Color("8a6a58")
	normal.set_border_width_all(1)
	var hover := normal.duplicate()
	hover.bg_color = Color("6b4232")
	for st: String in ["normal", "disabled", "focus"]:
		b.add_theme_stylebox_override(st, normal)
	b.add_theme_stylebox_override("hover", hover)
	b.add_theme_stylebox_override("pressed", hover)
	b.pressed.connect(cb)
	var icon := TextureRect.new()
	icon.texture = load("res://assets/common/ui/hud/%s.png" % BAR_ICONS[k])
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	icon.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	icon.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(icon)
	var key := _key_of("act" if k == "act" else k)
	# 키 배지는 휴대폰에서만 숨긴다 (터치 노트북은 키보드도 있다)
	var phone := OS.has_feature("mobile") or OS.has_feature("web_android") or OS.has_feature("web_ios")
	if key != "" and not phone:
		var badge := PanelContainer.new()
		var bs := StyleBoxFlat.new()
		bs.bg_color = Color("6b4a3c")
		bs.set_corner_radius_all(2)
		bs.border_color = Color("2b1a18")
		bs.set_border_width_all(1)
		bs.set_content_margin_all(0)
		bs.content_margin_left = 2
		bs.content_margin_right = 2
		badge.add_theme_stylebox_override("panel", bs)
		badge.position = Vector2(-3, -4)
		badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var kl := _label(key, 8)
		badge.add_child(kl)
		b.add_child(badge)
	var count := _label("", 8)
	count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	count.position = Vector2(14, 18)
	count.size = Vector2(15, 10)
	count.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(count)
	var name_l := _label(_bar_name(k), 8)
	name_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	name_l.custom_minimum_size = Vector2(30, 0)
	box.add_child(b)
	box.add_child(name_l)
	_buttons[k] = b
	_bar[k] = {"box": box, "name": name_l, "count": count}
	return box


## 그 행동의 첫 키 이름 (입력 설정에서): "E", "Q" …
func _key_of(action: String) -> String:
	if not InputMap.has_action(action):
		return ""
	for ev in InputMap.action_get_events(action):
		if ev is InputEventKey:
			var code: int = ev.physical_keycode if ev.physical_keycode != 0 else ev.keycode
			return OS.get_keycode_string(code)
	return ""


func _bar_name(k: String) -> String:
	if k == "act" and _m and _m.direct_team():
		return I18n.t("hud.bar.drop")
	return I18n.t("hud.bar.%s" % k)


func _build_assign() -> void:
	_assign = _panel(Color(0.14, 0.1, 0.11, 0.95))
	_assign.size = Vector2(340, 180)
	_assign.position = Vector2((W - _assign.size.x) * 0.5, (H - _assign.size.y) * 0.5)
	_assign.mouse_filter = Control.MOUSE_FILTER_STOP
	_assign.visible = false
	add_child(_assign)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 5)
	_assign.add_child(v)
	_assign_labels["title"] = _label("", 14, GOLD)
	v.add_child(_assign_labels["title"])
	_assign_labels["info"] = _label("", 11, DIM)
	v.add_child(_assign_labels["info"])
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 10)
	row.add_child(_button("◀", func() -> void: _assign_step(-1), 40, 32))
	_assign_labels["n"] = _label("", 18)
	_assign_labels["n"].custom_minimum_size = Vector2(90, 0)
	_assign_labels["n"].horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	row.add_child(_assign_labels["n"])
	row.add_child(_button("▶", func() -> void: _assign_step(1), 40, 32))
	v.add_child(row)
	_assign_labels["eta"] = _label("", 11)
	v.add_child(_assign_labels["eta"])
	_assign_labels["err"] = _label("", 10, BAD)
	_assign_labels["err"].autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_assign_labels["err"].custom_minimum_size = Vector2(320, 0)
	v.add_child(_assign_labels["err"])
	var btns := HBoxContainer.new()
	btns.alignment = BoxContainer.ALIGNMENT_CENTER
	btns.add_theme_constant_override("separation", 8)
	_assign_labels["ok"] = _button(I18n.t("hud.btn.assign_enter"), _assign_confirm, 110, 32)
	btns.add_child(_assign_labels["ok"])
	btns.add_child(_button(I18n.t("ui.close"), close_assign, 90, 32))
	v.add_child(btns)


# --- 배정 창 -------------------------------------------------------------------

func is_assign_open() -> bool:
	return _assign.visible


func open_assign(l: Loot) -> void:
	if _m == null or not _m.running:
		return
	if l == null:
		_m.toast(I18n.t("mission.near_item"))
		return
	if _m.direct_team():
		_m.toast(I18n.t("mission.no_assign_direct"))
		return
	_assign_loot = l
	var avail := _m.squad.free_followers().size()
	_assign_n = clampi(l.item.min_carriers, 1, maxi(1, mini(l.item.max_carriers, avail)))
	_assign.visible = true
	_m.input_locked = true
	_m.joystick.set_process_input(false)
	_refresh_assign()


func close_assign() -> void:
	_assign.visible = false
	_assign_loot = null
	if _m and _m.running:
		_m.input_locked = false
		_m.joystick.set_process_input(true)


func _assign_step(d: int) -> void:
	if _assign_loot == null:
		return
	var avail := _m.squad.free_followers().size()
	var hi := maxi(_assign_loot.item.min_carriers, mini(_assign_loot.item.max_carriers, avail))
	_assign_n = clampi(_assign_n + d, _assign_loot.item.min_carriers, hi)
	_refresh_assign()


func _assign_confirm() -> void:
	if _assign_loot == null:
		return
	var l := _assign_loot
	var n := _assign_n
	if _m.assign_error(l, n) != "":
		_refresh_assign()
		return
	close_assign()
	_m.assign_auto(l, n)


func _refresh_assign() -> void:
	var it := _assign_loot.item
	var avail := _m.squad.free_followers().size()
	_assign_labels["title"].text = I18n.t("mission.assign_title", [it.localized_name()])
	_assign_labels["info"].text = I18n.t("hud.assign_info", [it.value, it.carriers_text(), avail])
	_assign_labels["n"].text = I18n.t("hud.carriers_n", [_assign_n])
	var err := _m.assign_error(_assign_loot, _assign_n)
	var eta := _m.eta_for(_assign_loot, _assign_n)
	_assign_labels["eta"].text = I18n.t("hud.speed_eta", [int(it.speed_for(_assign_n) * _m.carry_mult), int(ceil(eta))]) if eta < INF else I18n.t("hud.no_path_eta")
	_assign_labels["err"].text = err
	_assign_labels["ok"].disabled = err != ""


## Mission 이 먼저 물어본다: 배정 창·결과 화면이 입력을 가져가면 true
func handle_input(event: InputEvent) -> bool:
	if _result and _result.visible:
		if event.is_action_pressed("call"):
			_m.restart()
			return true
		if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_N and _m.next_stage():
			_m.to_next()
			return true
		if event.is_action_pressed("confirm") or event.is_action_pressed("act"):
			_m.to_hq()
			return true
		return false
	if not _assign.visible:
		return false
	if event.is_action_pressed("move_left"):
		_assign_step(-1)
	elif event.is_action_pressed("move_right"):
		_assign_step(1)
	elif event.is_action_pressed("confirm") or event.is_action_pressed("assign"):
		_assign_confirm()
	elif event.is_action_pressed("back"):
		close_assign()
	else:
		return event is InputEventKey   # 창이 열린 동안 다른 키는 무시
	return true


# --- 갱신 -------------------------------------------------------------------

func _process(delta: float) -> void:
	_tick_toast(delta)
	if _note.visible:
		_note_t -= delta
		if _note_t <= 0.0 or (_result and _result.visible):
			_note.visible = false
	_update_timer()
	_refresh_t -= delta
	if _refresh_t <= 0.0:
		_refresh_t = 0.1
		_refresh()


## 남은 시간 분:초:1/100초 (매 프레임 갱신)
func _update_timer() -> void:
	if _m == null:
		return
	var t := maxf(_m.time_left, 0.0)
	var sec := ceili(t)
	var text := "%02d:%02d" % [mini(sec / 60, 99), sec % 60]
	if _timer.text != text:
		_timer.text = text
	_timer.add_theme_color_override("font_color", BAD if t <= 30.0 else (WARN if t <= 60.0 else TXT))


func _refresh() -> void:
	if _m == null:
		return
	if _m.seed_run:
		# 해씨 줍기: 모은 해씨 | 대장 볼주머니 (목표 칸은 숨긴다)
		var sr := _m.seed_run
		var bag := sr.pouch_of(_m.squad.leader) if _m.squad.leader else 0
		_value.text = I18n.t("seedrun.hud", [_comma(sr.banked), bag, SeedRun.POUCH_CAP])
		_value.add_theme_color_override("font_color", BAD if bag >= SeedRun.POUCH_CAP else (GOOD if sr.banked > 0 else TXT))
		_obj_panel.visible = false
	else:
		var v := _m.total_value()
		_value.text = I18n.t("hud.value_short", [_comma(v), _comma(_m.stage.bonus_value)])
		_value.add_theme_color_override("font_color", GOOD if v >= _m.stage.bonus_value else TXT)
		_refresh_objective_icons()
	_refresh_crew_faces()
	_place_top_right()
	var sq := _m.squad
	var carrying := 0
	for t2 in _m.teams:
		carrying += t2.members.size()
	_crew.text = I18n.t("hud.crew_line", [sq.in_state(Hamster.State.FREE).size(), carrying, sq.in_state(Hamster.State.WAITING_EXIT).size() + sq.in_state(Hamster.State.RETURNING).size()])
	if _m.bubbles > 0:
		_crew.text += I18n.t("hud.bubbles", [_m.bubbles])
	_refresh_prompt()
	_refresh_buttons()
	_refresh_team_rows()
	if _assign.visible:
		if _assign_loot == null or not _assign_loot.is_free():
			close_assign()
		else:
			_refresh_assign()


func _icon_wrap(tex: Texture2D, tip: String) -> Dictionary:
	var wrap := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(1, 1, 1, 0.07)
	sb.set_corner_radius_all(3)
	sb.set_content_margin_all(2)
	wrap.add_theme_stylebox_override("panel", sb)
	wrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tr := TextureRect.new()
	tr.custom_minimum_size = ICON_SLOT
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tr.texture = tex
	tr.tooltip_text = tip
	wrap.add_child(tr)
	return {"wrap": wrap, "icon": tr}


func _rebuild_objective_icons() -> void:
	for c in _req_box.get_children():
		_req_box.remove_child(c)
		c.queue_free()
	for c in _bonus_flow.get_children():
		_bonus_flow.remove_child(c)
		c.queue_free()
	_req_icons.clear()
	_req_labels.clear()
	_bonus_icons.clear()
	_req_plan = _m.required_item_plan() if _m else []
	_bonus_plan = _m.bonus_item_plan() if _m else []
	for it in _req_plan:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 4)
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_theme_constant_override("separation", 1)
		var slot: Dictionary = _icon_wrap(_silhouette(it.icon) if it.icon else null, I18n.t("hud.item_seed", [it.localized_name(), it.value]))
		row.add_child(slot["wrap"])
		var name := _label("1", 11, TXT)   # 이 칸의 개수 (필수 물건은 칸마다 하나)
		name.size_flags_vertical = Control.SIZE_SHRINK_END
		row.add_child(name)
		_req_box.add_child(row)
		_req_icons.append(slot["icon"])
		_req_labels.append(name)
	for it in _bonus_plan:
		var slot: Dictionary = _icon_wrap(_silhouette(it.icon) if it.icon else null, I18n.t("hud.item_seed", [it.localized_name(), it.value]))
		_bonus_flow.add_child(slot["wrap"])
		_bonus_icons.append(slot["icon"])


func _refresh_objective_icons() -> void:
	var pool: Array = []
	for it in _m.claimed:
		pool.append(it)
	for i in _req_plan.size():
		var want: ItemData = _req_plan[i]
		var idx := _take_from_pool(pool, want.id)
		var tr := _req_icons[i]
		var lb := _req_labels[i]
		if idx >= 0:
			tr.texture = want.icon
			tr.modulate = Color.WHITE
			tr.tooltip_text = I18n.t("hud.item_seed", [want.localized_name(), want.value])
			lb.add_theme_color_override("font_color", GOOD)
		else:
			# 아직 못 찾은 목표는 실루엣만 (이름 풍선도 숨긴다: 모양을 보고 추리)
			tr.texture = _silhouette(want.icon) if want.icon else null
			tr.modulate = Color(1, 1, 1, 0.9)
			tr.tooltip_text = "?"
			lb.add_theme_color_override("font_color", TXT)
	for i in _bonus_plan.size():
		var want2: ItemData = _bonus_plan[i]
		var idx2 := _take_from_pool(pool, want2.id)
		var tr2 := _bonus_icons[i]
		if idx2 >= 0:
			tr2.texture = want2.icon
			tr2.modulate = Color.WHITE
			tr2.tooltip_text = I18n.t("hud.item_seed", [want2.localized_name(), want2.value])
		else:
			tr2.tooltip_text = "?"
			tr2.texture = _silhouette(want2.icon) if want2.icon else null
			tr2.modulate = Color(1, 1, 1, 0.9)


func _take_from_pool(pool: Array, id: String) -> int:
	for i in pool.size():
		if (pool[i] as ItemData).id == id:
			pool.remove_at(i)
			return i
	return -1


func _silhouette(tex: Texture2D) -> Texture2D:
	if tex == null:
		return null
	if _sil_cache.has(tex):
		return _sil_cache[tex]
	var img := tex.get_image()
	if img == null:
		return tex
	img = img.duplicate()
	if img.is_compressed():
		img.decompress()
	for y in img.get_height():
		for x in img.get_width():
			var c := img.get_pixel(x, y)
			img.set_pixel(x, y, SIL_COLOR if c.a > 0.12 else Color(0, 0, 0, 0))
	var out := ImageTexture.create_from_image(img)
	_sil_cache[tex] = out
	return out


func _refresh_prompt() -> void:
	var text := ""
	var d := _m.direct_team()
	if not _m.search.is_empty():
		var sp: SearchSpot = _m.search["spot"]
		var k := _m.search_progress()
		var n := int(round(k * 12.0))
		text = I18n.t("hud.search_bar", [sp.localized_name(), sp.crew, "■".repeat(n), "□".repeat(12 - n), int(k * 100.0)])
	elif d:
		var extra := _m.bundle_candidate()
		var bag := I18n.t("hud.bundle_plus", [_m.bundle.item.localized_name()]) if _m.bundle else ""
		var e_text := I18n.t("hud.stash_named", [extra.item.localized_name()]) if extra else I18n.t("hud.drop_e")
		text = I18n.t("hud.carry_status", [d.loot.item.localized_name() + bag, d.carrier_count(), int(d.speed()), e_text])
	else:
		var l := _m.nearby_loot()
		if l:
			var it := l.item
			var crew := _m.direct_power()
			var line2 := I18n.t("hud.btn.carry_n", [crew]) if crew >= it.min_carriers else I18n.t("hud.direct_short", [crew, it.min_carriers])
			var label := it.localized_name() if l.where == "" else I18n.t("hud.where_fmt", [it.localized_name(), l.where])
			text = I18n.t("hud.auto_line", [label, it.value, it.carriers_text(), int(it.base_speed), int(it.max_speed), line2])
		elif _m.nearby_spot():
			var sp := _m.nearby_spot()
			var have := _m.direct_crew().size()
			text = I18n.t("hud.open_spot", [sp.localized_name(), sp.crew, "%.1f" % _m.search_time(sp), have])
			if have < sp.crew:
				text += I18n.t("mission.power_short")
		elif _m.nearby_note():
			text = I18n.t("hud.note_line", [_m.nearby_note().localized_name()])
		elif _m.leader_in_exit():
			var waiting := _m.squad.in_state(Hamster.State.WAITING_EXIT).size()
			text = I18n.t("hud.exit_safe") + ("" if _m.required_met() else I18n.t("hud.exit_fail_hint"))
			if waiting > 0:
				text += I18n.t("hud.waiting_followers", [waiting])
	_prompt.text = text
	_prompt_panel.visible = text != "" and not _assign.visible and (_result == null or not _result.visible)


func _refresh_buttons() -> void:
	var running := _m.running
	var free := _m.squad.leader and _m.squad.leader.state == Hamster.State.FREE
	var can_act := _m.direct_team() != null or _m.nearby_loot() != null or _m.nearby_spot() != null or _m.nearby_note() != null
	_buttons["act"].disabled = not running or not can_act
	_buttons["assign"].disabled = not running or not free or _m.nearby_loot() == null
	_buttons["call"].disabled = not running or (_m.squad.in_state(Hamster.State.WAITING_EXIT).is_empty() and _m.squad.in_state(Hamster.State.HIDING).is_empty())
	_buttons["escape"].disabled = not running or not _m.leader_in_exit() or _m.direct_team() != null
	_buttons["treat"].disabled = not running or _m.treats <= 0 or _m.cat == null
	_buttons["energy"].disabled = not running or _m.energy_bars <= 0
	_buttons["rescue"].disabled = not running or _m.ropes <= 0 or _m.rope_used or _m.rescuable() == null
	_bar["act"]["name"].text = _bar_name("act")
	_bar["treat"]["count"].text = str(_m.treats)
	_bar["rescue"]["count"].text = str(_m.ropes)
	# 에너지바: 효과 중엔 남은 초, 아니면 개수
	_bar["energy"]["count"].text = "%ds" % ceili(_m.energy_t) if _m.energy_t > 0.0 else str(_m.energy_bars)
	for k: String in _bar:
		_bar[k]["box"].modulate.a = 0.5 if _buttons[k].disabled else 1.0


func _rebuild_teams() -> void:
	for c in _teams.get_children():
		c.queue_free()
	for t in _m.teams:
		var row := _panel(BG_SOFT)
		row.custom_minimum_size = Vector2(176, 0)
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 4)
		row.add_child(h)
		var l := _label("", 10)
		l.custom_minimum_size = Vector2(118, 0)
		l.name = "Info"
		h.add_child(l)
		if not t.is_direct():
			var b := _button(I18n.t("hud.btn.cancel"), func() -> void: _m.cancel_team(t), 44, 24)
			b.add_theme_font_size_override("font_size", 10)
			h.add_child(b)
		row.set_meta("team", t)
		_teams.add_child(row)
	_refresh_team_rows()


func _refresh_team_rows() -> void:
	for row in _teams.get_children():
		if not row.has_meta("team"):
			continue
		var t: CarryTeam = row.get_meta("team")
		var info: Label = row.find_child("Info", true, false)
		if info:
			var kind := I18n.t("hud.direct") if t.is_direct() else I18n.t("hud.auto")
			info.text = I18n.t("hud.team_row", [kind, t.loot.item.localized_name(), I18n.t("hud.carriers_n", [t.carrier_count()]), t.status_text()])


# --- 안내 문구 -------------------------------------------------------------------

func _on_message(text: String) -> void:
	_toast_queue.append(text)
	if _toast_queue.size() > 3:
		_toast_queue.pop_front()
	if not _toast_panel.visible:
		_next_toast()


func _next_toast() -> void:
	if _toast_queue.is_empty():
		_toast_panel.visible = false
		return
	_toast.text = _toast_queue.pop_front()
	_toast_panel.visible = true
	_toast_panel.reset_size()
	_toast_t = 2.4


func _tick_toast(delta: float) -> void:
	if not _toast_panel.visible:
		return
	_toast_t -= delta
	if _toast_t <= 0.0:
		_next_toast()


# --- 결과 화면 (픽셀 점수판 · 프로젝트 갈색 톤) --------------------------------

const RESULT_BG := Color("2a1d1a")
const RESULT_FRAME := Color("c9a06a")
const RESULT_FRAME_DARK := Color("5a4030")
const RESULT_INNER := Color("3a2822")
const RESULT_ROW := Color("241814")
const RESULT_HQ := Color("d4a84a")
const RESULT_STAR_ON := "res://assets/common/ui/hud/result_star_on.png"
const RESULT_STAR_OFF := "res://assets/common/ui/hud/result_star_off.png"
const RESULT_CHECK := "res://assets/common/ui/hud/result_check.png"
const RESULT_CROSS := "res://assets/common/ui/hud/result_cross.png"
const RESULT_SPARK := "res://assets/common/ui/hud/result_spark.png"
const RESULT_FRAME_9 := "res://assets/common/ui/hud/result_frame_9.png"
const SEED_TEX := "res://assets/common/items/sunflower_seed.png"
const ESCAPE_TEX := "res://assets/common/ui/hud/escape.png"


## 각진 픽셀 패널 (둥근 모서리 없음)
func _result_box(bg: Color, border: Color, radius := 0, margin := 8, border_w := 2) -> PanelContainer:
	var p := PanelContainer.new()
	p.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.set_corner_radius_all(radius)
	sb.set_content_margin_all(margin)
	sb.border_color = border
	sb.set_border_width_all(border_w)
	sb.anti_aliasing = false
	sb.shadow_size = 0
	p.add_theme_stylebox_override("panel", sb)
	p.mouse_filter = Control.MOUSE_FILTER_STOP
	return p


## 겉 테두리: 9-slice 픽셀 나무 프레임 (모서리 장식 포함)
func _result_pixel_frame(margin := 10) -> PanelContainer:
	var p := PanelContainer.new()
	p.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var sb := StyleBoxTexture.new()
	sb.texture = load(RESULT_FRAME_9)
	sb.texture_margin_left = 16
	sb.texture_margin_right = 16
	sb.texture_margin_top = 16
	sb.texture_margin_bottom = 16
	sb.content_margin_left = margin
	sb.content_margin_right = margin
	sb.content_margin_top = margin
	sb.content_margin_bottom = margin
	sb.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	sb.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	p.add_theme_stylebox_override("panel", sb)
	p.mouse_filter = Control.MOUSE_FILTER_STOP
	return p


func _result_btn(text: String, cb: Callable, w: float, h: float, bg: Color, fg: Color = TXT) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(w, h)
	b.focus_mode = Control.FOCUS_NONE
	b.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	b.add_theme_font_size_override("font_size", 11)
	var n := StyleBoxFlat.new()
	n.bg_color = bg
	n.set_corner_radius_all(0)
	n.border_color = Color("1e1210")
	n.set_border_width_all(2)
	n.anti_aliasing = false
	n.content_margin_left = 6
	n.content_margin_right = 6
	var hv := n.duplicate()
	hv.bg_color = bg.lightened(0.10)
	hv.border_color = RESULT_FRAME
	b.add_theme_stylebox_override("normal", n)
	b.add_theme_stylebox_override("hover", hv)
	b.add_theme_stylebox_override("pressed", hv)
	b.add_theme_color_override("font_color", fg)
	b.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.08))
	b.add_theme_constant_override("outline_size", 2)
	b.pressed.connect(cb)
	return b


func _result_tex(path: String, box: Vector2) -> TextureRect:
	var tr := TextureRect.new()
	if path != "" and ResourceLoader.exists(path):
		tr.texture = load(path)
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.custom_minimum_size = box
	tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return tr


func _result_star(filled: bool) -> TextureRect:
	return _result_tex(RESULT_STAR_ON if filled else RESULT_STAR_OFF, Vector2(32, 32))


func _result_check_row(ok: bool, icon: TextureRect, text: String) -> PanelContainer:
	var wrap := _result_box(RESULT_ROW, Color("1e1210"), 0, 4, 2)
	wrap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	wrap.add_child(row)
	row.add_child(_result_tex(RESULT_CHECK if ok else RESULT_CROSS, Vector2(18, 18)))
	if icon:
		row.add_child(icon)
	var lab := _label(text, 11, TXT if ok else DIM)
	lab.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(lab)
	return wrap


func _result_title_row(success: bool) -> Control:
	var wrap := Control.new()
	wrap.custom_minimum_size = Vector2(280, 36)
	wrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var title := _label(I18n.t("result.success") if success else I18n.t("result.fail"), 22, GOOD if success else BAD)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	title.add_theme_constant_override("outline_size", 6)
	title.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	wrap.add_child(title)
	if success:
		for pos: Vector2 in [Vector2(8, 4), Vector2(258, 6), Vector2(24, 22), Vector2(246, 20)]:
			var sp := _result_tex(RESULT_SPARK, Vector2(12, 12))
			sp.position = pos
			wrap.add_child(sp)
	return wrap


func _show_result(r: MissionResult) -> void:
	close_assign()
	_prompt_panel.visible = false
	_m.joystick.set_process_input(false)
	_result = Control.new()
	_result.set_anchors_preset(Control.PRESET_FULL_RECT)
	_result.mouse_filter = Control.MOUSE_FILTER_STOP
	_result.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(_result)
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.62)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	_result.add_child(dim)
	# 겉: 9-slice 픽셀 나무 테두리
	var outer := _result_pixel_frame(12)
	outer.custom_minimum_size = Vector2(328, 0)
	_result.add_child(outer)
	var card := _result_box(RESULT_BG, Color("1e1210"), 0, 8, 2)
	outer.add_child(card)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	card.add_child(v)
	if _m.seed_run:
		_seed_run_result(outer, v)
		return
	v.add_child(_result_title_row(r.success))
	# 별 3개 (픽셀)
	var stars := HBoxContainer.new()
	stars.alignment = BoxContainer.ALIGNMENT_CENTER
	stars.add_theme_constant_override("separation", 8)
	for i in 3:
		stars.add_child(_result_star(i < r.stars))
	v.add_child(stars)
	if not r.success:
		var reason := _label(r.reason_text(), 11, DIM)
		reason.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(reason)
	# 체크리스트
	var checklist := _result_box(RESULT_INNER, Color("1e1210"), 0, 6, 2)
	checklist.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_child(checklist)
	var cl := VBoxContainer.new()
	cl.add_theme_constant_override("separation", 4)
	checklist.add_child(cl)
	# 필수 물건마다 한 줄: ✔ 주전자 1/1, ✘ 이불 0/1
	for rid: String in _m.stage.required:
		var it := _m.item(rid)
		var need := int(_m.stage.required[rid])
		var got := mini(_m.claimed_count(rid), need)
		var req_icon: TextureRect = null
		if it and it.icon:
			req_icon = _result_tex("", Vector2(20, 20))
			req_icon.texture = it.icon
		cl.add_child(_result_check_row(got >= need, req_icon, I18n.t("result.required_item", [it.localized_name(), got, need])))
	cl.add_child(_result_check_row(r.bonus_met, _result_tex(SEED_TEX, Vector2(16, 20)), I18n.t("result.seeds_goal", [_comma(_m.stage.bonus_value)])))
	cl.add_child(_result_check_row(r.safe_escape, _result_tex(ESCAPE_TEX, Vector2(20, 20)), I18n.t("result.safe_escape")))
	# 해씨 보상
	var pay := _result_box(RESULT_ROW, RESULT_FRAME_DARK, 0, 8, 2)
	pay.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_child(pay)
	var pay_v := VBoxContainer.new()
	pay_v.add_theme_constant_override("separation", 2)
	pay.add_child(pay_v)
	var pay_row := HBoxContainer.new()
	pay_row.alignment = BoxContainer.ALIGNMENT_CENTER
	pay_row.add_theme_constant_override("separation", 8)
	pay_v.add_child(pay_row)
	pay_row.add_child(_result_tex(SEED_TEX, Vector2(24, 28)))
	var gained := 0
	if _m.campaign and not _m.report.is_empty():
		gained = int(_m.report["total"])
	else:
		gained = r.total_value
	var gain_l := _label(I18n.t("result.seeds_plus", [_comma(gained)]), 18, GOLD)
	gain_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	gain_l.add_theme_constant_override("outline_size", 4)
	pay_row.add_child(gain_l)
	if _m.campaign and not _m.report.is_empty():
		var tot := _label(I18n.t("result.seeds_owned", [_comma(Profile.seeds)]), 11, DIM)
		tot.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		pay_v.add_child(tot)
		for line: Array in _m.report["lines"]:
			if line[0] != I18n.t("settle.sale"):
				var extra := _label(I18n.t("result.extra_line", [line[0], _comma(int(line[1]))]), 10, GOOD)
				extra.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
				pay_v.add_child(extra)
		var ri := int(_m.report.get("rank_up", -1))
		if ri >= 0:
			var rk: Array = Settlement.rank_entry(ri)
			var up := _label(I18n.t("result.rank_up", [rk[0], rk[1], rk[2]]), 11, GOLD)
			up.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			pay_v.add_child(up)
	# 버튼
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 6)
	v.add_child(row)
	if _m.campaign:
		var nx := _m.next_stage() if r.success else null
		if nx:
			var short := Profile.crew_size() < Profile.needed_crew(nx)
			if short:
				row.add_child(_result_btn(I18n.t("result.need_crew", [Profile.needed_crew(nx)]), func() -> void: _m.to_hq(), 118, 32, Color("5a4030")))
			else:
				row.add_child(_result_btn(I18n.t("ui.next_fmt", [nx.localized_name()]), func() -> void: _m.to_next(), 118, 32, Color("5a4030")))
		row.add_child(_result_btn(I18n.t("result.retry"), func() -> void: _m.restart(), 90, 32, Color("6b4232")))
		row.add_child(_result_btn(I18n.t("result.hq"), func() -> void: _m.to_hq(), 90, 32, RESULT_HQ, Color("2a1d1a")))
	else:
		row.add_child(_result_btn(I18n.t("ui.retry"), func() -> void: _m.restart(), 140, 32, Color("6b4232")))
	outer.reset_size()
	var sz := outer.get_combined_minimum_size()
	outer.size = Vector2(maxi(324, int(sz.x)), int(sz.y))
	outer.position = Vector2(floor((W - outer.size.x) * 0.5), floor(maxf(6.0, (H - outer.size.y) * 0.5)))


## 해씨 줍기 결과: 모은 해씨 → 받은 해씨 (또는 연습), 놓고 온 볼주머니
func _seed_run_result(outer: PanelContainer, v: VBoxContainer) -> void:
	var rep: Dictionary = _m.report
	var banked := int(rep.get("banked", _m.seed_run.banked))
	var center := func(l: Label) -> Label:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
		return l
	center.call(_label(I18n.t("seedrun.result_title"), 20, GOLD))
	center.call(_label(I18n.t("seedrun.result_banked", [_comma(banked)]), 14, TXT))
	if bool(rep.get("practice", false)):
		center.call(_label(I18n.t("seedrun.result_practice"), 11, DIM))
	elif _m.campaign:
		center.call(_label(I18n.t("seedrun.result_paid", [_comma(int(rep.get("total", 0))), _comma(Profile.seeds)]), 14, GOLD))
		if bool(rep.get("capped", false)):
			center.call(_label(I18n.t("seedrun.result_capped", [_comma(Profile.SEED_RUN_CAP)]), 11, DIM))
	var left := int(rep.get("carried_lost", 0))
	if left > 0:
		center.call(_label(I18n.t("seedrun.result_left", [left]), 11, DIM))
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 6)
	row.add_child(_result_btn(I18n.t("result.retry"), func() -> void: _m.restart(), 90, 32, Color("6b4232")))
	row.add_child(_result_btn(I18n.t("result.hq"), func() -> void: _m.to_hq(), 90, 32, RESULT_HQ, Color("2a1d1a")))
	v.add_child(row)
	outer.reset_size()
	var sz := outer.get_combined_minimum_size()
	outer.size = Vector2(maxi(300, int(sz.x)), int(sz.y))
	outer.position = Vector2(floor((W - outer.size.x) * 0.5), floor(maxf(6.0, (H - outer.size.y) * 0.5)))


static func _comma(n: int) -> String:
	var s := str(absi(n))
	var out := ""
	while s.length() > 3:
		out = "," + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	return ("-" if n < 0 else "") + s + out


func _on_lang() -> void:
	if _m == null:
		return
	_stage.text = "%s | %s" % [_m.stage.localized_place(), _m.stage.localized_name()]
	if _must_label:
		_must_label.text = I18n.t("hud.target")
	if _bonus_label:
		_bonus_label.text = I18n.t("hud.bonus")
	_rebuild_objective_icons()
	_refresh()
