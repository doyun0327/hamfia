extends Node
## 최상위 장면. 언어 선택(최초) → 모드 선택 → 혼자 출동(기존 Mission) / 친구와 출동(로비·멀티 월드).
## 화면 비율·전체화면은 여기서 다루고, 작전 규칙 로직은 Mission / UI는 MissionHud 가 맡는다.

const MODE_SELECT := preload("res://scenes/menu/ModeSelect.tscn")
const LANG_SELECT := preload("res://scenes/menu/LanguageSelect.tscn")
const HQ_SCENE := preload("res://scenes/hq/HQ.tscn")
const MISSION_SCENE := preload("res://scenes/mission/Mission.tscn")


const UI_FONT := "res://assets/common/fonts/NanumGothic-Regular.ttf"   # 나눔고딕 (OFL). 한글·영문 공용


func _ready() -> void:
	# 모든 화면(모드 선택·로비·고양이 말풍선 등)의 기본 글꼴. project.godot 의 gui/theme/custom_font 는
	# 헤드리스 --import 를 멈추게 해서(4.7.2) 여기서 정한다
	if ResourceLoader.exists(UI_FONT):
		var font: Font = load(UI_FONT)
		ThemeDB.fallback_font = font
		ThemeDB.get_default_theme().default_font = font
	if DebugCapture.has_arg("hq"):
		show_hq()
		var hq: HQ = get_child(get_child_count() - 1)
		if DebugCapture.get_arg("hq") in ["shop", "crew", "ops", "vault", "codex", "settings"]:
			hq._set_tab(DebugCapture.get_arg("hq"))
		return
	if DebugCapture.has_arg("stage") and not DebugCapture.has_arg("capture") and not DebugCapture.has_arg("autopilot") and not _is_test_run():
		start_stage(load("res://data/stages/%s.tres" % DebugCapture.get_arg("stage")))
		return
	if DebugCapture.has_arg("demo") or DebugCapture.has_arg("autopilot") or DebugCapture.has_arg("stage") or _is_test_run():
		add_child(preload("res://scenes/mission/Mission.tscn").instantiate())
	elif I18n.needs_language_select():
		show_language_select()
	else:
		add_child(MODE_SELECT.instantiate())


func _is_test_run() -> bool:
	var scene := str(get_tree().current_scene.scene_file_path) if get_tree().current_scene else ""
	return scene.begins_with("res://tests/")


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("fullscreen"):
		_toggle_fullscreen()
		get_viewport().set_input_as_handled()


func _toggle_fullscreen() -> void:
	var mode := DisplayServer.window_get_mode()
	if mode == DisplayServer.WINDOW_MODE_FULLSCREEN or mode == DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	else:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)


func _clear() -> void:
	for c in get_children():
		c.queue_free()


func show_language_select() -> void:
	_clear()
	var ls := LANG_SELECT.instantiate()
	ls.chosen.connect(func(_code: String) -> void: show_menu())
	add_child(ls)


func show_menu() -> void:
	_clear()
	add_child(MODE_SELECT.instantiate())


func show_hq() -> void:
	_clear()
	var hq: HQ = HQ_SCENE.instantiate()
	hq.start_stage.connect(start_stage)
	hq.back_to_menu.connect(show_menu)
	add_child(hq)


func start_stage(stage: StageData) -> void:
	_clear()
	var m: Mission = MISSION_SCENE.instantiate()
	m.setup_campaign(stage)
	m.leave.connect(func(action: String) -> void:
		if action == "retry":
			start_stage(stage)
		elif action == "next" and m.next_stage():
			start_stage(m.next_stage())
		else:
			show_hq())
	add_child(m)
