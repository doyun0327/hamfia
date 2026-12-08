extends Node
## Phase 5 자동 검증: 혼자 시작 → 첫 작전 → 정산 → 영입·숙소·상점 (화면 없이 실행)
##   godot_console --headless --path . --fixed-fps 60 res://tests/Phase5Test.tscn
## 저장 파일은 건드리지 않는다 (Profile.autosave = false).
##  P1 정산: 첫 성공 = 양말 30 + 최초 클리어 270 = 300, 같은 결과 두 번 반영 안 됨, 두 번째 성공엔 최초 보상 없음
##  P2 영입: 300해씨로 첫 동료, 중복 불가, 숙소가 차면 확장해야 영입 가능
##  P3 상점: 운동화 단계별 속도, 다 사면 더 못 삼
##  P4 해금: 1번 성공해야 2번이 열림, 필요 인원 1/2/5
##  P5 저장: to_dict → from_dict 그대로
##  P6 실제 작전: 대장 혼자 침대 위 양말을 직접 옮겨 반출·탈출 → 성공, 300해씨 정산, 운동화 효과 적용
##  P7 미니 수레: 없으면 혼자 휴대폰(2인용) 못 듦, 있으면 혼자 들어 반출
##  P8 손전등: 가장 값진 숨긴 물건(반지)의 자리가 반짝
##  P9 고양이 간식: 쓰면 고양이가 먹느라 멈추고(위협 없음) 개수 줄어듦, 다 먹으면 다시 순찰
##  P11 구역 잠금: 1번 작전은 현관·복도·침실만 열림 → 화장실 문이 잠겨 길도 없고 밀어도 못 들어감, 닫힌 방의 물건·뒤질 곳은 빠짐. 노트북 작전은 다 열림
##  P10 작전 순서: 1 → 빨래 → 2 → 부엌 → 노트북, 스테이지별 고양이 빠르기·순찰

const MISSION := preload("res://scenes/mission/Mission.tscn")
const S1 := preload("res://data/stages/house_s01.tres")
const S2 := preload("res://data/stages/house_s02.tres")
const S3 := preload("res://data/stages/house_s03.tres")
const S4 := preload("res://data/stages/house_s04.tres")
const S5 := preload("res://data/stages/house_s05.tres")

var _fails: Array[String] = []


func _ready() -> void:
	Profile.autosave = false
	_p1_settlement()
	_p2_recruit()
	_p3_shop()
	_p4_unlock()
	_p5_save()
	await _p6_solo_mission()
	await _p7_cart()
	await _p8_flashlight()
	await _p9_treat()
	await _p10_stages()
	await _p11_locked_rooms()
	print("")
	if _fails.is_empty():
		print("PHASE5 TEST: PASS")
	else:
		print("PHASE5 TEST: FAIL")
		for f in _fails:
			print("  - " + f)
	get_tree().quit(0 if _fails.is_empty() else 1)


func _fail(msg: String) -> void:
	_fails.append(msg)
	print("  FAIL " + msg)


func _expect(cond: bool, msg: String) -> void:
	if not cond:
		_fail(msg)


func _result(stage: StageData, items: Array[String], success: bool, rid: String) -> MissionResult:
	var r := MissionResult.new()
	r.result_id = rid
	r.stage_id = stage.id
	for id in items:
		var it: ItemData = load("res://data/items/%s.tres" % id)
		r.claimed.append(it)
		r.total_value += it.value
	r.success = success
	r.required_met = success
	r.stars = 1 if success else 0
	return r


func _p1_settlement() -> void:
	Profile.reset()
	_expect(Profile.seeds == 0 and Profile.crew_size() == 1, "P1: new game should be leader alone with 0 seeds")
	var rep := Settlement.compute(_result(S1, ["sock"], true, "r1"), S1, Profile.record(S1.id))
	_expect(int(rep["total"]) == 300, "P1: first clear with a sock should pay 300, got %d" % rep["total"])
	_expect(Profile.apply(rep), "P1: first apply should work")
	_expect(not Profile.apply(rep), "P1: same result must not apply twice")
	_expect(Profile.seeds == 300, "P1: seeds should be 300, got %d" % Profile.seeds)
	var rep2 := Settlement.compute(_result(S1, ["sock"], true, "r2"), S1, Profile.record(S1.id))
	_expect(int(rep2["total"]) == 30, "P1: second clear should pay items only (30), got %d" % rep2["total"])
	var fail := Settlement.compute(_result(S2, ["sock"], false, "r3"), S2, Profile.record(S2.id))
	_expect(int(fail["total"]) == 30 and not fail["first_clear"], "P1: failed run still pays item value only")
	print("[P1] settlement: first=%d, again=%d, fail=%d" % [rep["total"], rep2["total"], fail["total"]])


func _p2_recruit() -> void:
	Profile.reset()
	Profile.seeds = 300
	_expect(Profile.next_recruit_cost() == 300, "P2: first recruit costs 300")
	_expect(Profile.recruit("golden"), "P2: should recruit golden with 300")
	_expect(Profile.seeds == 0 and Profile.crew_size() == 2, "P2: after recruit seeds 0 crew 2")
	_expect(Profile.recruit_error("golden") != "", "P2: duplicate recruit must be refused")
	_expect(Profile.recruit_error("white").contains("부족"), "P2: no seeds → refused")
	Profile.seeds = 99999
	for look in ["white", "gray", "black"]:
		Profile.recruit(look)
	_expect(Profile.crew_size() == 5, "P2: crew should be 5 (=dorm LV1 cap)")
	_expect(Profile.recruit_error("cream").contains("숙소"), "P2: full dorm must block recruiting")
	_expect(Profile.upgrade_dorm() and Profile.capacity() == 10, "P2: dorm LV2 = 10")
	_expect(Profile.recruit("cream"), "P2: recruit after dorm upgrade")
	print("[P2] recruit: crew=%d cap=%d next cost=%d" % [Profile.crew_size(), Profile.capacity(), Profile.next_recruit_cost()])


func _p3_shop() -> void:
	Profile.reset()
	Profile.seeds = 5000
	_expect(is_equal_approx(Profile.speed_mult(), 1.0), "P3: base speed x1")
	_expect(Profile.buy("shoes") and is_equal_approx(Profile.speed_mult(), 1.12), "P3: shoes lv1 = x1.12")
	Profile.buy("shoes")
	Profile.buy("shoes")
	_expect(Profile.level("shoes") == 3 and Profile.shop_error("shoes") != "", "P3: shoes max 3")
	_expect(Profile.buy("gloves") and is_equal_approx(Profile.carry_mult(), 1.15), "P3: gloves lv1 = x1.15")
	_expect(Profile.buy("teeth") and is_equal_approx(Profile.search_mult(), 0.8), "P3: teeth lv1 = x0.8")
	print("[P3] shop: speed x%.2f carry x%.2f search x%.2f seeds left %d" % [Profile.speed_mult(), Profile.carry_mult(), Profile.search_mult(), Profile.seeds])


func _p4_unlock() -> void:
	Profile.reset()
	# 인간의 집은 챕터 1(원룸) 손목시계 뒤에 열린다
	Profile.stage_records["room_s10"] = {"first_cleared": true, "best_stars": 1, "clears": 1}
	_expect(Profile.is_unlocked(S1) and not Profile.is_unlocked(S2), "P4: only stage 1 open at start")
	Profile.apply(Settlement.compute(_result(S1, ["sock"], true, "u1"), S1, Profile.record(S1.id)))
	_expect(Profile.is_unlocked(S4) and not Profile.is_unlocked(S2), "P4: 빨래하는 날 opens after stage 1, stage 2 still locked")
	Profile.apply(Settlement.compute(_result(S4, ["shower_puff", "shower_puff"], true, "u4"), S4, Profile.record(S4.id)))
	_expect(Profile.is_unlocked(S2) and not Profile.is_unlocked(S5), "P4: stage 2 opens after 빨래하는 날")
	_expect(Profile.needed_crew(S1) == 1 and Profile.needed_crew(S4) == 1 and Profile.needed_crew(S2) == 2 and Profile.needed_crew(S5) == 2 and Profile.needed_crew(S3) == 5, "P4: needed crew 1/1/2/2/5")
	print("[P4] unlock: s4=%s s2=%s s5=%s" % [Profile.is_unlocked(S4), Profile.is_unlocked(S2), Profile.is_unlocked(S5)])


func _p5_save() -> void:
	Profile.reset()
	Profile.seeds = 777
	Profile.recruits.append("orange")
	Profile.upgrades["gloves"] = 2
	var d := Profile.to_dict()
	Profile.reset()
	Profile.from_dict(JSON.parse_string(JSON.stringify(d)))
	_expect(Profile.seeds == 777 and Profile.recruits == ["orange"] and Profile.level("gloves") == 2, "P5: save round trip")


func _p6_solo_mission() -> void:
	Profile.reset()
	Profile.seeds = 150
	Profile.buy("shoes")   # 0해씨 남음
	var m: Mission = MISSION.instantiate()
	m.setup_campaign(S1)
	m.loot_seed = 7
	m.cat_enabled = false
	var left := []
	m.leave.connect(func(a: String) -> void: left.append(a))
	add_child(m)
	await get_tree().physics_frame
	_expect(m.squad.hamsters.size() == 1, "P6: solo start should be the leader only, got %d" % m.squad.hamsters.size())
	_expect(is_equal_approx(m.tuning.leader_speed, 70.0 * 1.12), "P6: shoes should speed the leader up (%.1f)" % m.tuning.leader_speed)
	var sock: Loot = null
	for l in m.loots:
		if l.item.id == "sock" and l.on_furniture():
			sock = l
	await _go(m, sock.global_position + Vector2(0, sock.radius + 8))
	_expect(m.nearby_loot() == sock, "P6: leader should stand at the sock on the bed")
	_expect(m.start_direct(sock), "P6: the leader alone should lift a sock")
	await _go(m, m.exit_target(), 90.0)
	await _frames(30)
	_expect(m.claimed_count("sock") == 1 and m.required_met(), "P6: sock should be delivered")
	m.try_escape()
	_expect(m.result != null and m.result.success, "P6: escape with the sock should succeed")
	_expect(int(m.report.get("total", 0)) == 300 and Profile.seeds == 300, "P6: settlement 300 (seeds %d)" % Profile.seeds)
	_expect(Profile.is_unlocked(S4), "P6: 빨래하는 날 should unlock")
	m.to_hq()
	_expect(left == ["hq"], "P6: result → 본부 should ask to leave to hq")
	print("[P6] solo run: success=%s stars=%d report=%s seeds=%d" % [m.result.success if m.result else false, m.result.stars if m.result else 0, m.report.get("lines"), Profile.seeds])
	m.queue_free()
	await get_tree().process_frame


## 캠페인 작전 하나 띄우기 (장비는 Profile 에서)
func _campaign(stage: StageData, cat := false) -> Mission:
	var m: Mission = MISSION.instantiate()
	m.setup_campaign(stage)
	m.loot_seed = 7
	m.cat_enabled = cat
	add_child(m)
	await get_tree().physics_frame
	return m


func _p7_cart() -> void:
	Profile.reset()
	var m := await _campaign(S2)
	var phone: Loot = null
	for l in m.loots:
		if l.item.id == "phone" and l.on_furniture():
			phone = l
	await _go(m, phone.global_position + Vector2(0, phone.radius + 8))
	_expect(not m.start_direct(phone), "P7: without a cart the leader alone must not lift a phone")
	m.queue_free()
	await get_tree().process_frame
	Profile.seeds = 400
	_expect(Profile.buy("cart"), "P7: buy cart")
	m = await _campaign(S2)
	for l in m.loots:
		if l.item.id == "phone" and l.on_furniture():
			phone = l
	await _go(m, phone.global_position + Vector2(0, phone.radius + 8))
	_expect(m.direct_power() == 2, "P7: cart counts as one hamster (power %d)" % m.direct_power())
	_expect(m.start_direct(phone), "P7: with a cart the leader alone lifts the phone")
	_expect(m.direct_team() != null and m.direct_team().carrier_count() == 2, "P7: carry power should be 2")
	await _go(m, m.exit_target(), 120.0)
	await _frames(30)
	_expect(m.claimed_count("phone") == 1, "P7: phone delivered with the cart")
	print("[P7] cart: phone delivered=%d" % m.claimed_count("phone"))
	m.queue_free()
	await get_tree().process_frame


func _p8_flashlight() -> void:
	Profile.reset()
	Profile.seeds = 300
	_expect(Profile.buy("flashlight"), "P8: buy flashlight")
	var m := await _campaign(S1)
	var g := m.glinting_spot()
	var best := 0
	for sp in m.spots:
		if sp.content != "":
			best = maxi(best, m.item(sp.content).value)
	_expect(g != null and m.item(g.content).value == best, "P8: the glint should mark the most valuable hidden item")
	print("[P8] flashlight: glint on %s (%s)" % [g.id if g else "-", g.content if g else "-"])
	m.queue_free()
	await get_tree().process_frame


func _p9_treat() -> void:
	Profile.reset()
	Profile.seeds = 200
	_expect(Profile.buy_consumable("treat") and Profile.buy_consumable("treat"), "P9: buy 2 treats")
	var m := await _campaign(S1, true)
	_expect(m.treats == 2, "P9: mission should carry 2 treats")
	_expect(m.use_treat(), "P9: use a treat")
	_expect(m.cat.call("is_distracted") and not m.cat.call("is_threatening"), "P9: cat should be busy eating")
	_expect(Profile.item_count("treat") == 1 and m.treats == 1, "P9: one treat used")
	for i in 60 * 30:
		await get_tree().physics_frame
		if not m.cat.call("is_distracted"):
			break
	_expect(not m.cat.call("is_distracted"), "P9: cat should go back to patrol after eating")
	print("[P9] treat: left=%d, cat back on patrol=%s" % [Profile.item_count("treat"), not m.cat.call("is_distracted")])
	m.queue_free()
	await get_tree().process_frame


func _p10_stages() -> void:
	var ids: Array[String] = []
	for st in Profile.stage_list():
		ids.append(st.id)
	_expect(ids.slice(10) == ["house_s01", "house_s04", "house_s02", "house_s05", "house_s03"], "P10: stage order %s" % [ids])
	Profile.reset()
	var m := await _campaign(S5, true)
	_expect(is_equal_approx(float(m.cat.get("speed_mult")), 1.15), "P10: 부엌 털이 cat should be faster")
	var wps: Array = m.cat.get("waypoints")
	_expect(wps.size() >= 4, "P10: stage patrol route should be set (%d points)" % wps.size())
	print("[P10] stages: %s, s05 cat x%.2f, patrol points %d" % [ids, float(m.cat.get("speed_mult")), wps.size()])
	m.queue_free()
	await get_tree().process_frame


func _p11_locked_rooms() -> void:
	Profile.reset()
	var m := await _campaign(S1)
	_expect(m.map.closed_doors.size() >= 4, "P11: stage 1 should lock several doors (got %d)" % m.map.closed_doors.size())
	_expect(m.map.nav.find_path("S", Vector2(160, 690), Vector2(690, 400)).is_empty(), "P11: no path into the locked bathroom")
	for l in m.loots:
		_expect(m.map.is_open(l.global_position), "P11: loot %s inside a closed room" % l.item.id)
	for sp in m.spots:
		if sp.content != "":
			_expect(not sp.has_meta("locked"), "P11: %s hidden in locked %s" % [sp.content, sp.id])
	# 화장실 문 앞(복도)에서 위로 2초 밀어도 문을 못 지나간다
	m.squad.leader.global_position = Vector2(672, 700)
	var start_y := m.squad.leader.global_position.y
	m.start_autopilot([Vector2(672, 560)])   # 문을 향해 곧장 위로
	await _frames(120)
	var y := m.squad.leader.global_position.y
	_expect(y < start_y - 20.0, "P11: leader should actually walk up (y %.1f)" % y)
	_expect(y > 640.0, "P11: leader should be stopped by the locked bathroom door (y %.1f)" % y)
	print("[P11] locked: doors=%d, pushed leader stopped at y=%.1f" % [m.map.closed_doors.size(), y])
	m.queue_free()
	await get_tree().process_frame
	m = await _campaign(S3)
	_expect(m.map.closed_doors.is_empty(), "P11: laptop stage opens the whole house")
	m.queue_free()
	await get_tree().process_frame


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _go(m: Mission, target: Vector2, max_s := 60.0) -> void:
	m.autopilot_to(target)
	var f := 0
	while m.is_autopiloting() and f < int(max_s * 60):
		await get_tree().physics_frame
		f += 1
