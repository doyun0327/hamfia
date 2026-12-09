class_name ItemPools
extends RefCounted
## 챕터별 무작위 물건 목록 (D70). 판의 loot/hidden 항목에 "item" 대신 "pool": "S" 또는 "M" 을 쓰면
## 작전을 시작할 때마다 그 챕터 목록에서 하나를 뽑는다 (필수 목표 물건은 "item" 으로 고정).
## 등급 (D73): "S1"(1마리·30) "S2"(2마리·60) "M3"(3마리·150) "M5"(5마리·300). 같은 등급은 값이 같아 판 합계가 늘 같다.
## "S"·"M" 은 크기만 같은 전체 목록 (마리 수가 섞이므로 고정 목표 판에는 등급 목록을 쓴다).
## tools/items1980/register.py 가 만든다.

const POOLS := {
	1: {
		"S": ["pot", "kettle", "basket_green", "basket_red", "matchbox", "soup_bowl", "spoon", "check_cushion", "gift_set", "cutting_board", "small_ladle", "photo_frame", "dial_phone", "cassette", "cassette2", "back_scratcher", "yakgwa_plate", "floral_cushion", "ladle", "toothbrush_cup", "toothpaste", "bath_stool"],
		"M": ["crt_tv", "radio", "jagae_cabinet", "mantel_clock", "grandfather_clock", "blanket", "vanity", "lace_box", "basin"],
		"S1": ["matchbox", "soup_bowl", "spoon", "check_cushion", "small_ladle", "cassette", "cassette2", "back_scratcher", "yakgwa_plate", "ladle", "toothbrush_cup", "toothpaste"],
		"S2": ["pot", "kettle", "basket_green", "basket_red", "gift_set", "cutting_board", "photo_frame", "dial_phone", "floral_cushion", "bath_stool"],
		"M3": ["radio", "mantel_clock", "blanket", "vanity", "lace_box", "basin"],
		"M5": ["crt_tv", "jagae_cabinet", "grandfather_clock"],
	},
}


static func pool(chapter: int, size: String) -> Array:
	return POOLS.get(chapter, {}).get(size, [])
