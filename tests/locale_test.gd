extends Node
## 문구 표 검증 (게임은 영어만): 표 읽기·폴백·예전 저장의 언어·예시 문구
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
	_expect(not en.is_empty(), "Q1: en table loaded")
	_expect(I18n.SUPPORTED == ["en"], "Q1: game is English only (%s)" % [I18n.SUPPORTED])
	_expect(not FileAccess.file_exists("res://locales/ko.json"), "Q1: no Korean table")
	var empty: Array = []
	for k in en.keys():
		if str(en[k]).strip_edges() == "":
			empty.append(k)
	_expect(empty.is_empty(), "Q1: empty texts %s" % [empty.slice(0, 10)])
	print("[Q1] keys en=%d" % en.size())


func _q_fallback() -> void:
	var missing := "___missing.locale.key.for.test___"
	var got := I18n.t(missing)
	_expect(got == missing, "Q2: missing key returns key string, got %s" % got)
	_expect(I18n.missing_keys().has(missing) or not OS.is_debug_build(), "Q2: missing tracked in debug")
	_expect(I18n.t("menu.title") == "HAMFIA", "Q2: en menu.title")
	print("[Q2] fallback ok")


func _q_language_persist() -> void:
	var seeds_before := Profile.seeds
	var crew_before := Profile.crew_size()
	# 예전 저장(한국어 "ko" 또는 빈 값)을 불러와도 영어로 시작한다
	for old in ["ko", ""]:
		Profile.language = old
		I18n.set_language(Profile.language, false)
		_expect(I18n.locale == "en", "Q3: old language '%s' falls back to en" % old)
	_expect(Profile.seeds == seeds_before and Profile.crew_size() == crew_before, "Q3: progress untouched by language")
	print("[Q3] persist ok")


func _q_sample_strings() -> void:
	_expect(I18n.t("mission.start", ["Sock ×1"]).contains("Heist"), "Q4: en mission.start")
	_expect(I18n.t("hud.btn.action") != "", "Q4: en hud button")
	var it: ItemData = load("res://data/items/sock.tres")
	_expect(it.localized_name() != "" and it.localized_name() != it.display_name, "Q4: item name in English (%s)" % it.localized_name())
	var st: StageData = load("res://data/stages/room_s01.tres")
	_expect(st.localized_name() != "" and st.localized_place() != "", "Q4: stage localized")
	print("[Q4] samples ok")
