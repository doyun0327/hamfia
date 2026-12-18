extends Node
## 배치 편집기 [경로 검사]: 챕터 1 (1980년대 집) 작전 5개를 무작위 배치로 5번씩 열어 물건·뒤질 곳이 출구까지 갈 수 있는지 본다.
## 실행: godot_console --headless --path . res://tools/map_editor/PathProbe.tscn

const STAGES := ["h80_s01", "h80_s02", "h80_s03", "h80_s04", "h80_s05"]


func _ready() -> void:
	Profile.autosave = false
	# 무작위 번호는 할 때마다 새로 뽑는다 (실제 게임처럼 매번 다른 배치). 실패하면 출력된 번호로 다시 볼 수 있다
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	for sid in STAGES:
		for k in 5:
			var seed := rng.randi_range(1, 999999)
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
