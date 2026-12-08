class_name HQ
extends Control
## 도적단 본부 (계획서 §3.5): 작전 고르기 · 동료 영입/숙소 · 장비 상점 · 금고 · 도감.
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

## 도적단 등급별 본부 그림 (D31). 그림이 없는 등급은 가장 가까운 아래 등급 그림을 쓴다
const RANK_ART := {"F": "res://assets/hq/hq_rank_f.png", "E": "res://assets/hq/hq_rank_e.png"}
const ICONS := "res://assets/hq/shop_icons.png"
const ICON_INDEX := {"shoes": 0, "gloves": 1, "teeth": 2, "flashlight": 3, "cart": 4, "treat": 5, "bundle": 6}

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
var _title: Label
var _box: TextureRect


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
	for p in ["res://assets/fonts/NanumGothic-Regular.ttf"]:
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
	_title = _label("", 13, Color("3a2b2e"))
	_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	th.add_child(_title)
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
	_box = TextureRect.new()
	_box.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_box.position = Vector2(4, 0)
	art.add_child(_box)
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
	for t: Array in [["ops", "작전실"], ["crew", "동료 영입"], ["shop", "장비 상점"], ["vault", "금고"], ["codex", "도감"]]:
		var key: String = t[0]
		_tabs[key] = _button(t[1], func() -> void: _set_tab(key), 82, 26)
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

## 지금 등급의 본부 그림 (없으면 아래 등급 그림)
static func rank_art(index: int) -> String:
	for i in range(index, -1, -1):
		var key: String = Settlement.RANKS[i][0]
		if RANK_ART.has(key):
			return RANK_ART[key]
	return RANK_ART["F"]


func _refresh() -> void:
	var rk := Profile.rank()
	_title.text = "햄찌 도적단 본부  |  %s (%s등급 %s)" % [rk[2], rk[0], rk[1]]
	_box.texture = load(rank_art(Profile.rank_index()))
	_seeds.text = "해바라기씨  %s해씨" % _comma(Profile.seeds)
	_crew_label.text = "도적단 %d마리 · 숙소 LV.%d (최대 %d)" % [Profile.crew_size(), Profile.dorm_level, Profile.capacity()]
	# 장비로 바뀐 것만 보여 준다
	var stats: PackedStringArray = []
	if Profile.speed_mult() != 1.0:
		stats.append("이동 속도 x%.2f" % Profile.speed_mult())
	if Profile.carry_mult() != 1.0:
		stats.append("운반 속도 x%.2f" % Profile.carry_mult())
	if Profile.search_mult() != 1.0:
		stats.append("여는 시간 x%.2f" % Profile.search_mult())
	_stats.text = "\n".join(stats)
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
	for k: String in ["ops", "crew", "shop", "vault", "codex"]:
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
		"vault":
			_build_vault()
		"codex":
			_build_codex()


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


## 작전실: 챕터마다 한 페이지. ◀ ▶ 로 넘긴다 (처음엔 지금 진행 중인 챕터)
var _ops_chapter := -1


func _chapters() -> Array[int]:
	var out: Array[int] = []
	for st in Profile.stage_list():
		if not out.has(st.chapter):
			out.append(st.chapter)
	out.sort()
	return out


## 열린 작전 중 가장 뒤의 작전이 있는 챕터
func _current_chapter() -> int:
	var cur := 1
	for st in Profile.stage_list():
		if Profile.is_unlocked(st):
			cur = st.chapter
	return cur


func _flip_chapter(step: int) -> void:
	var chs := _chapters()
	var i := clampi(chs.find(_ops_chapter) + step, 0, chs.size() - 1)
	_ops_chapter = chs[i]
	_refresh()


func _build_ops() -> void:
	if Profile.crew_size() == 1 and Profile.seeds >= Profile.next_recruit_cost() and Profile.recruit_error(Profile.RECRUITS.keys()[0]) == "":
		_content.add_child(_label("해바라기씨가 모였어요! [동료 영입]에서 첫 동료를 데려와요", 11, GOOD))
		_tabs["crew"].modulate = Color(1.3, 1.25, 0.8)
	var chs := _chapters()
	if _ops_chapter < 0 or not chs.has(_ops_chapter):
		_ops_chapter = _current_chapter()
	var stages: Array[StageData] = []
	for st in Profile.stage_list():
		if st.chapter == _ops_chapter:
			stages.append(st)
	# 머리줄: ◀  챕터 1 · 자취생의 원룸  ▶
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 6)
	_content.add_child(head)
	var i := chs.find(_ops_chapter)
	var prev_b := _button("◀", func() -> void: _flip_chapter(-1), 28, 24)
	prev_b.disabled = i <= 0
	head.add_child(prev_b)
	var title := _label("챕터 %d · %s" % [_ops_chapter, stages[0].place_name if not stages.is_empty() else ""], 12, GOLD)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	head.add_child(title)
	var next_b := _button("▶", func() -> void: _flip_chapter(1), 28, 24)
	next_b.disabled = i >= chs.size() - 1
	head.add_child(next_b)
	if not stages.is_empty() and not Profile.is_unlocked(stages[0]):
		_content.add_child(_label(_locked_chapter_text(_ops_chapter), 11, DIM))
		return
	for st in stages:
		var unlocked := Profile.is_unlocked(st)
		_content.add_child(_stage_card(st, unlocked))
		if not unlocked:
			break   # 아직 못 여는 작전은 바로 다음 하나만 보여 준다


## 잠긴 챕터 안내: 앞 챕터의 전설 보물을 얻으면 열린다
func _locked_chapter_text(ch: int) -> String:
	for v: Dictionary in Profile.VAULT:
		if int(v["chapter"]) == ch - 1:
			var nm: String = v["name"]
			var c := nm.unicode_at(nm.length() - 1)
			var obj := "을" if c >= 0xAC00 and c <= 0xD7A3 and (c - 0xAC00) % 28 != 0 else "를"
			return "챕터 %d의 %s%s 얻으면 열려요" % [ch - 1, nm, obj]
	return "앞 챕터를 끝내면 열려요"


## 작전 카드: 제목·별 / 한 줄 소개 + 출동 버튼 (인원이 모자라면 버튼이 "영입 필요")
func _stage_card(st: StageData, unlocked: bool) -> PanelContainer:
	var p := _panel(Color(0.24, 0.17, 0.15, 0.95))
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if not unlocked:
		p.modulate = Color(1, 1, 1, 0.55)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	p.add_child(h)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 1)
	h.add_child(v)
	var rec := Profile.record(st.id)
	var top := HBoxContainer.new()
	v.add_child(top)
	var title := _label("%d. %s" % [st.order, st.display_name], 12, TXT)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(title)
	var n := int(rec["best_stars"])
	top.add_child(_label("★".repeat(n) + "☆".repeat(3 - n), 11, GOLD))
	var desc := _label(st.description if unlocked else "앞 작전을 성공하면 열려요", 10, DIM)
	desc.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	desc.custom_minimum_size = Vector2(280, 0)
	desc.clip_text = true
	v.add_child(desc)
	var need := Profile.needed_crew(st)
	var short := unlocked and Profile.crew_size() < need
	var go := _button("출동" if unlocked and not short else ("영입 필요" if short else "잠김"), func() -> void: start_stage.emit(st), 64, 28, Color("8a4a38"))
	go.disabled = not unlocked or short
	go.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(go)
	return p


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


# --- 금고 · 도감 -------------------------------------------------------------------

## 물건 그림을 칸 크기에 맞춰. seen=false 면 검은 실루엣
func _item_icon(it: ItemData, box: float, seen := true) -> TextureRect:
	var tr := TextureRect.new()
	tr.texture = it.icon
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.custom_minimum_size = Vector2(box, box)
	tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if not seen:
		tr.modulate = Color(0, 0, 0, 0.55)
	return tr


## 금고 (§30): 챕터마다 전설 보물 칸. 얻은 보물만 전시, 나머지는 잠김
func _build_vault() -> void:
	var got := 0
	for v: Dictionary in Profile.VAULT:
		if v["item"] != "" and Profile.has_legendary(v["item"]):
			got += 1
	var head := _label("보물 금고  %d / %d  ·  전설 보물은 팔지 않아요. 금고에 넣으면 그 장소가 닫혀요" % [got, Profile.VAULT.size()], 11, GOLD)
	head.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	head.custom_minimum_size = Vector2(400, 0)
	_content.add_child(head)
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 6)
	grid.add_theme_constant_override("v_separation", 6)
	_content.add_child(grid)
	for v: Dictionary in Profile.VAULT:
		var owned: bool = v["item"] != "" and Profile.has_legendary(v["item"])
		var card := _panel(Color(0.36, 0.27, 0.12, 0.95) if owned else Color(0.2, 0.15, 0.14, 0.95))
		card.custom_minimum_size = Vector2(128, 0)
		grid.add_child(card)
		var cv := VBoxContainer.new()
		card.add_child(cv)
		cv.add_child(_label("챕터 %d · %s" % [v["chapter"], v["place"]], 10, DIM))
		if v["item"] != "":
			var it: ItemData = load("res://data/items/%s.tres" % v["item"])
			cv.add_child(_item_icon(it, 40, owned))
		else:
			var lock := _label("잠김", 12, DIM)
			lock.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			lock.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			lock.custom_minimum_size = Vector2(0, 40)
			cv.add_child(lock)
		cv.add_child(_label(v["name"] if owned else "???", 11, GOLD if owned else DIM))
		cv.add_child(_label("전시 중" if owned else "%d마리가 들어야 해요" % int(v["crew"]), 10, GOOD if owned else DIM))


## 도감 (§30): 한 번이라도 반출한 일반 물건 기록
func _build_codex() -> void:
	var seen := 0
	for id: String in Profile.CODEX_ITEMS:
		if Profile.codex.has(id):
			seen += 1
	_content.add_child(_label("물건 도감  %d / %d" % [seen, Profile.CODEX_ITEMS.size()], 11, GOLD))
	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 5)
	grid.add_theme_constant_override("v_separation", 5)
	_content.add_child(grid)
	for id: String in Profile.CODEX_ITEMS:
		var it: ItemData = load("res://data/items/%s.tres" % id)
		var n := int(Profile.codex.get(id, 0))
		var card := _panel(Color(0.24, 0.17, 0.15, 0.95))
		card.custom_minimum_size = Vector2(96, 0)
		grid.add_child(card)
		var cv := VBoxContainer.new()
		card.add_child(cv)
		cv.add_child(_item_icon(it, 28, n > 0))
		cv.add_child(_label(it.display_name if n > 0 else "???", 11, TXT if n > 0 else DIM))
		if n > 0:
			cv.add_child(_label("%s해씨 · %s" % [_comma(it.value), it.carriers_text()], 9, DIM))
			cv.add_child(_label("반출 %d번" % n, 9, GOOD))
		else:
			cv.add_child(_label("아직 못 훔쳤어요", 9, DIM))
