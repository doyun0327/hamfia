extends Node
## 개발용: 명령줄 인자로 화면을 PNG로 저장하고 종료한다.
## 예) godot --path . -- --capture=C:/tmp/shot.png --capture-frame=600 --size=32 --autopilot

var args := {}
var _capture_path := ""
var _capture_frame := 0


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--"):
			var kv := a.substr(2).split("=", true, 1)
			args[kv[0]] = kv[1] if kv.size() > 1 else "true"
	_capture_path = args.get("capture", "")
	_capture_frame = int(args.get("capture-frame", "120"))
	set_process(_capture_path != "")


func has_arg(key: String) -> bool:
	return args.has(key)


func get_arg(key: String, default: String = "") -> String:
	return args.get(key, default)


func _process(_delta: float) -> void:
	if Engine.get_process_frames() < _capture_frame:
		return
	set_process(false)
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var err := img.save_png(_capture_path)
	print("[capture] saved %s (%s)" % [_capture_path, error_string(err)])
	get_tree().quit()
