# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(__file__).resolve().parents[2] / "scenes/mission/mission.gd"
t = p.read_text(encoding="utf-8")
reps = [
    ('toast("작전 시작! 필수 목표: %s" % required_text())', 'toast(I18n.t("mission.start", [required_text()]))'),
    ("toast(stage.time_events[sec])", "toast(stage.localized_event(str(stage.time_events[sec])))"),
    (
        'parts.append("%s %d개" % [item(id).display_name, int(stage.required[id])])',
        'parts.append(I18n.t("mission.required_count", [item(id).localized_name(), int(stage.required[id])]))',
    ),
    (
        'toast("%s을(를) 내려놓았어요" % d.loot.item.display_name)',
        'toast(I18n.t("mission.drop", [d.loot.item.localized_name()]))',
    ),
    ('toast("탈출하려면 F 또는 [탈출]")', 'toast(I18n.t("hud.escape_prompt"))'),
    (
        'toast("%s 직접 운반! 방향키로 출입구까지 (E 내려놓기)" % l.item.display_name)',
        'toast(I18n.t("mission.direct_carry", [l.item.localized_name()]))',
    ),
    (
        'toast("%s 운반팀 %d마리 출발!" % [l.item.display_name, n])',
        'toast(I18n.t("mission.assign_start", [l.item.localized_name(), n]))',
    ),
    (
        'toast("동료 %d마리를 불렀어요" % n if n > 0 else "부를 동료가 없어요")',
        'toast(I18n.t("mission.called", [n]) if n > 0 else I18n.t("mission.nobody_to_call"))',
    ),
    ('toast("취소할 운반팀이 없어요")', 'toast(I18n.t("mission.no_cancel_team"))'),
    (
        'toast("물건을 출입구 안까지 옮기거나 내려놓고 탈출하세요")',
        'toast(I18n.t("mission.need_drop_to_escape"))',
    ),
    (
        'toast("출입구(현관 매트)에서만 탈출할 수 있어요")',
        'toast(I18n.t("mission.escape_zone_only"))',
    ),
    (
        'toast("%s 반출 성공! +%d해씨" % [it.display_name, it.value])',
        'toast(I18n.t("mission.loot_out", [it.localized_name(), it.value]))',
    ),
    (
        'toast("보따리 속 %s도 반출! +%d해씨" % [extra.item.display_name, extra.item.value])',
        'toast(I18n.t("mission.bundle_out", [extra.item.localized_name(), extra.item.value]))',
    ),
    (
        'toast("필수 목표 달성! 더 훔치거나 출입구에서 탈출하세요")',
        'toast(I18n.t("mission.required_met"))',
    ),
    (
        'toast("고양이 간식이 없어요 (본부 상점에서 살 수 있어요)")',
        'toast(I18n.t("mission.no_treat"))',
    ),
    ('toast("지금은 고양이가 없어요")', 'toast(I18n.t("mission.no_cat"))'),
    (
        'toast("고양이 간식! %d초 동안 먹느라 바빠요 (남은 간식 %d)" % [int(TREAT_TIME), treats])',
        'toast(I18n.t("mission.treat_used", [int(TREAT_TIME), treats]))',
    ),
    ('toast("고양이가 뭔가 눈치챘어요")', 'toast(I18n.t("mission.cat_suspect"))'),
    ('toast("고양이가 쫓아와요!")', 'toast(I18n.t("mission.cat_chase"))'),
    ('toast("대장이 붙잡혔어요")', 'toast(I18n.t("mission.leader_caught"))'),
    (
        'toast("대장이 붙잡혔어요. 동료가 이어 받아요")',
        'toast(I18n.t("mission.leader_passed"))',
    ),
    (
        'toast("고양이가 한 마리를 물고 가요! 지금 흩어져서 피해요")',
        'toast(I18n.t("mission.cat_caught_one"))',
    ),
    (
        'var name := t.loot.item.display_name',
        'var name := t.loot.item.localized_name()',
    ),
    (
        'toast("%s 운반을 취소했어요. 동료가 숨어요" % name)',
        'toast(I18n.t("mission.cancel_danger", [name]))',
    ),
    (
        'toast("%s을(를) 내려놓았어요. 동료가 숨어요" % name)',
        'toast(I18n.t("mission.drop_flee", [name]))',
    ),
    (
        'toast("%s 운반을 취소했어요. 동료가 돌아와요" % name if not t.is_direct() else "%s을(를) 내려놓았어요" % name)',
        'toast(I18n.t("mission.cancel_safe", [name]) if not t.is_direct() else I18n.t("mission.drop", [name]))',
    ),
    (
        'toast("%s을(를) 들 힘이 부족해 내려놓았어요" % t.loot.item.display_name)',
        'toast(I18n.t("mission.drop_short", [t.loot.item.localized_name()]))',
    ),
]
n = 0
for a, b in reps:
    if a in t:
        t = t.replace(a, b)
        n += 1
    else:
        print("MISS:", a[:80])
print("replaced", n)
p.write_text(t, encoding="utf-8")
