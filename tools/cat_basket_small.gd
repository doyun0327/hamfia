extends SceneTree
## 고양이 등 바구니 작게·단순하게 (D48 개정 B안, 2026-12-08 사용자 피드백 "가방 멘 고양이가 어색해").
## 예전(tools/cat_basket.py): 바구니 36×40 이 고양이 몸통 절반보다 크고, 정면·뒷모습에도 멜빵, 잡힌 햄스터 머리가 통째로.
## 지금:
##   - 바구니 24×26 (같은 팔레트·엮은 무늬), 옆모습에선 등에 SINK 만큼 파묻힘
##   - 끈: 바구니 앞에서 목을 감아 턱 밑에 리본으로 묶음 (사용자 요청 "고양이 머리 밑에 묶은 것처럼").
##     옆모습 = 바구니 앞 → 머리 뒤 목을 따라 → 턱 밑 리본, 정면 = 턱 밑 목줄 + 리본, 뒷모습 = 끈 안 보임
##   - 잡힌 햄스터는 반 크기 머리(햄스터 그림이 16px 도트를 2배로 키운 것이라 반으로 줄여도 그대로)로 귀·눈만 테두리 위로
## 덮어쓰는 파일: assets/sprites/cat/cat_basket_back.png, cat_basket_front.png, cat_harness_4dir.png, cat_basket.json
## 미리보기: tools/cat_basket_preview.gd
## 사용: Godot --headless --path . -s res://tools/cat_basket_small.gd

const DIR := "res://assets/sprites/cat/"
const CW := 88
const CH := 72
const BW := 24
const BH := 26
const RIM_Y := 13          # 바구니 그림 안 앞 테두리 윗줄
const HEAD_ROWS := 18      # 햄스터 정면 그림에서 쓰는 윗부분 (반 크기로 9줄: 귀~코)
const HEAD_SCALE := 0.5
const HAM_Y := RIM_Y - 10  # 반 크기 머리 윗변: 귀·눈이 테두리 위로
const SIDE_SINK := 8       # 옆모습: 바구니 밑변을 등선보다 이만큼 아래로
const FRONT_PEEK := 16     # 정면: 바구니 밑변을 머리 꼭대기보다 이만큼 아래로 (머리 뒤로 위쪽만 보임)
const BACK_DROP := 30      # 뒷모습: 바구니 밑변 = 등 꼭대기 + 이만큼
const NECK_X := 9          # 옆모습: 목줄이 시작하는 곳 = 바구니 가운데에서 머리 쪽으로 이만큼
const NECK_LEN := 24       # 옆모습: 목줄 길이 (등선에서 턱 밑까지)
const COLLAR_FRONT := 32   # 정면: 목줄 높이 = 머리 꼭대기 + 이만큼 (턱 바로 밑)

const INK := Color("3e2a2a")
const LIGHT := Color("e6c792")
const MID := Color("d1a873")
const DARK := Color("b88a5c")
const SHADE := Color("9a6b45")
const HOLE := Color("5a3a34")
const STRAP := Color("7a3e30")
const STRAP_L := Color("a5583f")
const GOLD := Color("ecc874")
const GOLD_D := Color("a8782c")
const STRAP_INK := Color("3a2b2e")


func _init() -> void:
	var back := Image.create_empty(BW, BH, false, Image.FORMAT_RGBA8)
	var front := Image.create_empty(BW, BH, false, Image.FORMAT_RGBA8)
	_draw_back(back)
	_draw_front(front)
	back.save_png(ProjectSettings.globalize_path(DIR + "cat_basket_back.png"))
	front.save_png(ProjectSettings.globalize_path(DIR + "cat_basket_front.png"))

	var sheet := Image.load_from_file(ProjectSettings.globalize_path(DIR + "cat_4dir.png"))
	sheet.convert(Image.FORMAT_RGBA8)
	var harness := Image.create_empty(CW * 8, CH * 4, false, Image.FORMAT_RGBA8)
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + "cat_basket.json"))
	var anchors: Array = meta["anchors"]
	for f in 32:
		var row := f / 8
		var ox := (f % 8) * CW
		var oy := row * CH
		var ax := int(anchors[f][0])
		var top := _top(sheet, ox + ax, oy)
		match row:
			0:
				anchors[f] = [ax, top + FRONT_PEEK]
				_collar_front(harness, sheet, ox, oy, ax, top + COLLAR_FRONT)
			1:
				anchors[f] = [ax, top + BACK_DROP]
			_:
				anchors[f] = [ax, top + SIDE_SINK]
				_collar_side(harness, sheet, ox, oy, ax, -1 if row == 2 else 1)
	harness.save_png(ProjectSettings.globalize_path(DIR + "cat_harness_4dir.png"))
	meta["anchors"] = anchors
	meta["size"] = [BW, BH]
	meta["rim_y"] = RIM_Y
	meta["ham_y"] = HAM_Y
	meta["head_rows"] = HEAD_ROWS
	meta["head_scale"] = HEAD_SCALE
	var fa := FileAccess.open(DIR + "cat_basket.json", FileAccess.WRITE)
	fa.store_string(JSON.stringify(meta))
	fa.close()
	print("small basket %dx%d, anchors front %s side %s" % [BW, BH, anchors[0], anchors[16]])
	quit()


# --- 바구니 -------------------------------------------------------------------

## 손잡이 + 어두운 입구 (잡힌 햄스터보다 뒤)
func _draw_back(img: Image) -> void:
	var cx := BW / 2.0
	for y in RIM_Y + 1:
		for x in BW:
			var d := pow((x + 0.5 - cx) / 9.5, 2) + pow((y + 0.5 - RIM_Y) / 12.5, 2)
			if d > 0.66 and d <= 1.0:
				img.set_pixel(x, y, LIGHT if (x / 2 + y / 2) % 2 == 0 else MID)
			elif (d > 1.0 and d <= 1.2) or (d > 0.5 and d <= 0.66):
				img.set_pixel(x, y, INK)
	for y in range(RIM_Y - 2, RIM_Y + 3):
		for x in BW:
			var d := pow((x + 0.5 - cx) / 10.5, 2) + pow((y + 0.5 - RIM_Y - 0.5) / 2.6, 2)
			if d <= 0.75:
				img.set_pixel(x, y, HOLE)
			elif d <= 1.0:
				img.set_pixel(x, y, INK)


## 앞 테두리 + 엮은 몸통 (햄스터 아랫몸을 가린다)
func _draw_front(img: Image) -> void:
	for y in range(RIM_Y, BH):
		var inset := 0 if y < RIM_Y + 3 else (y - RIM_Y - 3) / 3
		var x0 := inset
		var x1 := BW - 1 - inset
		for x in range(x0, x1 + 1):
			var c: Color
			if x == x0 or x == x1 or y == BH - 1:
				c = INK
			elif y < RIM_Y + 2:
				c = LIGHT if (x / 2) % 2 == 0 else MID       # 테두리
			elif y == RIM_Y + 2:
				c = SHADE
			elif (y - RIM_Y - 3) % 3 == 2:
				c = SHADE                                    # 엮은 줄 사이 그림자
			else:
				var band := (y - RIM_Y - 3) / 3
				c = LIGHT if ((x + band * 2) / 2) % 2 == 0 else DARK
			img.set_pixel(x, y, c)
	for x in range(1, BW - 1):
		img.set_pixel(x, RIM_Y - 1, INK)


# --- 목줄 + 리본 -------------------------------------------------------------------

## 옆모습: 바구니 앞 → 머리 뒤 목을 따라 턱 쪽으로 비스듬히 → 턱 밑 리본
func _collar_side(harness: Image, sheet: Image, ox: int, oy: int, ax: int, fwd: int) -> void:
	var x0 := ax + fwd * NECK_X
	var y0 := _top(sheet, ox + x0, oy) + 2
	var mask := {}
	var p := Vector2(x0, y0)
	var dir := Vector2(fwd * 0.32, 1.0).normalized()
	var last := Vector2i(x0, y0)
	for i in NECK_LEN:
		var q := Vector2i(roundi(p.x), roundi(p.y))
		if not _in(sheet, ox, oy, q):
			break
		last = q
		mask[q + Vector2i(-1, 0)] = STRAP
		mask[q] = STRAP_L
		mask[q + Vector2i(1, 0)] = STRAP
		p += dir
	_paint(harness, sheet, ox, oy, mask)
	_bow(harness, ox, oy, last + Vector2i(0, 1))


## 정면: 턱 밑 목을 가로지르는 줄 + 가운데 리본
func _collar_front(harness: Image, sheet: Image, ox: int, oy: int, ax: int, y: int) -> void:
	var mask := {}
	for x in CW:
		for dy in range(0, 2):
			if sheet.get_pixel(ox + x, oy + y + dy).a > 0.0:
				mask[Vector2i(x, y + dy)] = STRAP_L if dy == 0 else STRAP
	_paint(harness, sheet, ox, oy, mask)
	_bow(harness, ox, oy, Vector2i(ax, y + 1))


## 끈 칠하기 (고양이 그림 안쪽만) + 아래·옆 어두운 테두리
func _paint(harness: Image, sheet: Image, ox: int, oy: int, mask: Dictionary) -> void:
	for k: Vector2i in mask:
		if _in(sheet, ox, oy, k):
			harness.set_pixel(ox + k.x, oy + k.y, mask[k])
	for k: Vector2i in mask:
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = k + d
			if not mask.has(n) and _in(sheet, ox, oy, n) and harness.get_pixel(ox + n.x, oy + n.y).a <= 0.0:
				harness.set_pixel(ox + n.x, oy + n.y, STRAP_INK)


## 리본 매듭 (가운데 c). 고양이 그림 밖으로 살짝 나와도 그린다 (턱 밑에 달랑)
const BOW := [
	"##...##",
	"#o#.#o#",
	"#oo*oo#",
	"#o#*#o#",
	"##.#.##",
	"..#.#..",
]


func _bow(harness: Image, ox: int, oy: int, c: Vector2i) -> void:
	for y in BOW.size():
		var line: String = BOW[y]
		for x in line.length():
			var ch := line[x]
			if ch == ".":
				continue
			var k := c + Vector2i(x - 3, y - 2)
			if k.x < 0 or k.y < 0 or k.x >= CW or k.y >= CH:
				continue
			harness.set_pixel(ox + k.x, oy + k.y, STRAP_INK if ch == "#" else (GOLD if ch == "*" else STRAP_L))


func _in(sheet: Image, ox: int, oy: int, k: Vector2i) -> bool:
	return k.x >= 0 and k.y >= 0 and k.x < CW and k.y < CH and sheet.get_pixel(ox + k.x, oy + k.y).a > 0.0


## 칸 안 x 열에서 고양이 그림의 맨 윗점
func _top(img: Image, x: int, oy: int) -> int:
	for y in CH:
		if img.get_pixel(x, oy + y).a > 0.0:
			return y
	return 0
