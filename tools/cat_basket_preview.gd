extends SceneTree
## 고양이 + 멜빵 + 바구니(+잡힌 햄스터 머리) 미리보기 그림. 위: 대기 프레임 4방향, 아래: 걷기 프레임 4방향 (3배 확대)
## 사용: HAM=walk/leader_4dir.png OUT=/절대/경로.png Godot --headless --path . -s res://tools/cat_basket_preview.gd
func _img(p: String) -> Image:
	var i := Image.load_from_file(ProjectSettings.globalize_path(p)); i.convert(Image.FORMAT_RGBA8); return i
func _init():
	var sheet := _img("res://assets/sprites/cat/cat_4dir.png")
	var harness := _img("res://assets/sprites/cat/cat_harness_4dir.png")
	var back := _img("res://assets/sprites/cat/cat_basket_back.png")
	var front := _img("res://assets/sprites/cat/cat_basket_front.png")
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/cat/cat_basket.json"))
	var ham := _img("res://assets/sprites/hamster/" + OS.get_environment("HAM"))
	var rows := int(meta.get("head_rows", 21))
	var head := ham.get_region(Rect2i(4*32, 0, 32, rows))
	var hs := float(meta.get("head_scale", 1.0))
	if hs != 1.0: head.resize(int(32*hs), int(rows*hs), Image.INTERPOLATE_NEAREST)
	var bw := back.get_width()
	var bh := back.get_height()
	var frames := [0, 8, 16, 24, 2, 10, 18, 26]
	var out := Image.create_empty(88*4, 72*2, false, Image.FORMAT_RGBA8)
	out.fill(Color("d8c3a0"))
	for k in frames.size():
		var f: int = frames[k]
		var cell := Image.create_empty(88, 72, false, Image.FORMAT_RGBA8)
		var r := Rect2i((f%8)*88, (f/8)*72, 88, 72)
		var bas := Image.create_empty(bw, bh, false, Image.FORMAT_RGBA8)
		bas.blend_rect(back, Rect2i(0,0,bw,bh), Vector2i.ZERO)
		bas.blend_rect(head, Rect2i(Vector2i.ZERO, head.get_size()), Vector2i((bw - head.get_width())/2, int(meta["ham_y"])))
		bas.blend_rect(front, Rect2i(0,0,bw,bh), Vector2i.ZERO)
		var a: Array = meta["anchors"][f]
		var bp := Vector2i(int(a[0]) - bw/2, int(a[1]) - bh)
		var behind: bool = meta["behind"][f/8]
		if behind: cell.blend_rect(bas, Rect2i(0,0,bw,bh), bp)
		cell.blend_rect(sheet, r, Vector2i.ZERO)
		cell.blend_rect(harness, r, Vector2i.ZERO)
		if not behind: cell.blend_rect(bas, Rect2i(0,0,bw,bh), bp)
		out.blend_rect(cell, Rect2i(0,0,88,72), Vector2i((k%4)*88, (k/4)*72))
	out.resize(out.get_width()*3, out.get_height()*3, Image.INTERPOLATE_NEAREST)
	out.save_png(OS.get_environment("OUT"))
	quit()
