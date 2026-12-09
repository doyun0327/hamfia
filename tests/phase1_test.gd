extends Node
## Phase 1 자동 검증 (화면 없이 실행)
##   godot_console --headless --path . --fixed-fps 60 res://tests/Phase1Test.tscn
## 대장이 인간의 집(현관→복도→화장실→복도→거실)을 돌게 한 뒤 32px 로 확인한다 (캐릭터 크기 32px 확정):
##  - 대장이 경로를 끝까지 감 (벽에 끼지 않음)
##  - 멈춘 뒤 동료 9마리가 모두 대장 근처에 모임 (뒤처지거나 끼인 햄스터 없음)
##  - 벽·가구 안에 들어간 햄스터 없음
##  - 서로 완전히 겹친 햄스터 없음
##  - 인원 장부(역할·상태) 검사 통과

const MISSION := preload("res://scenes/mission/Mission.tscn")
const MAX_FRAMES := 60 * 90


func _ready() -> void:
	var failures: Array[String] = []
	failures.append_array(await _run_case(32))
	print("")
	if failures.is_empty():
		print("PHASE1 TEST: PASS")
	else:
		print("PHASE1 TEST: FAIL")
		for f in failures:
			print("  - " + f)
	get_tree().quit(0 if failures.is_empty() else 1)


func _run_case(size: int) -> Array[String]:
	var fails: Array[String] = []
	var m: Mission = MISSION.instantiate()
	m.sprite_size = size
	m.cat_enabled = false
	m.stage = load("res://tests/fixtures/house_s03.tres")   # 집 전체가 열린 작전에서 동선 검사
	add_child(m)
	await get_tree().physics_frame
	m.start_autopilot(m.demo_path())

	var frames := 0
	var max_spread := 0.0
	var wall_hits := 0
	while m.is_autopiloting() and frames < MAX_FRAMES:
		await get_tree().physics_frame
		frames += 1
		if frames % 10 == 0:
			max_spread = maxf(max_spread, _max_follower_distance(m))
			wall_hits += _count_inside_walls(m)
	if m.is_autopiloting():
		fails.append("[%dpx] leader did not finish the route in %d frames (stuck?)" % [size, frames])

	for i in 180:  # 3초 정지 후 모이는지
		await get_tree().physics_frame

	var settle := _max_follower_distance(m)
	var limit := 70.0 * size / 24.0
	if settle > limit:
		fails.append("[%dpx] follower too far after stop: %.1f > %.1f" % [size, settle, limit])
	if wall_hits > 0:
		fails.append("[%dpx] hamsters inside walls %d times" % [size, wall_hits])
	var min_pair := _min_pair_distance(m)
	var min_ok := m.tuning.body_radius_ratio * size * 0.8
	if min_pair < min_ok:
		fails.append("[%dpx] hamsters overlapping: min distance %.1f < %.1f" % [size, min_pair, min_ok])
	for e in m.squad.check_invariants():
		fails.append("[%dpx] invariant: %s" % [size, e])

	print("[%dpx] route %.1fs, max spread while moving %.0fpx, after stop %.0fpx, min pair %.1fpx, wall hits %d"
		% [size, frames / 60.0, max_spread, settle, min_pair, wall_hits])
	m.queue_free()
	await get_tree().process_frame
	return fails


func _max_follower_distance(m: Mission) -> float:
	var worst := 0.0
	for h in m.squad.hamsters:
		if not h.is_leader():
			worst = maxf(worst, h.global_position.distance_to(m.squad.leader.global_position))
	return worst


func _count_inside_walls(m: Mission) -> int:
	var n := 0
	var rects := m.map.solid_rects()
	for h in m.squad.hamsters:
		for r: Rect2 in rects:
			if r.has_point(h.global_position):
				n += 1
				break
	return n


func _min_pair_distance(m: Mission) -> float:
	var best := INF
	var hs := m.squad.hamsters
	for i in hs.size():
		for j in range(i + 1, hs.size()):
			best = minf(best, hs[i].global_position.distance_to(hs[j].global_position))
	return best
