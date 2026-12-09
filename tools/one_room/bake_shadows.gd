extends SceneTree
## 원룸 가구 그림자(shadows.png) 굽기. Pillow 없이 Godot 로 만든다.
## 규칙은 tools/house_art/build_map.py 와 같다: 가구 그림 아래쪽 절반의 실루엣을 (+4, +3) 옮겨 반투명으로.
## 사용: Godot --headless --path . -s res://tools/one_room/bake_shadows.gd

const MAP_DIR := "res://assets/chapter1_oneroom/map/"
const ALPHA := 70


func _init() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MAP_DIR + "map.json"))
	var asset_dir: String = data.get("asset_dir", MAP_DIR)
	var T := int(data["tile_size"])
	var W := int(data["width"]) * T
	var H := int(data["height"]) * T
	# 그림자 색은 인간의 집 그림자에서 가져온다
	var color := _shadow_color(asset_dir + "shadows.png")
	var mask := PackedByteArray()
	mask.resize(W * H)
	for o: Dictionary in data["objects"]:
		if o["kind"] != "furniture":
			continue
		var img := Image.load_from_file(ProjectSettings.globalize_path(asset_dir + o["sprite"]))
		var ox := int(o["x"]) + 4
		var oy := int(o["y"]) + 3
		for y in range(img.get_height() / 2, img.get_height()):
			for x in img.get_width():
				if img.get_pixel(x, y).a > 0.0:
					var px := ox + x
					var py := oy + y
					if px >= 0 and py >= 0 and px < W and py < H:
						mask[py * W + px] = 1
	var out := Image.create_empty(W, H, false, Image.FORMAT_RGBA8)
	var c := Color(color, ALPHA / 255.0)
	for y in H:
		for x in W:
			if mask[y * W + x]:
				out.set_pixel(x, y, c)
	var path := ProjectSettings.globalize_path(MAP_DIR + "shadows.png")
	out.save_png(path)
	print("shadows: ", path)
	quit()


func _shadow_color(path: String) -> Color:
	var img := Image.load_from_file(ProjectSettings.globalize_path(path))
	for y in img.get_height():
		for x in img.get_width():
			var p := img.get_pixel(x, y)
			if p.a > 0.0:
				return Color(p.r, p.g, p.b)
	return Color(0.16, 0.1, 0.1)
