# HAMFIA (햄찌 도적단) — 개발 규칙

## 다국어 (i18n) — 필수

사용자에게 보이는 **모든** 문자열은 하드코딩하지 말고 `I18n.t("key")` / `I18n.t("key", [args])` 로 가져온다.

### 리소스

- `locales/en.json` — 기본(폴백) 언어
- `locales/ko.json` — 한국어
- `locales/event_aliases.json` — 스테이지 time-event 원문 → 번역 키
- Autoload: `I18n` (`autoload/i18n.gd`) — JSON → TranslationServer, `{0}` 보간

### 규칙

1. **새 UI/토스트/버튼/팝업/에러 문구**를 추가할 때 반드시 `en.json`과 `ko.json`에 **동일 키**를 추가한다.
2. 코드에는 번역 키만 두고, 언어별 문장은 JSON에만 둔다.
3. 동적 값(수량·가격·시간·이름)은 문자열 연결(`"A" + n + "B"`) 대신 `I18n.t("key", [n])` / `{0}` 보간을 쓴다.
4. 데이터 표시 이름은 `ItemData.localized_name()`, `StageData.localized_*()`, `SearchSpot.localized_*()` 등 기존 헬퍼를 사용한다.
5. 언어 변경은 `I18n.set_language(code, true)` — 진행/해씨/동료/상점 저장은 건드리지 않는다 (`Profile.language`만 갱신).
6. 키가 없으면 영어 → 키 문자열 순으로 폴백한다. 개발 빌드에서는 `I18n.missing_keys()`로 누락을 확인한다.
7. 새 언어(예: `ja`)를 넣을 때는 `locales/ja.json` 추가 + `I18n.SUPPORTED`에 코드만 추가하면 되도록 유지한다.

### 검증

```bash
python tools/i18n/check_locales.py
# Godot --headless --path . res://tests/LocaleTest.tscn
```

키 집합이 en/ko에서 다르면 CI/로컬에서 실패로 본다.

### 최초 실행 / 설정

- `Profile.language == ""` 이면 메인 전에 `LanguageSelect` (영문 크롬 + 한국어/English 버튼).
- HQ 설정 탭에서 언제든 언어 변경, 즉시 `language_changed`로 UI 갱신.

## 기타

- 밸런스·맵·그래픽·보상 수치는 i18n과 무관한 변경으로 섞지 않는다.
- 테스트는 가능하면 헤드리스로 돌리고, 저장 파일은 `Profile.autosave = false`로 보호한다.
