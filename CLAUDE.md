# HAMFIA (햄찌 도적단) — 개발 규칙

## 게임 문구 — 영어만 (필수)

게임은 **영어만** 지원한다 (한국어 표·언어 선택 화면·HQ 설정 탭은 없앴다).
사용자에게 보이는 **모든** 문자열은 하드코딩하지 말고 `I18n.t("key")` / `I18n.t("key", [args])` 로 가져온다.

### 리소스

- `locales/en.json` — 게임 문구 (유일한 언어)
- `locales/event_aliases.json` — 스테이지 time-event 원문(데이터에 한국어로 적혀 있음) → 문구 키
- Autoload: `I18n` (`autoload/i18n.gd`) — JSON → TranslationServer, `{0}` 보간, `SUPPORTED = ["en"]`

### 규칙

1. **새 UI/토스트/버튼/팝업/에러 문구**를 추가할 때 `en.json`에 키를 추가한다.
2. 코드에는 키만 두고, 문장은 JSON에만 둔다.
3. 동적 값(수량·가격·시간·이름)은 문자열 연결(`"A" + n + "B"`) 대신 `I18n.t("key", [n])` / `{0}` 보간을 쓴다.
4. 데이터 표시 이름은 `ItemData.localized_name()`, `StageData.localized_*()`, `SearchSpot.localized_*()` 등 기존 헬퍼를 사용한다
   (데이터의 `display_name` 등 한국어 원문은 키가 없을 때의 대체값일 뿐, 화면에는 영어 키 문구가 나와야 한다).
5. 키가 없으면 키 문자열이 나온다. 개발 빌드에서는 `I18n.missing_keys()`로 누락을 확인한다.
6. 예전 저장(`Profile.language == "ko"` 또는 빈 값)도 영어로 시작한다. 진행/해씨/동료/상점 저장은 건드리지 않는다.
7. 나중에 다른 언어를 넣을 때는 `locales/<code>.json` 추가 + `I18n.SUPPORTED`에 코드 추가로 되도록 키 구조를 유지한다.

### 검증

```bash
python tools/i18n/check_locales.py
# Godot --headless --path . res://tests/LocaleTest.tscn
```

- 빈 문구가 있거나, 코드의 `I18n.t("고정 키")`가 `en.json`에 없거나, 다른 언어 표가 생기면 실패로 본다.

## 기타

- 밸런스·맵·그래픽·보상 수치는 문구와 무관한 변경으로 섞지 않는다.
- 테스트는 가능하면 헤드리스로 돌리고, 저장 파일은 `Profile.autosave = false`로 보호한다.
