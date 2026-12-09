extends Node
## 다국어 (JSON → TranslationServer). locales/en.json · locales/ko.json
## 사용: I18n.t("key") / I18n.t("key", ["a", 1]) — 자리 표시는 {0} {1}
## 키가 없으면 영어 → 키 문자열 순으로 대체. 개발 빌드에서 누락 키를 모은다.

signal language_changed(locale: String)

const LOCALES_DIR := "res://locales"
const SUPPORTED: Array[String] = ["en", "ko"]
const FALLBACK := "en"

var locale := FALLBACK
var _tables := {}          # locale → Dictionary
var _missing := {}         # key → true (debug)
var _event_aliases := {}   # raw Korean time-event text → key


func _ready() -> void:
	_load_all()
	var saved := str(Profile.language)
	if saved in SUPPORTED:
		set_language(saved, false)
	else:
		locale = suggested_locale()
		TranslationServer.set_locale(locale)
	_apply_window_title()


## 게임 창 이름도 언어에 따라: "HAMFIA: 햄찌도적단" / "HAMFIA: Hamster Heist Gang"
func _apply_window_title() -> void:
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_title(t("app.title"))


func needs_language_select() -> bool:
	return str(Profile.language) == ""


func suggested_locale() -> String:
	return "ko" if OS.get_locale_language() == "ko" else FALLBACK


func set_language(code: String, save := true) -> void:
	if code not in SUPPORTED:
		code = FALLBACK
	locale = code
	TranslationServer.set_locale(code)
	if save:
		Profile.language = code
		Profile.save_game()
		Profile.changed.emit()
	_apply_window_title()
	language_changed.emit(code)


## args: Array (positional {0}) or Dictionary ({name}) or null
func t(key: String, args = null, fallback := "") -> String:
	if key == "":
		return fallback
	var text := _lookup(key)
	if text == "":
		if OS.is_debug_build():
			_missing[key] = true
		text = fallback if fallback != "" else key
	return _format(text, args)


func has_key(key: String) -> bool:
	for code in [locale, FALLBACK]:
		var table: Dictionary = _tables.get(code, {})
		if table.has(key):
			return true
	return false


func missing_keys() -> PackedStringArray:
	var out: PackedStringArray = []
	for k in _missing.keys():
		out.append(str(k))
	out.sort()
	return out


func reload() -> void:
	_tables.clear()
	TranslationServer.clear()
	_load_all()
	TranslationServer.set_locale(locale)


func event_text(raw: String) -> String:
	var key := str(_event_aliases.get(raw, ""))
	if key != "":
		return t(key, null, raw)
	return raw


func _load_all() -> void:
	for code in SUPPORTED:
		var path := "%s/%s.json" % [LOCALES_DIR, code]
		if not FileAccess.file_exists(path):
			push_warning("I18n: missing locale file %s" % path)
			continue
		var raw := FileAccess.get_file_as_string(path)
		var data = JSON.parse_string(raw)
		if not data is Dictionary:
			push_warning("I18n: bad JSON %s" % path)
			continue
		_tables[code] = data
		var tr := Translation.new()
		tr.locale = code
		for k in data.keys():
			tr.add_message(str(k), str(data[k]))
		TranslationServer.add_translation(tr)
	var alias_path := "%s/event_aliases.json" % LOCALES_DIR
	if FileAccess.file_exists(alias_path):
		var ad = JSON.parse_string(FileAccess.get_file_as_string(alias_path))
		if ad is Dictionary:
			_event_aliases = ad


func _lookup(key: String) -> String:
	for code in [locale, FALLBACK]:
		var table: Dictionary = _tables.get(code, {})
		if table.has(key):
			return str(table[key])
	return ""


func _format(text: String, args) -> String:
	if args == null:
		return text
	if args is Array:
		var out := text
		for i in args.size():
			out = out.replace("{%d}" % i, str(args[i]))
		return out
	if args is Dictionary:
		var out := text
		for k in args.keys():
			out = out.replace("{%s}" % str(k), str(args[k]))
		return out
	return text.replace("{0}", str(args))
