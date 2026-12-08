class_name CarrySlots
extends RefCounted
## 운반 슬롯 배치 (계획서 §3.3): 물건 둘레에 고르게, 인원이 많으면 바깥 줄을 더해 여러 줄로 (D26).
## 0번 슬롯은 물건 아래쪽(화면 앞) → 직접 운반 때 대장이 선다.

const GAP := 11.0          # 같은 줄 안 햄스터 사이 최소 간격
const ROW_STEP := 10.0     # 줄 사이 거리


static func offsets(n: int, radius: float) -> Array[Vector2]:
	var out: Array[Vector2] = []
	var r := radius + 7.0
	var left := n
	var row := 0
	while left > 0:
		var cap := maxi(3, int(TAU * r / GAP))
		var k := mini(cap, left)
		var start := PI / 2.0 + (0.0 if row % 2 == 0 else PI / k)  # 아래쪽부터
		for i in k:
			var a := start + TAU * i / k
			out.append(Vector2(cos(a) * r, sin(a) * r * 0.75))  # 3/4 시점이라 세로를 눌러 준다
		left -= k
		r += ROW_STEP
		row += 1
	return out
