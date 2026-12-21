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
const S1 := preload("res://tests/fixtures/house_s01.tres")
const S2 := preload("res://tests/fixtures/house_s02.tres")
const S3 := preload("res://tests/fixtures/house_s03.tres")
const S4 := preload("res://tests/fixtures/house_s04.tres")
const S5 := preload("res://tests/fixtures/house_s05.tres")

var _fails: Array[String] = []


func _ready() -> void:
	Profile.autosave = false
	Profile.unlock_all = false   # 잠금·인원 규칙을 검사하므로 시험 플레이 설정은 끈다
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
	await _p12_energy_bar()
	await _p13_bubble_wrap()
	await _p14_seed_run()
	_p15_mart_map()
	await _p16_random_items()
	await _p17_quit_mid_mission()
	await _p18_stopwatch_and_cat_start()
	await _p19_rescue_rope()
	await _p20_clean_escape()
	await _p21_recruit_guide()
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
	_expect(int(rep["total"]) == 180, "P1: first clear with a sock should pay 180 (150 + 30), got %d" % rep["total"])
	_expect(Profile.apply(rep), "P1: first apply should work")
	_expect(not Profile.apply(rep), "P1: same result must not apply twice")
	_expect(Profile.seeds == 180, "P1: seeds should be 180, got %d" % Profile.seeds)
	var rep2 := Settlement.compute(_result(S1, ["sock"], true, "r2"), S1, Profile.record(S1.id))
	_expect(int(rep2["total"]) == 12 and not rep2["claim_bonus"], "P1: second 1-star clear pays 40 percent of the sock (12), got %d" % rep2["total"])
	var two := _result(S1, ["sock"], true, "r2b")
	two.stars = 2
	var rep_star := Settlement.compute(two, S1, Profile.record(S1.id))
	_expect(int(rep_star["total"]) == 92 and rep_star["claim_bonus"] and not rep_star["claim_perfect"], "P1: first time reaching 2 stars adds 80, got %d" % rep_star["total"])
	Profile.apply(rep_star)
	var two_again := _result(S1, ["sock"], true, "r2c")
	two_again.stars = 2
	var rep_same := Settlement.compute(two_again, S1, Profile.record(S1.id))
	_expect(int(rep_same["total"]) == 12 and not rep_same["claim_bonus"], "P1: another 2-star run pays the sock only, got %d" % rep_same["total"])
	var three := _result(S1, ["sock"], true, "r2d")
	three.stars = 3
	var rep3 := Settlement.compute(three, S1, Profile.record(S1.id))
	_expect(int(rep3["total"]) == 52 and rep3["claim_perfect"] and not rep3["claim_bonus"], "P1: first 3 stars adds 40, got %d" % rep3["total"])
	var fail := Settlement.compute(_result(S2, ["sock"], false, "r3"), S2, Profile.record(S2.id))
	_expect(int(fail["total"]) == 12 and not fail["first_clear"], "P1: failed run pays 40 percent of item value only (D55), got %d" % fail["total"])
	print("[P1] settlement: first=%d, again=%d, fail=%d" % [rep["total"], rep2["total"], fail["total"]])


func _p2_recruit() -> void:
	Profile.reset()
	Profile.seeds = 300
	_expect(Profile.next_recruit_cost() == 300, "P2: first recruit costs 300")
	_expect(Profile.recruit("golden"), "P2: should recruit golden with 300")
	_expect(Profile.seeds == 0 and Profile.crew_size() == 2, "P2: after recruit seeds 0 crew 2")
	_expect(Profile.recruit_error("golden") != "", "P2: duplicate recruit must be refused")
	_expect(Profile.recruit_error("white") == I18n.t("err.not_enough_seeds"), "P2: no seeds → refused")
	Profile.seeds = 99999
	for look in ["white", "gray", "black"]:
		Profile.recruit(look)
	_expect(Profile.crew_size() == 5, "P2: crew should be 5 (=dorm LV1 cap)")
	_expect(Profile.recruit_error("cream") == I18n.t("err.dorm_full"), "P2: full dorm must block recruiting")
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
	# 인간의 집은 챕터 1(1980년대 집) 빨간 돼지 저금통 뒤에 열린다
	Profile.stage_records["h80_s05"] = {"first_cleared": true, "best_stars": 1, "clears": 1}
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
	_expect(int(m.report.get("total", 0)) == 180 and Profile.seeds == 180, "P6: settlement 180 (seeds %d)" % Profile.seeds)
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
	_expect(Profile.buy_consumable("flashlight") and Profile.buy_consumable("flashlight"), "P8: buy 2 flashlights")
	_expect(not Profile.SHOP.has("flashlight"), "P8: flashlight is no longer permanent gear")
	var m := await _campaign(S1)
	_expect(Profile.item_count("flashlight") == 1 and m.flashlight_used, "P8: one flashlight used at heist start")
	var g := m.glinting_spot()
	var best := 0
	for sp in m.spots:
		if sp.content != "":
			best = maxi(best, m.item(sp.content).value)
	_expect(g != null and m.item(g.content).value == best, "P8: the glint should mark the most valuable hidden item")
	print("[P8] flashlight: glint on %s (%s)" % [g.id if g else "-", g.content if g else "-"])
	m.queue_free()
	await get_tree().process_frame
	# 예전 저장의 장비 손전등 → 소모품 3개
	Profile.from_dict({"seeds": 0, "upgrades": {"flashlight": 1, "shoes": 1}})
	_expect(Profile.item_count("flashlight") == 3 and not Profile.upgrades.has("flashlight") and Profile.level("shoes") == 1, "P8: old flashlight gear becomes 3 flashlights (%s / %s)" % [Profile.items, Profile.upgrades])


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
	for st in _campaign_stages():
		ids.append(st.id)
	_expect(ids.slice(5, 12) == ["house_s01", "house_s04", "house_s02", "house_s05", "house_s03", "house_s06", "house_s07"], "P10: stage order %s" % [ids])
	# 챕터 2 (D56): 3마리부터 시작해 8마리로, 앞 판을 깨야 다음 판, 마지막은 전설 보물
	var needs: Array[int] = []
	var prev := "h80_s05"
	for st in _campaign_stages().slice(5, 12):
		needs.append(Profile.needed_crew(st))
		_expect(st.unlock_after == prev and st.chapter == 2, "P10: %s should unlock after %s (chapter %d)" % [st.id, prev, st.chapter])
		prev = st.id
	_expect(needs == [3, 3, 3, 3, 5, 7, 8], "P10: chapter 2 needed crew %s" % [needs])
	var last: StageData = _campaign_stages()[11]   # 챕터 2 마지막
	_expect(load("res://data/items/%s.tres" % last.required.keys()[0]).is_legendary(), "P10: chapter 2 ends with a legendary treasure")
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


## P12 해씨 에너지바: 사서 작전에 들고 가 G 로 먹으면 8초 동안 운반 속도 ×1.5, 효과 중 운반팀 속도도 1.5배
func _p12_energy_bar() -> void:
	Profile.reset()
	Profile.seeds = 300
	_expect(Profile.buy_consumable("energy_bar") and Profile.buy_consumable("energy_bar"), "P12: buy two energy bars")
	_expect(Profile.item_count("energy_bar") == 2 and Profile.seeds == 100, "P12: 2 bars for 200 seeds (seeds %d)" % Profile.seeds)
	var m := await _campaign(S1)
	_expect(m.energy_bars == 2 and is_equal_approx(m.energy_mult(), 1.0), "P12: mission starts with 2 bars, no boost")
	var sock: Loot = null
	for l in m.loots:
		if l.item.id == "sock":
			sock = l
	await _go(m, sock.global_position + Vector2(0, sock.radius + 8))
	_expect(m.start_direct(sock), "P12: leader lifts the sock")
	var team := m.direct_team()
	var base := team.speed()
	_expect(m.use_energy_bar(), "P12: eat an energy bar")
	_expect(is_equal_approx(team.speed(), base * 1.5), "P12: carry speed x1.5 while boosted (%.1f -> %.1f)" % [base, team.speed()])
	_expect(m.energy_bars == 1 and Profile.item_count("energy_bar") == 1, "P12: one bar used")
	for i in int(60 * 8.2):
		await get_tree().physics_frame
	_expect(is_equal_approx(m.energy_mult(), 1.0) and is_equal_approx(team.speed(), base), "P12: boost ends after 8 s")
	print("[P12] energy bar: base %.1f, boosted %.1f, left %d" % [base, base * 1.5, m.energy_bars])
	m.queue_free()
	await get_tree().process_frame


## P13 뽁뽁이 갑옷: 고양이가 덮치면 자동으로 하나 써서 막고(안 잡힘, 고양이 3초 멈춤), 다 쓰면 잡힌다
func _p13_bubble_wrap() -> void:
	Profile.reset()
	Profile.seeds = 150
	_expect(Profile.buy_consumable("bubble_wrap"), "P13: buy a bubble wrap")
	var m := await _campaign(S1, true)
	var leader := m.squad.leader
	_expect(m.bubbles == 1, "P13: mission starts with 1 bubble wrap")
	m.cat_pounce(leader)
	_expect(leader.state != Hamster.State.CAPTURED and m.running, "P13: the pounce is blocked")
	_expect(m.bubbles == 0 and Profile.item_count("bubble_wrap") == 0, "P13: one bubble wrap used")
	_expect(m.cat.get("mode") == HouseCat.Mode.STARTLED and not m.cat.call("is_threatening"), "P13: cat is startled, not chasing")
	for i in int(60 * 3.3):
		await get_tree().physics_frame
	_expect(m.cat.get("mode") != HouseCat.Mode.STARTLED, "P13: cat recovers after 3 s")
	m.cat_pounce(leader)
	_expect(leader.state == Hamster.State.CAPTURED, "P13: without bubble wrap the hamster is caught")
	print("[P13] bubble wrap: blocked once, then caught (cat mode %d)" % int(m.cat.get("mode")))
	m.queue_free()
	await get_tree().process_frame


## P14 오늘의 해씨 줍기 (D65): 4마리까지, 지나가면 볼주머니, 출입구에서 비워야 받음, 잡히면 볼주머니 잃음, 하루 한 번
func _p14_seed_run() -> void:
	Profile.reset()
	Profile.seeds = 0
	for look in ["golden", "white", "gray", "black", "cream"]:
		Profile.recruits.append(look)
	var st: StageData = load(Profile.SEED_RUN_HOUSE)
	var m := await _campaign(st)
	var sr := m.seed_run
	_expect(sr != null and m.loots.is_empty(), "P14: seed run has seeds, no loot")
	_expect(m.squad.hamsters.size() == 4, "P14: leader + 3 crew (got %d)" % m.squad.hamsters.size())
	var leader := m.squad.leader
	var total := sr.remaining()
	_expect(total >= 120, "P14: seeds scattered (%d)" % total)
	# 해씨 위로 데려가 줍기
	var spot: Vector2 = sr._seeds[0][0]
	leader.global_position = spot
	await _frames(3)
	_expect(sr.pouch_of(leader) >= 1 and sr.remaining() < total, "P14: walking over a seed picks it up")
	var carried := sr.pouch_value(leader)
	# 동료 하나도 줍게 하고 잡히면 잃는다
	var mate: Hamster = m.squad.free_followers()[0]
	mate.global_position = sr._seeds[5][0]
	await _frames(3)
	var mate_bag := sr.pouch_value(mate)
	m.capture_hamster(mate)
	_expect(mate_bag > 0 and sr.pouch_of(mate) == 0 and sr.banked == 0, "P14: caught hamster loses its pouch (%d)" % mate_bag)
	# 출입구에서 비우기
	leader.global_position = m.map.exit_rect.get_center()
	await _frames(3)
	_expect(sr.banked == carried and sr.pouch_of(leader) == 0, "P14: emptied at the exit (%d banked)" % sr.banked)
	m.finish(true)
	_expect(Profile.seeds == sr.banked and Profile.seed_run_day == Profile.today() and not bool(m.report["practice"]), "P14: today's seeds paid (%d)" % Profile.seeds)
	var paid := Profile.seeds
	m.queue_free()
	await get_tree().process_frame
	# 같은 날 두 번째 = 연습
	var m2 := await _campaign(st)
	m2.seed_run.banked = 50
	m2.finish(true)
	_expect(Profile.seeds == paid and bool(m2.report["practice"]), "P14: second run today is practice")
	_expect(Profile.claim_seed_run(9999) == 0, "P14: no second claim today")
	Profile.seed_run_day = ""
	_expect(Profile.claim_seed_run(9999) == Profile.SEED_RUN_CAP, "P14: daily cap %d" % Profile.SEED_RUN_CAP)
	print("[P14] seed run: %d seeds on the floor, banked %d, then practice; cap %d" % [total, paid, Profile.SEED_RUN_CAP])
	m2.queue_free()
	await get_tree().process_frame


## P15 챕터 3 마트 맵 (tools/mart/build_map.py): 구역 10개, 모두 열면 출발점에서 다 갈 수 있고, 1판(입구+과일)만 열면 나머지는 문으로 막힌다
func _p15_mart_map() -> void:
	var map := HouseMap.new()
	add_child(map)
	map.use_map("mart")
	_expect(map.data["rooms"].size() == 10, "P15: mart has 10 zones (%d)" % map.data["rooms"].size())
	var reach := {}
	for p in map.nav.walkable_points("S", map.spawn_point, 2):
		reach[map.room_at(p)] = true
	for r: String in map.data["rooms"]:
		_expect(reach.has(r), "P15: zone %s reachable from the entrance" % r)
	map.close_doors(["front", "produce"])
	var reach2 := {}
	for p in map.nav.walkable_points("S", map.spawn_point, 2):
		reach2[map.room_at(p)] = true
	_expect(reach2.has("produce") and not reach2.has("snack") and not reach2.has("meat") and not reach2.has("freezer"), "P15: stage 1 doors lock the other zones (%s)" % [reach2.keys()])
	print("[P15] mart: %d zones, %d doors locked for stage 1" % [map.data["rooms"].size(), map.closed_doors.size()])
	map.queue_free()


## 정식 캠페인 판만 (시험용 판 mart_s01 은 빼고 순서를 본다)
func _campaign_stages() -> Array[StageData]:
	var out: Array[StageData] = []
	for st in Profile.stage_list():
		if st.id not in ["mart_s01", "v90_s01"]:
			out.append(st)
	return out


## P16 무작위 물건 (D70·D73): 필수 목표는 고정, "pool" 칸은 작전마다 같은 등급 안에서 다르게, 필수 물건은 또 안 나옴, 합계·추가 목표는 고정
## 1980년대 집 4 (온 집안 대작전): 바닥에 꽃무늬 이불, 가구 안에 주전자(필수) + 무작위 S1·M3 → 합계 390, 추가 목표 330
func _p16_random_items() -> void:
	Profile.reset()
	var st: StageData = load("res://data/stages/h80_s04.tres")
	var runs: Array = []
	for seed in [1, 2, 3]:
		var m: Mission = MISSION.instantiate()
		m.setup_campaign(st)
		m.loot_seed = seed
		m.cat_enabled = false
		add_child(m)
		await get_tree().physics_frame
		var pooled: Array = []
		var fixed: Array = []
		for i in st.loot.size():
			if st.loot[i].has("item"):
				fixed.append(m.loot_ids[i])
				_expect(m.loot_ids[i] == st.loot[i]["item"], "P16: required %s stays fixed" % st.loot[i]["item"])
				continue
			pooled.append(m.loot_ids[i])
			var want: String = st.loot[i]["pool"]
			_expect(ItemPools.pool(1, want).has(m.loot_ids[i]), "P16: slot %d is a %s item (%s)" % [i, want, m.loot_ids[i]])
		for hi in st.hidden.size():   # 숨긴 칸 중 무작위 칸만 (필수 물건을 숨긴 칸은 빼고)
			if st.hidden[hi].has("pool"):
				pooled.append(m.hidden_ids[hi])
		for id: String in st.required:
			_expect(not pooled.has(id), "P16: required %s not repeated in random slots (%s)" % [id, pooled])
		var total := 0
		for id in m.loot_ids + m.hidden_ids:
			total += m.item(id).value
		_expect(total == 390 and m.stage.bonus_value == 330, "P16: tier values keep the stage total fixed (%d, goal %d)" % [total, m.stage.bonus_value])
		runs.append(pooled)
		m.queue_free()
		await get_tree().process_frame
	_expect(runs[0] != runs[1] or runs[1] != runs[2], "P16: random slots differ between runs")
	print("[P16] random items: %s" % [runs[0]])


## P17 작전 중에 게임을 끄면: 이미 옮긴 물건만 실패 비율(40%)로 정산, 판은 깬 것으로 치지 않음, 저장에 남음
func _p17_quit_mid_mission() -> void:
	Profile.reset()
	var st: StageData = load("res://data/stages/h80_s02.tres")
	var m := await _campaign(st)
	var spoon: ItemData = load("res://data/items/spoon.tres")
	m.claimed.append(spoon)   # 필수(양은냄비)는 못 옮기고 숟가락(30)만 현관까지 옮겨 둔 상태
	m.notification(NOTIFICATION_WM_CLOSE_REQUEST)
	_expect(not m.running and m.result != null and not m.result.success, "P17: closing the game ends the mission as a failure")
	_expect(Profile.seeds == 12, "P17: secured items pay 40%% on quit (30 -> 12), got %d" % Profile.seeds)
	_expect(not bool(Profile.record(st.id)["first_cleared"]), "P17: quitting does not clear the stage")
	print("[P17] quit mid-mission: seeds %d, cleared %s" % [Profile.seeds, Profile.record(st.id)["first_cleared"]])
	m.queue_free()
	await get_tree().process_frame


func _p18_stopwatch_and_cat_start() -> void:
	Profile.reset()
	Profile.seeds = 300
	_expect(Profile.buy_consumable("stopwatch") and Profile.buy_consumable("stopwatch"), "P18: buy 2 stopwatches")
	var st: StageData = load("res://data/stages/h80_s04.tres")
	var m := await _campaign(st, true)
	_expect(is_equal_approx(m.time_left, st.time_limit + Profile.STOPWATCH_SECS), "P18: stopwatch adds 30 s (%s)" % m.time_left)
	_expect(Profile.item_count("stopwatch") == 1, "P18: one stopwatch used")
	m.queue_free()
	await get_tree().process_frame
	# 고양이 출발 자리: 무작위마다 다르고, 늘 햄스터 출발점에서 떨어져 있다
	var starts := {}
	for sd in [1, 2, 3, 4, 5, 6]:
		var c: Mission = load("res://scenes/mission/Mission.tscn").instantiate()
		c.setup_campaign(st)
		c.loot_seed = sd
		add_child(c)
		await get_tree().process_frame
		var pos: Vector2 = c.cat.global_position
		starts[Vector2i(pos)] = true
		_expect(pos.distance_to(c.map.spawn_point) >= Mission.CAT_START_MIN - 1.0, "P18: cat starts away from the squad (%s)" % pos)
		c.queue_free()
		await get_tree().process_frame
	_expect(starts.size() >= 3, "P18: cat start should vary between runs (%d places)" % starts.size())
	print("[P18] stopwatch ok, cat starts in %d places" % starts.size())


## P19 구출 밧줄: 잡힌 동료(가장 최근)를 바구니에서 꺼내 대장 곁으로. 아무도 안 잡혔으면 안 쓰인다
func _p19_rescue_rope() -> void:
	Profile.reset()
	Profile.seeds = 2000
	Profile.recruit("golden")
	Profile.recruit("white")
	_expect(Profile.buy_consumable("rescue_rope") and Profile.buy_consumable("rescue_rope"), "P19: buy 2 rescue ropes")
	var m := await _campaign(load("res://data/stages/h80_s04.tres"), true)
	_expect(m.ropes == 2, "P19: mission starts with 2 ropes")
	_expect(not m.use_rescue_rope() and m.ropes == 2, "P19: nobody caught → rope is not used")
	var f: Array[Hamster] = m.squad.free_followers()
	_expect(f.size() >= 2, "P19: need 2 followers (%d)" % f.size())
	m.capture_hamster(f[0])
	m.capture_hamster(f[1])
	_expect((m.cat.get("carried") as Array).size() == 2, "P19: two in the basket")
	_expect(m.use_rescue_rope(), "P19: use the rope")
	_expect(f[1].state == Hamster.State.FREE and f[1].visible, "P19: the last caught buddy is back")
	_expect(f[0].state == Hamster.State.CAPTURED, "P19: the first one stays caught")
	_expect((m.cat.get("carried") as Array).size() == 1, "P19: one left in the basket")
	_expect(f[1].global_position.distance_to(m.squad.leader.global_position) < 20.0, "P19: rescued next to the leader")
	_expect(m.ropes == 1 and Profile.item_count("rescue_rope") == 1, "P19: one rope used")
	_expect(not m.use_rescue_rope() and f[0].state == Hamster.State.CAPTURED and m.ropes == 1, "P19: only once per heist")
	print("[P19] rescue rope: %s back, basket %d" % [f[1].look_id, (m.cat.get("carried") as Array).size()])
	m.queue_free()
	await get_tree().process_frame


## P20 별 3 (모두 탈출): 대장을 따라온 동료는 출구 구역 밖에 줄 서 있어도 함께 탈출. 물건 나르다 멀리 있는 동료는 두고 간 것
func _p20_clean_escape() -> void:
	Profile.reset()
	Profile.seeds = 2000
	Profile.recruit("golden")
	Profile.recruit("white")
	var m := await _campaign(load("res://data/stages/h80_s02.tres"))
	var ex: Rect2 = m.map.exit_rect
	var f: Array[Hamster] = m.squad.free_followers()
	m.squad.leader.global_position = ex.get_center() + Vector2(0, ex.size.y * 0.3)
	f[0].global_position = Vector2(ex.get_center().x, ex.position.y - 4)    # 줄 끝: 구역 바로 위
	f[1].global_position = ex.get_center()
	var r := MissionResult.build(m.stage, [] as Array[ItemData], true, m.squad.hamsters, ex, 10.0)
	_expect(r.safe_escape, "P20: a follower just outside the zone escapes with the leader")
	var timeout := MissionResult.build(m.stage, [] as Array[ItemData], false, m.squad.hamsters, ex, 0.0)
	_expect(not timeout.safe_escape, "P20: on time-out only hamsters inside the zone are safe")
	m.squad.set_state(f[0], Hamster.State.DIRECT_CARRY)
	f[0].global_position = ex.get_center() + Vector2(0, -60)
	var left := MissionResult.build(m.stage, [] as Array[ItemData], true, m.squad.hamsters, ex, 10.0)
	_expect(not left.safe_escape, "P20: a buddy still carrying loot is left behind")
	print("[P20] clean escape: follow=%s timeout=%s carrying=%s" % [r.safe_escape, timeout.safe_escape, left.safe_escape])
	m.queue_free()
	await get_tree().process_frame


## P21 본부 영입 안내 화살표: 대장 혼자 + 첫 동료 살 돈 → Crew Hall → Recruit Crew → 영입 버튼, 영입하면 사라짐
func _p21_recruit_guide() -> void:
	Profile.reset()
	Profile.seeds = 450
	var hq: HQ = load("res://scenes/hq/HQ.tscn").instantiate()
	add_child(hq)
	await get_tree().process_frame
	hq._set_tab("ops")
	_expect(hq.guide_target() == hq._tabs["crew_hall"], "P21: arrow on the Crew Hall tab")
	hq.sub_tab = "shop"
	hq._set_tab("crew_hall")
	_expect(hq.guide_target() == hq._recruit_cell, "P21: arrow on Recruit Crew while in Upgrade Gear")
	hq._set_sub_tab("recruit")
	var b := hq.guide_target()
	_expect(b is Button and not (b as Button).disabled, "P21: arrow on a hire button")
	(b as Button).pressed.emit()
	await get_tree().process_frame
	_expect(Profile.crew_size() == 2 and hq.guide_target() == null, "P21: arrow gone after the first hire")
	Profile.reset()
	Profile.seeds = 100
	_expect(hq.guide_target() == null, "P21: no arrow without enough seeds")
	print("[P21] recruit guide ok")
	hq.queue_free()
	await get_tree().process_frame
