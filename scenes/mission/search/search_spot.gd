class_name SearchSpot
extends RefCounted
## 뒤질 곳 하나 (신발장·TV장·소파 방석·서랍…). 열기 전엔 안에 뭐가 있는지 모른다.
## 무거운 곳은 여러 마리가 힘을 합쳐야 열리고(crew), 여는 데 시간이 든다(time).
## 대부분은 비어 있다 → 쪽지 단서를 읽고 어디를 열지 머리를 써야 한다.

var id := ""          # 맵 가구 id
var type := ""        # 가구 그림 종류 (1980년대 집: 배치가 바뀌어도 이름·단서는 종류별 문구 spot.type.<종류>.*)
var display_name := ""
var crew := 1
var time := 1.5
var front := Vector2.ZERO
var open_texture := ""
var only_with_item := false   # true: 물건이 있을 때만 열린 그림으로 바뀐다 (귤 바구니·방석: 비었으면 그대로)
var flip := false             # true: 열 때 뒤집히는 효과 (방석)
var hint := ""
var prop: HouseProp
var content := ""     # 숨겨진 물건 ID ("" = 비어 있음)
var opened := false


static func from_dict(d: Dictionary, p: HouseProp) -> SearchSpot:
	var s := SearchSpot.new()
	s.id = d["prop"]
	s.type = str(d.get("type", ""))
	s.display_name = d["name"]
	s.crew = int(d["crew"])
	s.time = float(d["time"])
	s.front = d["front"]
	s.open_texture = d["open"]
	s.only_with_item = bool(d.get("only_with_item", false))
	s.flip = bool(d.get("flip", false))
	s.hint = d["hint"]
	s.prop = p
	return s


func localized_name() -> String:
	if type != "":
		return I18n.t("spot.type.%s.name" % type, null, display_name)
	return I18n.t("spot.%s.name" % id, null, display_name)


func localized_hint() -> String:
	if type != "":
		return I18n.t("spot.type.%s.hint" % type, null, hint)
	return I18n.t("spot.%s.hint" % id, null, hint)


## 가구 그림 가운데 (물건이 튀어나오는 출발점)
func center() -> Vector2:
	return prop.rect.get_center() if prop else front


## 열 때 햄스터들이 서는 자리: 가구 앞에 가로로 나란히
func slot(i: int, n: int) -> Vector2:
	return front + Vector2((i - (n - 1) / 2.0) * 11.0, (i % 2) * 3.0)
