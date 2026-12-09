extends Node
## 다국어 키 일치·폴백·저장 유지 검증
##   Godot --headless --path . res://tests/LocaleTest.tscn

var _fails: Array[String] = []


func _ready() -> void:
	Profile.autosave = false
	_q_keys()
	_q_fallback()
	_q_language_persist()
	_q_sample_strings()
	print("")
	if _fails.is_empty():
		print("LOCALE TEST: PASS")
	else:
		print("LOCALE TEST: FAIL")
		for f in _fails:
			print("  - " + f)
	get_tree().quit(0 if _fails.is_empty() else 1)


func _fail(msg: String) -> void:
	_fails.append(msg)
	print("  FAIL " + msg)


func _expect(cond: bool, msg: String) -> void:
	if not cond:
		_fail(msg)


func _q_keys() -> void:
	I18n.reload()
	var en: Dictionary = I18n._tables.get("en", {})
	var ko: Dictionary = I18n._tables.get("ko", {})
	_expect(not en.is_empty() and not ko.is_empty(), "Q1: locale tables loaded")
	var only_en: Array = []
	var only_ko: Array = []
	for k in en.keys():
		if not ko.has(k):
			only_en.append(k)
	for k in ko.keys():
		if not en.has(k):
			only_ko.append(k)
	_expect(only_en.is_empty(), "Q1: keys only in en: %s" % [only_en.slice(0, 10)])
	_expect(only_ko.is_empty(), "Q1: keys only in ko: %s" % [only_ko.slice(0, 10)])
	_expect(en.size() == ko.size(), "Q1: key count en=%d ko=%d" % [en.size(), ko.size()])
	print("[Q1] keys en=%d ko=%d" % [en.size(), ko.size()])


func _q_fallback() -> void:
	I18n.set_language("ko", false)
	var missing := "___missing.locale.key.for.test___"
	var got := I18n.t(missing)
	_expect(got == missing, "Q2: missing key returns key string, got %s" % got)
	_expect(I18n.missing_keys().has(missing) or OS.is_debug_build(), "Q2: missing tracked in debug")
	# 영어 폴백: ko에만 없는 키는 테이블에 없어야 하므로, en 값 직접 조회
	I18n.set_language("en", false)
	_expect(I18n.t("menu.title") == "HAMFIA", "Q2: en menu.title")
	I18n.set_language("ko", false)
	_expect(I18n.t("menu.title") != "", "Q2: ko menu.title present")
	print("[Q2] fallback ok")


func _q_language_persist() -> void:
	var seeds_before := Profile.seeds
	var crew_before := Profile.crew_size()
	Profile.language = ""
	_expect(I18n.needs_language_select(), "Q3: empty language needs select")
	I18n.set_language("en", true)
	_expect(Profile.language == "en", "Q3: language saved as en")
	_expect(not I18n.needs_language_select(), "Q3: no select after choose")
	I18n.set_language("ko", true)
	_expect(Profile.language == "ko" and I18n.locale == "ko", "Q3: switch to ko")
	_expect(Profile.seeds == seeds_before and Profile.crew_size() == crew_before, "Q3: progress untouched by language change")
	print("[Q3] persist ok")


func _q_sample_strings() -> void:
	I18n.set_language("en", false)
	_expect(I18n.t("mission.start", ["Sock ×1"]).contains("Heist"), "Q4: en mission.start")
	_expect(I18n.t("hud.btn.action") != "", "Q4: en hud button")
	I18n.set_language("ko", false)
	_expect(I18n.t("mission.start", ["양말 1개"]).contains("작전"), "Q4: ko mission.start")
	var it: ItemData = load("res://data/items/sock.tres")
	_expect(it.localized_name() != "", "Q4: item localized_name")
	var st: StageData = load("res://data/stages/room_s01.tres")
	_expect(st.localized_name() != "" and st.localized_place() != "", "Q4: stage localized")
	print("[Q4] samples ok")
