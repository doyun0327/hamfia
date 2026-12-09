class_name CarryTeam
extends RefCounted
## 운반팀 하나 (계획서 §3.3, mode = AUTO | DIRECT).
## - DIRECT: 대장 + 따라오던 동료 전원(D26). 방향키로 팀 전체를 움직인다. 출입구에 닿으면 반출, 전원 FREE.
## - AUTO: 배정한 동료들이 물건으로 모인 뒤 경로를 따라 출입구로 간다. 반출 후 출입구에서 대기.
## 속도·슬롯·반출·취소는 두 모드가 같이 쓴다.

enum Mode { AUTO, DIRECT }
enum Phase { PREP, CARRY, ARRIVED, DROPPED }

const PREP_DIRECT_TIME := 0.25   # 직접 운반: 슬롯으로 모이는 짧은 연출
const PREP_TIMEOUT := 5.0        # 자동 운반: 모이는 데 이보다 오래 걸리면 자리로 옮긴다
const WALK_SPEED := 120.0

static var _next_id := 1

var id := 0
var mode: Mode
var phase: Phase = Phase.PREP
var loot: Loot
var members: Array[Hamster] = []
var path := PackedVector2Array()
var path_total := 0.0
var path_done := 0.0

var _mission: Mission
var _offsets: Array[Vector2] = []
var _prep_t := 0.0
var _prep_from: Array[Vector2] = []
var _path_i := 1


func _init(mission: Mission, p_mode: Mode, p_loot: Loot, p_members: Array[Hamster]) -> void:
	id = _next_id
	_next_id += 1
	_mission = mission
	mode = p_mode
	loot = p_loot
	members = p_members
	loot.status = Loot.Status.CARRIED
	loot.team = self
	loot.highlighted = false
	loot.take_down()   # 가구 위에 있던 물건이면 바닥으로 끌어내린다
	_offsets = CarrySlots.offsets(members.size(), loot.radius)
	var st := Hamster.State.DIRECT_PREP if mode == Mode.DIRECT else Hamster.State.AUTO_PREP
	for h in members:
		_mission.squad.set_state(h, st)
		_prep_from.append(h.global_position)


func is_direct() -> bool:
	return mode == Mode.DIRECT


## 드는 힘: 햄스터 수 (+ 직접 운반이면 미니 수레 한 마리 몫)
func carrier_count() -> int:
	return members.size() + (1 if mode == Mode.DIRECT and _mission.has_cart else 0)


func speed() -> float:
	return loot.item.speed_for(carrier_count()) * _mission.carry_mult * _mission.energy_mult()


## 남은 경로 길이 / 속도 (자동 운반만)
func eta() -> float:
	var sp := speed()
	return (path_total - path_done) / sp if sp > 0.0 else INF


func progress() -> float:
	return clampf(path_done / path_total, 0.0, 1.0) if path_total > 0.0 else 0.0


func status_text() -> String:
	match phase:
		Phase.PREP:
			return I18n.t("hud.gathering")
		Phase.CARRY:
			return I18n.t("hud.carrying_pct", [int(progress() * 100.0)]) if mode == Mode.AUTO else I18n.t("hud.direct_carrying")
		Phase.ARRIVED:
			return I18n.t("hud.arrived")
	return I18n.t("hud.dropped")


func update(delta: float, input_vec: Vector2) -> void:
	match phase:
		Phase.PREP:
			_update_prep(delta)
		Phase.CARRY:
			_update_carry(delta, input_vec)


func _slot(i: int) -> Vector2:
	return loot.global_position + _offsets[i]


func _update_prep(delta: float) -> void:
	_prep_t += delta
	if mode == Mode.DIRECT:
		var k := minf(1.0, _prep_t / PREP_DIRECT_TIME)
		for i in members.size():
			members[i].global_position = _prep_from[i].lerp(_slot(i), k)
		if k >= 1.0:
			_begin_carry()
		return
	var all_there := true
	for i in members.size():
		var h := members[i]
		var target := _slot(i)
		if h.global_position.distance_to(target) > 3.0:
			all_there = false
			_mission.squad.walk_toward(h, target, delta, WALK_SPEED)
		else:
			h.velocity = Vector2.ZERO
	if all_there or _prep_t > PREP_TIMEOUT:
		_begin_carry()


func _begin_carry() -> void:
	phase = Phase.CARRY
	var st := Hamster.State.DIRECT_CARRY if mode == Mode.DIRECT else Hamster.State.AUTO_CARRY
	for h in members:
		_mission.squad.set_state(h, st)
	if mode == Mode.AUTO:
		path = _mission.map.nav.find_path(loot.item.size_key(), loot.global_position, _mission.exit_target())
		if path.is_empty():
			_mission.toast(I18n.t("mission.path_blocked_fmt", [loot.item.localized_name()]))
			cancel()
			return
		path_total = NavGrid.path_length(path)
		path_done = 0.0
		_path_i = 1
	_place_members()


func _update_carry(delta: float, input_vec: Vector2) -> void:
	var sp := speed()
	if mode == Mode.DIRECT:
		loot.velocity = input_vec.limit_length(1.0) * sp
		loot.move_and_slide()
		_place_members()
		if _mission.map.exit_rect.has_point(loot.global_position):
			_arrive()
		return
	var step := sp * delta
	while step > 0.0 and _path_i < path.size():
		var to := path[_path_i] - loot.global_position
		var d := to.length()
		if d <= step:
			loot.global_position = path[_path_i]
			_path_i += 1
			step -= d
			path_done += d
		else:
			loot.global_position += to / d * step
			path_done += step
			step = 0.0
	_place_members()
	if _path_i >= path.size():
		_arrive()


func _place_members() -> void:
	for i in members.size():
		members[i].global_position = _slot(i)
		members[i].velocity = Vector2.ZERO


func _arrive() -> void:
	phase = Phase.ARRIVED
	var item := loot.item
	loot.claim()
	if mode == Mode.DIRECT:
		for h in members:
			_mission.squad.set_state(h, Hamster.State.FREE)
		_mission.squad.seed_trail(Vector2.UP, 40.0)
	else:
		var r := _mission.map.exit_rect.grow(-8.0)
		for i in members.size():
			var h := members[i]
			_mission.squad.set_state(h, Hamster.State.WAITING_EXIT)
			if not r.has_point(h.global_position):
				h.global_position = Vector2(clampf(h.global_position.x, r.position.x, r.end.x), clampf(h.global_position.y, r.position.y, r.end.y))
	_mission.on_team_finished(self, item, true)


## 자동 운반: 작업 취소 / 직접 운반: 내려놓기 (D34). 물건은 그 자리에 남는다.
func cancel(danger := false) -> void:
	if phase == Phase.ARRIVED or phase == Phase.DROPPED:
		return
	phase = Phase.DROPPED
	loot.status = Loot.Status.IDLE
	loot.team = null
	loot.velocity = Vector2.ZERO
	for h in members:
		if not h.is_active():
			continue
		if danger and not h.is_leader():
			_mission.squad.set_state(h, Hamster.State.FLEEING)
			h.set_meta("hide_at", _mission.nearest_hide(h.global_position))
		elif mode == Mode.DIRECT or h.is_leader():
			_mission.squad.set_state(h, Hamster.State.FREE)
		else:
			_mission.squad.set_state(h, Hamster.State.RETURNING)
	if mode == Mode.DIRECT and _mission.squad.leader:
		_mission.squad.seed_trail(Vector2.UP, 40.0)
	_mission.on_team_finished(self, loot.item, false)
