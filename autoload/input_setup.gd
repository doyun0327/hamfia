extends Node
## 입력 액션을 코드로 등록한다. (project.godot에 직접 쓰는 것보다 읽고 고치기 쉽다)

const ACTIONS := {
	"move_left": [KEY_A, KEY_LEFT],
	"move_right": [KEY_D, KEY_RIGHT],
	"move_up": [KEY_W, KEY_UP],
	"move_down": [KEY_S, KEY_DOWN],
	"debug_toggle_size": [KEY_TAB],
	# 작전 행동 (PC 웹 기준, 화면 버튼과 같은 동작)
	"act": [KEY_E, KEY_SPACE],         # 직접 운반 / 내려놓기
	"assign": [KEY_Q],                 # 자동 운반팀 배정 창
	"call": [KEY_R],                   # 출입구 대기 동료 호출
	"cancel_team": [KEY_C],            # 마지막 자동 운반팀 취소
	"escape": [KEY_F],                 # 탈출 (출입구 안에서만)
	"treat": [KEY_T],                  # 고양이 간식 떨어뜨리기
	"energy": [KEY_G],                 # 해씨 에너지바 (운반 속도 잠깐 올리기)
	"rescue": [KEY_V],                 # 구출 밧줄 (고양이 바구니에 잡힌 동료 하나 데려오기)
	"confirm": [KEY_ENTER, KEY_KP_ENTER],
	"back": [KEY_ESCAPE],
	"fullscreen": [KEY_F11],
}


func _enter_tree() -> void:
	for action: String in ACTIONS:
		if not InputMap.has_action(action):
			InputMap.add_action(action, 0.2)
		for keycode: int in ACTIONS[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = keycode
			InputMap.action_add_event(action, ev)
