# -*- coding: utf-8 -*-
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def patch(path: Path, reps: list[tuple[str, str]], label: str) -> None:
    t = path.read_text(encoding="utf-8")
    n = 0
    for a, b in reps:
        if a in t:
            t = t.replace(a, b)
            n += 1
        else:
            print(f"{label} MISS:", a[:100].replace("\n", " "))
    path.write_text(t, encoding="utf-8")
    print(f"{label} replaced", n)


HUD = [
    (
        '_stage.text = "%s | %s" % [m.stage.place_name, m.stage.display_name]',
        '_stage.text = "%s | %s" % [m.stage.localized_place(), m.stage.localized_name()]\n\tI18n.language_changed.connect(func(_l: String) -> void: _on_lang())',
    ),
    (
        'root.add_child(_label("필수", 10, GOLD))',
        '_must_label = _label(I18n.t("hud.must"), 10, GOLD)\n\troot.add_child(_must_label)',
    ),
    (
        'root.add_child(_label("추가", 10, DIM))',
        '_bonus_label = _label(I18n.t("hud.bonus"), 10, DIM)\n\troot.add_child(_bonus_label)',
    ),
    (
        '_buttons["act"] = _button("행동 E", func() -> void: _m.action(), 88, 36)\n\t_buttons["assign"] = _button("배정 Q", func() -> void: open_assign(_m.nearby_loot()), 88, 36)\n\t_buttons["call"] = _button("호출 R", func() -> void: _m.recall(), 88, 36)\n\t_buttons["escape"] = _button("탈출 F", func() -> void: _m.try_escape(), 88, 36)\n\t_buttons["treat"] = _button("간식 T", func() -> void: _m.use_treat(), 88, 36)\n\t_buttons["energy"] = _button("에너지 G", func() -> void: _m.use_energy_bar(), 88, 36)',
        '_buttons["act"] = _button(I18n.t("hud.btn.action"), func() -> void: _m.action(), 88, 36)\n\t_buttons["assign"] = _button(I18n.t("hud.btn.assign"), func() -> void: open_assign(_m.nearby_loot()), 88, 36)\n\t_buttons["call"] = _button(I18n.t("hud.btn.call"), func() -> void: _m.recall(), 88, 36)\n\t_buttons["escape"] = _button(I18n.t("hud.btn.escape"), func() -> void: _m.try_escape(), 88, 36)\n\t_buttons["treat"] = _button(I18n.t("hud.btn.treat0"), func() -> void: _m.use_treat(), 88, 36)\n\t_buttons["energy"] = _button(I18n.t("hud.btn.energy0"), func() -> void: _m.use_energy_bar(), 88, 36)',
    ),
    (
        '_assign_labels["ok"] = _button("배정 Enter", _assign_confirm, 110, 32)\n\tbtns.add_child(_assign_labels["ok"])\n\tbtns.add_child(_button("닫기 Esc", close_assign, 90, 32))',
        '_assign_labels["ok"] = _button(I18n.t("hud.btn.assign_enter"), _assign_confirm, 110, 32)\n\tbtns.add_child(_assign_labels["ok"])\n\tbtns.add_child(_button(I18n.t("ui.close"), close_assign, 90, 32))',
    ),
    (
        '\t\t_m.toast("물건 앞에서 배정할 수 있어요")\n\t\treturn\n\tif _m.direct_team():\n\t\t_m.toast("직접 운반 중엔 배정할 수 없어요")',
        '\t\t_m.toast(I18n.t("mission.near_item"))\n\t\treturn\n\tif _m.direct_team():\n\t\t_m.toast(I18n.t("mission.no_assign_direct"))',
    ),
    (
        '\t_assign_labels["title"].text = "%s 운반팀 배정" % it.display_name\n\t_assign_labels["info"].text = "%d해씨 | 필요 %s | 따라오는 동료 %d마리 (대장 제외)" % [it.value, it.carriers_text(), avail]\n\t_assign_labels["n"].text = "%d마리" % _assign_n\n\tvar err := _m.assign_error(_assign_loot, _assign_n)\n\tvar eta := _m.eta_for(_assign_loot, _assign_n)\n\t_assign_labels["eta"].text = "속도 %d | 예상 도착 약 %d초" % [int(it.speed_for(_assign_n) * _m.carry_mult), int(ceil(eta))] if eta < INF else "출입구까지 길이 없어요"',
        '\t_assign_labels["title"].text = I18n.t("mission.assign_title", [it.localized_name()])\n\t_assign_labels["info"].text = I18n.t("hud.assign_info", [it.value, it.carriers_text(), avail])\n\t_assign_labels["n"].text = I18n.t("hud.carriers_n", [_assign_n])\n\tvar err := _m.assign_error(_assign_loot, _assign_n)\n\tvar eta := _m.eta_for(_assign_loot, _assign_n)\n\t_assign_labels["eta"].text = I18n.t("hud.speed_eta", [int(it.speed_for(_assign_n) * _m.carry_mult), int(ceil(eta))]) if eta < INF else I18n.t("hud.no_path_eta")',
    ),
    (
        '\t_value.text = "획득 %s해씨 | 목표 %s" % [_comma(v), _comma(_m.stage.bonus_value)]',
        '\t_value.text = I18n.t("hud.value_goal", [_comma(v), _comma(_m.stage.bonus_value)])',
    ),
    (
        '\t_crew.text = "무리 %d | 운반 %d | 대기 %d" % [sq.in_state(Hamster.State.FREE).size(), carrying, sq.in_state(Hamster.State.WAITING_EXIT).size() + sq.in_state(Hamster.State.RETURNING).size()]',
        '\t_crew.text = I18n.t("hud.crew_line", [sq.in_state(Hamster.State.FREE).size(), carrying, sq.in_state(Hamster.State.WAITING_EXIT).size() + sq.in_state(Hamster.State.RETURNING).size()])',
    ),
    (
        '\t\tvar slot: Dictionary = _icon_wrap(_silhouette(it.icon) if it.icon else null, "%s  %d해씨" % [it.display_name, it.value])\n\t\t_req_box.add_child(slot["root"])\n\t\tvar name := _label(it.display_name, 11, TXT)',
        '\t\tvar slot: Dictionary = _icon_wrap(_silhouette(it.icon) if it.icon else null, I18n.t("hud.item_seed", [it.localized_name(), it.value]))\n\t\t_req_box.add_child(slot["root"])\n\t\tvar name := _label(it.localized_name(), 11, TXT)',
    ),
    (
        '\t\tvar slot: Dictionary = _icon_wrap(_silhouette(it.icon) if it.icon else null, "%s  %d해씨" % [it.display_name, it.value])\n\t\t_bonus_flow.add_child(slot["root"])',
        '\t\tvar slot: Dictionary = _icon_wrap(_silhouette(it.icon) if it.icon else null, I18n.t("hud.item_seed", [it.localized_name(), it.value]))\n\t\t_bonus_flow.add_child(slot["root"])',
    ),
    (
        '\t\ttext = "%s 여는 중… (%d마리)\\n[%s%s] %d%%" % [sp.display_name, sp.crew, "■".repeat(n), "□".repeat(12 - n), int(k * 100.0)]\n\telif d:\n\t\tvar extra := _m.bundle_candidate()\n\t\tvar bag := " + 보따리 %s" % _m.bundle.item.display_name if _m.bundle else ""\n\t\tvar e_text := "E %s 보따리에 담기" % extra.item.display_name if extra else "E 내려놓기"\n\t\ttext = "%s%s 직접 운반 중 | %d마리 | 속도 %d\\n방향키로 출입구(현관 매트)까지 | %s" % [d.loot.item.display_name, bag, d.carrier_count(), int(d.speed()), e_text]\n\telse:\n\t\tvar l := _m.nearby_loot()\n\t\tif l:\n\t\t\tvar it := l.item\n\t\t\tvar crew := _m.direct_power()\n\t\t\tvar line2 := "E 직접 운반 (%d마리)" % crew if crew >= it.min_carriers else "직접 운반 인원 부족 (%d/%d)" % [crew, it.min_carriers]\n\t\t\tvar label := it.display_name if l.where == "" else "%s (%s)" % [it.display_name, l.where]\n\t\t\ttext = "%s | %d해씨 | %s | 속도 %d~%d\\n%s | Q 운반팀 배정" % [label, it.value, it.carriers_text(), int(it.base_speed), int(it.max_speed), line2]\n\t\telif _m.nearby_spot():\n\t\t\tvar sp := _m.nearby_spot()\n\t\t\tvar have := _m.direct_crew().size()\n\t\t\ttext = "%s | E 열어 보기\\n%d마리 필요 | %.1f초 (지금 %d마리)" % [sp.display_name, sp.crew, _m.search_time(sp), have]\n\t\t\tif have < sp.crew:\n\t\t\t\ttext += " | 힘이 부족해요"\n\t\telif _m.nearby_note():\n\t\t\ttext = "%s | E 읽기" % _m.nearby_note().display_name\n\t\telif _m.leader_in_exit():\n\t\t\tvar waiting := _m.squad.in_state(Hamster.State.WAITING_EXIT).size()\n\t\t\ttext = "출입구 안전구역 | F 탈출" + ("" if _m.required_met() else "  (필수 목표 미달성: 탈출하면 실패)")\n\t\t\tif waiting > 0:\n\t\t\t\ttext += "\\n대기 중인 동료 %d마리" % waiting',
        '\t\ttext = I18n.t("hud.search_bar", [sp.localized_name(), sp.crew, "■".repeat(n), "□".repeat(12 - n), int(k * 100.0)])\n\telif d:\n\t\tvar extra := _m.bundle_candidate()\n\t\tvar bag := I18n.t("hud.bundle_plus", [_m.bundle.item.localized_name()]) if _m.bundle else ""\n\t\tvar e_text := I18n.t("hud.stash_named", [extra.item.localized_name()]) if extra else I18n.t("hud.drop_e")\n\t\ttext = I18n.t("hud.carry_status", [d.loot.item.localized_name() + bag, d.carrier_count(), int(d.speed()), e_text])\n\telse:\n\t\tvar l := _m.nearby_loot()\n\t\tif l:\n\t\t\tvar it := l.item\n\t\t\tvar crew := _m.direct_power()\n\t\t\tvar line2 := I18n.t("hud.direct_line", ["E", crew]) if crew >= it.min_carriers else I18n.t("hud.direct_short", [crew, it.min_carriers])\n\t\t\tvar label := it.localized_name() if l.where == "" else I18n.t("hud.where_fmt", [it.localized_name(), l.where])\n\t\t\ttext = I18n.t("hud.auto_line", [label, it.value, it.carriers_text(), int(it.base_speed), int(it.max_speed), line2])\n\t\telif _m.nearby_spot():\n\t\t\tvar sp := _m.nearby_spot()\n\t\t\tvar have := _m.direct_crew().size()\n\t\t\ttext = I18n.t("hud.open_spot", [sp.localized_name(), sp.crew, "%.1f" % _m.search_time(sp), have])\n\t\t\tif have < sp.crew:\n\t\t\t\ttext += I18n.t("mission.power_short")\n\t\telif _m.nearby_note():\n\t\t\ttext = I18n.t("hud.note_line", [_m.nearby_note().display_name])\n\t\telif _m.leader_in_exit():\n\t\t\tvar waiting := _m.squad.in_state(Hamster.State.WAITING_EXIT).size()\n\t\t\ttext = I18n.t("hud.exit_safe") + ("" if _m.required_met() else I18n.t("hud.exit_fail_hint"))\n\t\t\tif waiting > 0:\n\t\t\t\ttext += I18n.t("hud.waiting_followers", [waiting])',
    ),
    (
        '\t_buttons["act"].text = "내려놓기 E" if _m.direct_team() else "행동 E"\n\t_buttons["assign"].disabled = not running or not free or _m.nearby_loot() == null\n\t_buttons["call"].disabled = not running or (_m.squad.in_state(Hamster.State.WAITING_EXIT).is_empty() and _m.squad.in_state(Hamster.State.HIDING).is_empty())\n\t_buttons["escape"].disabled = not running or not _m.leader_in_exit() or _m.direct_team() != null\n\t_buttons["treat"].text = "간식 T (%d)" % _m.treats\n\t_buttons["treat"].disabled = not running or _m.treats <= 0 or _m.cat == null\n\t# 효과 중엔 남은 시간, 아니면 개수\n\t_buttons["energy"].text = ("에너지 %d초" % ceili(_m.energy_t)) if _m.energy_t > 0.0 else ("에너지 G (%d)" % _m.energy_bars)',
        '\t_buttons["act"].text = I18n.t("hud.btn.drop") if _m.direct_team() else I18n.t("hud.btn.action")\n\t_buttons["assign"].disabled = not running or not free or _m.nearby_loot() == null\n\t_buttons["call"].disabled = not running or (_m.squad.in_state(Hamster.State.WAITING_EXIT).is_empty() and _m.squad.in_state(Hamster.State.HIDING).is_empty())\n\t_buttons["escape"].disabled = not running or not _m.leader_in_exit() or _m.direct_team() != null\n\t_buttons["treat"].text = I18n.t("hud.btn.treat", [_m.treats])\n\t_buttons["treat"].disabled = not running or _m.treats <= 0 or _m.cat == null\n\t# 효과 중엔 남은 시간, 아니면 개수\n\t_buttons["energy"].text = I18n.t("hud.btn.energy_cd", [ceili(_m.energy_t)]) if _m.energy_t > 0.0 else I18n.t("hud.btn.energy", [_m.energy_bars])',
    ),
    (
        '\t\t\tvar b := _button("취소", func() -> void: _m.cancel_team(t), 44, 24)',
        '\t\t\tvar b := _button(I18n.t("hud.btn.cancel"), func() -> void: _m.cancel_team(t), 44, 24)',
    ),
    (
        '\t\t\tvar kind := "직접" if t.is_direct() else "자동"\n\t\t\tinfo.text = "%s %s | %d마리\\n%s" % [kind, t.loot.item.display_name, t.carrier_count(), t.status_text()]',
        '\t\t\tvar kind := I18n.t("hud.direct") if t.is_direct() else I18n.t("hud.auto")\n\t\t\tinfo.text = I18n.t("hud.team_row", [kind, t.loot.item.localized_name(), I18n.t("hud.carriers_n", [t.carrier_count()]), t.status_text()])',
    ),
    (
        '\tvar title := _label("작전 성공!" if r.success else "작전 실패…", 22, GOOD if r.success else BAD)',
        '\tvar title := _label(I18n.t("result.success") if r.success else I18n.t("result.fail"), 22, GOOD if r.success else BAD)',
    ),
    (
        '\t\t[r.bonus_met, "%s해씨" % _comma(_m.stage.bonus_value), DIM],\n\t\t[r.safe_escape, "전원 탈출", DIM],',
        '\t\t[r.bonus_met, I18n.t("result.seeds_goal", [_comma(_m.stage.bonus_value)]), DIM],\n\t\t[r.safe_escape, I18n.t("result.safe_escape"), DIM],',
    ),
    (
        '\t\tvar money := _label("+%s해씨  (보유 %s)" % [_comma(int(_m.report["total"])), _comma(Profile.seeds)], 14, GOLD)',
        '\t\tvar money := _label(I18n.t("result.total_fmt", [_comma(int(_m.report["total"])), _comma(Profile.seeds)]), 14, GOLD)',
    ),
    (
        '\t\t\tif line[0] != "판매 수익":\n\t\t\t\tvar extra := _label("%s +%s" % [line[0], _comma(int(line[1]))], 11, GOOD)',
        '\t\t\tif line[0] != I18n.t("settle.sale"):\n\t\t\t\tvar extra := _label(I18n.t("result.extra_line", [line[0], _comma(int(line[1]))]), 11, GOOD)',
    ),
    (
        '\t\t\tvar up := _label("도적단 승급! %s등급 「%s」 — 본부가 %s(으)로 바뀌어요" % [rk[0], rk[1], rk[2]], 12, GOLD)',
        '\t\t\tvar up := _label(I18n.t("result.rank_up", [rk[0], rk[1], rk[2]]), 12, GOLD)',
    ),
    (
        '\t\t\t\tnames.append(_m.item(id).display_name)\n\t\t\tvar cx := _label("도감에 새로 등록: %s" % ", ".join(names), 11, DIM)',
        '\t\t\t\tnames.append(_m.item(id).localized_name())\n\t\t\tvar cx := _label(I18n.t("result.codex_new", [", ".join(names)]), 11, DIM)',
    ),
    (
        '\t\t\tvar label := "다음: %s N" % nx.display_name if not short else "영입 필요 (%d마리)" % Profile.needed_crew(nx)\n\t\t\tvar nb := _button(label, func() -> void: _m.to_next(), 150, 32)\n\t\t\trow.add_child(nb)\n\t\trow.add_child(_button("본부로 Enter", func() -> void: _m.to_hq(), 120, 32))\n\t\trow.add_child(_button("다시 하기 R", func() -> void: _m.restart(), 120, 32))\n\telse:\n\t\tvar earned := _label("판매 수익 %s해씨" % _comma(r.total_value), 14, GOLD)\n\t\tearned.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER\n\t\tv.add_child(earned)\n\t\trow.add_child(_button("다시 하기 Enter", func() -> void: _m.restart(), 160, 36))',
        '\t\t\tvar label := I18n.t("ui.next_fmt", [nx.localized_name()]) if not short else I18n.t("result.need_crew", [Profile.needed_crew(nx)])\n\t\t\tvar nb := _button(label, func() -> void: _m.to_next(), 150, 32)\n\t\t\trow.add_child(nb)\n\t\trow.add_child(_button(I18n.t("ui.hq"), func() -> void: _m.to_hq(), 120, 32))\n\t\trow.add_child(_button(I18n.t("ui.retry_r"), func() -> void: _m.restart(), 120, 32))\n\telse:\n\t\tvar earned := _label(I18n.t("result.sale_line", [_comma(r.total_value)]), 14, GOLD)\n\t\tearned.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER\n\t\tv.add_child(earned)\n\t\trow.add_child(_button(I18n.t("ui.retry"), func() -> void: _m.restart(), 160, 36))',
    ),
]


def inject_hud_helpers() -> None:
    p = ROOT / "scenes/mission/ui/hud.gd"
    t = p.read_text(encoding="utf-8")
    if "_must_label" not in t:
        t = t.replace(
            "const ICON_SLOT := Vector2(24, 24)\n",
            "const ICON_SLOT := Vector2(24, 24)\n\nvar _must_label: Label\nvar _bonus_label: Label\n",
        )
    helper = '''

func _on_lang() -> void:
	if _m == null:
		return
	_stage.text = "%s | %s" % [_m.stage.localized_place(), _m.stage.localized_name()]
	if _must_label:
		_must_label.text = I18n.t("hud.must")
	if _bonus_label:
		_bonus_label.text = I18n.t("hud.bonus")
	_rebuild_objective_icons()
	_refresh()
'''
    if "func _on_lang()" not in t:
        t += helper
    p.write_text(t, encoding="utf-8")


def main() -> None:
    patch(ROOT / "scenes/mission/ui/hud.gd", HUD, "hud")
    inject_hud_helpers()
    # mp_world
    patch(
        ROOT / "scenes/multiplayer/mp_world.gd",
        [
            ('_status.text = "친구와 출동 중 | Esc 나가기"', '_status.text = I18n.t("mp.hud")'),
            (
                'p.call("setup", id, str(info.get("nick", "햄찌")), str(info.get("look", "golden")), local, Vector2(float(info.get("x", 160)), float(info.get("y", 1040))))',
                'p.call("setup", id, str(info.get("nick", I18n.t("lobby.nick_default"))), str(info.get("look", "golden")), local, Vector2(float(info.get("x", 160)), float(info.get("y", 1040))))',
            ),
            (
                '_status.text = "방 %s | 나: %s | 인원 %d | Esc 나가기" % [NetSession.room_code, str(_local.get("nick")), _players.size()]',
                '_status.text = I18n.t("mp.room_line", [NetSession.room_code, str(_local.get("nick")), _players.size()])',
            ),
            ('_status.text = "%s 님이 나갔어요" % nick', '_status.text = I18n.t("mp.left", [nick])'),
            ('_status.text = "서버 연결이 끊겼어요"', '_status.text = I18n.t("mp.lost")'),
        ],
        "mp",
    )


if __name__ == "__main__":
    main()
