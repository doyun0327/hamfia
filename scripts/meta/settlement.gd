class_name Settlement
extends RefCounted
## 작전 정산 (계획서 §3.4). 화면 없는 순수 계산: MissionResult + 지금 기록 → 보고서.
## - 반출한 일반 물건 가치: 첫 성공 판만 전액. 이미 성공한 판의 재도전과 실패한 판은 40% (D54·D55)
##   (첫 성공 전에 일부러 실패하며 비싼 물건만 전액으로 빼 가는 반복을 막는다)
## - 최초 클리어 보상: 그 스테이지를 처음 성공했을 때 한 번만 (별 1)
## - 별 2·별 3 보상: 그 별에 처음 닿은 성공 한 번만 (D54). 같은 별을 다시 따면 별 보상은 없다
## - 전설 보물 (D29): 처음 반출하면 최초 획득 보상만, 이미 금고에 있으면 반복 획득 보상. 재도전의 반복 보상도 40%
## - 도감 (§30): 처음 반출한 일반 물건은 codex_new 로 알려 준다
## - 등급 (§29): 챕터의 전설 보물을 처음 얻을 때마다 한 등급 오른다 (F → E → … → S)
## 반영은 Profile.apply(report) 가 하고, 같은 result_id 는 두 번 반영하지 않는다.

## 도적단 등급 (D31): [등급 코드]. 이름·본부 모습은 I18n rank.{code}.name / .hq
const RANKS := [
	["F"], ["E"], ["D"], ["C"], ["B"], ["A"], ["S"],
]


static func rank_entry(i: int) -> Array:
	var code: String = RANKS[clampi(i, 0, RANKS.size() - 1)][0]
	return [code, I18n.t("rank.%s.name" % code), I18n.t("rank.%s.hq" % code)]


## 별 2·별 3에 처음 닿았을 때의 보상 (해씨, 한 번)
const STAR2_REWARD := 80
const STAR3_REWARD := 40
## 이미 성공한 스테이지를 다시 돌 때 판매 수익·전설 반복 보상에 곱하는 비율
const REPLAY_PERCENT := 40


## 얻은 전설 보물 수 → 등급 번호 (0 = F)
static func rank_index(legendary_count: int) -> int:
	return clampi(legendary_count, 0, RANKS.size() - 1)


## 깎인 판이면 40% (내림)
static func replay_pay(amount: int, replay: bool) -> int:
	if amount <= 0 or not replay:
		return amount
	return int(amount * REPLAY_PERCENT / 100)


static func compute(r: MissionResult, stage: StageData, record: Dictionary, owned_legendary: Array = [], seen_codex: Array = []) -> Dictionary:
	var lines: Array = []
	var total := 0
	var replay := bool(record.get("first_cleared", false))
	# 깎인 값으로 줄 판: 재도전이거나 실패한 판 (D55)
	var reduced := replay or not r.success
	var sale := replay_pay(r.total_value, reduced)
	if sale > 0:
		lines.append([I18n.t("settle.sale"), sale])
		total += sale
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
			var repeat_pay := replay_pay(it.repeat_reward, reduced)
			if repeat_pay > 0:
				lines.append([I18n.t("settle.legendary_repeat", [it.localized_name()]), repeat_pay])
				total += repeat_pay
		else:
			legendary_new.append(it.id)
			lines.append([I18n.t("settle.legendary_first", [it.localized_name()]), it.first_acquire_reward])
			total += it.first_acquire_reward
	var first := r.success and not replay
	if first and stage.first_clear_reward > 0:
		lines.append([I18n.t("settle.first_clear"), stage.first_clear_reward])
		total += stage.first_clear_reward
	var claim_bonus := r.success and r.stars >= 2 and not bool(record.get("bonus_claimed", false))
	if claim_bonus:
		lines.append([I18n.t("settle.bonus"), STAR2_REWARD])
		total += STAR2_REWARD
	var claim_perfect := r.success and r.stars >= 3 and not bool(record.get("perfect_claimed", false))
	if claim_perfect:
		lines.append([I18n.t("settle.perfect"), STAR3_REWARD])
		total += STAR3_REWARD
	return {
		"result_id": r.result_id,
		"stage_id": stage.id,
		"success": r.success,
		"stars": r.stars,
		"first_clear": first,
		"claim_bonus": claim_bonus,
		"claim_perfect": claim_perfect,
		"legendary_new": legendary_new,
		"codex_new": codex_new,
		"claimed_normal": claimed_normal,
		# 등급이 오르면 새 등급 번호, 아니면 -1
		"rank_up": rank_index(owned_legendary.size() + legendary_new.size()) if not legendary_new.is_empty() and rank_index(owned_legendary.size() + legendary_new.size()) > rank_index(owned_legendary.size()) else -1,
		"lines": lines,
		"total": total,
	}
