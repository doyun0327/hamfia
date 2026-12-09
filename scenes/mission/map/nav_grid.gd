class_name NavGrid
extends RefCounted
## 운반 경로 격자 (계획서 §3.3). 8px 칸, 크기 등급(S/M/L)마다 AStarGrid2D 하나.
## 장애물을 등급별 여유 반경만큼 부풀려 막는다 → 큰 물건은 넓은 통로만 지나간다.

const CELL := 8
## 물건 크기 등급별 여유 반경 (px). 햄스터 혼자 다닐 때도 S를 쓴다
const CLEARANCE := {"S": 7.0, "M": 13.0, "L": 21.0}

var grids := {}
var size_cells := Vector2i.ZERO


func build(map_size: Vector2, solids: Array[Rect2]) -> void:
	size_cells = Vector2i(ceili(map_size.x / CELL), ceili(map_size.y / CELL))
	for key: String in CLEARANCE:
		var g := AStarGrid2D.new()
		g.region = Rect2i(Vector2i.ZERO, size_cells)
		g.cell_size = Vector2(CELL, CELL)
		g.offset = Vector2(CELL / 2.0, CELL / 2.0)
		g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		g.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
		g.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
		g.update()
		var r: float = CLEARANCE[key]
		for rect in solids:
			_block(g, rect.grow(r))
		# 맵 가장자리
		_block(g, Rect2(-100, -100, map_size.x + 200, 100 + r))
		_block(g, Rect2(-100, map_size.y - r, map_size.x + 200, 100 + r))
		_block(g, Rect2(-100, -100, 100 + r, map_size.y + 200))
		_block(g, Rect2(map_size.x - r, -100, 100 + r, map_size.y + 200))
		grids[key] = g


func _block(g: AStarGrid2D, r: Rect2) -> void:
	var x0 := maxi(0, ceili((r.position.x - CELL / 2.0) / CELL))
	var y0 := maxi(0, ceili((r.position.y - CELL / 2.0) / CELL))
	var x1 := mini(size_cells.x - 1, floori((r.end.x - CELL / 2.0) / CELL))
	var y1 := mini(size_cells.y - 1, floori((r.end.y - CELL / 2.0) / CELL))
	for y in range(y0, y1 + 1):
		for x in range(x0, x1 + 1):
			g.set_point_solid(Vector2i(x, y), true)


func cell_of(p: Vector2) -> Vector2i:
	return Vector2i(clampi(int(p.x / CELL), 0, size_cells.x - 1), clampi(int(p.y / CELL), 0, size_cells.y - 1))


## from 에서 걸어서 갈 수 있는 빈 칸들의 가운데 (step 칸마다 하나). 해씨 줍기 판에서 해씨를 흩어 놓을 자리
func walkable_points(size_key: String, from: Vector2, step := 2) -> Array[Vector2]:
	var g: AStarGrid2D = grids[size_key]
	var start := nearest_free(size_key, from)
	var seen := {start: true}
	var queue: Array[Vector2i] = [start]
	var out: Array[Vector2] = []
	while not queue.is_empty():
		var c: Vector2i = queue.pop_back()
		if c.x % step == 0 and c.y % step == 0:
			out.append(Vector2(c) * CELL + Vector2(CELL, CELL) * 0.5)
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = c + d
			if n.x < 0 or n.y < 0 or n.x >= size_cells.x or n.y >= size_cells.y or seen.has(n) or g.is_point_solid(n):
				continue
			seen[n] = true
			queue.append(n)
	return out


func is_free(size_key: String, p: Vector2) -> bool:
	return not grids[size_key].is_point_solid(cell_of(p))


## 막힌 칸이면 가까운 빈 칸으로 옮긴다 (최대 반경 radius 칸)
func nearest_free(size_key: String, p: Vector2, radius := 8) -> Vector2i:
	var g: AStarGrid2D = grids[size_key]
	var c := cell_of(p)
	if not g.is_point_solid(c):
		return c
	for d in range(1, radius + 1):
		var best := Vector2i(-1, -1)
		var best_d := INF
		for y in range(c.y - d, c.y + d + 1):
			for x in range(c.x - d, c.x + d + 1):
				var q := Vector2i(x, y)
				if not g.is_in_boundsv(q) or g.is_point_solid(q):
					continue
				var dd := Vector2(q - c).length_squared()
				if dd < best_d:
					best_d = dd
					best = q
		if best.x >= 0:
			return best
	return Vector2i(-1, -1)


## 월드 좌표 경로. 갈 수 없으면 빈 배열.
func find_path(size_key: String, from: Vector2, to: Vector2) -> PackedVector2Array:
	var g: AStarGrid2D = grids[size_key]
	var a := nearest_free(size_key, from)
	var b := nearest_free(size_key, to)
	if a.x < 0 or b.x < 0:
		return PackedVector2Array()
	var path := g.get_point_path(a, b)
	if path.is_empty():
		return path
	path[path.size() - 1] = to if is_free(size_key, to) else path[path.size() - 1]
	return _simplify(path)


## 같은 방향으로 이어지는 점을 줄인다
func _simplify(path: PackedVector2Array) -> PackedVector2Array:
	if path.size() < 3:
		return path
	var out := PackedVector2Array([path[0]])
	for i in range(1, path.size() - 1):
		var d1 := (path[i] - path[i - 1]).normalized()
		var d2 := (path[i + 1] - path[i]).normalized()
		if d1.distance_to(d2) > 0.01:
			out.append(path[i])
	out.append(path[path.size() - 1])
	return out


static func path_length(path: PackedVector2Array) -> float:
	var total := 0.0
	for i in range(1, path.size()):
		total += path[i - 1].distance_to(path[i])
	return total
