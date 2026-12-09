# -*- coding: utf-8 -*-
"""Add missing locale keys and patch remaining hardcoded UI strings."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load_json(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def save_json(p: Path, data: dict) -> None:
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


NEW_KEYS = {
    "en": {
        "mission.searching_team": "{0} hamsters team up to open {1}…",
        "mission.energy_gone": "Energy bar wore off",
        "mission.no_energy": "No Seed Energy Bars (buy some at HQ)",
        "mission.energy_used": "Seed Energy Bar! Carry speed +{1}% for {0}s ({2} left)",
        "mission.inside": "inside {0}",
        "mission.on_furniture": "on furniture",
        "mission.found_in": "Found {0} inside {1}!",
        "mission.note_body": "Oh right — the {0} is {1}",
        "hud.btn.energy": "Energy G ({0})",
        "hud.btn.energy0": "Energy G",
        "hud.btn.energy_cd": "Energy {0}s",
        "hud.btn.cancel": "Cancel",
        "hud.carriers_n": "{0} hamsters",
        "hud.bundle_plus": " + satchel {0}",
        "hud.stash_named": "E stash {0}",
        "hud.drop_e": "E drop",
        "hud.team_row": "{0} {1} | {2}\n{3}",
        "hud.where_fmt": "{0} ({1})",
        "hud.no_path_eta": "No path to the exit",
        "result.need_crew": "Need recruits ({0})",
        "result.extra_line": "{0} +{1}",
        "lobby.empty": "Empty",
        "lobby.wait_friend_enter": "Wait for your friend to join and ready up",
        "spot.k_shoecab.hint": "Wedged between those stinky shoes, maybe…",
        "spot.r_tv.hint": "Stashed in the cabinet under the TV.",
        "spot.r_sofa.hint": "Under the sofa cushion — nobody will look.",
        "spot.r_dresser.hint": "Top drawer of the pink dresser.",
        "spot.r_bedns.hint": "Bedside stand drawer, next to the lamp.",
        "spot.r_ns.hint": "Nightstand drawer with the alarm clock.",
        "spot.r_wardrobe.hint": "Hidden between clothes in the big wardrobe.",
        "spot.r_laundry.hint": "Mixed into the laundry basket…",
        "spot.b_vanity.hint": "Under the sink cabinet?",
        "spot.r_desk.hint": "Deep in the study desk drawer.",
        "spot.r_boxes.hint": "Moving boxes — haven't even opened them…",
        "spot.k_counter.hint": "Lower kitchen drawer.",
        "spot.r_tv.name": "TV Stand",
        "spot.r_sofa.name": "Sofa Cushion",
        "spot.r_bedns.name": "Bedside Stand",
        "spot.r_sofa_cush.name": "Sofa Cushion",
        "spot.living_tv.name": "TV Stand",
        "spot.living_sofa.name": "Sofa",
    },
    "ko": {
        "mission.searching_team": "{0}마리가 힘을 합쳐 {1} 여는 중…",
        "mission.energy_gone": "에너지바 효과가 끝났어요",
        "mission.no_energy": "해씨 에너지바가 없어요 (본부 상점에서 살 수 있어요)",
        "mission.energy_used": "해씨 에너지바! {0}초 동안 운반 속도 +{1}% (남은 에너지바 {2})",
        "mission.inside": "{0} 안",
        "mission.on_furniture": "가구 위",
        "mission.found_in": "{1} 안에서 {0}을(를) 찾았어요!",
        "mission.note_body": "아 맞다, {0}은(는) {1}",
        "hud.btn.energy": "에너지 G ({0})",
        "hud.btn.energy0": "에너지 G",
        "hud.btn.energy_cd": "에너지 {0}초",
        "hud.btn.cancel": "취소",
        "hud.carriers_n": "{0}마리",
        "hud.bundle_plus": " + 보따리 {0}",
        "hud.stash_named": "E {0} 보따리에 담기",
        "hud.drop_e": "E 내려놓기",
        "hud.team_row": "{0} {1} | {2}\n{3}",
        "hud.where_fmt": "{0} ({1})",
        "hud.no_path_eta": "출입구까지 길이 없어요",
        "result.need_crew": "영입 필요 ({0}마리)",
        "result.extra_line": "{0} +{1}",
        "lobby.empty": "비어 있음",
        "lobby.wait_friend_enter": "친구 입장과 준비를 기다려 주세요",
        "spot.k_shoecab.hint": "냄새나는 신발들 틈에 끼워 뒀지 아마…",
        "spot.r_tv.hint": "TV 밑 문 달린 칸에 넣어 놨어.",
        "spot.r_sofa.hint": "소파 방석 밑이면 아무도 모를 거야.",
        "spot.r_dresser.hint": "분홍 서랍장 맨 윗칸에 있어.",
        "spot.r_bedns.hint": "침대 옆, 스탠드 놓인 협탁 서랍에.",
        "spot.r_ns.hint": "알람시계 있는 협탁 서랍에.",
        "spot.r_wardrobe.hint": "큰 옷장 안, 옷 사이에 숨겨 뒀어.",
        "spot.r_laundry.hint": "빨래 바구니에 섞여 들어간 것 같아…",
        "spot.b_vanity.hint": "세면대 밑 수납장에 뒀던가?",
        "spot.r_desk.hint": "서재 책상 서랍 깊숙이.",
        "spot.r_boxes.hint": "이사 상자, 아직 열지도 않았는데…",
        "spot.k_counter.hint": "주방 서랍장 아래 칸에.",
        "spot.r_tv.name": "TV장",
        "spot.r_sofa.name": "소파 방석",
        "spot.r_bedns.name": "침대 협탁",
        "spot.r_sofa_cush.name": "소파 방석",
        "spot.living_tv.name": "TV장",
        "spot.living_sofa.name": "소파",
    },
}


def merge_locales() -> None:
    for code in ("en", "ko"):
        path = ROOT / "locales" / f"{code}.json"
        data = load_json(path)
        # fix wrong note.inside_furniture meaning if needed
        if code == "ko":
            data["note.inside_furniture"] = "가구 안"
            data["note.on_furniture"] = "가구 위"
        else:
            data["note.inside_furniture"] = "inside the furniture"
            data["note.on_furniture"] = "on the furniture"
        for k, v in NEW_KEYS[code].items():
            data[k] = v
        save_json(path, data)
        print(f"locale {code}: {len(data)} keys")


def patch_mission() -> None:
    p = ROOT / "scenes/mission/mission.gd"
    t = p.read_text(encoding="utf-8")
    reps = [
        (
            'n.text = "아 맞다, %s %s" % [it.display_name + _topic(it.display_name), sp.hint if sp else "어디 뒀더라…"]',
            'n.text = I18n.t("mission.note_body", [it.localized_name(), sp.localized_hint() if sp else I18n.t("note.somewhere")])',
        ),
        (
            'toast("에너지바 효과가 끝났어요")',
            'toast(I18n.t("mission.energy_gone"))',
        ),
        (
            'toast("힘이 부족해요! %s%s 열려면 %d마리가 필요해요 (지금 %d마리)" % [sp.display_name, _object(sp.display_name), sp.crew, crew.size()])',
            'toast(I18n.t("mission.search_need", [sp.crew, sp.localized_name(), crew.size()]))',
        ),
        (
            'toast("%s%s 여는 중…" % [sp.display_name, _object(sp.display_name)] if sp.crew == 1 else "%d마리가 힘을 합쳐 %s%s 여는 중…" % [sp.crew, sp.display_name, _object(sp.display_name)])',
            'toast(I18n.t("mission.searching", [sp.localized_name()]) if sp.crew == 1 else I18n.t("mission.searching_team", [sp.crew, sp.localized_name()]))',
        ),
        (
            'toast("%s%s 텅 비어 있어요…" % [sp.display_name, _topic(sp.display_name)])',
            'toast(I18n.t("mission.empty", [sp.localized_name()]))',
        ),
        (
            'var l := _add_loot(it, drop, drop, sp.display_name + " 안")',
            'var l := _add_loot(it, drop, drop, I18n.t("mission.inside", [sp.localized_name()]))',
        ),
        (
            'toast("%s 안에서 %s%s 찾았어요!" % [sp.display_name, it.display_name, _object(it.display_name)])',
            'toast(I18n.t("mission.found_in", [it.localized_name(), sp.localized_name()]))',
        ),
        (
            'toast("인원이 부족해요 (현재 %d / 필요 %d마리)%s" % [direct_power(), l.item.min_carriers, "" if has_cart else " | 미니 수레가 있으면 한 마리 몫을 해요"])',
            'toast(I18n.t("mission.crew_short", [direct_power(), l.item.min_carriers, "" if has_cart else I18n.t("mission.cart_help")]))',
        ),
        (
            'return "옮길 물건이 없어요"',
            'return I18n.t("mission.no_loot")',
        ),
        (
            'return "직접 운반 중엔 배정할 수 없어요"',
            'return I18n.t("mission.no_assign_direct")',
        ),
        (
            'return "자동 운반팀은 동시에 %d팀까지예요" % stage.max_concurrent_teams',
            'return I18n.t("mission.team_cap", [stage.max_concurrent_teams])',
        ),
        (
            'return "따라오는 동료가 부족해요 (현재 %d / 필요 %d마리, 대장 제외)" % [avail, l.item.min_carriers]',
            'return I18n.t("mission.followers_short", [avail, l.item.min_carriers])',
        ),
        (
            'return "배정 인원은 %d~%d마리예요" % [l.item.min_carriers, mini(l.item.max_carriers, avail)]',
            'return I18n.t("mission.assign_range", [l.item.min_carriers, mini(l.item.max_carriers, avail)])',
        ),
        (
            'return "출입구까지 지나갈 길이 없어요"',
            'return I18n.t("mission.no_path")',
        ),
        (
            'toast("보따리에 %s%s 담았어요! 반출하면 함께 나가요" % [l.item.display_name, _object(l.item.display_name)])',
            'toast(I18n.t("mission.bundle_pack", [l.item.localized_name()]))',
        ),
        (
            'toast("보따리에서 %s%s 떨어졌어요" % [l.item.display_name, _topic(l.item.display_name).replace("은", "이").replace("는", "가")])',
            'toast(I18n.t("mission.bundle_drop", [l.item.localized_name()]))',
        ),
        (
            'toast("해씨 에너지바가 없어요 (본부 상점에서 살 수 있어요)")',
            'toast(I18n.t("mission.no_energy"))',
        ),
        (
            'toast("해씨 에너지바! %d초 동안 운반 속도 +%d%% (남은 에너지바 %d)" % [int(ENERGY_TIME), int(round((ENERGY_MULT - 1.0) * 100.0)), energy_bars])',
            'toast(I18n.t("mission.energy_used", [int(ENERGY_TIME), int(round((ENERGY_MULT - 1.0) * 100.0)), energy_bars]))',
        ),
        (
            '_add_loot(item(d["item"]), d["pos"], show_pos, "가구 위" if show_pos.distance_to(d["pos"]) > 1.0 else "")',
            '_add_loot(item(d["item"]), d["pos"], show_pos, I18n.t("mission.on_furniture") if show_pos.distance_to(d["pos"]) > 1.0 else "")',
        ),
    ]
    n = 0
    for a, b in reps:
        if a in t:
            t = t.replace(a, b)
            n += 1
        else:
            print("MISSION MISS:", a[:90].replace("\n", " "))
    p.write_text(t, encoding="utf-8")
    print("mission replaced", n)


def main() -> None:
    merge_locales()
    patch_mission()


if __name__ == "__main__":
    main()
