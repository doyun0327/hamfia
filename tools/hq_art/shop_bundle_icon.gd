extends SceneTree
## 상점 아이콘 띠(assets/common/ui/shop_icons.png, 16px 칸)에 「도둑 보따리」(index 6)를 그려 붙인다.
## 초록 바탕에 흰 덩굴무늬 보자기, 위에 묶은 매듭. 이미 7칸이면 7번째 칸을 다시 그린다.
## 사용: Godot --headless --path . -s res://tools/hq_art/shop_bundle_icon.gd
const PATH := "res://assets/common/ui/shop_icons.png"
const INDEX := 6
const INK := Color("3a2b2e")
const G0 := Color("2f8a4e")
const G1 := Color("46ad66")
const G2 := Color("1f6a3a")
const W := Color("f4f1e6")

const ART := [
	"................",
	"......#..#......",
	".....#k##k#.....",
	"......#kk#......",
	".....#kkkk#.....",
	"....#gggggg#....",
	"...#gGgwggGg#...",
	"..#gGwgggwgGg#..",
	"..#gwgggwggwg#..",
	".#ggggwgggwgdg#.",
	".#gwgggwggggdg#.",
	".#ggwgggggwddg#.",
	".#dgggwggwgddd#.",
	"..#dddggggddd#..",
	"...##########...",
	"................",
]

func _init() -> void:
	var img := Image.load_from_file(ProjectSettings.globalize_path(PATH))
	img.convert(Image.FORMAT_RGBA8)
	var need := (INDEX + 1) * 16
	if img.get_width() < need:
		var big := Image.create_empty(need, 16, false, Image.FORMAT_RGBA8)
		big.blit_rect(img, Rect2i(0, 0, img.get_width(), 16), Vector2i.ZERO)
		img = big
	var ox := INDEX * 16
	img.fill_rect(Rect2i(ox, 0, 16, 16), Color(0, 0, 0, 0))
	var pal := {"#": INK, "g": G0, "G": G1, "d": G2, "w": W, "k": G1}
	for y in 16:
		var line: String = ART[y]
		for x in 16:
			var ch := line[x]
			if pal.has(ch):
				img.set_pixel(ox + x, y, pal[ch])
	img.save_png(ProjectSettings.globalize_path(PATH))
	print("bundle icon drawn, strip width ", img.get_width())
	quit()
