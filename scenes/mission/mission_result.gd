class_name MissionResult
extends RefCounted
## 작전 결과 (계획서 §3.3). 돈 계산(정산)은 하지 않는다 — 그건 Phase 5 settlement.gd 몫.

var result_id := ""
var stage_id := ""
var claimed: Array[ItemData] = []
## 반출하지 못한 필수 물건 이름 (실패 이유에 쓴다)
var missing: PackedStringArray = []
var required_met := false
var bonus_met := false
var escaped := false        # 탈출 버튼으로 끝냈는지 (아니면 시간 종료)
var safe_escape := false    # 참여 햄스터 전원이 출입구 안전구역에 있었는지
var success := false
var stars := 0
var participants := 0
var safe_count := 0
var captured_count := 0
var total_value := 0
var time_left := 0.0


## 탈출할 때 대장과 함께 나가는 것으로 치는 상태와 거리
const FOLLOWING := [Hamster.State.FREE, Hamster.State.RETURNING, Hamster.State.WAITING_EXIT]
const FOLLOW_RANGE := 120.0


static func build(stage: StageData, p_claimed: Array[ItemData], p_escaped: bool, hamsters: Array[Hamster], exit_rect: Rect2, p_time_left: float) -> MissionResult:
	var r := MissionResult.new()
	r.result_id = "%s_%d" % [stage.id, Time.get_unix_time_from_system()]
	r.stage_id = stage.id
	r.claimed = p_claimed.duplicate()
	r.escaped = p_escaped
	r.time_left = p_time_left
	r.required_met = required_done(stage, p_claimed)
	for id: String in stage.required:
		var n := 0
		var it: ItemData = null
		for c in p_claimed:
			if c.id == id:
				n += 1
		if n < int(stage.required[id]):
			it = load("res://data/items/%s.tres" % id)
			r.missing.append(it.localized_name() if it else id)
	for it in p_claimed:
		if it.category == ItemData.Category.NORMAL:
			r.total_value += it.value
	r.bonus_met = r.total_value >= stage.bonus_value
	r.participants = hamsters.size()
	# 대장이 출구 안에서 탈출하면, 대장 곁에서 따라다니던 동료도 함께 빠져나간 것으로 친다 (줄 끝이 구역 밖이어도).
	# 물건을 나르는 중이거나 숨어 있어 멀리 떨어진 동료는 두고 간 것 (사용자 결정 2026-12-18)
	var leader_out := false
	var leader_pos := Vector2.ZERO
	for h in hamsters:
		if h.is_leader() and h.state != Hamster.State.CAPTURED:
			leader_pos = h.global_position
			leader_out = p_escaped and exit_rect.has_point(leader_pos)
	for h in hamsters:
		if h.state == Hamster.State.CAPTURED:
			r.captured_count += 1
		elif exit_rect.has_point(h.global_position):
			r.safe_count += 1
		elif leader_out and h.state in FOLLOWING and h.global_position.distance_to(leader_pos) <= FOLLOW_RANGE:
			r.safe_count += 1
	r.safe_escape = r.safe_count == r.participants
	# 성공: 필수 목표 달성 (탈출했든 시간이 끝났든). 목표 없이 탈출하면 실패 (§31)
	r.success = r.required_met
	if r.success:
		r.stars = 1
		if r.bonus_met:
			r.stars = 2
			if r.safe_escape:
				r.stars = 3
	return r


static func required_done(stage: StageData, p_claimed: Array[ItemData]) -> bool:
	for id: String in stage.required:
		var n := 0
		for it in p_claimed:
			if it.id == id:
				n += 1
		if n < int(stage.required[id]):
			return false
	return true


func reason_text() -> String:
	if captured_count == participants and participants > 0:
		return I18n.t("mission.all_caught")
	if success:
		return I18n.t("fail.escape_ok") if escaped else I18n.t("fail.timeout_ok")
	if escaped:
		return I18n.t("fail.escape_missing", [", ".join(missing)]) if not missing.is_empty() else I18n.t("fail.escape_no_goal")
	return I18n.t("fail.timeout_missing", [", ".join(missing)]) if not missing.is_empty() else I18n.t("fail.timeout")
