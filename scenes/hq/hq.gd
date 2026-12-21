class_name HQ
extends Control
## 도적단 본부 (계획서 §3.5): 작전 고르기 · Crew Hall(영입/숙소·장비) · 금고.
## 규칙(값·조건)은 Profile 이 갖고 있고, 여기서는 보여 주고 버튼만 누른다.
## 640×360 화면 기준.

signal start_stage(stage: StageData)
signal back_to_menu

const W := 640.0
const H := 360.0
const BG := Color("241814")
const BOX := Color("c9a06a")        # 종이상자 헤더
const PANEL := Color("3a2822")
const PANEL_ROW := Color("4a342c")
const TAB_ON := Color("8a5a3c")
const TAB_OFF := Color("4a342c")
const BTN := Color("6b4232")
const BTN_BUY := Color("8a4a38")
const BORDER := Color("1e1210")
const TXT := Color("fbf3e6")
const DIM := Color("c9b9a6")
const GOOD := Color("9be08a")
const BAD := Color("ff8a7a")
const GOLD := Color("f7d26a")
const INK := Color("3a2b2e")

## 도적단 등급별 본부 그림 (D31). 그림이 없는 등급은 가장 가까운 아래 등급 그림을 쓴다
const RANK_ART := {"F": "res://assets/common/ui/hq_rank_f.png", "E": "res://assets/common/ui/hq_rank_e.png"}
const ICONS := "res://assets/common/ui/shop_icons.png"
const MENU_ICONS := "res://assets/common/ui/hq_menu_icons.png"
const FACE := "res://assets/common/ui/hq_hamster_face.png"
const SEED_ICON := "res://assets/common/items/sunflower_seed.png"
const ICON_INDEX := {"shoes": 0, "gloves": 1, "teeth": 2, "flashlight": 3, "cart": 4, "treat": 5, "bundle": 6, "energy_bar": 7, "bubble_wrap": 8}
## 아이콘 묶음(shop_icons.png)에 없는 상품은 따로 그린 그림
const SINGLE_ICON := {"stopwatch": "res://assets/common/ui/hud/stopwatch.png", "rescue_rope": "res://assets/common/ui/hud/rescue.png"}
const MENU_ICON := {"ops": 0, "crew_hall": 1, "vault": 2, "shop": 3, "seed": 4}

var tab := "ops"
var sub_tab := "recruit"   # Crew Hall 안: recruit | shop
var _font: Font
var _seeds: Label
var _brand: Label
var _rank_badge: Label
var _hq_tag: Label
var _crew_short: Label
var _dorm_short: Label
var _vault_label: Label
var _vault_fill: ColorRect
var _crew_box: HBoxContainer
var _stats: Label
var _menu_btn: Button
var _content: VBoxContainer
var _toast: Label
var _toast_t := 0.0
var _tabs := {}
## 첫 동료 영입 안내 화살표 (해씨가 모이면 Crew Hall → Recruit Crew → 영입 버튼 순으로 가리킨다)
var _guide: GuideArrow
var _recruit_cell: Control
var _recruit_btn: Button
var _box: TextureRect
var _our_crew_title: Label


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_font = _make_font()
	var th := Theme.new()
	th.default_font = _font
	th.default_font_size = 11
	theme = th
	_build()
	Profile.changed.connect(_refresh)
	I18n.language_changed.connect(func(_l: String) -> void: _refresh())
	_refresh()


func _make_font() -> Font:
	for p in ["res://assets/common/fonts/NanumGothic-Regular.ttf"]:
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


func _style_box(color: Color, radius := 6, margin := 6, border := 3) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = color
	sb.set_corner_radius_all(radius)
	sb.set_content_margin_all(margin)
	sb.border_color = BORDER
	sb.set_border_width_all(border)
	# 픽셀 느낌의 살짝 밝은 윗테두리
	sb.shadow_color = Color(0, 0, 0, 0.25)
	sb.shadow_size = 0
	return sb


func _panel(color := PANEL) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", _style_box(color))
	return p


func _apply_btn_style(b: Button, color: Color) -> void:
	var n := _style_box(color, 6, 4, 2)
	var hv := n.duplicate()
	hv.bg_color = color.lightened(0.12)
	var dis := n.duplicate()
	dis.bg_color = Color(0.28, 0.22, 0.21, 0.85)
	b.add_theme_stylebox_override("normal", n)
	b.add_theme_stylebox_override("hover", hv)
	b.add_theme_stylebox_override("pressed", hv)
	b.add_theme_stylebox_override("disabled", dis)
	b.add_theme_color_override("font_color", TXT)
	b.add_theme_color_override("font_disabled_color", Color(1, 1, 1, 0.4))


func _button(text: String, cb: Callable, w := 90.0, h := 26.0, color := BTN) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(w, h)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 11)
	_apply_btn_style(b, color)
	b.pressed.connect(cb)
	return b


## 버튼 가운데에 [해씨 한 알 + 값] 을 나란히 (글자 대신). 해씨 그림의 앞쪽 한 알만 잘라 쓴다 (상단바 HUD 와 같은 칸)
func _price_content(b: Button, cost: int) -> void:
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(center)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 3)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	center.add_child(row)
	var one := AtlasTexture.new()
	one.atlas = load(SEED_ICON)
	one.region = Rect2(0, 0, 11, 17)
	var icon := TextureRect.new()
	icon.texture = one
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.custom_minimum_size = Vector2(9, 13)
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(icon)
	var l := _label(_comma(cost), 11)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(l)
	# 못 살 때는 버튼처럼 흐리게
	b.draw.connect(func() -> void: row.modulate.a = 0.45 if b.disabled else 1.0)


func _face_tex() -> TextureRect:
	var tr := TextureRect.new()
	tr.texture = load(FACE)
	tr.custom_minimum_size = Vector2(20, 20)
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return tr


func _menu_atlas(index: int) -> AtlasTexture:
	var at := AtlasTexture.new()
	at.atlas = load(MENU_ICONS)
	at.region = Rect2(index * 32, 0, 32, 32)
	return at


func _apply_tab_btn_style(b: Button, color: Color) -> void:
	# 아이콘이 잘리지 않게 안쪽 여백을 얇게 (높이 대비)
	var n := _style_box(color, 6, 2, 2)
	n.content_margin_left = 6
	n.content_margin_right = 6
	n.content_margin_top = 2
	n.content_margin_bottom = 2
	var hv := n.duplicate()
	hv.bg_color = color.lightened(0.12)
	var dis := n.duplicate()
	dis.bg_color = Color(0.28, 0.22, 0.21, 0.85)
	b.add_theme_stylebox_override("normal", n)
	b.add_theme_stylebox_override("hover", hv)
	b.add_theme_stylebox_override("pressed", hv)
	b.add_theme_stylebox_override("disabled", dis)
	b.add_theme_color_override("font_color", TXT)
	b.add_theme_color_override("font_disabled_color", Color(1, 1, 1, 0.4))


func _icon_tab_button(text: String, icon: Texture2D, cb: Callable, w := 110.0, h := 32.0, active := false) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(w, h)
	b.focus_mode = Control.FOCUS_NONE
	b.clip_contents = false
	b.add_theme_font_size_override("font_size", 11)
	_apply_tab_btn_style(b, TAB_ON if active else TAB_OFF)
	b.icon = icon
	b.expand_icon = true
	b.add_theme_constant_override("icon_max_width", 20)
	b.alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.pressed.connect(cb)
	return b


func _set_tab_active(b: Button, active: bool) -> void:
	_apply_tab_btn_style(b, TAB_ON if active else TAB_OFF)
	b.modulate = Color.WHITE if active else Color(0.92, 0.88, 0.84, 0.85)


func _build() -> void:
	var bg := ColorRect.new()
	bg.color = BG
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	# 위: 햄찌 얼굴 + HAMFIA HQ + 등급 + 해씨
	var top := _panel(BOX)
	top.position = Vector2(6, 4)
	top.size = Vector2(W - 12, 34)
	add_child(top)
	var th := HBoxContainer.new()
	th.add_theme_constant_override("separation", 6)
	top.add_child(th)
	th.add_child(_face_tex())
	_brand = _label(I18n.t("hq.brand"), 14, INK)
	th.add_child(_brand)
	_rank_badge = _label("", 11, Color("5a3a28"))
	th.add_child(_rank_badge)
	_hq_tag = _label("", 11, Color("6a4a38"))
	_hq_tag.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	th.add_child(_hq_tag)
	var seed_icon := TextureRect.new()
	seed_icon.texture = load(SEED_ICON)
	seed_icon.custom_minimum_size = Vector2(14, 18)
	seed_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	seed_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	seed_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	seed_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	th.add_child(seed_icon)
	_seeds = _label("", 12, INK)
	th.add_child(_seeds)
	# 왼쪽: Our crew
	var left := _panel()
	left.position = Vector2(6, 44)
	left.size = Vector2(190, H - 50)
	add_child(left)
	var lv := VBoxContainer.new()
	lv.add_theme_constant_override("separation", 4)
	left.add_child(lv)
	var crew_head := HBoxContainer.new()
	crew_head.add_theme_constant_override("separation", 4)
	lv.add_child(crew_head)
	crew_head.add_child(_face_tex())
	_our_crew_title = _label(I18n.t("hq.our_crew"), 12, GOLD)
	crew_head.add_child(_our_crew_title)
	# 본부 그림 + 그 앞에 선 도적단 (아이콘·아트 유지)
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
	_crew_short = _label("", 11, TXT)
	lv.add_child(_crew_short)
	_dorm_short = _label("", 11, TXT)
	lv.add_child(_dorm_short)
	_vault_label = _label("", 10, DIM)
	lv.add_child(_vault_label)
	var track := PanelContainer.new()
	track.add_theme_stylebox_override("panel", _style_box(Color("1a1210"), 3, 2, 2))
	track.custom_minimum_size = Vector2(176, 12)
	lv.add_child(track)
	var track_inner := Control.new()
	track_inner.custom_minimum_size = Vector2(172, 8)
	track.add_child(track_inner)
	_vault_fill = ColorRect.new()
	_vault_fill.color = GOLD
	_vault_fill.position = Vector2.ZERO
	_vault_fill.size = Vector2(0, 8)
	track_inner.add_child(_vault_fill)
	_stats = _label("", 10, DIM)
	_stats.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_stats.custom_minimum_size = Vector2(176, 0)
	lv.add_child(_stats)
	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	lv.add_child(spacer)
	_menu_btn = _button(I18n.t("ui.menu"), func() -> void: back_to_menu.emit(), 78, 26)
	lv.add_child(_menu_btn)
	# 오른쪽: 아이콘 탭(패널 너비에 균등) + 내용
	const RIGHT_X := 204.0
	const RIGHT_W := W - 210.0
	var tabs := HBoxContainer.new()
	tabs.position = Vector2(RIGHT_X, 42)
	tabs.size = Vector2(RIGHT_W, 34)
	tabs.add_theme_constant_override("separation", 4)
	add_child(tabs)
	for t: Array in [["ops", "hq.tab.ops"], ["crew_hall", "hq.tab.crew_hall"], ["vault", "hq.tab.vault"]]:
		var key: String = t[0]
		var b := _icon_tab_button(I18n.t(t[1]), _menu_atlas(MENU_ICON[key]), func() -> void: _set_tab(key), 0.0, 34, false)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size = Vector2(0, 34)
		_tabs[key] = b
		tabs.add_child(b)
	var right := _panel()
	right.position = Vector2(RIGHT_X, 80)
	right.size = Vector2(RIGHT_W, H - 106)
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
	if t == "crew_hall" and sub_tab != "recruit" and sub_tab != "shop":
		sub_tab = "recruit"
	_refresh()


func _set_sub_tab(t: String) -> void:
	sub_tab = t
	_refresh()


func _process(delta: float) -> void:
	_update_guide()
	if _toast_t > 0.0:
		_toast_t -= delta
		if _toast_t <= 0.0:
			_toast.text = ""


## 첫 동료를 살 돈이 생겼는데 아직 대장 혼자일 때 (1판을 깨고 돌아온 때)
func recruit_guide_on() -> bool:
	return Profile.crew_size() == 1 and Profile.seeds >= Profile.next_recruit_cost() and Profile.recruit_error(Profile.RECRUITS.keys()[0]) == ""


## 화살표가 가리킬 곳: 다른 탭이면 Crew Hall 탭, Upgrade Gear 면 Recruit Crew, 영입 화면이면 첫 영입 버튼
func guide_target() -> Control:
	if not recruit_guide_on():
		return null
	if tab != "crew_hall":
		return _tabs.get("crew_hall")
	if sub_tab != "recruit":
		return _recruit_cell
	return _recruit_btn


func _update_guide() -> void:
	if _guide == null:
		_guide = GuideArrow.new()
		_guide.color = GOLD
		_guide.z_index = 20
		add_child(_guide)
	var t := guide_target()
	_guide.visible = t != null and is_instance_valid(t) and t.is_visible_in_tree()
	if _guide.visible:
		# 대상 위 가운데, 아래를 향해 통통
		_guide.position = t.global_position - global_position + Vector2(t.size.x * 0.5, -2.0 + absf(sin(Time.get_ticks_msec() * 0.006)) * -6.0)
		_guide.queue_redraw()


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
	_brand.text = I18n.t("hq.brand")
	_rank_badge.text = I18n.t("hq.rank_badge", [rk[0], rk[1]])
	_hq_tag.text = I18n.t("hq.hq_tag", [rk[2]])
	_box.texture = load(rank_art(Profile.rank_index()))
	_seeds.text = I18n.t("hq.seeds_fmt", [_comma(Profile.seeds)])
	_crew_short.text = I18n.t("hq.crew_short", [Profile.crew_size(), Profile.capacity()])
	_dorm_short.text = I18n.t("hq.dorm_short", [Profile.dorm_level])
	var vault_got := Profile.legendary_acquired.size()
	var vault_max := Profile.VAULT.size()
	_vault_label.text = I18n.t("hq.next_rank_vault", [vault_got, vault_max])
	var fill_w := 172.0 * (float(vault_got) / float(maxi(vault_max, 1)))
	_vault_fill.size = Vector2(fill_w, 8)
	var stats: PackedStringArray = []
	if Profile.speed_mult() != 1.0:
		stats.append(I18n.t("hq.speed_mult", ["%.2f" % Profile.speed_mult()]))
	if Profile.carry_mult() != 1.0:
		stats.append(I18n.t("hq.carry_mult", ["%.2f" % Profile.carry_mult()]))
	if Profile.search_mult() != 1.0:
		stats.append(I18n.t("hq.search_mult", ["%.2f" % Profile.search_mult()]))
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
	if _our_crew_title:
		_our_crew_title.text = I18n.t("hq.our_crew")
	if _menu_btn:
		_menu_btn.text = I18n.t("ui.menu")
	# 예전 탭 키(crew/shop/codex) → 새 구조로
	if tab in ["crew", "shop"]:
		sub_tab = "shop" if tab == "shop" else "recruit"
		tab = "crew_hall"
	elif tab == "codex":
		tab = "ops"
	# 탭 글자·활성 스타일
	for pair: Array in [["ops", "hq.tab.ops"], ["crew_hall", "hq.tab.crew_hall"], ["vault", "hq.tab.vault"]]:
		if _tabs.has(pair[0]):
			_tabs[pair[0]].text = I18n.t(pair[1])
			_tabs[pair[0]].icon = _menu_atlas(MENU_ICON[pair[0]])
			_set_tab_active(_tabs[pair[0]], tab == pair[0])
	for c in _content.get_children():
		c.queue_free()
	match tab:
		"ops":
			_build_ops()
		"crew_hall":
			_build_crew_hall()
		"vault":
			_build_vault()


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
	var tr := TextureRect.new()
	if SINGLE_ICON.has(id):
		tr.texture = load(SINGLE_ICON[id])
	else:
		var at := AtlasTexture.new()
		at.atlas = load(ICONS)
		at.region = Rect2(int(ICON_INDEX.get(id, 0)) * 16, 0, 16, 16)
		tr.texture = at
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.custom_minimum_size = Vector2(32, 32)
	tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	return tr


func _row() -> PanelContainer:
	var p := _panel(PANEL_ROW)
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
		if st.id in ["mart_s01", "v90_s01"]:
			continue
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
		_content.add_child(_label(I18n.t("hq.recruit_hint"), 11, GOOD))
		if _tabs.has("crew_hall"):
			_tabs["crew_hall"].modulate = Color(1.15, 1.1, 0.9)
	_content.add_child(_seed_run_card())
	var chs := _chapters()
	if _ops_chapter < 0 or not chs.has(_ops_chapter):
		_ops_chapter = _current_chapter()
	var stages: Array[StageData] = []
	for st in Profile.stage_list():
		if st.chapter == _ops_chapter:
			stages.append(st)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 6)
	_content.add_child(head)
	var i := chs.find(_ops_chapter)
	var prev_b := _button("◀", func() -> void: _flip_chapter(-1), 28, 24)
	prev_b.disabled = i <= 0
	head.add_child(prev_b)
	var place := stages[0].localized_place() if not stages.is_empty() else ""
	var title := _label(I18n.t("hq.chapter_fmt", [_ops_chapter, place]), 12, GOLD)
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
			return I18n.t("hq.chapter_item_fmt", [ch - 1, Profile.vault_treasure(v)])
	return I18n.t("hq.clear_chapter")


## 작전 카드: 제목·별 / 한 줄 소개 + 출동 버튼 (인원이 모자라면 버튼이 "영입 필요")
## 오늘의 해씨 줍기 (하루 한 번 받음, 이미 받았으면 연습만) — D65
func _seed_run_card() -> PanelContainer:
	var st := Profile.seed_run_stage()
	var open := Profile.seed_run_open_today()
	var p := _panel(Color("5a4030"))
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	p.add_child(h)
	var icon := TextureRect.new()
	var at := AtlasTexture.new()
	at.atlas = SeedRun.SEED_TEX
	at.region = Rect2(Vector2.ZERO, SeedRun.SEED_SIZE)
	icon.texture = at
	icon.custom_minimum_size = SeedRun.SEED_SIZE * 1.5
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	h.add_child(icon)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 1)
	h.add_child(v)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	# 제목 + 짧은 상태 한 줄 (규칙은 판 시작 안내에서 알려 준다)
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 8)
	v.add_child(line)
	line.add_child(_label(I18n.t("seedrun.card_name"), 12, GOLD))
	line.add_child(_label(I18n.t("seedrun.card_open", [_comma(Profile.SEED_RUN_CAP)]) if open else I18n.t("seedrun.card_done"), 11, TXT if open else DIM))
	var go := _button(I18n.t("seedrun.go"), func() -> void: start_stage.emit(st), 72, 28, Color("8a6a30") if open else BTN)
	go.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(go)
	return p


func _stage_target(st: StageData) -> String:
	if st.required.is_empty():
		return st.localized_desc()
	var parts: PackedStringArray = []
	for id: String in st.required:
		var path := "res://data/items/%s.tres" % id
		if not ResourceLoader.exists(path):
			continue
		var it: ItemData = load(path)
		parts.append(I18n.t("mission.required_count", [it.localized_name(), int(st.required[id])]))
	if parts.is_empty():
		return st.localized_desc()
	return I18n.t("hq.target_fmt", [", ".join(parts)])


func _stage_zones(st: StageData) -> String:
	if st.open_rooms.is_empty():
		return I18n.t("hq.zone.full")
	var parts: PackedStringArray = []
	for r in st.open_rooms:
		var key := "hq.zone.%s" % str(r)
		var t := I18n.t(key)
		parts.append(t if t != key else str(r).capitalize())
	return " / ".join(parts)


func _stage_card(st: StageData, unlocked: bool) -> PanelContainer:
	var p := _panel(PANEL_ROW)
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
	var title := _label(I18n.t("hq.stage_title", [st.order, st.localized_name()]), 12, TXT)
	title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	title.clip_text = true
	v.add_child(title)
	var target := _label(st.localized_desc() if not unlocked else _stage_target(st), 10, DIM)
	target.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	target.custom_minimum_size = Vector2(280, 0)
	target.clip_text = true
	target.autowrap_mode = TextServer.AUTOWRAP_OFF
	v.add_child(target)
	if unlocked:
		var zone := _label(_stage_zones(st), 10, Color("b8a090"))
		zone.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		zone.clip_text = true
		v.add_child(zone)
	else:
		v.add_child(_label(I18n.t("hq.clear_prev"), 10, DIM))
	var bot := HBoxContainer.new()
	bot.add_theme_constant_override("separation", 8)
	v.add_child(bot)
	var n := int(rec["best_stars"])
	bot.add_child(_label("★".repeat(n) + "☆".repeat(3 - n), 11, GOLD))
	var need := Profile.needed_crew(st)
	var short := unlocked and Profile.crew_size() < need and not Profile.unlock_all
	var go_txt := I18n.t("hq.deploy") if unlocked and not short else (I18n.t("hq.need_recruit") if short else I18n.t("ui.locked"))
	var go := _button(go_txt, func() -> void: start_stage.emit(st), 72, 28, BTN_BUY)
	go.disabled = not unlocked or short
	go.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(go)
	return p


## Crew Hall 2depth: 아이콘+글자 + 활성 시 금색 밑줄 (목업)
func _sub_tab_cell(text: String, icon: Texture2D, active: bool, cb: Callable) -> Control:
	var cell := VBoxContainer.new()
	cell.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cell.add_theme_constant_override("separation", 3)
	var btn := Button.new()
	btn.focus_mode = Control.FOCUS_NONE
	btn.clip_contents = false
	btn.custom_minimum_size = Vector2(0, 26)
	btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	btn.text = text
	btn.icon = icon
	btn.expand_icon = true
	btn.add_theme_constant_override("icon_max_width", 18)
	btn.add_theme_font_size_override("font_size", 12)
	btn.alignment = HORIZONTAL_ALIGNMENT_CENTER
	# 납작한 텍스트 탭 (박스 버튼 아님)
	var flat := StyleBoxEmpty.new()
	flat.content_margin_left = 4
	flat.content_margin_right = 4
	flat.content_margin_top = 2
	flat.content_margin_bottom = 2
	btn.add_theme_stylebox_override("normal", flat)
	btn.add_theme_stylebox_override("hover", flat)
	btn.add_theme_stylebox_override("pressed", flat)
	btn.add_theme_stylebox_override("disabled", flat)
	var col := TXT if active else Color(0.78, 0.70, 0.62, 0.75)
	btn.add_theme_color_override("font_color", col)
	btn.add_theme_color_override("font_hover_color", TXT)
	btn.add_theme_color_override("font_pressed_color", TXT)
	btn.modulate = Color.WHITE if active else Color(0.85, 0.82, 0.78, 0.9)
	btn.pressed.connect(cb)
	cell.add_child(btn)
	var line := ColorRect.new()
	line.custom_minimum_size = Vector2(0, 3)
	line.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.color = GOLD if active else Color(0.35, 0.26, 0.22, 0.55)
	cell.add_child(line)
	return cell


func _build_crew_hall() -> void:
	var bar := PanelContainer.new()
	bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var bar_sb := StyleBoxFlat.new()
	bar_sb.bg_color = Color("2e211c")
	bar_sb.set_corner_radius_all(4)
	bar_sb.set_content_margin_all(4)
	bar_sb.content_margin_bottom = 2
	bar_sb.border_color = BORDER
	bar_sb.set_border_width_all(2)
	bar.add_theme_stylebox_override("panel", bar_sb)
	_content.add_child(bar)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 0)
	row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_child(row)
	_recruit_cell = _sub_tab_cell(I18n.t("hq.sub.recruit"), load(FACE), sub_tab == "recruit", func() -> void: _set_sub_tab("recruit"))
	row.add_child(_recruit_cell)
	row.add_child(_sub_tab_cell(I18n.t("hq.sub.shop"), _menu_atlas(MENU_ICON["shop"]), sub_tab == "shop", func() -> void: _set_sub_tab("shop")))
	match sub_tab:
		"shop":
			_build_shop()
		_:
			_build_crew()


func _build_crew() -> void:
	var p := _row()
	var h := HBoxContainer.new()
	p.add_child(h)
	var cost := Profile.dorm_next_cost()
	var info_txt := I18n.t("hq.dorm_info", [Profile.dorm_level, Profile.capacity()])
	if cost >= 0:
		info_txt += I18n.t("hq.dorm_expand_hint", [int(Profile.DORM[Profile.dorm_level]["cap"])])
	var info := _label(info_txt, 11)
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	h.add_child(info)
	var b := _button(I18n.t("hq.expand", [_comma(cost)]) if cost >= 0 else I18n.t("hq.max_level"), func() -> void: _try(Profile.upgrade_dorm(), Profile.dorm_error(), I18n.t("msg.dorm_upgraded")), 110, 30)
	b.disabled = Profile.dorm_error() != ""
	h.add_child(b)
	_content.add_child(_label(I18n.t("hq.recruits_header", [_comma(Profile.next_recruit_cost())]), 11, GOLD))
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 6)
	grid.add_theme_constant_override("v_separation", 6)
	_content.add_child(grid)
	_recruit_btn = null
	for look: String in Profile.RECRUITS:
		var card := _panel(PANEL_ROW)
		card.custom_minimum_size = Vector2(130, 0)
		grid.add_child(card)
		var ch := HBoxContainer.new()
		card.add_child(ch)
		ch.add_child(_hamster_icon(look))
		var cv := VBoxContainer.new()
		ch.add_child(cv)
		cv.add_child(_label(Profile.recruit_name(look), 11))
		var hired := Profile.recruits.has(look)
		var err := Profile.recruit_error(look)
		# 영입 버튼: 해씨 그림 + 값 (글자 "Hire" 없이, 사용자 요청 2026-12-18)
		var rb := _button(I18n.t("hq.join") if hired else "", func() -> void: _try(Profile.recruit(look), Profile.recruit_error(look), I18n.t("msg.recruited", [Profile.recruit_name(look)])), 84, 22)
		if not hired:
			_price_content(rb, Profile.next_recruit_cost())
		rb.disabled = hired or err != ""
		cv.add_child(rb)
		if _recruit_btn == null and not rb.disabled:
			_recruit_btn = rb


func _build_shop() -> void:
	_content.add_child(_label(I18n.t("hq.shop_header"), 10, DIM))
	for id: String in Profile.SHOP_ORDER:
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
		var nm := Profile.shop_name(id)
		v.add_child(_label(I18n.t("hq.gear_level", [nm, lv, mx]), 12, GOLD))
		var desc := _label(Profile.shop_desc(id), 10, DIM)
		desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		desc.custom_minimum_size = Vector2(220, 0)
		v.add_child(desc)
		var cost := Profile.shop_cost(id)
		var b := _button(I18n.t("hq.buy", [_comma(cost)]) if cost >= 0 else I18n.t("hq.bought"), func() -> void: _try(Profile.buy(id), Profile.shop_error(id), I18n.t("msg.bought", [nm])), 96, 30, BTN_BUY)
		b.disabled = Profile.shop_error(id) != ""
		h.add_child(b)

	_content.add_child(_label(I18n.t("hq.consumables"), 11, GOLD))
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
		var nm := Profile.shop_name(id)
		v.add_child(_label(I18n.t("hq.owned_count", [nm, Profile.item_count(id), int(c["max"])]), 12, GOLD))
		var desc := _label(Profile.shop_desc(id), 10, DIM)
		desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		desc.custom_minimum_size = Vector2(220, 0)
		v.add_child(desc)
		var b := _button(I18n.t("hq.buy", [_comma(int(c["cost"]))]), func() -> void: _try(Profile.buy_consumable(id), Profile.consumable_error(id), I18n.t("msg.got_consumable", [nm])), 96, 30, BTN_BUY)
		b.disabled = Profile.consumable_error(id) != ""
		h.add_child(b)


func _try(ok: bool, err: String, msg: String) -> void:
	toast(msg if ok else err)


static func _comma(n: int) -> String:
	var s := str(absi(n))
	var out := ""
	while s.length() > 3:
		out = "," + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	return ("-" if n < 0 else "") + s + out


# --- 금고 -------------------------------------------------------------------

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
	var head := _label(I18n.t("hq.vault_header", [got, Profile.VAULT.size()]), 11, GOLD)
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
		cv.add_child(_label(I18n.t("hq.chapter_fmt", [v["chapter"], Profile.vault_place(v)]), 10, DIM))
		if v["item"] != "":
			var it: ItemData = load("res://data/items/%s.tres" % v["item"])
			cv.add_child(_item_icon(it, 40, owned))
		else:
			var lock := _label(I18n.t("ui.locked"), 12, DIM)
			lock.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			lock.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			lock.custom_minimum_size = Vector2(0, 40)
			cv.add_child(lock)
		cv.add_child(_label(Profile.vault_treasure(v) if owned else "???", 11, GOLD if owned else DIM))
		cv.add_child(_label(I18n.t("hq.on_display") if owned else I18n.t("hq.crew_need", [int(v["crew"])]), 10, GOOD if owned else DIM))
