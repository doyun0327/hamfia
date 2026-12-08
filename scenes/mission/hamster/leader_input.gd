class_name LeaderInput
extends Node
## 대장 이동 입력을 하나로 모은다: 키보드(WASD/방향키) + 가상 조이스틱 + 자동 조종(테스트용).

var joystick: TouchStick
## 자동 조종(테스트·캡처)이 켜져 있으면 사람 입력 대신 이 값을 쓴다
var override_active := false
var override_vector := Vector2.ZERO


func get_vector() -> Vector2:
	if override_active:
		return override_vector.limit_length(1.0)
	var v := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	if joystick and joystick.output.length() > v.length():
		v = joystick.output
	return v.limit_length(1.0)
