class_name HamsterLook
extends RefCounted
## 외형 ID + 캐릭터 크기 → 텍스처. 작전·본부·영입 화면이 같이 쓴다.
## Phase 1은 tools/make_temp_sprites.py 로 만든 임시 그림을 쓴다.

const TEMP_DIR := "res://assets/sprites/hamster/temp/"
const SIZES: Array[int] = [24, 32]
const FOLLOWER_LOOKS: Array[String] = [
	"golden", "white", "gray", "black", "cream", "cocoa", "orange", "silver", "choco",
]

## 4방향 걷기/대기 시트 (tools/house_art/leader_sheet.py 로 만든다)
const WALK_DIR := "res://assets/sprites/hamster/walk/"

static var _cache := {}


## 외형 ID → 4방향 시트. "leader" 는 대장(빨간 스카프), 나머지는 동료 털색.
static func sheet_for(look_id: String) -> Texture2D:
	var key := "sheet_" + look_id
	if not _cache.has(key):
		var path := WALK_DIR + ("leader_4dir.png" if look_id == "leader" else "member_%s_4dir.png" % look_id)
		if not ResourceLoader.exists(path):
			push_error("HamsterLook: missing sheet %s" % path)
			path = WALK_DIR + "member_golden_4dir.png"
		_cache[key] = load(path)
	return _cache[key]


static func texture_for(look_id: String, size: int) -> Texture2D:
	var key := "%s_%d" % [look_id, size]
	if not _cache.has(key):
		var path := TEMP_DIR + key + ".png"
		_cache[key] = load(path) if ResourceLoader.exists(path) else null
		if _cache[key] == null:
			push_error("HamsterLook: missing texture %s" % path)
	return _cache[key]
