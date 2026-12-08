extends Node
## 최상위 장면. 모드 선택 → 혼자 출동(기존 Mission) / 친구와 출동(로비·멀티 월드).
## 화면 비율·전체화면은 여기서 다루고, 작전 규칙 로직은 Mission / UI는 MissionHud 가 맡는다.

const MODE_SELECT := preload("res://scenes/menu/ModeSelect.tscn")
const HQ_SCENE := preload("res://scenes/hq/HQ.tscn")
const MISSION_SCENE := preload("res://scenes/mission/Mission.tscn")


func _ready() -> void:
	# 캡처·헤드리스 테스트는 곧바로 작전 장면이 필요하므로 모드 선택을 건너뛴다.
	if DebugCapture.has_arg("hq"):   # 개발용: 본부 화면 바로 열기 (--hq=shop|crew|ops)
		show_hq()
		var hq: HQ = get_child(get_child_count() - 1)
		if DebugCapture.get_arg("hq") in ["shop", "crew", "ops"]:
			hq._set_tab(DebugCapture.get_arg("hq"))
		return
	if DebugCapture.has_arg("demo") or DebugCapture.has_arg("autopilot") or DebugCapture.has_arg("stage") or _is_test_run():
		add_child(preload("res://scenes/mission/Mission.tscn").instantiate())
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


# --- 혼자 출동: 본부 ↔ 작전 (캠페인) ---------------------------------------------

func _clear() -> void:
	for c in get_children():
		c.queue_free()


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
		else:
			show_hq())
	add_child(m)
