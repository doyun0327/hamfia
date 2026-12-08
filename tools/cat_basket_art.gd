extends SceneTree
## 바구니 멘 고양이 시트 만들기 (D48 A안, 2026-12-08 사용자 그림 3장: 정면·옆·뒤).
## 1) 원본에서 흰 배경을 지우고(테두리에서 채우기) 세 그림을 오려 낸다
## 2) 고양이 몸 키가 지금 고양이(약 61px)와 같도록 칸마다 가장 많은 색으로 줄인다
## 3) 그림 속 햄스터를 지우고(자리 표시만 남김) 실제 잡힌 햄스터 머리를 넣을 자리·앞 가림 줄을 기록한다
## 4) 4방향(옆은 좌우 반전) × 8칸 시트 + 앞 가림 시트 + 자리 JSON
## 사용: SRC=/원본.webp Godot --headless --path . -s res://tools/cat_basket_art.gd
##   → assets/sprites/cat/cat_carry_4dir.png (햄스터 뒤), cat_carry_front_4dir.png (햄스터 앞 가림), cat_carry.json
##   원본은 assets/sprites/cat/source/cat_basket_ref.webp 에 둔다
##   STEP=cut / STEP=hole 이면 확인용 그림만 OUT 폴더에 저장

const BG_TOL := 0.10
## 원본 한 도트 크기 (px). 고양이 정면 키(귀 끝~발) 약 470px → 61px
const BLOCK := 7.7


func _init() -> void:
	var src := Image.load_from_file(OS.get_environment("SRC"))
	src.convert(Image.FORMAT_RGBA8)
	var mask := _background(src)
	var figs := _figures(mask, src.get_width(), src.get_height())
	print("figures: ", figs)
	var small: Array[Image] = []
	for r: Rect2i in figs:
		small.append(_clean(_downscale(src, mask, r)))
	if OS.get_environment("STEP") == "" or OS.get_environment("STEP") == "sheet":
		_build_sheet(small)
		quit()
		return
	if OS.get_environment("STEP") == "hole":
		var dir := OS.get_environment("OUT").get_base_dir()
		var heads := [_head(0), _head(0), _head(1)]
		var w := 0
		var h := 0
		for i in 3:
			var v := _carve(small[i], VIEWS[i])
			var comp: Image = v["back"].duplicate()
			var hp: Vector2i = v["head"]
			comp.blend_rect(heads[i], Rect2i(Vector2i.ZERO, heads[i].get_size()), hp)
			comp.blend_rect(v["front"], Rect2i(Vector2i.ZERO, comp.get_size()), Vector2i.ZERO)
			comp.save_png(dir + "/comp_%d.png" % i)
			_grid(comp).save_png(dir + "/cgrid_%d.png" % i)
		quit()
		return
	if OS.get_environment("STEP") == "cut":
		var w := 0
		var h := 0
		for im in small:
			w += im.get_width() + 4
			h = maxi(h, im.get_height())
		var out := Image.create_empty(w, h, false, Image.FORMAT_RGBA8)
		out.fill(Color("d8c3a0"))
		var x := 0
		for im in small:
			out.blend_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i(x, h - im.get_height()))
			print("  size ", im.get_size())
			x += im.get_width() + 4
		out.resize(out.get_width() * 5, out.get_height() * 5, Image.INTERPOLATE_NEAREST)
		out.save_png(OS.get_environment("OUT"))
		for i in small.size():
			small[i].save_png(OS.get_environment("OUT").get_base_dir() + "/view_%d.png" % i)
			_grid(small[i]).save_png(OS.get_environment("OUT").get_base_dir() + "/grid_%d.png" % i)
	quit()


## 배경 = 가장자리에서 이어진, 모서리 색과 비슷한 칸 (true = 배경)
func _background(img: Image) -> PackedByteArray:
	var w := img.get_width()
	var h := img.get_height()
	var bg := img.get_pixel(0, 0)
	var m := PackedByteArray()
	m.resize(w * h)
	var stack: Array[Vector2i] = []
	for x in w:
		stack.append(Vector2i(x, 0))
		stack.append(Vector2i(x, h - 1))
	for y in h:
		stack.append(Vector2i(0, y))
		stack.append(Vector2i(w - 1, y))
	while not stack.is_empty():
		var p: Vector2i = stack.pop_back()
		if p.x < 0 or p.y < 0 or p.x >= w or p.y >= h or m[p.y * w + p.x]:
			continue
		var c := img.get_pixel(p.x, p.y)
		if absf(c.r - bg.r) + absf(c.g - bg.g) + absf(c.b - bg.b) > BG_TOL * 3.0:
			continue
		m[p.y * w + p.x] = 1
		stack.append(p + Vector2i(1, 0))
		stack.append(p + Vector2i(-1, 0))
		stack.append(p + Vector2i(0, 1))
		stack.append(p + Vector2i(0, -1))
	return m


## 배경이 아닌 열이 이어진 구간 = 그림 하나
func _figures(m: PackedByteArray, w: int, h: int) -> Array[Rect2i]:
	var out: Array[Rect2i] = []
	var start := -1
	for x in w + 1:
		var any := false
		if x < w:
			for y in h:
				if not m[y * w + x]:
					any = true
					break
		if any and start < 0:
			start = x
		elif not any and start >= 0:
			if x - start > 40:
				var y0 := h
				var y1 := 0
				for xx in range(start, x):
					for y in h:
						if not m[y * w + xx]:
							y0 = mini(y0, y)
							y1 = maxi(y1, y)
				out.append(Rect2i(start, y0, x - start, y1 - y0 + 1))
			start = -1
	return out


## 칸마다 가장 많은 색 (5비트로 묶어 센 뒤 그 묶음의 평균). 칸 절반 이상이 배경이면 투명
func _downscale(img: Image, m: PackedByteArray, r: Rect2i) -> Image:
	var w := img.get_width()
	var ow := ceili(r.size.x / BLOCK)
	var oh := ceili(r.size.y / BLOCK)
	var out := Image.create_empty(ow, oh, false, Image.FORMAT_RGBA8)
	for oy in oh:
		for ox in ow:
			var counts := {}
			var sums := {}
			var bgn := 0
			var n := 0
			var x0 := r.position.x + int(ox * BLOCK + BLOCK * 0.2)
			var x1 := r.position.x + int((ox + 1) * BLOCK - BLOCK * 0.2)
			var y0 := r.position.y + int(oy * BLOCK + BLOCK * 0.2)
			var y1 := r.position.y + int((oy + 1) * BLOCK - BLOCK * 0.2)
			for y in range(y0, mini(y1 + 1, img.get_height())):
				for x in range(x0, mini(x1 + 1, w)):
					n += 1
					if m[y * w + x]:
						bgn += 1
						continue
					var c := img.get_pixel(x, y)
					var key := (int(c.r * 31) << 10) | (int(c.g * 31) << 5) | int(c.b * 31)
					counts[key] = int(counts.get(key, 0)) + 1
					var s: Color = sums.get(key, Color(0, 0, 0, 0))
					sums[key] = Color(s.r + c.r, s.g + c.g, s.b + c.b, s.a + 1.0)
			if n == 0 or bgn * 2 >= n or counts.is_empty():
				continue
			var best := -1
			var bc := 0
			for k in counts:
				if int(counts[k]) > bc:
					bc = counts[k]
					best = k
			var s: Color = sums[best]
			out.set_pixel(ox, oy, Color(s.r / s.a, s.g / s.a, s.b / s.a, 1.0))
	return out


const INK := Color("3e2a2a")


static func _lum(c: Color) -> float:
	return 0.3 * c.r + 0.59 * c.g + 0.11 * c.b


## 다듬기: 테두리의 빨간 티(webp 번짐) → 테두리색, 테두리 밖 밝은 점(수염·번짐) 지우기, 바깥 테두리 다시 두르기
func _clean(img: Image) -> Image:
	var w := img.get_width()
	var h := img.get_height()
	for y in h:
		for x in w:
			var c := img.get_pixel(x, y)
			if c.a > 0.0 and c.r > c.g + 0.22 and c.r > c.b + 0.22 and c.g < 0.55:
				img.set_pixel(x, y, INK)
	# 테두리 밖으로 삐져나온 밝은 점(수염 등) 지우기: 그림 가장자리에서 투명·밝은 칸을 따라 채우고
	# (어두운 테두리에서 멈춤) 닿은 밝은 칸을 지운다. 테두리 안쪽 털은 테두리에 막혀 닿지 않는다
	var seen := {}
	var stack: Array[Vector2i] = []
	for x in w:
		stack.append(Vector2i(x, 0))
		stack.append(Vector2i(x, h - 1))
	for y in h:
		stack.append(Vector2i(0, y))
		stack.append(Vector2i(w - 1, y))
	var kill: Array[Vector2i] = []
	while not stack.is_empty():
		var q: Vector2i = stack.pop_back()
		if q.x < 0 or q.y < 0 or q.x >= w or q.y >= h or seen.has(q):
			continue
		seen[q] = true
		var c := img.get_pixelv(q)
		if c.a > 0.0:
			if _lum(c) < 0.6:
				continue        # 테두리 (막힘)
			kill.append(q)      # 테두리 밖 밝은 점
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			stack.append(q + d)
	for k in kill:
		img.set_pixelv(k, Color(0, 0, 0, 0))
	print("  whisker/fringe pixels removed: ", kill.size())
	# 몸에서 떨어진 작은 점 덩어리(수염 테두리 찌꺼기) 지우기: 12칸보다 작은 덩어리
	var comp := {}
	var dropped := 0
	for y in h:
		for x in w:
			var s0 := Vector2i(x, y)
			if comp.has(s0) or img.get_pixelv(s0).a == 0.0:
				continue
			var group: Array[Vector2i] = []
			var st: Array[Vector2i] = [s0]
			comp[s0] = true
			while not st.is_empty():
				var q: Vector2i = st.pop_back()
				group.append(q)
				for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					var n: Vector2i = q + d
					if n.x >= 0 and n.y >= 0 and n.x < w and n.y < h and not comp.has(n) and img.get_pixelv(n).a > 0.0:
						comp[n] = true
						st.append(n)
			if group.size() < 12:
				for q in group:
					img.set_pixelv(q, Color(0, 0, 0, 0))
				dropped += group.size()
	print("  stray specks removed: ", dropped)
	# 바깥 테두리: 밝은 칸이 투명과 맞닿으면 그 투명 칸을 테두리색으로
	var add: Array[Vector2i] = []
	for y in h:
		for x in w:
			if img.get_pixel(x, y).a > 0.0:
				continue
			for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var n: Vector2i = Vector2i(x, y) + d
				if n.x >= 0 and n.y >= 0 and n.x < w and n.y < h:
					var c := img.get_pixelv(n)
					if c.a > 0.0 and _lum(c) >= 0.45:
						add.append(Vector2i(x, y))
						break
	for k in add:
		img.set_pixelv(k, INK)
	return img


## 확인용: 8배 + 5칸마다 격자
func _grid(img: Image) -> Image:
	var S := 8
	var out := Image.create_empty(img.get_width() * S, img.get_height() * S, false, Image.FORMAT_RGBA8)
	out.fill(Color("d8c3a0"))
	var big := img.duplicate()
	big.resize(img.get_width() * S, img.get_height() * S, Image.INTERPOLATE_NEAREST)
	out.blend_rect(big, Rect2i(Vector2i.ZERO, big.get_size()), Vector2i.ZERO)
	for x in range(0, img.get_width(), 5):
		out.fill_rect(Rect2i(x * S, 0, 1, out.get_height()), Color(0, 0.4, 1, 0.8) if x % 10 == 0 else Color(0, 0.6, 1, 0.4))
	for y in range(0, img.get_height(), 5):
		out.fill_rect(Rect2i(0, y * S, out.get_width(), 1), Color(0, 0.4, 1, 0.8) if y % 10 == 0 else Color(0, 0.6, 1, 0.4))
	return out


# --- 그림 속 햄스터 지우고 바구니 다시 그리기 ----------------------------------------

## 그림마다 (줄인 그림 좌표):
##   cx 바구니 가운데 x, top 손잡이 꼭대기 y, rx 손잡이 반지름(가로),
##   cover 가림 줄 y (정면 = 고양이 머리 꼭대기, 옆·뒤 = 바구니 앞 테두리): 이 줄부터 아래는 햄스터 앞에 그린다
##   clear 지울 영역 (cover 위쪽만), keep 남길 영역 (리본), hole 바구니 입구를 그릴지
##   fill: 지운 자리를 이 칸의 색(고양이 털)으로 채움 (뒷모습: 손잡이 안쪽이 고양이 머리 뒤), handle=false 면 원래 손잡이를 그대로 둠
const VIEWS := [
	{"cx": 18, "top": 1, "rx": 12, "cover": 16, "clear": Rect2i(5, 0, 27, 16), "keep": Rect2i(26, 0, 12, 11), "hole": false},
	{"cx": 48, "top": 0, "rx": 13, "cover": 18, "clear": Rect2i(34, 0, 30, 18), "keep": Rect2i(52, 1, 12, 12), "hole": true},
	{"cx": 21, "top": 11, "rx": 11, "cover": 28, "clear": Rect2i(10, 10, 22, 18), "keep": Rect2i(3, 12, 10, 11), "hole": true, "fill": Vector2i(20, 3)},
]
const LIGHT := Color("e6c792")
const MID := Color("d1a873")
const HOLE := Color("5a3a34")
const HEAD_ROWS := 18


## 실제 햄스터 머리 (반 크기): dir_row 0 = 정면, 1 = 뒷모습
func _head(dir_row: int) -> Image:
	var sheet := Image.load_from_file(ProjectSettings.globalize_path("res://assets/sprites/hamster/walk/member_golden_4dir.png"))
	sheet.convert(Image.FORMAT_RGBA8)
	var r := sheet.get_region(Rect2i(4 * 32, dir_row * 32, 32, HEAD_ROWS))
	r.resize(16, HEAD_ROWS / 2, Image.INTERPOLATE_NEAREST)
	return r


## {back: 햄스터 뒤 그림, front: 햄스터 앞 가림(같은 크기), head: 머리 왼쪽 위}
func _carve(src: Image, v: Dictionary) -> Dictionary:
	var back := src.duplicate()
	var front := Image.create_empty(src.get_width(), src.get_height(), false, Image.FORMAT_RGBA8)
	var clear: Rect2i = v["clear"]
	var keep: Rect2i = v["keep"]
	var cover: int = v["cover"]
	var fill := Color(0, 0, 0, 0)
	if v.has("fill"):
		fill = src.get_pixelv(v["fill"])
	var cleared := {}
	for y in range(clear.position.y, clear.end.y):
		for x in range(clear.position.x, clear.end.x):
			if not keep.has_point(Vector2i(x, y)) and y < cover:
				back.set_pixel(x, y, fill)
				cleared[Vector2i(x, y)] = true
	# 손잡이 (빈 칸에만)
	var cx := float(v["cx"]) + 0.5
	var rx := float(v["rx"])
	var ry := float(cover - int(v["top"]))
	for y in range(int(v["top"]) if v.get("handle", true) else cover, cover):
		for x in range(clear.position.x, clear.end.x):
			if not cleared.has(Vector2i(x, y)):
				continue
			var d := pow((x + 0.5 - cx) / rx, 2) + pow((y + 0.5 - cover) / ry, 2)
			if d > 0.68 and d <= 1.0:
				back.set_pixel(x, y, LIGHT if (x / 2 + y / 2) % 2 == 0 else MID)
			elif (d > 1.0 and d <= 1.22) or (d > 0.52 and d <= 0.68):
				back.set_pixel(x, y, INK)
	# 털로 채운 그림(뒷모습): 손잡이 고리 바깥은 원래 털 그림으로 되돌린다
	if v.has("fill"):
		for k: Vector2i in cleared:
			var d := pow((k.x + 0.5 - cx) / rx, 2) + pow((k.y + 0.5 - cover) / ry, 2)
			if d > 1.22 or k.y < int(v["top"]):
				back.set_pixelv(k, src.get_pixelv(k))
	# 바구니 입구 (어두운 안쪽)
	if v["hole"]:
		for y in range(cover - 3, cover + 1):
			for x in range(clear.position.x, clear.end.x):
				var d := pow((x + 0.5 - cx) / (rx - 1.0), 2) + pow((y + 0.5 - cover) / 2.8, 2)
				if d <= 0.7:
					back.set_pixel(x, y, HOLE)
				elif d <= 1.0 and cleared.has(Vector2i(x, y)):
					back.set_pixel(x, y, INK)
	# 앞 가림: cover 줄부터 아래, 머리가 들어가는 열 범위
	for y in range(cover, mini(cover + 12, src.get_height())):
		for x in range(clear.position.x, clear.end.x):
			front.set_pixel(x, y, src.get_pixel(x, y))
	var head_pos := Vector2i(int(v["cx"]) - 7, cover - 9)
	return {"back": back, "front": front, "head": head_pos}


# --- 시트 -------------------------------------------------------------------

const OUT_DIR := "res://assets/sprites/cat/"
const CELL := Vector2i(88, 88)
const FOOT := Vector2i(44, 85)
## 걷기 0~3 은 몸을 통통 (위로 0/1/0/1), 대기 4~7 은 그대로
const BOB := [0, -1, 0, -1, 0, 0, 0, 0]
## 그림 순서 → 시트 행 (down, up, left, right). 옆모습 원본은 왼쪽을 본다 → 오른쪽은 좌우 반전
const ROWS := [[0, false], [2, false], [1, false], [1, true]]


func _build_sheet(small: Array[Image]) -> void:
	var back_sheet := Image.create_empty(CELL.x * 8, CELL.y * 4, false, Image.FORMAT_RGBA8)
	var front_sheet := Image.create_empty(CELL.x * 8, CELL.y * 4, false, Image.FORMAT_RGBA8)
	var heads := []
	for row in 4:
		var vi: int = ROWS[row][0]
		var flip: bool = ROWS[row][1]
		var v := _carve(small[vi], VIEWS[vi])
		var back: Image = v["back"]
		var front: Image = v["front"]
		var hp: Vector2i = v["head"]
		if flip:
			back = back.duplicate()
			back.flip_x()
			front = front.duplicate()
			front.flip_x()
			hp = Vector2i(back.get_width() - hp.x - 16, hp.y)
		# 그림 밑변 가운데를 발밑에
		var org := Vector2i(FOOT.x - back.get_width() / 2, FOOT.y + 1 - back.get_height())
		for col in 8:
			var at := Vector2i(col * CELL.x, row * CELL.y) + org + Vector2i(0, BOB[col])
			back_sheet.blend_rect(back, Rect2i(Vector2i.ZERO, back.get_size()), at)
			front_sheet.blend_rect(front, Rect2i(Vector2i.ZERO, front.get_size()), at)
		# 머리 자리: 발밑 기준 (고양이 노드 좌표)
		heads.append([org.x + hp.x - FOOT.x, org.y + hp.y - FOOT.y])
	back_sheet.save_png(ProjectSettings.globalize_path(OUT_DIR + "cat_carry_4dir.png"))
	front_sheet.save_png(ProjectSettings.globalize_path(OUT_DIR + "cat_carry_front_4dir.png"))
	var meta := {
		"cell": [CELL.x, CELL.y], "foot": [FOOT.x, FOOT.y], "bob": BOB,
		# 행마다 반 크기 머리(16칸 폭)의 왼쪽 위, 고양이 발밑 기준
		"heads": heads,
		# 행마다 햄스터 시트에서 쓸 방향 행 (뒷모습이면 햄스터도 뒷모습)
		"head_dir_row": [0, 1, 0, 0],
		"head_rows": HEAD_ROWS, "head_scale": 0.5,
	}
	var f := FileAccess.open(OUT_DIR + "cat_carry.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(meta))
	f.close()
	print("carry sheet saved, heads ", heads)
