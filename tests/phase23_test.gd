extends Node
## Phase 2~3 자동 검증 (화면 없이 실행)
##   godot_console --headless --path . --fixed-fps 60 res://tests/Phase23Test.tscn
## 계획서 Phase 2·3 완료 기준을 인간의 집에서 확인한다:
##  A. 10마리 전원이 의자(최소 7, L)를 직접 운반 → 반출 → 전원 FREE 복귀
##  B. 노트북 자동 운반팀(5) + 휴대폰 직접 운반(대장+4)을 동시에 → 둘 다 반출, 대기 동료 합류, 탈출 → 성공 1별
##  C. 자동 운반 3팀 동시 + 4번째 거절 + 취소 후 동료 복귀
##  D. 시간 종료 → 실패 / 필수 목표 없이 탈출 → 실패
##  E. 뒤지기: 인원이 모자라면 소파 방석을 못 듦, 빈 곳은 열어도 물건 없음, 쪽지는 노트북 숨긴 곳을 알려 줌
##  F. 고양이: 동료 포획 후 대장 유지, 전원 포획 시 작전 종료
## 숨긴 자리는 loot_seed = 7 로 고정한다 (판마다 무작위인 게임과 달리 테스트는 같은 결과)
## 매 프레임 인원 장부·운반팀 구성 검사 (검증 9·10)

const MISSION := preload("res://scenes/mission/Mission.tscn")

var _fails: Array[String] = []
var _invariant_errors := 0


func _ready() -> void:
	await _case_a()
	await _case_b()
	await _case_c()
	await _case_d()
	await _case_e()
	await _case_f()
	await _case_g()
	print("")
	if _fails.is_empty():
		print("PHASE23 TEST: PASS")
	else:
		print("PHASE23 TEST: FAIL")
		for f in _fails:
			print("  - " + f)
	get_tree().quit(0 if _fails.is_empty() else 1)


# --- 도우미 -------------------------------------------------------------------

func _new_mission(time_limit := 600.0, followers := 9) -> Mission:
	var m: Mission = MISSION.instantiate()
	m.loot_seed = 7
	m.follower_count = followers
	m.cat_enabled = false
	# 운반 규칙은 디버그 10마리로 노트북 작전(스테이지 3)에서 검증한다 (계획서 Phase 2~3)
	m.stage = load("res://tests/fixtures/house_s03.tres").duplicate()
	m.stage.time_limit = time_limit
	add_child(m)
	await get_tree().physics_frame
	return m


func _end(m: Mission) -> void:
	m.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame


func _frames(m: Mission, n: int) -> void:
	for i in n:
		await get_tree().physics_frame
		_check(m)


func _check(m: Mission) -> void:
	if not is_instance_valid(m) or not m.running:
		return
	var errs := m.check_invariants()
	if not errs.is_empty():
		_invariant_errors += 1
		if _invariant_errors < 5:
			_fail("invariant: " + ", ".join(errs))


## 대장(직접 운반 중이면 물건)을 경로로 target 까지. 도착하면 true
func _go(m: Mission, target: Vector2, size_key := "S", max_s := 60.0) -> bool:
	m.autopilot_to(target, size_key)
	var f := 0
	while m.is_autopiloting() and f < int(max_s * 60):
		await get_tree().physics_frame
		_check(m)
		f += 1
	return not m.is_autopiloting()


func _loot(m: Mission, id: String, near := Vector2.INF) -> Loot:
	var best: Loot = null
	for l in m.loots:
		if l.item.id == id and l.is_free():
			if best == null or l.global_position.distance_to(near) < best.global_position.distance_to(near):
				best = l
	return best


## 물건 바로 아래(화면 앞)로 걸어가 멈추고 동료가 모일 때까지 기다린다
func _walk_to_loot(m: Mission, l: Loot) -> bool:
	var ok := await _go(m, l.global_position + Vector2(0, l.radius + 8))
	await _frames(m, 120)
	return ok and m.nearby_loot() == l


func _wait_until(m: Mission, cond: Callable, max_s: float) -> bool:
	var f := 0
	while not cond.call() and f < int(max_s * 60):
		await get_tree().physics_frame
		_check(m)
		f += 1
	return cond.call()


func _all_state(m: Mission, s: Hamster.State) -> bool:
	for h in m.squad.hamsters:
		if h.state != s:
			return false
	return true


## 숨긴 물건: 숨긴 곳 앞으로 가서 열고, 튀어나온 물건을 돌려준다
func _reveal(m: Mission, id: String) -> Loot:
	var sp := m.spot_with(id)
	if sp == null:
		_fail("%s has no hiding spot" % id)
		return null
	await _go(m, sp.front)
	await _frames(m, 90)
	if not m.start_search(sp):
		_fail("search of %s for %s refused (crew %d / need %d)" % [sp.id, id, m.direct_crew().size(), sp.crew])
		return null
	if not await _wait_until(m, func() -> bool: return sp.opened, 10.0):
		_fail("%s never opened" % sp.id)
		return null
	await _frames(m, 40)
	return _loot(m, id, sp.front)


func _fail(msg: String) -> void:
	_fails.append(msg)
	print("  FAIL " + msg)


# --- A: 전원 직접 운반 (의자, L) ---------------------------------------------------

func _case_a() -> void:
	var m := await _new_mission()
	var chair := _loot(m, "chair")
	if not await _walk_to_loot(m, chair):
		_fail("A: leader could not reach the chair")
	if not m.start_direct(chair):
		_fail("A: direct carry of chair refused with %d crew" % m.direct_crew().size())
	await _frames(m, 30)
	var t := m.direct_team()
	if t == null or t.carrier_count() != 10:
		_fail("A: direct team should have all 10 (D26), got %s" % (t.carrier_count() if t else -1))
	var reached := await _go(m, m.exit_target(), "L", 120.0)
	await _frames(m, 30)
	if m.claimed_count("chair") != 1:
		_fail("A: chair not delivered (path finished=%s, loot at %s)" % [reached, chair.global_position])
	if not _all_state(m, Hamster.State.FREE):
		_fail("A: after delivery everyone should be FREE: %s" % m.squad.count_by_state())
	print("[A] chair direct carry by 10: delivered=%d  states=%s" % [m.claimed_count("chair"), m.squad.count_by_state()])
	await _end(m)


# --- B: 자동 + 직접 동시 ---------------------------------------------------------

func _case_b() -> void:
	var m := await _new_mission()
	var laptop := await _reveal(m, "laptop")
	if laptop == null or not await _walk_to_loot(m, laptop):
		_fail("B: could not reach laptop")
	var err := m.assign_error(laptop, 5)
	if err != "" or not m.assign_auto(laptop, 5):
		_fail("B: auto assign laptop x5 refused: " + err)
	var phone := _loot(m, "phone", Vector2(757, 912))   # TV장 위
	if not await _walk_to_loot(m, phone):
		_fail("B: could not reach phone")
	if not m.start_direct(phone):
		_fail("B: direct phone refused (crew %d)" % m.direct_crew().size())
	elif m.direct_team().carrier_count() != 5:
		_fail("B: phone direct crew should be leader+4, got %d" % m.direct_team().carrier_count())
	# 직접 운반 중엔 다른 배정 불가 (계획서 §3.3)
	if m.assign_error(_loot(m, "sock", Vector2(240, 302)), 1) == "":
		_fail("B: assigning while direct-carrying should be refused")
	await _go(m, m.exit_target(), "S", 90.0)
	await _frames(m, 20)
	if m.claimed_count("phone") != 1:
		_fail("B: phone not delivered")
	var got_laptop := await _wait_until(m, func() -> bool: return m.claimed_count("laptop") == 1, 120.0)
	if not got_laptop:
		_fail("B: laptop auto team never arrived (teams: %d)" % m.teams.size())
	# 대장이 출입구에 있으면 대기 동료가 합류해야 한다 (§14)
	var joined := await _wait_until(m, func() -> bool: return _all_state(m, Hamster.State.FREE), 5.0)
	if not joined:
		_fail("B: waiting members did not rejoin at exit: %s" % m.squad.count_by_state())
	if not m.required_met():
		_fail("B: required goal (laptop) should be met")
	await _frames(m, 90)   # 동료가 대장 옆(안전구역)으로 모이도록
	m.try_escape()
	if m.result == null:
		_fail("B: escape at exit did not end the mission")
	else:
		var r := m.result
		if not r.success or r.stars < 1:
			_fail("B: expected success, got success=%s stars=%d" % [r.success, r.stars])
		if r.total_value != 800:
			_fail("B: total value should be 800, got %d" % r.total_value)
		if r.bonus_met:
			_fail("B: bonus (1500) should not be met with 800")
		print("[B] laptop auto + phone direct: success=%s stars=%d value=%d safe=%d/%d" % [r.success, r.stars, r.total_value, r.safe_count, r.participants])
	await _end(m)


# --- C: 자동 3팀 + 4번째 거절 + 취소 ---------------------------------------------------

func _case_c() -> void:
	var m := await _new_mission()
	var phone := _loot(m, "phone", Vector2(757, 912))   # TV장 위
	var sock := _loot(m, "sock", Vector2(240, 302))     # 침대 위
	var ring := await _reveal(m, "ring")
	for pair: Array in [[phone, 2], [sock, 1], [ring, 1]]:
		var l: Loot = pair[0]
		if l == null:
			_fail("C: missing loot")
			continue
		if not await _walk_to_loot(m, l):
			_fail("C: could not reach %s" % l.item.id)
			continue
		if not m.assign_auto(l, pair[1]):
			_fail("C: assign %s x%d refused: %s" % [l.item.id, pair[1], m.assign_error(l, pair[1])])
	if m.auto_team_count() != 3:
		_fail("C: expected 3 auto teams, got %d" % m.auto_team_count())
	# 4번째 팀: 팀 수 제한이 인원 검사보다 먼저 걸린다
	var err := m.assign_error(_loot(m, "chair"), 7)
	if err == "" or not err.contains("3 auto-carry teams"):
		_fail("C: 4th auto team should be refused for the team cap, got '%s'" % err)
	# 반지 팀 취소 → 물건은 그 자리, 동료는 복귀
	var ring_team: CarryTeam = null
	for t in m.teams:
		if t.loot == ring:
			ring_team = t
	await _frames(m, 60)
	var ring_members := ring_team.members.duplicate() if ring_team else []
	if ring_team:
		m.cancel_team(ring_team)
	if not ring.is_free():
		_fail("C: cancelled ring should be back on the floor")
	var back := await _wait_until(m, func() -> bool:
		for h: Hamster in ring_members:
			if h.state != Hamster.State.FREE:
				return false
		return true, 15.0)
	if not back:
		_fail("C: cancelled members did not return to the squad")
	var delivered := await _wait_until(m, func() -> bool: return m.claimed_count("phone") == 1 and m.claimed_count("sock") == 1, 90.0)
	if not delivered:
		_fail("C: phone/sock auto teams did not both arrive")
	print("[C] 3 auto teams, cap, cancel: phone=%d sock=%d ring free=%s" % [m.claimed_count("phone"), m.claimed_count("sock"), ring.is_free()])
	await _end(m)


# --- D: 시간 종료·목표 없는 탈출 ---------------------------------------------------

func _case_d() -> void:
	var m := await _new_mission(2.0)
	await _frames(m, 180)
	if m.result == null:
		_fail("D: mission did not end when time ran out")
	elif m.result.success or m.result.escaped:
		_fail("D: timeout without goal should fail (success=%s)" % m.result.success)
	else:
		print("[D1] timeout: success=%s reason=%s" % [m.result.success, m.result.reason_text()])
	await _end(m)
	m = await _new_mission()
	await _go(m, m.exit_target())
	m.try_escape()
	if m.result != null:
		_fail("D: the first F without the goal should only warn")
	m.try_escape()
	if m.result == null:
		_fail("D: escape from exit should end the mission")
	elif m.result.success:
		_fail("D: escaping without the goal should fail")
	else:
		print("[D2] escape without goal: success=%s stars=%d" % [m.result.success, m.result.stars])
	await _end(m)


# --- E: 뒤지기 규칙 ---------------------------------------------------------------

func _case_e() -> void:
	var m := await _new_mission(600.0, 1)   # 대장 + 동료 1 = 2마리
	# 소파 방석은 3마리가 필요 → 거절, 그대로 닫혀 있음
	var sofa := m.spot("l_sofa")
	await _go(m, sofa.front)
	await _frames(m, 60)
	if m.nearby_spot() != sofa:
		_fail("E: leader should be at the sofa spot")
	if m.start_search(sofa) or sofa.opened:
		_fail("E: sofa (crew 3) should be refused with 2 hamsters")
	# 비어 있는 1마리짜리 곳: 열려도 물건이 안 나온다
	var empty: SearchSpot = null
	for sp in m.spots:
		if sp.crew == 1 and sp.content == "" and not sp.opened:
			empty = sp
			break
	var before := m.loots.size()
	await _go(m, empty.front)
	await _frames(m, 30)
	if not m.start_search(empty):
		_fail("E: crew-1 search of %s refused" % empty.id)
	var opened := await _wait_until(m, func() -> bool: return empty.opened, 10.0)
	if not opened:
		_fail("E: %s never opened" % empty.id)
	if m.loots.size() != before:
		_fail("E: empty spot %s should not add loot" % empty.id)
	# 쪽지: 노트북 숨긴 곳의 단서
	var target := m.spot_with("laptop")
	var note: Note = null
	for n in m.notes:
		if n.about == "laptop":
			note = n
	var text := m.read_note(note) if note else ""
	if target == null or not text.contains(target.localized_hint()):   # 게임은 영어만: 단서 문구도 영어
		_fail("E: laptop note '%s' should mention %s" % [text, target.localized_hint() if target else "?"])
	print("[E] crew refused=%s  empty %s opened, loot unchanged=%s  note: %s" % [not sofa.opened, empty.id, m.loots.size() == before, text])
	await _end(m)


# --- F: 고양이 포획·대장 교체·전원 포획 ------------------------------------------

func _case_f() -> void:
	var m := await _new_mission(600.0, 2)
	var followers := m.squad.free_followers()
	if followers.size() < 2:
		_fail("F: need 2 followers")
		await _end(m)
		return
	var leader_id := m.squad.leader.uid
	m.capture_hamster(followers[0])
	if followers[0].state != Hamster.State.CAPTURED:
		_fail("F: follower was not captured")
	if m.squad.leader.uid != leader_id or not m.running:
		_fail("F: capturing a follower should keep the leader and the mission")
	m.capture_hamster(m.squad.leader)
	if not m.running:
		_fail("F: one follower should take over when the leader is captured")
	elif m.squad.leader.uid == leader_id:
		_fail("F: leader did not change")
	var guard := 0
	while m.running and guard < 8:
		var alive: Hamster = null
		for h in m.squad.hamsters:
			if h.is_active():
				alive = h
				break
		if alive == null:
			break
		m.capture_hamster(alive)
		guard += 1
	if m.running or m.result == null or m.result.reason_text() != I18n.t("mission.all_caught"):
		_fail("F: wiping the squad should end the mission")
	else:
		print("[F] capture successor=%s wiped=%s" % [m.squad.leader.uid != leader_id, m.result.reason_text()])
	await _end(m)


## G: 4마리가 모여 있을 때 고양이가 한 마리를 잡으면, 남은 무리가 흩어질 시간이 있어야 한다
##    (예전엔 2초 쉬고 곧바로 다시 덮쳐서 가만히 있던 무리가 줄줄이 잡혔다)
func _case_g() -> void:
	var m: Mission = MISSION.instantiate()
	m.loot_seed = 7
	m.follower_count = 3
	m.stage = load("res://tests/fixtures/house_s03.tres").duplicate()
	m.stage.time_limit = 600.0
	add_child(m)
	await get_tree().physics_frame
	await _frames(m, 30)
	var cat = m.cat
	if cat == null:
		_fail("G: no cat")
		await _end(m)
		return
	# 출입구 안전구역 밖 복도에 4마리를 모아 둔다
	var spot := Vector2(560, 690)
	for i in m.squad.hamsters.size():
		m.squad.hamsters[i].global_position = spot + Vector2(-10 * i, 4 * (i % 2))
	m.squad.seed_trail(Vector2.RIGHT, 40.0)
	await _frames(m, 20)
	cat.global_position = m.squad.leader.global_position + Vector2(80, 0)
	cat.set("facing", Vector2.LEFT)
	cat.set("mode", 2)   # CHASE
	var first_t := -1
	for f in 240:
		await get_tree().physics_frame
		if _captured(m) >= 1:
			first_t = f
			break
	if first_t < 0:
		_fail("G: the cat should catch one hamster from the group")
		await _end(m)
		return
	# 아무도 안 움직여도 물고 가는 동안(멈춤 1.2초 + 물고 가기 2초)엔 더 잡지 않는다
	await _frames(m, 180)
	var after := _captured(m)
	if after != 1:
		_fail("G: the cat caught %d hamsters within 3 s of the first capture" % after)
	else:
		print("[G] capture grace: 1 caught, the other %d had 3 s to scatter (cat mode %d)" % [m.squad.hamsters.size() - 1, int(cat.get("mode"))])
	await _end(m)


func _captured(m: Mission) -> int:
	var n := 0
	for h in m.squad.hamsters:
		if h.state == Hamster.State.CAPTURED:
			n += 1
	return n
