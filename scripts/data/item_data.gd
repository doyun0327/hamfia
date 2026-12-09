class_name ItemData
extends Resource
## 훔칠 수 있는 물건 하나 (일반 물건과 전설 보물이 같은 타입을 쓴다, 계획서 §3.1).

enum Category { NORMAL, LEGENDARY }
enum SizeClass { S, M, L }

@export var id := ""
@export var display_name := ""
@export var icon: Texture2D
@export var category: Category = Category.NORMAL
## 판매 가치 (해씨). 전설 보물은 환산하지 않으므로 0
@export var value := 0
@export var min_carriers := 1
## 자동 운반 최대 배정 인원이자 속도 증가가 멈추는 인원 (D26)
@export var max_carriers := 1
@export var base_speed := 40.0
@export var max_speed := 60.0
## 통로 크기 등급: S 좁은 곳, M 보통, L 넓은 통로만
@export var size_class: SizeClass = SizeClass.S
## 전설 보물: 처음 반출하면 한 번 받는 보상 (D29). 이미 얻은 보물을 다시 반출하면 repeat_reward
@export var first_acquire_reward := 0
@export var repeat_reward := 0


func is_legendary() -> bool:
	return category == Category.LEGENDARY


## 운반 속도 (자동·직접 공용). 최대 인원보다 많이 들어도 max_speed 를 넘지 않는다.
func speed_for(n: int) -> float:
	if n < min_carriers:
		return 0.0
	if max_carriers <= min_carriers:
		return max_speed
	var n_eff := mini(n, max_carriers)
	return base_speed + (max_speed - base_speed) * float(n_eff - min_carriers) / float(max_carriers - min_carriers)


func size_key() -> String:
	return SizeClass.keys()[size_class]


func localized_name() -> String:
	return I18n.t("item.%s.name" % id, null, display_name)


func carriers_text() -> String:
	if min_carriers == max_carriers:
		return I18n.t("hud.carriers_one", [min_carriers])
	return I18n.t("hud.carriers_range", [min_carriers, max_carriers])
