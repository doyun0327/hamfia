"""그림 폴더 위치 (챕터별 정리, 2026-12-09).

assets/
  common/            모든 챕터 공통: hamster, cat, ui(본부·상점 아이콘), fonts, characters, doors(닫힌 방문), items(여러 챕터 물건)
  chapter1_oneroom/  map(원룸 맵), items(챕터 1 전용 물건)
  chapter2_house/    map(집 맵·가구 props), items(챕터 2 전용 물건)
  chapter3_mart/     map(마트 맵·가구 props), items
새 물건 그림은 item_dir(id) 로 자리를 고른다: 한 챕터에만 나오면 그 챕터 items, 여러 챕터면 common/items.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CHAPTER_ITEMS = {
    "chapter1_oneroom": ["gold_watch", "hairpin"],
    "chapter2_house": ["chair", "laptop", "piggy_bank"],
    "chapter3_mart": [],
}


def item_dir(item_id: str) -> Path:
    for chapter, ids in CHAPTER_ITEMS.items():
        if item_id in ids:
            return ASSETS / chapter / "items"
    return ASSETS / "common" / "items"


def item_png(item_id: str) -> Path:
    return item_dir(item_id) / f"{item_id}.png"


def item_res(item_id: str) -> str:
    """Godot 경로 (res://...)"""
    return "res://" + item_png(item_id).relative_to(ROOT).as_posix()
