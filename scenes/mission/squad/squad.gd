class_name Squad
extends Node
## 작전 중 인원 장부 + 무리 이동.
## - 햄스터 상태는 반드시 set_state() 로만 바꾼다 (상태 중복 방지, 계획서 §3.3).
## - 대장은 입력으로 움직이고, FREE 동료는 대장 자취(trail)를 따라 무리를 이룬다.
## - 햄스터끼리는 물리 충돌 대신 분리 조향으로 겹치지 않게 한다.

signal leader_changed(leader: Hamster)

const LEADER_FORBIDDEN_STATES := [
	Hamster.State.AUTO_PREP, Hamster.State.AUTO_CARRY, Hamster.State.WAITING_EXIT,
	Hamster.State.RETURNING, Hamster.State.FLEEING, Hamster.State.HIDING,
]

const RETURN_JOIN_DIST := 22.0   # 복귀 중인 햄스터가 이 거리 안에 오면 무리에 합류

var tuning: TuningData
var input: LeaderInput
var nav: NavGrid
## 출입구 안전구역 (대장이 들어오면 대기 중인 동료가 합류)
var exit_rect := Rect2()
## 직접 운반 중엔 출입구 근접 자동 합류를 끈다 (D33)
var auto_join_enabled := true
var paused := false
var hamsters: Array[Hamster] = []
var leader: Hamster

var _trail := PackedVector2Array()  # 오래된 점 → 최근 점
var _facing := Vector2.UP
var _scale := 1.0
var _frame := 0


# --- 장부 -----------------------------------------------------------------

func add_hamster(h: Hamster, as_leader := false) -> void:
	h.tuning = tuning
	hamsters.append(h)
	if as_leader:
		_set_leader(h)


func set_state(h: Hamster, s: Hamster.State) -> void:
	if h.is_leader() and s in LEADER_FORBIDDEN_STATES:
		push_error("Squad: leader cannot enter state %s" % Hamster.State.keys()[s])
		return
	h.state = s


func count_by_state() -> Dictionary:
	var counts := {}
	for h in hamsters:
		var key: String = Hamster.State.keys()[h.state]
		counts[key] = counts.get(key, 0) + 1
	return counts


func free_followers() -> Array[Hamster]:
	return in_state(Hamster.State.FREE, false)


func in_state(s: Hamster.State, include_leader := true) -> Array[Hamster]:
	var out: Array[Hamster] = []
	for h in hamsters:
		if h.state == s and (include_leader or not h.is_leader()):
			out.append(h)
	return out


## 호출: 출입구 대기·은신 중인 동료를 대장에게 부른다
func recall() -> int:
	var n := 0
	for h in hamsters:
		if h.state == Hamster.State.WAITING_EXIT or h.state == Hamster.State.HIDING:
			set_state(h, Hamster.State.RETURNING)
			n += 1
	return n


## 디버그 검사: 문제가 있으면 메시지 목록을 돌려준다
func check_invariants() -> Array[String]:
	var errors: Array[String] = []
	var leaders := hamsters.filter(func(h: Hamster) -> bool: return h.is_leader())
	if leaders.size() != 1:
		errors.append("leader count is %d" % leaders.size())
	elif leaders[0] != leader:
		errors.append("leader reference mismatch")
	if leader and leader.state in LEADER_FORBIDDEN_STATES:
		errors.append("leader in forbidden state")
	var total := 0
	for n: int in count_by_state().values():
		total += n
	if total != hamsters.size():
		errors.append("state counts %d != squad size %d" % [total, hamsters.size()])
	return errors


func set_sprite_size(size: int) -> void:
	_scale = tuning.scale_for(size)
	for h in hamsters:
		h.set_sprite_size(size)


## 시작할 때 대장 뒤쪽으로 자취를 미리 깔아 동료들이 바로 줄을 선다
func seed_trail(facing: Vector2, length := 70.0) -> void:
	_facing = facing.normalized()
	_trail.clear()
	var p := leader.global_position
	var steps := int(length / tuning.trail_point_spacing)
	for i in range(steps, 0, -1):
		_trail.append(p - _facing * tuning.trail_point_spacing * i)
	_trail.append(p)


func promote(h: Hamster) -> void:
	_set_leader(h)


func _set_leader(h: Hamster) -> void:
	if leader:
		leader.role = Hamster.Role.MEMBER
		leader.refresh_marks()
	leader = h
	h.role = Hamster.Role.LEADER
	h.refresh_marks()
	_trail.clear()
	_trail.append(h.global_position)
	leader_changed.emit(h)


# --- 이동 -----------------------------------------------------------------

func _physics_process(delta: float) -> void:
	if leader == null or paused:
		return
	if leader.state == Hamster.State.FREE:
		_move_leader()
	_record_trail()
	_move_followers(delta)
	_move_returning(delta)
	_move_fleeing(delta)
	_auto_join_at_exit()
	_frame += 1
	if OS.is_debug_build() and _frame % 30 == 0:
		for e in check_invariants():
			push_error("Squad invariant: " + e)


func _move_leader() -> void:
	var v := input.get_vector() if input else Vector2.ZERO
	if v.length() > 0.05:
		_facing = v.normalized()
	leader.velocity = v * tuning.leader_speed
	leader.move_and_slide()


## 복귀 중인 햄스터: 대장에게 걸어가서 가까워지면 무리(FREE)에 합류
func _move_returning(delta: float) -> void:
	for h in in_state(Hamster.State.RETURNING, false):
		if h.global_position.distance_to(leader.global_position) < RETURN_JOIN_DIST * _scale:
			set_state(h, Hamster.State.FREE)
			h.remove_meta("path")
			continue
		walk_toward(h, leader.global_position, delta, tuning.follower_max_speed)
	for h in in_state(Hamster.State.WAITING_EXIT, false):
		h.velocity = Vector2.ZERO


func _move_fleeing(delta: float) -> void:
	for h in in_state(Hamster.State.FLEEING, false):
		var goal: Vector2 = h.get_meta("hide_at", exit_rect.get_center())
		if h.global_position.distance_to(goal) < 12.0:
			set_state(h, Hamster.State.HIDING)
			h.velocity = Vector2.ZERO
		else:
			walk_toward(h, goal, delta, tuning.follower_max_speed)
	for h in in_state(Hamster.State.HIDING, false):
		h.velocity = Vector2.ZERO


## 대장이 출입구 안전구역에 들어오면 대기 중인 동료가 합류 (§14). 직접 운반 중엔 끔 (D33)
func _auto_join_at_exit() -> void:
	if not auto_join_enabled or leader.state != Hamster.State.FREE:
		return
	if not exit_rect.has_point(leader.global_position):
		return
	for h in in_state(Hamster.State.WAITING_EXIT, false):
		set_state(h, Hamster.State.FREE)


## 한 마리를 목표로 걷게 한다. 벽에 가리면 경로 격자(S)로 돌아간다.
func walk_toward(h: Hamster, target: Vector2, delta: float, max_speed: float) -> void:
	var space := h.get_world_2d().direct_space_state
	var aim := target
	if _blocked(space, h.global_position, target) and nav:
		var path: PackedVector2Array = h.get_meta("path", PackedVector2Array())
		var goal: Vector2 = h.get_meta("path_goal", Vector2.INF)
		if path.is_empty() or goal.distance_to(target) > 24.0:
			path = nav.find_path("S", h.global_position, target)
			h.set_meta("path", path)
			h.set_meta("path_goal", target)
		while path.size() > 1 and h.global_position.distance_to(path[0]) < 6.0:
			path.remove_at(0)
			h.set_meta("path", path)
		if not path.is_empty():
			aim = path[0]
	var to := aim - h.global_position
	var dist := to.length()
	var desired := Vector2.ZERO
	if dist > 0.5:
		desired = to / dist * minf(max_speed, dist / maxf(delta, 0.001))
	desired += _separation(h) * 0.5
	h.velocity = desired.limit_length(max_speed)
	h.move_and_slide()


func _record_trail() -> void:
	var p := leader.global_position
	if not _trail.is_empty() and _trail[_trail.size() - 1].distance_to(p) < tuning.trail_point_spacing:
		return
	_trail.append(p)
	var total := 0.0
	var i := _trail.size() - 1
	while i > 0:
		total += _trail[i].distance_to(_trail[i - 1])
		if total > tuning.trail_max_length:
			_trail = _trail.slice(i)
			return
		i -= 1


func _move_followers(delta: float) -> void:
	var space := leader.get_world_2d().direct_space_state
	var k := 0
	for h in free_followers():
		_steer(h, _formation_target(k, space), delta, space)
		k += 1


## k번째 동료가 설 자리: 대장 자취를 따라 뒤로 (줄 × 칸) 배치
func _formation_target(k: int, space: PhysicsDirectSpaceState2D) -> Vector2:
	var row := k / tuning.columns
	var col := k % tuning.columns
	var d := (tuning.first_gap + row * tuning.row_gap) * _scale
	var at := _trail_point_at(d)
	var base: Vector2 = at[0]
	var dir: Vector2 = at[1]
	var lateral := (col - (tuning.columns - 1) / 2.0) * tuning.column_spacing * _scale
	if row % 2 == 1:
		lateral *= 0.6  # 줄마다 폭을 바꿔 덩어리처럼 보이게
	var target := base + Vector2(-dir.y, dir.x) * lateral
	if lateral != 0.0 and _blocked(space, base, target):
		target = base  # 좁은 곳에서는 옆으로 벌리지 않는다
	return target


## 대장 위치에서 자취를 따라 d만큼 뒤의 점과 그 지점의 진행 방향
func _trail_point_at(d: float) -> Array:
	var prev := leader.global_position
	var dir := _facing
	var remaining := d
	var i := _trail.size() - 1
	while i >= 0:
		var p := _trail[i]
		var seg := prev.distance_to(p)
		if seg > 0.001:
			dir = (prev - p) / seg
			if seg >= remaining:
				return [prev - dir * remaining, dir]
			remaining -= seg
		prev = p
		i -= 1
	return [prev - dir * remaining, dir]


func _steer(h: Hamster, target: Vector2, delta: float, space: PhysicsDirectSpaceState2D) -> void:
	var pos := h.global_position
	var aim := target
	if _blocked(space, pos, target):
		aim = _trail_fallback(pos)  # 벽에 가리면 자취를 따라 돌아간다
	var to := aim - pos
	var dist := to.length()
	var desired := Vector2.ZERO
	if dist > tuning.arrive_radius * _scale:
		desired = to / dist * minf(tuning.follower_max_speed, dist * tuning.follower_gain)
	desired += _separation(h)
	desired = desired.limit_length(tuning.follower_max_speed * 1.15)
	h.velocity = h.velocity.lerp(desired, clampf(delta * 12.0, 0.0, 1.0))
	h.move_and_slide()


## 자취 중 가장 가까운 점보다 조금 앞(대장 쪽) 점
func _trail_fallback(pos: Vector2) -> Vector2:
	if _trail.is_empty():
		return leader.global_position
	var best := 0
	var best_d := INF
	for i in _trail.size():
		var d := pos.distance_squared_to(_trail[i])
		if d < best_d:
			best_d = d
			best = i
	return _trail[mini(best + 3, _trail.size() - 1)]


func _separation(h: Hamster) -> Vector2:
	var r := tuning.separation_radius * _scale
	var push := Vector2.ZERO
	for o in hamsters:
		if o == h or o.state == Hamster.State.CAPTURED or (o.state != Hamster.State.FREE and o.state != Hamster.State.RETURNING):
			continue  # 운반 중·대기 중인 햄스터는 밀어내지 않는다
		var off := h.global_position - o.global_position
		var d := off.length()
		if d < 0.001:
			push += Vector2.RIGHT.rotated(float(hamsters.find(h)))  # 완전히 겹치면 정해진 방향으로
		elif d < r:
			push += off / d * (1.0 - d / r)
	return push * tuning.separation_strength


func _blocked(space: PhysicsDirectSpaceState2D, a: Vector2, b: Vector2) -> bool:
	var q := PhysicsRayQueryParameters2D.create(a, b, 1)
	return not space.intersect_ray(q).is_empty()
