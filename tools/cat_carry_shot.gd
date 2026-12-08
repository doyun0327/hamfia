extends SceneTree
## 확인용 캡처: 바구니 멘 고양이 4방향 (잡힌 햄스터 = 대장 + 동료). 실제 게임 렌더링 그대로.
## 사용: OUT=/절대/경로.png Godot --path . -s res://tools/cat_carry_shot.gd
const CAT := preload("res://scenes/mission/cat/cat.gd")
var _n := 0
var _cats := []

func _initialize() -> void:
	var bg := ColorRect.new()
	bg.color = Color("e8d2a8")
	bg.size = Vector2(640, 360)
	root.add_child(bg)
	var looks := [["leader"], ["leader", "golden"], ["golden", "black", "leader"], ["leader"]]
	var dirs := ["down", "up", "left", "right"]
	for i in 4:
		var c = CAT.new()
		c.position = Vector2(90 + i * 150, 250)
		root.add_child(c)
		c.set("_dir", dirs[i])
		c.set_meta("looks", looks[i])
		_cats.append(c)

func _process(_d: float) -> bool:
	_n += 1
	if _n == 3:
		for c in _cats:
			for l in c.get_meta("looks"):
				c.call("carry", l)
	if _n == 20:
		var img := root.get_texture().get_image()
		img.resize(img.get_width() * 2, img.get_height() * 2, Image.INTERPOLATE_NEAREST)
		img.save_png(OS.get_environment("OUT"))
		return true
	return false
