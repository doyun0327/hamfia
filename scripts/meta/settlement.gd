class_name Settlement
extends RefCounted
## 작전 정산 (계획서 §3.4). 화면 없는 순수 계산: MissionResult + 지금 기록 → 보고서.
## - 반출한 일반 물건 가치: 성공·실패 상관없이 매번 지급
## - 최초 클리어 보상: 그 스테이지를 처음 성공했을 때 한 번만
## - 전설 보물 (D29): 처음 반출하면 최초 획득 보상만, 이미 금고에 있으면 반복 획득 보상. 실패해도 반출했으면 받는다
## - 도감 (§30): 처음 반출한 일반 물건은 codex_new 로 알려 준다
## - 등급 (§29): 챕터의 전설 보물을 처음 얻을 때마다 한 등급 오른다 (F → E → … → S)
## 반영은 Profile.apply(report) 가 하고, 같은 result_id 는 두 번 반영하지 않는다.

## 도적단 등급 (D31): [등급, 명칭, 본부 모습]
const RANKS := [
	["F", "동네 꼬마 도둑", "종이상자"],
	["E", "신생 도적단", "작은 비밀 아지트"],
	["D", "골목의 무법자", "확장된 아지트"],
	["C", "전문 도적단", "전문 도적단 본부"],
	["B", "악명 높은 도적단", "대규모 지하 본부"],
	["A", "최고의 괴도단", "최고급 비밀 본부"],
	["S", "전설의 HAMFIA", "전설의 HAMFIA 본부"],
]


## 얻은 전설 보물 수 → 등급 번호 (0 = F)
static func rank_index(legendary_count: int) -> int:
	return clampi(legendary_count, 0, RANKS.size() - 1)


static func compute(r: MissionResult, stage: StageData, record: Dictionary, owned_legendary: Array = [], seen_codex: Array = []) -> Dictionary:
	var lines: Array = []
	var total := 0
	if r.total_value > 0:
		lines.append(["판매 수익", r.total_value])
		total += r.total_value
	var legendary_new: Array[String] = []
	var codex_new: Array[String] = []
	var claimed_normal: Array[String] = []
	for it in r.claimed:
		if not it.is_legendary():
			claimed_normal.append(it.id)
			if not seen_codex.has(it.id) and not codex_new.has(it.id):
				codex_new.append(it.id)
			continue
		if owned_legendary.has(it.id) or legendary_new.has(it.id):
			if it.repeat_reward > 0:
				lines.append(["%s 반복 획득" % it.display_name, it.repeat_reward])
				total += it.repeat_reward
		else:
			legendary_new.append(it.id)
			lines.append(["전설 보물 최초 획득: %s" % it.display_name, it.first_acquire_reward])
			total += it.first_acquire_reward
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
		"legendary_new": legendary_new,
		"codex_new": codex_new,
		"claimed_normal": claimed_normal,
		# 등급이 오르면 새 등급 번호, 아니면 -1
		"rank_up": rank_index(owned_legendary.size() + legendary_new.size()) if not legendary_new.is_empty() and rank_index(owned_legendary.size() + legendary_new.size()) > rank_index(owned_legendary.size()) else -1,
		"lines": lines,
		"total": total,
	}
