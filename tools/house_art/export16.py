"""모든 가구·소품·열린 가구·훔칠 물건을 16px 밀도 코지 스타일로 내보낸다 (nearest 2배).

- 손으로 찍은 5종(소파·옷장·책상·서랍장·신발장)과 그 열린 모습: restyle16.py 격자
- 나머지: props.py 그림을 pixel16.convert 로 16px 밀도에 다시 찍는다 (같은 팔레트·외곽선·명암 규칙)
- 결과: assets/chapter2_house/map/props/*.png, 물건 그림은 tools/asset_paths.item_png(id) (챕터별 items 또는 common/items)
  그림 둘레에 외곽선 1도트(=2px) 여백이 있다. build_map.py 의 SPR_PAD 가 이 값을 쓴다.

사용: python tools/house_art/export16.py  (그다음 python tools/house_art/build_map.py map)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pixel16 as px  # noqa: E402
import props  # noqa: E402
import restyle16  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import asset_paths  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PROPS_DIR = ROOT / "assets" / "chapter2_house" / "map" / "props"
ITEMS_DIR = None   # 물건마다 asset_paths.item_png(id) 로 (챕터별 폴더)


def hand(fn):
    return px.finish(px.from_rows(fn().rows(), px.HAND_LEGEND))


def closed(name):
    if name in restyle16.ITEMS:
        return hand(restyle16.ITEMS[name])
    return px.convert(props.PROPS[name][0]())


def opened(name):
    if name in restyle16.OPEN:
        return hand(restyle16.OPEN[name])
    return px.convert(props.OPEN[name]())


def main():
    PROPS_DIR.mkdir(parents=True, exist_ok=True)
    for name in props.PROPS:
        closed(name).save(PROPS_DIR / f"{name}.png")
    for name in props.OPEN:
        a, b = closed(name), opened(name)
        assert (a.w, a.h) == (b.w, b.h), name
        b.save(PROPS_DIR / f"{name}_open.png")
    # 현관문은 벽 안에 끼워진 그림이라 외곽선 없이 64×32 그대로
    px.denoise(px.reduce(props.front_door())).save(PROPS_DIR / "front_door.png")
    for key, fn in props.LOOT.items():
        out = asset_paths.item_png(key.removeprefix('loot_'))
        out.parent.mkdir(parents=True, exist_ok=True)
        px.convert(fn()).save(out)
    print("props:", len(props.PROPS) + 1, "open:", len(props.OPEN), "items:", len(props.LOOT))


if __name__ == "__main__":
    main()
