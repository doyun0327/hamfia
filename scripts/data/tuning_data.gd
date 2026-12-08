class_name TuningData
extends Resource
## 이동·대형 관련 공통 수치. 값은 data/tuning.tres 에서 수정한다.
## 거리 값은 캐릭터 높이 reference_size(24px) 기준이며 실제 캐릭터 크기에 비례해 늘어난다.

@export var reference_size: float = 24.0

@export_group("Movement")
## 대장 이동 속도 (px/s)
@export var leader_speed: float = 88.0
## 동료 최대 속도 (대장보다 빨라야 따라잡는다)
@export var follower_max_speed: float = 120.0
## 목표까지 거리에 곱하는 가속 계수
@export var follower_gain: float = 5.0
## 이 거리 안이면 멈춘다
@export var arrive_radius: float = 2.5

@export_group("Formation")
## 대장 자취를 기록하는 간격
@export var trail_point_spacing: float = 4.0
## 자취를 보관하는 최대 길이
@export var trail_max_length: float = 1200.0
## 대장과 첫 줄 사이 거리
@export var first_gap: float = 15.0
## 줄 사이 거리
@export var row_gap: float = 11.0
## 한 줄에 서는 수
@export var columns: int = 3
## 같은 줄 안 좌우 간격
@export var column_spacing: float = 11.0

@export_group("Separation")
@export var separation_radius: float = 10.0
@export var separation_strength: float = 70.0

@export_group("Body")
## 충돌 반지름 = 캐릭터 높이 × 이 비율
@export var body_radius_ratio: float = 0.2


func scale_for(sprite_size: int) -> float:
	return float(sprite_size) / reference_size
