extends Node
## Phase 6 자동 검증: 챕터 1 1980년대 오래된 가정집 (작전 5개) (화면 없이 실행)
## 고양이 추격·가구 위 물건·보따리(Q2b·Q2c·Q6)는 예전 원룸 판(room_s*, 캠페인에서는 빠짐)으로 계속 본다
##   Godot --headless --path . --fixed-fps 60 res://tests/Phase6Test.tscn
## 저장 파일은 건드리지 않는다 (Profile.autosave = false).
##  Q1 작전 목록: 원룸 1~10 → 인간의 집. 새 게임은 원룸 1만 열림, 인간의 집은 손목시계(10) 성공 뒤. 필요 인원 1,1,1,2,2,3,2,3,3,5
##  Q2 맵·길: 스테이지마다 물건·뒤질 곳·쪽지·순찰 지점이 열린 구역에 있고, 출입구까지 물건 크기대로 지나갈 길이 있음
##  Q2b 쫓지 않는 고양이: 원룸 2에서 대장을 본 고양이는 "?"로 멈춰 있고 다가오지 않음, 원룸 6은 추격
##  Q2c 가구 위 물건: 침대 위 휴대폰·책상 위 머그컵·탁자 위 리모컨을 그림 앞에 서서도 집을 수 있음
##  Q3 경제 (계획서 §5.3 검증 1~5): 필수 목표만 하고 돈이 되면 바로 영입 → 재도전 없이 스테이지마다 필요 인원 충족,
##     손목시계는 LV.1 5마리 전원. 최초 획득 1,500 + 금고 기록, 다시 하면 반복 500 (최초 보상 중복 없음)
##  Q4 실제 작전: 1980년대 집 1 (튜토리얼), 대장 혼자 바닥의 성냥갑 → 매트, 가구를 열어 BONUS → 매트, 탈출 → 별 3, 450해씨, 2판 열림
##  Q3+ 금고·도감·등급: 손목시계로 F → E (rank_up), 반복 땐 승급 없음, 도감에 반출한 일반 물건과 횟수, 저장 왕복
##  Q4+ 튜토리얼: 원룸 1에서 단계가 움직이기 → 물건 → 직접 운반 → 반출 → 탈출 순으로 넘어감
##  Q6 도둑 보따리: 동전을 들고 가다 다른 동전 앞에서 E → 보따리에 담김 → 반출하면 둘 다. 내려놓으면 보따리 물건도 떨어짐
##  Q7 필수 물건이 여러 개: 하나만 반출하면 실패, 이유에 빠진 물건 이름. 필수 없이 F 는 한 번 경고 후 두 번째에 탈출
##  Q8 판마다 다른 집: 4판은 기본 배치. 4판 사본에 가구 옮기기·괘종시계를 넣으면 가구가 옮겨지고 길이 있고 고양이가 시계를 보러 감.
##     5판(정전된 밤) 어둠·손전등·고양이 시야 0.7
##  Q5 실제 작전: 원룸 10, 5마리가 숨긴 곳을 열고 손목시계를 직접 운반 → 성공, 전설 최초 획득 1,500

const MISSION := preload("res://scenes/mission/Mission.tscn")
const ROOM_STAGES := ["h80_s01", "h80_s02", "h80_s03", "h80_s04", "h80_s05"]
const NEED := [1, 2, 3, 3, 5]
const FINAL := "h80_s05"
const LEGEND := "red_piggy_bank"
const RECRUIT_ORDER := ["golden", "white", "gray", "black", "cream", "cocoa", "orange", "silver", "choco"]

var _fails: Array[String] = []


func _ready() -> void:
	Profile.autosave = false
	Profile.unlock_all = false   # 잠금·인원 규칙을 검사하므로 시험 플레이 설정은 끈다
	_q1_list()
	await _q2_paths()
	await _q2b_no_chase()
	await _q2c_pick_on_furniture()
	_q3_economy()
	await _q4_first_mission()
	await _q5_watch()
	await _q6_bundle()
	await _q7_missing_goal()
	await _q8_stage_twists()
	print("")
	if _fails.is_empty():
		print("PHASE6 TEST: PASS")
	else:
		print("PHASE6 TEST: FAIL")
		for f in _fails:
			print("  - " + f)
	get_tree().quit(0 if _fails.is_empty() else 1)


func _fail(msg: String) -> void:
	_fails.append(msg)
	print("  FAIL " + msg)


func _expect(cond: bool, msg: String) -> void:
	if not cond:
		_fail(msg)


func _stage(id: String) -> StageData:
	return load("res://data/stages/%s.tres" % id)


func _item(id: String) -> ItemData:
	return load("res://data/items/%s.tres" % id)


func _q1_list() -> void:
	Profile.reset()
	var ids: Array[String] = []
	for st in _campaign_stages():
		ids.append(st.id)
	_expect(ids.slice(0, 5) == Array(ROOM_STAGES, TYPE_STRING, "", null), "Q1: chapter 1 should come first: %s" % [ids])
	_expect(ids.size() == 12 and ids[5] == "house_s01", "Q1: house stages after chapter 1: %s" % [ids])
	_expect(Profile.is_unlocked(_stage(ROOM_STAGES[0])) and not Profile.is_unlocked(_stage(ROOM_STAGES[1])), "Q1: only stage 1 open at start")
	_expect(not Profile.is_unlocked(_stage("house_s01")), "Q1: house locked at start")
	var needs: Array[int] = []
	for id: String in ROOM_STAGES:
		var st := _stage(id)
		needs.append(Profile.needed_crew(st))
		_expect(st.map == "house_1980" and st.chapter == 1, "Q1: %s should use the 1980s house map" % id)
	_expect(needs == Array(NEED, TYPE_INT, "", null), "Q1: needed crew %s" % [needs])
	_expect(_stage(ROOM_STAGES[0]).cat and _stage(ROOM_STAGES[0]).cat_speed < _stage(ROOM_STAGES[1]).cat_speed, "Q1: a slow cat from the very first mission")
	for i in ROOM_STAGES.size():
		_expect(_stage(ROOM_STAGES[i]).cat_chase == (i >= 3), "Q1: %s cat_chase should be %s" % [ROOM_STAGES[i], i >= 3])
	# 열린 방: 주방 → +거실 → +안방 → 집 전체 (판마다 넓어진다)
	var rooms: Array = []
	for id: String in ROOM_STAGES:
		rooms.append(_stage(id).open_rooms.size())
	_expect(rooms == [1, 2, 3, 0, 0], "Q1: open rooms grow kitchen → all %s" % [rooms])
	Profile.stage_records[FINAL] = {"first_cleared": true, "best_stars": 1, "clears": 1}
	_expect(Profile.is_unlocked(_stage("house_s01")), "Q1: house opens after the red piggy bank")
	print("[Q1] stages: %s ... (%d) need %s" % [ids.slice(0, 3), ids.size(), needs])


## 작전 하나 띄우기 (고양이 끔, 동료 9마리)
func _open(st: StageData, crew := 9, cat := false) -> Mission:
	var m: Mission = MISSION.instantiate()
	m.stage = st
	m.follower_count = crew
	m.loot_seed = 3
	m.cat_enabled = cat
	add_child(m)
	await get_tree().physics_frame
	return m


func _close(m: Mission) -> void:
	m.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame


func _q2_paths() -> void:
	var checked := 0
	for id: String in ROOM_STAGES:
		var st := _stage(id)
		var m := await _open(st, 9, true)
		_expect(m.cat != null and is_equal_approx(float(m.cat.get("speed_mult")), st.cat_speed), "Q2 %s: cat should patrol (x%.2f)" % [id, st.cat_speed])
		_expect(m.map.map_name == "house_1980" and m.map.size == Vector2(26 * 32, 19 * 32), "Q2 %s: 1980s house map should be loaded" % id)
		var nav := m.map.nav
		var exit := m.exit_target()
		_expect(not nav.find_path("S", m.map.spawn_point, exit).is_empty(), "Q2 %s: spawn → exit" % id)
		# 보이는 물건: 열린 구역에 있고 출입구까지 그 크기로 지나갈 길
		var counts := {}
		for l in m.loots:
			counts[l.item.id] = int(counts.get(l.item.id, 0)) + 1
			_expect(not nav.find_path("S", m.map.spawn_point, l.global_position).is_empty(), "Q2 %s: reach %s at %s" % [id, l.item.id, l.global_position])
			_expect(not nav.find_path(l.item.size_key(), l.global_position, exit).is_empty(), "Q2 %s: carry %s (%s) to exit" % [id, l.item.id, l.item.size_key()])
			checked += 1
		# 숨긴 물건: 그 자리에 서서 열 수 있고, 꺼낸 물건을 그 크기로 옮길 길
		for sp in m.spots:
			if sp.has_meta("locked"):
				continue
			_expect(not nav.find_path("S", m.map.spawn_point, sp.front).is_empty(), "Q2 %s: reach spot %s at %s" % [id, sp.id, sp.front])
			if sp.content != "":
				counts[sp.content] = int(counts.get(sp.content, 0)) + 1
				var it := m.item(sp.content)
				_expect(not nav.find_path(it.size_key(), sp.front, exit).is_empty(), "Q2 %s: carry hidden %s (%s) from %s" % [id, it.id, it.size_key(), sp.id])
				_expect(sp.crew <= NEED[ROOM_STAGES.find(id)] + (0 if id == ROOM_STAGES[0] else 1), "Q2 %s: %s needs %d to open — too many for this point in the campaign" % [id, sp.id, sp.crew])
			checked += 1
		for id_req: String in st.required:
			_expect(int(counts.get(id_req, 0)) >= int(st.required[id_req]), "Q2 %s: required %s x%d should exist (found %d)" % [id, id_req, int(st.required[id_req]), int(counts.get(id_req, 0))])
		_expect(m.notes.size() == st.notes.size(), "Q2 %s: all notes in open rooms" % id)
		for n in m.notes:
			_expect(not nav.find_path("S", m.map.spawn_point, n.global_position).is_empty(), "Q2 %s: reach note %s" % [id, n.display_name])
		for p: Vector2 in (st.cat_patrol if not st.cat_patrol.is_empty() else m.map.patrol):
			_expect(m.map.is_open(p) and not nav.find_path("M", m.map.spawn_point, p).is_empty(), "Q2 %s: cat patrol point %s" % [id, p])
		_expect(m.check_invariants().is_empty(), "Q2 %s: invariants %s" % [id, m.check_invariants()])
		await _close(m)
	print("[Q2] %d stages, %d loot/spot paths checked" % [ROOM_STAGES.size(), checked])


func _q3_economy() -> void:
	Profile.reset()
	var log: PackedStringArray = []
	var hired := 0
	for i in ROOM_STAGES.size():
		var st := _stage(ROOM_STAGES[i])
		# 다음 작전 전에 돈이 되면 바로 영입 (숙소 LV.1 = 대장 포함 5마리)
		while Profile.crew_size() < Profile.capacity() and Profile.seeds >= Profile.next_recruit_cost():
			_expect(Profile.recruit(RECRUIT_ORDER[hired]), "Q3: recruit %s" % RECRUIT_ORDER[hired])
			hired += 1
		_expect(Profile.is_unlocked(st), "Q3: %s should be unlocked" % st.id)
		_expect(Profile.crew_size() >= Profile.needed_crew(st), "Q3: %s needs %d but crew is %d (seeds %d)" % [st.id, Profile.needed_crew(st), Profile.crew_size(), Profile.seeds])
		var items: Array[String] = []
		for id: String in st.required:
			for k in int(st.required[id]):
				items.append(id)
		var rep := Settlement.compute(_result(st, items, "e%d" % i), st, Profile.record(st.id), Profile.legendary_acquired, Profile.codex_seen())
		_expect(int(rep["rank_up"]) == (1 if st.id == FINAL else -1), "Q3: rank up only on the piggy bank (%s: %d)" % [st.id, int(rep["rank_up"])])
		if st.id == ROOM_STAGES[0]:
			_expect(rep["codex_new"] == ["matchbox"], "Q3: matchbox should be new in the codex (%s)" % [rep["codex_new"]])
		Profile.apply(rep)
		log.append("%d:%d/%d" % [i + 1, Profile.crew_size(), Profile.seeds])
	_expect(Profile.crew_size() == 5, "Q3: 5 hamsters (LV.1 full) for the piggy bank, got %d" % Profile.crew_size())
	_expect(Profile.has_legendary(LEGEND), "Q3: red piggy bank should be in the vault")
	_expect(Profile.rank()[0] == "E" and HQ.rank_art(Profile.rank_index()).ends_with("hq_rank_e.png"), "Q3: rank E with the hideout art (%s)" % [Profile.rank()])
	_expect(int(Profile.codex.get("matchbox", 0)) == 1 and int(Profile.codex.get("dial_phone", 0)) == 1 and not Profile.codex.has(LEGEND), "Q3: codex counts %s" % [Profile.codex])
	var saved := Profile.to_dict()
	var keep_seeds := Profile.seeds
	Profile.reset()
	Profile.from_dict(JSON.parse_string(JSON.stringify(saved)))
	_expect(Profile.seeds == keep_seeds and Profile.rank()[0] == "E" and int(Profile.codex.get("matchbox", 0)) == 1, "Q3: vault/codex/rank survive save")
	_expect(Profile.seeds >= 1500, "Q3: after chapter 1 the dorm LV.2 (1,500) should be affordable, seeds %d" % Profile.seeds)
	var before := Profile.seeds
	var st10 := _stage(FINAL)
	var again := Settlement.compute(_result(st10, [LEGEND], "e10b"), st10, Profile.record(st10.id), Profile.legendary_acquired)
	_expect(int(again["rank_up"]) == -1, "Q3: no second rank up")
	_expect(int(again["total"]) == 200 and not again["first_clear"] and (again["legendary_new"] as Array).is_empty(), "Q3: second piggy bank pays 200, 40 percent of the 500 repeat (%s)" % [again["lines"]])
	Profile.apply(again)
	_expect(Profile.seeds == before + 200, "Q3: repeat reward applied once")
	_expect(not Profile.apply(again), "Q3: same result must not apply twice")
	print("[Q3] economy (stage:crew/seeds): %s, after repeat %d" % [" ".join(log), Profile.seeds])


func _result(stage: StageData, items: Array[String], rid: String) -> MissionResult:
	var r := MissionResult.new()
	r.result_id = rid
	r.stage_id = stage.id
	for id in items:
		var it := _item(id)
		r.claimed.append(it)
		if not it.is_legendary():
			r.total_value += it.value
	r.success = true
	r.required_met = true
	r.stars = 1
	return r


func _go(m: Mission, target: Vector2, size_key := "S", max_s := 60.0) -> bool:
	m.autopilot_to(target, size_key)
	var f := 0
	while m.is_autopiloting() and f < int(max_s * 60):
		await get_tree().physics_frame
		f += 1
	return not m.is_autopiloting()


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _q4_first_mission() -> void:
	Profile.reset()
	var m: Mission = MISSION.instantiate()
	m.setup_campaign(_stage(ROOM_STAGES[0]))
	m.loot_seed = 1
	m.cat_enabled = false   # 경로·정산만 본다 (고양이는 Q1·Q2에서 확인)
	add_child(m)
	await get_tree().physics_frame
	_expect(m.squad.hamsters.size() == 1, "Q4: leader alone")
	var tut: Tutorial = m.world.get_node_or_null("Tutorial")
	_expect(tut != null and tut.step == 0, "Q4: tutorial should start at step 1")
	var seen_steps: Array[int] = []
	var track := func() -> void:
		if tut and not seen_steps.has(tut.step):
			seen_steps.append(tut.step)
	get_tree().physics_frame.connect(track)
	# 1980년대 집 1 (튜토리얼, 2026-12-18): TARGET 성냥갑은 바닥에 보인다 → 들고 매트로 → BONUS 는 가구를 열어 → 탈출
	var sock: Loot = null
	for l in m.loots:
		if l.item.id == "matchbox":
			sock = l
	_expect(sock != null, "Q4: the matchbox lies on the floor")
	_expect(m.spot_with("matchbox") == null, "Q4: the matchbox is not hidden")
	_expect(tut.call("_must_pos") == sock.global_position, "Q4: tutorial arrow (step 2) points at the matchbox")
	await _go(m, sock.global_position + Vector2(0, sock.radius + 8))
	await _frames(10)   # 물건 앞에 선 뒤 잠깐 (튜토리얼이 "E 로 들기" 단계를 보여 줄 틈)
	_expect(m.nearby_loot() == sock, "Q4: leader at the matchbox")
	_expect(m.start_direct(sock), "Q4: lift the matchbox alone")
	await _go(m, m.exit_target(), "S", 90.0)
	await _frames(30)
	_expect(m.claimed_count("matchbox") == 1, "Q4: matchbox delivered")
	# BONUS: 가구 안 S1 하나
	var sp: SearchSpot = null
	for s2 in m.spots:
		if s2.content != "":
			sp = s2
	_expect(sp != null and sp.crew == 1, "Q4: one bonus hidden in furniture one hamster can open")
	_expect(tut.step == 4 and tut.call("_bonus_pos") == sp.front, "Q4: tutorial points at the bonus furniture (step %d)" % tut.step)
	await _go(m, sp.front)
	await _frames(20)
	_expect(m.start_search(sp), "Q4: search %s" % sp.id)
	for i in 60 * 6:
		await get_tree().physics_frame
		if sp.opened:
			break
	await _frames(40)
	var bonus: Loot = null
	for l in m.loots:
		if is_instance_valid(l) and l.item.id != "matchbox" and l.is_free():
			bonus = l
	_expect(bonus != null, "Q4: bonus came out of the furniture")
	await _go(m, bonus.global_position + Vector2(0, bonus.radius + 8))
	await _frames(10)
	_expect(m.start_direct(bonus), "Q4: lift the bonus")
	await _go(m, m.exit_target(), "S", 90.0)
	await _frames(30)
	get_tree().physics_frame.disconnect(track)
	_expect(seen_steps == [0, 1, 2, 3, 4, 5], "Q4: tutorial steps in order %s" % [seen_steps])
	m.try_escape()
	_expect(m.result != null and m.result.success and m.result.stars == 3, "Q4: success with 3 stars (%s)" % [m.result.stars if m.result else -1])
	_expect(Profile.seeds == 270 + 60 + 80 + 40, "Q4: settlement 450 (seeds %d)" % Profile.seeds)
	_expect(Profile.is_unlocked(_stage(ROOM_STAGES[1])), "Q4: stage 2 unlocks")
	var left := []
	m.leave.connect(func(a: String) -> void: left.append(a))
	var nx := m.next_stage()
	_expect(nx != null and nx.id == ROOM_STAGES[1], "Q4: next stage should be stage 2 (%s)" % [nx.id if nx else "none"])
	m.to_next()
	# 2판(양은냄비)은 2마리가 필요하다 → 혼자면 다음 버튼이 본부(영입)로 보낸다
	_expect(left == ["hq"], "Q4: next button should send a lone leader to the HQ to recruit, got %s" % [left])
	print("[Q4] first mission: success=%s report=%s seeds=%d" % [m.result.success if m.result else false, m.report.get("lines"), Profile.seeds])
	await _close(m)


func _q5_watch() -> void:
	Profile.reset()
	Profile.seeds = 99999
	for look in RECRUIT_ORDER.slice(0, 4):
		Profile.recruit(look)
	var m: Mission = MISSION.instantiate()
	m.setup_campaign(_stage(FINAL))
	m.loot_seed = 5
	m.cat_enabled = false
	add_child(m)
	await get_tree().physics_frame
	_expect(m.squad.hamsters.size() == 5, "Q5: 5 hamsters")
	var sp := m.spot_with(LEGEND)
	_expect(sp != null, "Q5: the watch should be hidden somewhere")
	if sp == null:
		await _close(m)
		return
	await _go(m, sp.front)
	await _frames(60)
	_expect(m.start_search(sp), "Q5: open %s" % sp.id)
	for i in 60 * 10:
		await get_tree().physics_frame
		if sp.opened:
			break
	await _frames(60)
	var watch := m.nearby_loot()
	if watch == null or watch.item.id != LEGEND:
		for l in m.loots:
			if l.item.id == LEGEND:
				watch = l
		await _go(m, watch.global_position + Vector2(0, watch.radius + 8))
	_expect(watch != null and watch.item.is_legendary(), "Q5: the gold watch came out")
	_expect(m.start_direct(watch), "Q5: 5 hamsters lift the watch (power %d)" % m.direct_power())
	await _go(m, m.exit_target(), "M", 120.0)
	await _frames(60)
	_expect(m.claimed_count(LEGEND) == 1, "Q5: watch delivered")
	m.try_escape()
	_expect(m.result != null and m.result.success, "Q5: success")
	var lines: Array = m.report.get("lines", [])
	_expect(lines.any(func(l: Array) -> bool: return int(l[1]) == 1500), "Q5: legendary first reward 1,500 in %s" % [lines])
	_expect(Profile.has_legendary(LEGEND), "Q5: watch in the vault")
	print("[Q5] watch from %s: success=%s report=%s" % [sp.id, m.result.success if m.result else false, lines])
	await _close(m)


## 대장 옆(40px)에 고양이를 두고 2초: 쫓지 않는 판은 눈치("?")만 채고 다가오지 않음 (순찰은 계속), 쫓는 판은 쫓아온다
func _q2b_no_chase() -> void:
	for id: String in ["room_s02", "room_s06"]:
		var m := await _open(_stage(id), 0, true)
		var lead := m.squad.leader.global_position
		m.cat.global_position = lead + Vector2(40, 0)
		m.cat.set("facing", Vector2.LEFT)
		m.cat.set("waypoints", [] as Array[Vector2])
		var d0: float = m.cat.global_position.distance_to(lead)
		var modes := {}
		for i in 120:
			await get_tree().physics_frame
			modes[int(m.cat.get("mode"))] = true
		var d1: float = m.cat.global_position.distance_to(m.squad.leader.global_position)
		var caught := m.squad.leader.state == Hamster.State.CAPTURED or m.result != null
		if id == "room_s02":
			_expect(d1 >= d0 - 1.0 and not modes.has(2) and modes.has(1) and not caught, "Q2b %s: cat should only stare (dist %.0f→%.0f, modes %s)" % [id, d0, d1, modes.keys()])
		else:
			_expect(modes.has(2) or caught, "Q2b %s: cat should chase (modes %s)" % [id, modes.keys()])
		print("[Q2b] %s: dist %.0f→%.0f modes %s caught=%s" % [id, d0, d1, modes.keys(), caught])
		await _close(m)


func _q2c_pick_on_furniture() -> void:
	for spec in [["room_s05", "phone"], ["room_s06", "mug"], ["room_s07", "remote"]]:
		var m := await _open(_stage(spec[0]), 0)
		var target: Loot = null
		for l in m.loots:
			if l.item.id == spec[1]:
				target = l
		var ok := false
		if target:
			await _go(m, target.show_position() + Vector2(0, 6))
			ok = m.nearby_loot() == target
		_expect(ok, "Q2c %s: %s should be pickable from its picture on the furniture" % spec)
		print("[Q2c] %s %s pick from picture: %s (leader %s, show %s)" % [spec[0], spec[1], ok, m.squad.leader.global_position, target.show_position() if target else Vector2.ZERO])
		await _close(m)


func _q6_bundle() -> void:
	Profile.reset()
	Profile.seeds = 350
	_expect(Profile.buy("bundle") and Profile.has_gear("bundle"), "Q6: buy the bundle")
	var m: Mission = MISSION.instantiate()
	m.setup_campaign(_stage("room_s03"))
	m.loot_seed = 1
	m.cat_enabled = false
	add_child(m)
	await get_tree().physics_frame
	var coins: Array[Loot] = []
	for l in m.loots:
		if l.item.id == "coin":
			coins.append(l)
	coins.sort_custom(func(a: Loot, b: Loot) -> bool: return a.global_position.x < b.global_position.x)
	var a := coins[1]   # 협탁 옆
	var b := coins[0]   # 침대 밑
	await _go(m, a.global_position + Vector2(0, a.radius + 8))
	_expect(m.start_direct(a), "Q6: lift a coin")
	await _go(m, b.global_position + Vector2(6, 0))
	_expect(m.bundle_candidate() == b, "Q6: the other coin should be offered for the bundle")
	m.action()
	_expect(m.bundle == b and not b.visible, "Q6: coin stashed in the bundle")
	await _go(m, m.exit_target(), "S", 90.0)
	await _frames(30)
	_expect(m.claimed_count("coin") == 2 and m.bundle == null, "Q6: both coins delivered (%d)" % m.claimed_count("coin"))
	# 내려놓으면 보따리 물건도 떨어진다
	var c := coins[2]
	await _go(m, c.global_position + Vector2(0, c.radius + 8), "S", 90.0)
	_expect(m.start_direct(c), "Q6: lift the third coin")
	m.bundle = null
	var fake := m._add_loot(m.item("sock"), m.squad.leader.global_position + Vector2(4, 0), m.squad.leader.global_position + Vector2(4, 0), "")
	await _frames(2)
	m.action()   # 보따리에 양말 담기
	_expect(m.bundle == fake, "Q6: sock stashed")
	m.action()   # 담을 게 없으니 내려놓기
	await _frames(2)
	_expect(m.bundle == null and fake.visible and fake.is_free(), "Q6: dropping the carry drops the bundle item too")
	print("[Q6] bundle: coins delivered %d, drop returns item=%s" % [m.claimed_count("coin"), fake.is_free()])
	await _close(m)


## 정식 캠페인 판만 (시험용 판 mart_s01 은 빼고 순서를 본다)
func _campaign_stages() -> Array[StageData]:
	var out: Array[StageData] = []
	for st in Profile.stage_list():
		if st.id not in ["mart_s01", "v90_s01"]:
			out.append(st)
	return out


func _q7_missing_goal() -> void:
	var st := _stage("h80_s04")
	var got: Array[ItemData] = [_item("kettle")]
	var none: Array[Hamster] = []
	var r := MissionResult.build(st, got, true, none, Rect2(), 10.0)
	var blanket := _item("blanket").localized_name()
	_expect(not r.success and r.missing == PackedStringArray([blanket]) and r.reason_text().contains(blanket), "Q7: kettle only should fail naming the blanket (%s)" % r.reason_text())
	Profile.reset()
	var m: Mission = MISSION.instantiate()
	m.setup_campaign(_stage("room_s01"))
	m.cat_enabled = false
	add_child(m)
	await get_tree().physics_frame
	await _go(m, m.exit_target())
	m.try_escape()
	_expect(m.result == null, "Q7: first F without the goal should only warn")
	m.try_escape()
	_expect(m.result != null and not m.result.success, "Q7: second F escapes (and fails)")
	print("[Q7] reason: %s | double-F escape: %s" % [r.reason_text(), m.result != null])
	await _close(m)


func _q8_stage_twists() -> void:
	# 4판은 기본 배치로 되돌렸다. 기능(판마다 가구 배치·괘종시계)은 4판 사본에 넣어 확인한다
	var s4: StageData = _stage("h80_s04").duplicate()
	_expect(_stage("h80_s04").prop_moves.is_empty() and _stage("h80_s04").clock_chime == 0.0, "Q8: stage 4 uses the default layout")
	s4.prop_moves = {"d_cushionred1": Vector2(330, 420), "d_lacquertable1": Vector2(150, 195)}
	s4.clock_chime = 30.0
	var m := await _open(s4, 9, true)
	var moved: Vector2 = s4.prop_moves["d_cushionred1"]
	var prop: Node2D = m.map.props.get("d_cushionred1")
	_expect(prop != null and absf(m.map._object("d_cushionred1")["x"] - moved.x) < 0.5, "Q8: cushion should be moved for cleaning day")
	var nav := m.map.nav
	var exit := m.exit_target()
	var bad: PackedStringArray = []
	for sp in m.spots:
		if sp.has_meta("locked"):
			continue
		if nav.find_path("S", m.map.spawn_point, sp.front).is_empty():
			bad.append("reach " + sp.id)
		if sp.content != "" and nav.find_path(m.item(sp.content).size_key(), sp.front, exit).is_empty():
			bad.append("carry %s from %s" % [sp.content, sp.id])
	_expect(bad.is_empty(), "Q8: s04 paths %s" % [bad])
	m.chime()
	_expect(m.cat.get("mode") == 5 and m.cat.get("distract_kind") == "sound", "Q8: clock chime should send the cat to look (mode %s)" % m.cat.get("mode"))
	_expect(m.has_node("ClockChime"), "Q8: chime timer exists")
	await _close(m)
	var s5 := _stage("h80_s05")
	m = await _open(s5, 9, true)
	_expect(s5.night and m.has_node("Night") and m.world.has_node("Lantern"), "Q8: night darkness and lantern")
	_expect(is_equal_approx(float(m.cat.get("vision_mult")), 0.7), "Q8: shorter cat vision at night")
	var bad5: PackedStringArray = []
	for sp in m.spots:
		if sp.content != "" and m.map.nav.find_path(m.item(sp.content).size_key(), sp.front, m.exit_target()).is_empty():
			bad5.append(sp.id)
	_expect(bad5.is_empty(), "Q8: s05 carry paths %s" % [bad5])
	print("[Q8] s04 moved cushion + chime ok=%s, s05 night ok=%s" % [bad.is_empty(), m.has_node("Night")])
	await _close(m)
