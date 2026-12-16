extends Node
## 배치 편집기 [경로 검사]: 챕터 1 (1980년대 집) 작전 7개를 무작위 5번씩 열어 물건·뒤질 곳이 출구까지 갈 수 있는지 본다.
## 실행: godot_console --headless --path . res://tools/map_editor/PathProbe.tscn

const STAGES := ["h80_s01", "h80_s02", "h80_s03", "h80_s04", "h80_s05", "h80_s06", "h80_s07"]


func _ready() -> void:
	Profile.autosave = false
	for sid in STAGES:
		for seed in [1, 2, 3, 4, 5]:
			var m: Mission = load("res://scenes/mission/Mission.tscn").instantiate()
			m.setup_campaign(load("res://data/stages/%s.tres" % sid))
			m.loot_seed = seed
			add_child(m)
			await get_tree().process_frame
			await get_tree().process_frame
			var bad: Array[String] = []
			var tot := 0
			for l in m.loots:
				if m.map.nav.find_path(l.item.size_key(), l.global_position, m.exit_target()).is_empty():
					bad.append("물건 %s %s 출구로 못 감" % [l.item.id, l.global_position])
				tot += l.item.value
			for sp in m.spots:
				if sp.content != "":
					var it := m.item(sp.content)
					tot += it.value
					if m.map.nav.find_path(it.size_key(), sp.front, m.exit_target()).is_empty():
						bad.append("뒤질 곳 %s 앞 %s 에서 %s 크기가 출구로 못 감" % [sp.id, sp.front, it.size_key()])
			print("PROBE %s 무작위%d 합계=%d 목표=%d BAD=%s" % [sid, seed, tot, m.stage.bonus_value, bad])
			m.queue_free()
			await get_tree().process_frame
	get_tree().quit()
