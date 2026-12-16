class_name HouseProp
extends Node2D
## 집 맵의 가구·소품 하나 (assets/chapter2_house/map/props/*.png).
## 원점 = 발밑(sort_y). World(y-sort)에 넣으면 햄스터와 앞뒤가 맞게 그려진다.
## 햄스터가 뒤나 밑에 가려지면 반투명해져서 위치를 잃지 않는다.

const FADE_ALPHA := 0.5

var id := ""
var rect := Rect2()   # 그림 영역 (월드 좌표)
var _check_t := 0.0
var _sprite: Sprite2D


func setup(o: Dictionary, tex: Texture2D) -> HouseProp:
	id = o["id"]
	var sort_y: float = o["sort_y"]
	position = Vector2(float(o["x"]), sort_y)
	rect = Rect2(float(o["x"]), float(o["y"]), float(o["w"]), float(o["h"]))
	var s := Sprite2D.new()
	_sprite = s
	s.texture = tex
	s.centered = false
	s.position = Vector2(0, float(o["y"]) - sort_y)
	add_child(s)
	_check_t = randf() * 0.1
	return self


## 뒤질 곳이 열리면 열린 그림으로 바꾸고 살짝 흔든다 (넓은 열린 그림은 가운데 맞춤).
## flip: 납작하게 접혔다 펴지며 바뀐다 (방석이 뒤집히는 효과)
func set_open_texture(tex: Texture2D, flip := false) -> void:
	if flip:
		var tf := create_tween()
		tf.tween_property(_sprite, "scale:y", 0.05, 0.12)
		tf.tween_callback(_swap_texture.bind(tex))
		tf.tween_property(_sprite, "scale:y", 1.0, 0.12)
		return
	_swap_texture(tex)


func _swap_texture(tex: Texture2D) -> void:
	# 열린 문짝이 양옆으로 나와 그림이 넓어지면 가운데를 맞춘다 (1980년대 가구)
	if _sprite.texture and tex.get_width() != _sprite.texture.get_width():
		_sprite.position.x -= (tex.get_width() - _sprite.texture.get_width()) / 2.0
	_sprite.texture = tex
	var tw := create_tween()
	tw.tween_property(_sprite, "position:x", _sprite.position.x + 1.0, 0.05)
	tw.tween_property(_sprite, "position:x", _sprite.position.x - 1.0, 0.05)
	tw.tween_property(_sprite, "position:x", _sprite.position.x, 0.05)


func _process(delta: float) -> void:
	_check_t -= delta
	if _check_t > 0.0:
		return
	_check_t = 0.1
	var target := FADE_ALPHA if _hides_hamster() else 1.0
	if not is_equal_approx(modulate.a, target):
		var tw := create_tween()
		tw.tween_property(self, "modulate:a", target, 0.15)


func _hides_hamster() -> bool:
	for h: Hamster in get_tree().get_nodes_in_group("hamsters"):
		var feet := h.global_position
		if feet.y >= position.y:
			continue  # 앞쪽에 있으면 가리지 않는다
		var body := Rect2(feet.x - 9, feet.y - 28, 18, 28)
		if rect.grow(-3).intersects(body):
			return true
	return false
