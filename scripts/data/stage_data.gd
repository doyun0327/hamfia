class_name StageData
extends Resource
## 작전(스테이지) 하나. 물건 배치·목표·제한시간 (계획서 §3.1).

@export var id := ""
@export var display_name := ""
@export var place_name := ""
## 맵 이름 (HouseMap.MAP_DIRS → assets/chapterN_*/map/map.json): "one_room" 자취생의 원룸(챕터 1), "human_house" 인간의 집, "mart" 동네 마트
@export var map := "human_house"
## 챕터 번호 (작전실에서 장소별로 묶어 보여 준다)
@export var chapter := 2
## 작전실 목록 순서
@export var order := 1
## 한 줄 소개 (작전실)
@export var description := ""
## 이 스테이지를 처음 성공하면 열리는 조건: 앞 스테이지 ID ("" = 처음부터 열림)
@export var unlock_after := ""
## 최초 클리어 보상 (해씨, 1회만, D28·D30)
@export var first_clear_reward := 0
## 제한시간 (초)
@export var time_limit := 180.0
## 남은 시간 이벤트: 초 → 안내 문구
@export var time_events := {
	60: "남은 시간 1분!",
	30: "집사가 집 근처에 도착했어요!",
	10: "현관문 밖에서 발소리가 들려요…",
}
## 필수 목표: 물건 ID → 개수
@export var required := {}
## 추가 수익 목표: 반출한 일반 물건 총 가치
@export var bonus_value := 0
@export var max_participants := 10
## 동시에 움직일 수 있는 자동 운반팀 수 (D8). 직접 운반팀은 세지 않는다
@export var max_concurrent_teams := 3
## 눈에 보이는 물건: {item, pos(집는 바닥 자리), show(그림이 놓인 자리, 가구 위면 pos 와 다름)}
@export var loot := []
## 뒤질 곳 (가구를 열어야 안이 보인다):
## {prop(맵 가구 id), name, crew(필요 인원), time(초), front(서는 자리), open(열린 그림 이름), hint(쪽지 문구)}
@export var spots := []
## 뒤질 수 있는 가구를 작전마다 다르게 (0 = 모두 뒤질 수 있음). 0.4 면 물건이 숨은 곳 + 나머지 빈 곳 중 40% 만
## 뒤질 수 있고, 나머지 가구는 그냥 배경 (같은 판이라도 할 때마다 바뀐다)
@export var searchable_share := 0.0
## 숨길 물건: {item, spots(후보 뒤질 곳 id 목록)} — 판마다 후보 중 하나에 무작위로 숨긴다
@export var hidden := []
## 집사의 쪽지: {pos(읽는 자리), mark(그림 표시 자리), name, about(어느 숨긴 물건의 단서인지)}
@export var notes := []
## 고양이 순찰 지점 (비면 기본 순찰). 지점 사이는 길찾기로 잇는다
@export var cat_patrol := []
## 고양이 빠르기 배율
@export var cat_speed := 1.0
## 추격 속도에 한 번 더 곱하는 배율 (챕터 1 은 낮춰 대장이 달아날 수 있게). 순찰 속도에는 안 곱한다
@export var cat_chase_scale := 1.0
## 햄스터를 보고 쫓기 시작하기까지 ("?" 가 떠 있는 시간, 초)
@export var cat_suspect_time := 0.7
## 고양이가 나오는지 (챕터 1 첫 작전은 이동·운반만 배우도록 고양이 없음)
@export var cat := true
## 고양이가 쫓아오는지. false 면 햄스터를 봐도 멈춰서 쳐다보기만 한다 (챕터 1 의 1~5 작전)
@export var cat_chase := true
## 첫 작전 튜토리얼 (이동 → 물건 → 직접 운반 → 반출 → 탈출 안내)
@export var tutorial := false
## 이 작전만의 가구 배치: 가구 id → 새 왼쪽 위 자리 (그 위에 올린 소품도 같이 옮겨진다). 같은 집도 판마다 길이 달라진다
@export var prop_moves := {}
## 괘종시계가 이 초마다 울리면 고양이가 시계 쪽으로 가서 잠깐 쳐다본다 (0 = 없음)
@export var clock_chime := 0.0
## 정전된 밤: 화면이 어둡고 대장 둘레만 밝다. 고양이는 눈만 반짝이고 시야가 짧아진다
@export var night := false
## 이 작전에서 열려 있는 구역 (map.json rooms 이름). 비면 집 전체가 열림.
## 열린 구역과 닫힌 구역 사이 문은 잠긴 문으로 막힌다 → 작전이 진행될수록 넓어진다
@export var open_rooms := []
## 오늘의 해씨 줍기 판 (물건 대신 바닥에 해씨, 동료 최대 3, 하루 한 번 받음). scenes/mission/seed_run/seed_run.gd
@export var seed_run := false


func localized_name() -> String:
	return I18n.t("stage.%s.name" % id, null, display_name)


func localized_desc() -> String:
	return I18n.t("stage.%s.desc" % id, null, description)


func localized_place() -> String:
	var key: String = {"one_room": "stage.place.oneroom", "house_1980": "stage.place.house1980", "mart": "stage.place.mart", "video_1990": "stage.place.video1990"}.get(map, "stage.place.house")
	return I18n.t(key, null, place_name)


func localized_event(raw: String) -> String:
	return I18n.event_text(raw)
