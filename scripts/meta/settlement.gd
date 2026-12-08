class_name Settlement
extends RefCounted
## 작전 정산 (계획서 §3.4). 화면 없는 순수 계산: MissionResult + 지금 기록 → 보고서.
## - 반출한 일반 물건 가치: 성공·실패 상관없이 매번 지급
## - 최초 클리어 보상: 그 스테이지를 처음 성공했을 때 한 번만
## 반영은 Profile.apply(report) 가 하고, 같은 result_id 는 두 번 반영하지 않는다.


static func compute(r: MissionResult, stage: StageData, record: Dictionary) -> Dictionary:
	var lines: Array = []
	var total := 0
	if r.total_value > 0:
		lines.append(["판매 수익", r.total_value])
		total += r.total_value
	var first := r.success and not bool(record.get("first_cleared", false))
	if first and stage.first_clear_reward > 0:
		lines.append(["최초 클리어 보상", stage.first_clear_reward])
		total += stage.first_clear_reward
	return {
		"result_id": r.result_id,
		"stage_id": stage.id,
		"success": r.success,
		"stars": r.stars,
		"first_clear": first,
		"lines": lines,
		"total": total,
	}
