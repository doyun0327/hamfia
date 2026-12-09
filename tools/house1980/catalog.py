"""배치에 쓸 수 있는 모든 가구·소품 그림 목록 (1980년대 집 + 인간의 집 + 마트).

열쇠(layout.json 의 "sprite"):
  - 1980년대 집 그림: 이름 그대로 (예: "jagae_wardrobe")  → tools/house1980/furniture.py 가 그림
  - 다른 챕터 그림: "챕터폴더/이름" (예: "chapter2_house/bed") → 맵을 만들 때 props/챕터폴더__이름.png 로 복사
종류·충돌 상자는 그 그림을 쓰는 맵(map.json)에서 가져온다 (그림 왼쪽 위 기준 상자). 어느 맵에도 안 쓰인 그림은 가구로 보고
아래쪽 띠를 충돌 상자로 둔다.
kind: furniture(가구, 충돌) · decor(가구 위 소품, 충돌 없음) · wall(벽 장식) · rug(깔개)
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OWN = ROOT / "assets" / "chapter1_1980s" / "map" / "props"
# 그림을 빌려 올 곳: (열쇠, 폴더). "mine" = 사용자가 그린 1980년대 가구 (tools/house1980/cut_user_furniture.py)
OTHER = [("mine", ROOT / "assets" / "chapter1_1980s" / "map" / "props_user"),
         ("chapter2_house", ROOT / "assets" / "chapter2_house" / "map" / "props"),
         ("chapter3_mart", ROOT / "assets" / "chapter3_mart" / "map" / "props")]
WALL_MINE = {"calendar", "frame"}


def _meta_from_maps():
    """다른 맵에서 그림마다 처음 쓰인 모습: kind, 상대 충돌 상자, 밑으로 지나가기"""
    meta = {}
    for mj in sorted((ROOT / "assets").glob("*/map/map.json")):
        d = json.loads(mj.read_text(encoding="utf-8"))
        adir = (d.get("asset_dir") or f"res://assets/{mj.parent.parent.name}/map/").replace("res://assets/", "").split("/")[0]
        for o in d["objects"]:
            key = (adir, Path(o["sprite"]).stem)
            if key in meta:
                continue
            meta[key] = {
                "kind": o["kind"],
                "coll": [[c[0] - o["x"], c[1] - o["y"], c[2], c[3]] for c in o.get("collision", [])],
                "walk_under": bool(o.get("walk_under")),
            }
    return meta


def catalog():
    import furniture as F  # 1980년대 그림 정보 (그리지는 않는다)
    out = {}
    for name, (_fn, kind, has_open, coll_h) in F.SPECS.items():
        f = OWN / f"{name}.png"
        if not f.exists():
            continue
        w, h = Image.open(f).size
        coll = [[2, h - coll_h - 2, w - 4, coll_h]] if kind == "furniture" else []
        out[name] = {"path": f, "chapter": "chapter1_1980s", "w": w, "h": h, "kind": kind, "coll": coll,
                     "walk_under": False, "open": has_open, "file": f"{name}.png"}
    meta = _meta_from_maps()
    for chap, folder in OTHER:
        for f in sorted(folder.glob("*.png")):
            if f.stem.endswith("_open"):
                continue
            w, h = Image.open(f).size
            m = meta.get((chap, f.stem))
            if m is None and chap == "mine" and f.stem in WALL_MINE:
                m = {"kind": "wall", "coll": [], "walk_under": False}
            if m is None:
                ch = max(8, min(22, h // 3))
                m = {"kind": "furniture", "coll": [[2, h - ch - 2, w - 4, ch]], "walk_under": False}
            out[f"{chap}/{f.stem}"] = {"path": f, "chapter": chap, "w": w, "h": h, "kind": m["kind"], "coll": m["coll"],
                                       "walk_under": m["walk_under"], "open": f.with_name(f.stem + "_open.png").exists(),
                                       "file": f"{chap}__{f.stem}.png"}
    return out
