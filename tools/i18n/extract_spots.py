# -*- coding: utf-8 -*-
from pathlib import Path
import re
import json

ROOT = Path(__file__).resolve().parents[2]
props = {}
for p in (ROOT / "data/stages").glob("*.tres"):
    t = p.read_text(encoding="utf-8")
    for m in re.finditer(
        r'"prop": "([^"]+)".*?"name": "([^"]+)".*?"hint": "([^"]*)"',
        t,
        re.S,
    ):
        props[m.group(1)] = {"name": m.group(2), "hint": m.group(3)}

# Korean names already in data; ensure locale keys exist
NAME_EN = {
    "k_shoecab": "Shoe Cabinet",
    "r_tv": "TV Stand",
    "r_sofa": "Sofa Cushion",
    "r_dresser": "Pink Dresser",
    "r_bedns": "Bedside Stand",
    "r_ns": "Alarm Nightstand",
    "r_wardrobe": "Wardrobe",
    "r_laundry": "Laundry Basket",
    "b_vanity": "Sink Cabinet",
    "r_desk": "Desk Drawer",
    "r_boxes": "Moving Boxes",
    "k_counter": "Sink Drawer",
    "living_tv": "TV Stand",
    "living_sofa": "Sofa",
    "r_sofa_cush": "Sofa Cushion",
}

for code in ("en", "ko"):
    path = ROOT / "locales" / f"{code}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for pid, info in props.items():
        nk = f"spot.{pid}.name"
        hk = f"spot.{pid}.hint"
        if code == "ko":
            data[nk] = info["name"]
            data[hk] = info["hint"]
        else:
            data.setdefault(nk, NAME_EN.get(pid, info["name"]))
            # keep existing English hints if present
            if hk not in data:
                data[hk] = info["hint"]  # fallback until translated
    data["note.label"] = "Sticky Note" if code == "en" else "쪽지"
    data["err.generic"] = "Error" if code == "en" else "오류"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(code, len(data), "spots", len(props))

print("spot ids:", sorted(props))
