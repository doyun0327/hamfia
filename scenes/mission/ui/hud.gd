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

var _timer: Control
## 타이머 글자 칸 (분 : 초초 : 1/100 두 자리). 글자마다 폭을 고정해 숫자가 바뀌어도 좌우로 튀지 않는다
var _timer_cells: Array[Label] = []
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
var _req_box: VBoxContainer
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


func _build_top() -> void:
	var p := _panel()
	p.position = Vector2(4, 4)
	p.size = Vector2(W - 8, 28)
	add_child(p)
	var box := Control.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_child(box)
	_stage = _label("", 10, DIM)
	_stage.position = Vector2(4, 2)
	box.add_child(_stage)
	_value = _label("", 11)
	_value.position = Vector2(200, 2)
	box.add_child(_value)
	_crew = _label("", 10, DIM)
	_crew.position = Vector2(W - 280, 4)
	_crew.size = Vector2(160, 14)
	_crew.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	box.add_child(_crew)
	_timer = Control.new()
	_timer.position = Vector2(W - 96, 0)
	_timer.size = Vector2(76, 22)
	_timer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(_timer)
	# 칸 폭: 숫자 10px, 쌍점 5px. 1/100초 두 자리는 작게(12px)·흐리게, 아래쪽을 맞춘다
	var x := 76.0
	var cells: Array = [[9.0, 12, 1], [9.0, 12, 1], [5.0, 16, 0], [10.0, 16, 0], [10.0, 16, 0], [5.0, 16, 0], [10.0, 16, 0]]
	for spec: Array in cells:
		x -= float(spec[0])
	for i in cells.size():
		var spec: Array = cells[cells.size() - 1 - i]
		var l := _label("", int(spec[1]), TXT)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
		l.size = Vector2(float(spec[0]), 20)
		l.position = Vector2(x, 0)
		if int(spec[2]) == 1:
			l.modulate = Color(1, 1, 1, 0.7)
		_timer.add_child(l)
		_timer_cells.append(l)
		x += float(spec[0])


func _build_objectives() -> void:
	_obj_panel = _panel(BG_SOFT)
	_obj_panel.position = Vector2(4, 36)
	_obj_panel.custom_minimum_size = Vector2(118, 0)
	add_child(_obj_panel)
	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 4)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_obj_panel.add_child(root)
	_must_label = _label(I18n.t("hud.must"), 10, GOLD)
	root.add_child(_must_label)
	_req_box = VBoxContainer.new()
	_req_box.add_theme_constant_override("separation", 2)
	_req_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_req_box)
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


func _build_buttons() -> void:
	var row := HBoxContainer.new()
	row.position = Vector2(W - 556, H - 44)
	row.add_theme_constant_override("separation", 4)
	add_child(row)
	_buttons["act"] = _button(I18n.t("hud.btn.action"), func() -> void: _m.action(), 88, 36)
	_buttons["assign"] = _button(I18n.t("hud.btn.assign"), func() -> void: open_assign(_m.nearby_loot()), 88, 36)
	_buttons["call"] = _button(I18n.t("hud.btn.call"), func() -> void: _m.recall(), 88, 36)
	_buttons["escape"] = _button(I18n.t("hud.btn.escape"), func() -> void: _m.try_escape(), 88, 36)
	_buttons["treat"] = _button(I18n.t("hud.btn.treat0"), func() -> void: _m.use_treat(), 88, 36)
	_buttons["energy"] = _button(I18n.t("hud.btn.energy0"), func() -> void: _m.use_energy_bar(), 88, 36)
	for k: String in ["act", "assign", "call", "escape", "treat", "energy"]:
		row.add_child(_buttons[k])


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
	var cs := int(t * 100.0)
	var text := "%d:%02d:%02d" % [mini(cs / 6000, 9), cs / 100 % 60, cs % 100]
	var col := BAD if t <= 30.0 else (WARN if t <= 60.0 else TXT)
	for i in _timer_cells.size():
		var l := _timer_cells[i]
		var ch := text[i] if i < text.length() else ""
		if l.text != ch:
			l.text = ch
		l.add_theme_color_override("font_color", col)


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
		_value.text = I18n.t("hud.value_goal", [_comma(v), _comma(_m.stage.bonus_value)])
		_value.add_theme_color_override("font_color", GOOD if v >= _m.stage.bonus_value else TXT)
		_refresh_objective_icons()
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
		var slot: Dictionary = _icon_wrap(_silhouette(it.icon) if it.icon else null, I18n.t("hud.item_seed", [it.localized_name(), it.value]))
		row.add_child(slot["wrap"])
		var name := _label(it.localized_name(), 11, TXT)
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
			lb.add_theme_color_override("font_color", GOOD)
		else:
			tr.texture = _silhouette(want.icon) if want.icon else null
			tr.modulate = Color(1, 1, 1, 0.9)
			lb.add_theme_color_override("font_color", TXT)
	for i in _bonus_plan.size():
		var want2: ItemData = _bonus_plan[i]
		var idx2 := _take_from_pool(pool, want2.id)
		var tr2 := _bonus_icons[i]
		if idx2 >= 0:
			tr2.texture = want2.icon
			tr2.modulate = Color.WHITE
		else:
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
	_buttons["act"].text = I18n.t("hud.btn.drop") if _m.direct_team() else I18n.t("hud.btn.action")
	_buttons["assign"].disabled = not running or not free or _m.nearby_loot() == null
	_buttons["call"].disabled = not running or (_m.squad.in_state(Hamster.State.WAITING_EXIT).is_empty() and _m.squad.in_state(Hamster.State.HIDING).is_empty())
	_buttons["escape"].disabled = not running or not _m.leader_in_exit() or _m.direct_team() != null
	_buttons["treat"].text = I18n.t("hud.btn.treat", [_m.treats])
	_buttons["treat"].disabled = not running or _m.treats <= 0 or _m.cat == null
	# 효과 중엔 남은 시간, 아니면 개수
	_buttons["energy"].text = I18n.t("hud.btn.energy_cd", [ceili(_m.energy_t)]) if _m.energy_t > 0.0 else I18n.t("hud.btn.energy", [_m.energy_bars])
	_buttons["energy"].disabled = not running or _m.energy_bars <= 0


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


# --- 결과 화면 -------------------------------------------------------------------

func _show_result(r: MissionResult) -> void:
	close_assign()
	_prompt_panel.visible = false
	_m.joystick.set_process_input(false)
	_result = Control.new()
	_result.set_anchors_preset(Control.PRESET_FULL_RECT)
	_result.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_result)
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.55)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	_result.add_child(dim)
	var p := _panel(Color(0.16, 0.11, 0.12, 0.97))
	p.size = Vector2(360, 200)
	p.position = Vector2((W - p.size.x) * 0.5, (H - p.size.y) * 0.5)
	_result.add_child(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	p.add_child(v)
	if _m.seed_run:
		_seed_run_result(p, v)
		return
	var title := _label(I18n.t("result.success") if r.success else I18n.t("result.fail"), 22, GOOD if r.success else BAD)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(title)
	var stars := _label("★".repeat(r.stars) + "☆".repeat(3 - r.stars), 26, GOLD)
	stars.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(stars)
	# 실패했을 때만 이유를 적는다 (성공이면 별 조건 체크로 충분)
	if not r.success:
		var reason := _label(r.reason_text(), 11, DIM)
		reason.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(reason)
	# 별 조건 3개를 한 줄에: 필수 목표 / 추가 수익 / 전원 탈출
	var checks := HBoxContainer.new()
	checks.alignment = BoxContainer.ALIGNMENT_CENTER
	checks.add_theme_constant_override("separation", 14)
	for c: Array in [
		[r.required_met, _m.required_text(), BAD],
		[r.bonus_met, I18n.t("result.seeds_goal", [_comma(_m.stage.bonus_value)]), DIM],
		[r.safe_escape, I18n.t("result.safe_escape"), DIM],
	]:
		checks.add_child(_label("%s %s" % ["✔" if c[0] else "✘", c[1]], 11, GOOD if c[0] else c[2]))
	v.add_child(checks)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 8)
	if _m.campaign and not _m.report.is_empty():
		# 해바라기씨 정산 한 줄 (본부 영입·상점에 쓴다). 최초 클리어 보상은 받은 판에만
		var money := _label(I18n.t("result.total_fmt", [_comma(int(_m.report["total"])), _comma(Profile.seeds)]), 14, GOLD)
		money.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(money)
		for line: Array in _m.report["lines"]:
			if line[0] != I18n.t("settle.sale"):
				var extra := _label(I18n.t("result.extra_line", [line[0], _comma(int(line[1]))]), 11, GOOD)
				extra.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
				v.add_child(extra)
		var ri := int(_m.report.get("rank_up", -1))
		if ri >= 0:
			var rk: Array = Settlement.rank_entry(ri)   # [등급, 명칭, 본부 모습] (I18n)
			var up := _label(I18n.t("result.rank_up", [rk[0], rk[1], rk[2]]), 12, GOLD)
			up.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			v.add_child(up)
		var fresh: Array = _m.report.get("codex_new", [])
		if not fresh.is_empty():
			var names: PackedStringArray = []
			for id: String in fresh:
				names.append(_m.item(id).localized_name())
			var cx := _label(I18n.t("result.codex_new", [", ".join(names)]), 11, DIM)
			cx.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			v.add_child(cx)
		var nx := _m.next_stage() if r.success else null
		if nx:
			var short := Profile.crew_size() < Profile.needed_crew(nx)
			var label := I18n.t("ui.next_fmt", [nx.localized_name()]) if not short else I18n.t("result.need_crew", [Profile.needed_crew(nx)])
			var nb := _button(label, func() -> void: _m.to_next(), 150, 32)
			row.add_child(nb)
		row.add_child(_button(I18n.t("ui.hq"), func() -> void: _m.to_hq(), 120, 32))
		row.add_child(_button(I18n.t("ui.retry_r"), func() -> void: _m.restart(), 120, 32))
	else:
		var earned := _label(I18n.t("result.sale_line", [_comma(r.total_value)]), 14, GOLD)
		earned.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(earned)
		row.add_child(_button(I18n.t("ui.retry"), func() -> void: _m.restart(), 160, 36))
	v.add_child(row)
	# 줄 수에 맞춰 크기를 다시 잡고 화면 가운데로
	p.size = Vector2(p.size.x, 0)
	p.reset_size()
	p.position = Vector2((W - p.size.x) * 0.5, maxf(4.0, (H - p.size.y) * 0.5))


## 해씨 줍기 결과: 모은 해씨 → 받은 해씨 (또는 연습), 놓고 온 볼주머니
func _seed_run_result(p: PanelContainer, v: VBoxContainer) -> void:
	var rep: Dictionary = _m.report
	var banked := int(rep.get("banked", _m.seed_run.banked))
	var center := func(l: Label) -> Label:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
		return l
	center.call(_label(I18n.t("seedrun.result_title"), 22, GOLD))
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
	row.add_theme_constant_override("separation", 8)
	row.add_child(_button(I18n.t("ui.hq"), func() -> void: _m.to_hq(), 120, 32))
	row.add_child(_button(I18n.t("ui.retry_r"), func() -> void: _m.restart(), 120, 32))
	v.add_child(row)
	p.size = Vector2(p.size.x, 0)
	p.reset_size()
	p.position = Vector2((W - p.size.x) * 0.5, maxf(4.0, (H - p.size.y) * 0.5))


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
		_must_label.text = I18n.t("hud.must")
	if _bonus_label:
		_bonus_label.text = I18n.t("hud.bonus")
	_rebuild_objective_icons()
	_refresh()
