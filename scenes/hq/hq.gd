class_name HQ
extends Control
## 도적단 본부 (계획서 §3.5): 작전 고르기 · 동료 영입/숙소 · 장비 상점.
## 규칙(값·조건)은 Profile 이 갖고 있고, 여기서는 보여 주고 버튼만 누른다.
## 640×360 화면 기준.

signal start_stage(stage: StageData)
signal back_to_menu

const W := 640.0
const H := 360.0
const BG := Color("2a1d1a")
const BOX := Color("c9a06a")        # 종이상자 본부
const BOX_DARK := Color("9a7246")
const PANEL := Color(0.16, 0.11, 0.10, 0.92)
const TXT := Color("fbf3e6")
const DIM := Color("c9b9a6")
const GOOD := Color("9be08a")
const BAD := Color("ff8a7a")
const GOLD := Color("f7d26a")

## 도적단 등급별 본부 그림 (D31). 지금은 F(종이상자)만
const RANK_ART := {"F": "res://assets/hq/hq_rank_f.png"}
const ICONS := "res://assets/hq/shop_icons.png"
const ICON_INDEX := {"shoes": 0, "gloves": 1, "teeth": 2, "flashlight": 3, "cart": 4, "treat": 5}

const ROOM_LABELS := {"entrance": "현관", "hall": "복도", "bedroom": "침실", "bathroom": "화장실", "living": "거실", "kitchen": "주방", "study": "서재"}

var tab := "ops"
var _font: Font
var _seeds: Label
var _crew_label: Label
var _crew_box: HBoxContainer
var _stats: Label
var _content: VBoxContainer
var _toast: Label
var _toast_t := 0.0
var _tabs := {}
var _reset_armed := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_font = _make_font()
	var th := Theme.new()
	th.default_font = _font
	th.default_font_size = 11
	theme = th
	_build()
	Profile.changed.connect(_refresh)
	_refresh()


func _make_font() -> Font:
	for p in ["res://assets/fonts/ui_font.ttf", "res://assets/fonts/ui_font.otf"]:
		if ResourceLoader.exists(p):
			return load(p)
	var sf := SystemFont.new()
	sf.font_names = PackedStringArray(["Malgun Gothic", "Apple SD Gothic Neo", "Noto Sans CJK KR", "NanumGothic", "sans-serif"])
	return sf


# --- 만들기 -------------------------------------------------------------------

func _label(text: String, size := 11, color := TXT) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


func _panel(color := PANEL) -> PanelContainer:
	var p := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = color
	sb.set_corner_radius_all(5)
	sb.set_content_margin_all(6)
	sb.border_color = Color("2b1a18")
	sb.set_border_width_all(2)
	p.add_theme_stylebox_override("panel", sb)
	return p


func _button(text: String, cb: Callable, w := 90.0, h := 26.0, color := Color("6b4232")) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(w, h)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 11)
	var n := StyleBoxFlat.new()
	n.bg_color = color
	n.set_corner_radius_all(5)
	n.border_color = Color("2b1a18")
	n.set_border_width_all(2)
	var hv := n.duplicate()
	hv.bg_color = color.lightened(0.15)
	var dis := n.duplicate()
	dis.bg_color = Color(0.28, 0.22, 0.21, 0.8)
	b.add_theme_stylebox_override("normal", n)
	b.add_theme_stylebox_override("hover", hv)
	b.add_theme_stylebox_override("pressed", hv)
	b.add_theme_stylebox_override("disabled", dis)
	b.add_theme_color_override("font_color", TXT)
	b.add_theme_color_override("font_disabled_color", Color(1, 1, 1, 0.4))
	b.pressed.connect(cb)
	return b


func _build() -> void:
	var bg := ColorRect.new()
	bg.color = BG
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	# 위: 제목 + 해바라기씨
	var top := _panel(BOX)
	top.position = Vector2(6, 4)
	top.size = Vector2(W - 12, 30)
	add_child(top)
	var th := HBoxContainer.new()
	top.add_child(th)
	var title := _label("햄찌 도적단 본부  |  종이상자 (등급 F)", 13, Color("3a2b2e"))
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	th.add_child(title)
	_seeds = _label("", 13, Color("3a2b2e"))
	th.add_child(_seeds)
	# 왼쪽: 도적단
	var left := _panel()
	left.position = Vector2(6, 40)
	left.size = Vector2(190, H - 46)
	add_child(left)
	var lv := VBoxContainer.new()
	lv.add_theme_constant_override("separation", 6)
	left.add_child(lv)
	lv.add_child(_label("우리 도적단", 12, GOLD))
	# 본부 그림 (등급 F: 종이상자) + 그 앞에 선 도적단
	var art := Control.new()
	art.custom_minimum_size = Vector2(176, 104)
	lv.add_child(art)
	var box := TextureRect.new()
	box.texture = load(RANK_ART["F"])
	box.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	box.position = Vector2(4, 0)
	art.add_child(box)
	_crew_box = HBoxContainer.new()
	_crew_box.add_theme_constant_override("separation", -14)
	_crew_box.position = Vector2(4, 70)
	art.add_child(_crew_box)
	_crew_label = _label("")
	_crew_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_crew_label.custom_minimum_size = Vector2(176, 0)
	lv.add_child(_crew_label)
	_stats = _label("", 10, DIM)
	_stats.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_stats.custom_minimum_size = Vector2(176, 0)
	lv.add_child(_stats)
	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	lv.add_child(spacer)
	var lb := HBoxContainer.new()
	lb.add_theme_constant_override("separation", 4)
	lb.add_child(_button("메뉴로", func() -> void: back_to_menu.emit(), 70, 24))
	_tabs["reset"] = _button("처음부터", _on_reset, 90, 24, Color("5a3434"))
	lb.add_child(_tabs["reset"])
	lv.add_child(lb)
	# 오른쪽: 탭 + 내용
	var tabs := HBoxContainer.new()
	tabs.position = Vector2(204, 40)
	tabs.add_theme_constant_override("separation", 4)
	add_child(tabs)
	for t: Array in [["ops", "작전실"], ["crew", "동료 영입"], ["shop", "장비 상점"]]:
		var key: String = t[0]
		_tabs[key] = _button(t[1], func() -> void: _set_tab(key), 100, 26)
		tabs.add_child(_tabs[key])
	var right := _panel()
	right.position = Vector2(204, 70)
	right.size = Vector2(W - 210, H - 96)
	add_child(right)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	right.add_child(scroll)
	_content = VBoxContainer.new()
	_content.add_theme_constant_override("separation", 6)
	_content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_content)
	_toast = _label("", 11, GOLD)
	_toast.position = Vector2(206, H - 22)
	_toast.size = Vector2(W - 212, 18)
	add_child(_toast)


func _set_tab(t: String) -> void:
	tab = t
	_refresh()


func _process(delta: float) -> void:
	if _toast_t > 0.0:
		_toast_t -= delta
		if _toast_t <= 0.0:
			_toast.text = ""


func toast(text: String) -> void:
	_toast.text = text
	_toast_t = 3.0


# --- 갱신 -------------------------------------------------------------------

func _refresh() -> void:
	_seeds.text = "해바라기씨  %s해씨" % _comma(Profile.seeds)
	_crew_label.text = "도적단 %d마리  |  숙소 LV.%d (최대 %d마리)" % [Profile.crew_size(), Profile.dorm_level, Profile.capacity()]
	_stats.text = "이동 속도 x%.2f\n운반 속도 x%.2f\n여는 시간 x%.2f" % [Profile.speed_mult(), Profile.carry_mult(), Profile.search_mult()]
	for c in _crew_box.get_children():
		c.queue_free()
	_crew_box.add_child(_hamster_icon("leader"))
	var shown := 0
	for look in Profile.recruits:
		if shown >= 7:
			break
		_crew_box.add_child(_hamster_icon(look))
		shown += 1
	if Profile.recruits.size() > shown:
		_crew_box.add_child(_label(" +%d" % (Profile.recruits.size() - shown), 11, GOLD))
	for k: String in ["ops", "crew", "shop"]:
		_tabs[k].modulate = Color.WHITE if tab == k else Color(1, 1, 1, 0.6)
	for c in _content.get_children():
		c.queue_free()
	match tab:
		"ops":
			_build_ops()
		"crew":
			_build_crew()
		"shop":
			_build_shop()


## 4방향 시트의 정면 대기 프레임
func _hamster_icon(look: String) -> TextureRect:
	var at := AtlasTexture.new()
	at.atlas = HamsterLook.sheet_for(look)
	at.region = Rect2(4 * 32, 0, 32, 32)
	var tr := TextureRect.new()
	tr.texture = at
	tr.custom_minimum_size = Vector2(32, 32)
	tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	return tr


## 상점 아이콘 (16px 그림을 2배로)
func _shop_icon(id: String) -> TextureRect:
	var at := AtlasTexture.new()
	at.atlas = load(ICONS)
	at.region = Rect2(int(ICON_INDEX.get(id, 0)) * 16, 0, 16, 16)
	var tr := TextureRect.new()
	tr.texture = at
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.custom_minimum_size = Vector2(32, 32)
	tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	return tr


func _row() -> PanelContainer:
	var p := _panel(Color(0.24, 0.17, 0.15, 0.95))
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_content.add_child(p)
	return p


## 열린 구역 안내: "현관, 복도, 침실 (새로 열림: 화장실)"
func _rooms_text(st: StageData, prev: StageData) -> String:
	if st.open_rooms.is_empty():
		var t := "집 전체"
		if prev and not prev.open_rooms.is_empty():
			var added: PackedStringArray = []
			for r: String in ROOM_LABELS:
				if not prev.open_rooms.has(r):
					added.append(ROOM_LABELS[r])
			t += " (새로 열림: %s)" % ", ".join(added)
		return t
	var names: PackedStringArray = []
	var fresh: PackedStringArray = []
	for r: String in st.open_rooms:
		names.append(ROOM_LABELS.get(r, r))
		if prev and not prev.open_rooms.is_empty() and not prev.open_rooms.has(r):
			fresh.append(ROOM_LABELS.get(r, r))
	return ", ".join(names) + (" (새로 열림: %s)" % ", ".join(fresh) if not fresh.is_empty() else "")


func _build_ops() -> void:
	var prev: StageData = null
	for st in Profile.stage_list():
		var p := _row()
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 8)
		p.add_child(h)
		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(v)
		var rec := Profile.record(st.id)
		var unlocked := Profile.is_unlocked(st)
		var stars := "★".repeat(int(rec["best_stars"])) + "☆".repeat(3 - int(rec["best_stars"]))
		v.add_child(_label("%d. %s   %s" % [st.order, st.display_name, stars], 12, GOLD if unlocked else DIM))
		var d := _label(st.description, 10, DIM)
		d.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		d.custom_minimum_size = Vector2(290, 0)
		v.add_child(d)
		var need := Profile.needed_crew(st)
		var goal: PackedStringArray = []
		for id: String in st.required:
			var it: ItemData = load("res://data/items/%s.tres" % id)
			goal.append("%s %d개" % [it.display_name, int(st.required[id])])
		var info := "필수 %s | 필요 %d마리 | 제한 %d초" % [", ".join(goal), need, int(st.time_limit)]
		if not rec["first_cleared"] and st.first_clear_reward > 0:
			info += " | 첫 성공 +%d" % st.first_clear_reward
		v.add_child(_label(info, 10))
		v.add_child(_label("열린 구역: " + _rooms_text(st, prev), 10, Color("b4dcc4")))
		prev = st
		if not unlocked:
			v.add_child(_label("앞 작전을 먼저 성공하면 열려요", 10, BAD))
		elif Profile.crew_size() < need:
			v.add_child(_label("햄스터 영입이 필요해요 (지금 %d마리)" % Profile.crew_size(), 10, BAD))
		var go := _button("출동!", func() -> void: start_stage.emit(st), 64, 40, Color("8a4a38"))
		go.disabled = not unlocked
		h.add_child(go)


func _build_crew() -> void:
	var p := _row()
	var h := HBoxContainer.new()
	p.add_child(h)
	var cost := Profile.dorm_next_cost()
	var info := _label("숙소 LV.%d | 최대 %d마리 (대장 포함)" % [Profile.dorm_level, Profile.capacity()] + ("" if cost < 0 else "\n확장하면 최대 %d마리" % int(Profile.DORM[Profile.dorm_level]["cap"])), 11)
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(info)
	var b := _button("확장 %s" % _comma(cost) if cost >= 0 else "최고 단계", func() -> void: _try(Profile.upgrade_dorm(), Profile.dorm_error(), "숙소를 넓혔어요!"), 110, 30)
	b.disabled = Profile.dorm_error() != ""
	h.add_child(b)
	_content.add_child(_label("영입 후보 (다음 영입 %s해씨)" % _comma(Profile.next_recruit_cost()), 11, GOLD))
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 6)
	grid.add_theme_constant_override("v_separation", 6)
	_content.add_child(grid)
	for look: String in Profile.RECRUITS:
		var card := _panel(Color(0.24, 0.17, 0.15, 0.95))
		card.custom_minimum_size = Vector2(130, 0)
		grid.add_child(card)
		var ch := HBoxContainer.new()
		card.add_child(ch)
		ch.add_child(_hamster_icon(look))
		var cv := VBoxContainer.new()
		ch.add_child(cv)
		cv.add_child(_label(Profile.RECRUITS[look], 11))
		var hired := Profile.recruits.has(look)
		var err := Profile.recruit_error(look)
		var rb := _button("함께해요!" if hired else "영입 %s" % _comma(Profile.next_recruit_cost()), func() -> void: _try(Profile.recruit(look), Profile.recruit_error(look), "%s 영입 완료!" % Profile.RECRUITS[look]), 84, 22)
		rb.disabled = hired or err != ""
		cv.add_child(rb)


func _build_shop() -> void:
	_content.add_child(_label("장비는 한 번 사면 계속 효과가 있어요", 10, DIM))
	for id: String in Profile.SHOP_ORDER:
		var item: Dictionary = Profile.SHOP[id]
		var p := _row()
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 8)
		p.add_child(h)
		h.add_child(_shop_icon(id))
		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(v)
		var lv := Profile.level(id)
		var mx := Profile.max_level(id)
		v.add_child(_label("%s   %s" % [item["name"], "●".repeat(lv) + "○".repeat(mx - lv)], 12, GOLD))
		var desc := _label(("%s (단계마다)" if mx > 1 else "%s") % item["desc"], 10, DIM)
		desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		desc.custom_minimum_size = Vector2(240, 0)
		v.add_child(desc)
		var cost := Profile.shop_cost(id)
		var b := _button("구매 %s" % _comma(cost) if cost >= 0 else "다 샀어요", func() -> void: _try(Profile.buy(id), Profile.shop_error(id), "%s 구매!" % item["name"]), 96, 30)
		b.disabled = Profile.shop_error(id) != ""
		h.add_child(b)


	# 소모품: 작전에 들고 가서 쓰면 없어진다
	_content.add_child(_label("소모품 (작전 중에 쓰면 없어져요)", 11, GOLD))
	for id: String in Profile.CONSUMABLES:
		var c: Dictionary = Profile.CONSUMABLES[id]
		var p := _row()
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 8)
		p.add_child(h)
		h.add_child(_shop_icon(id))
		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(v)
		v.add_child(_label("%s   %d / %d개" % [c["name"], Profile.item_count(id), int(c["max"])], 12, GOLD))
		var desc := _label(c["desc"], 10, DIM)
		desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		desc.custom_minimum_size = Vector2(240, 0)
		v.add_child(desc)
		var b := _button("구매 %s" % _comma(int(c["cost"])), func() -> void: _try(Profile.buy_consumable(id), Profile.consumable_error(id), "%s 하나 챙겼어요!" % c["name"]), 96, 30)
		b.disabled = Profile.consumable_error(id) != ""
		h.add_child(b)


func _try(ok: bool, err: String, msg: String) -> void:
	toast(msg if ok else err)


func _on_reset() -> void:
	if not _reset_armed:
		_reset_armed = true
		_tabs["reset"].text = "정말 지울까요?"
		toast("한 번 더 누르면 저장이 지워지고 대장 혼자 처음부터 시작해요")
		return
	_reset_armed = false
	_tabs["reset"].text = "처음부터"
	Profile.reset()
	toast("처음부터 다시 시작해요")


static func _comma(n: int) -> String:
	var s := str(absi(n))
	var out := ""
	while s.length() > 3:
		out = "," + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	return ("-" if n < 0 else "") + s + out
