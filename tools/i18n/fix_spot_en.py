# -*- coding: utf-8 -*-
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAME_EN = {
    "b_vanity": "Sink Cabinet",
    "bath_vanity": "Bath Vanity",
    "bed_dresser": "Pink Dresser",
    "bed_laundry": "Laundry Basket",
    "bed_ns_l": "Left Nightstand",
    "bed_ns_r": "Right Nightstand",
    "bed_wardrobe": "Wardrobe",
    "e_shoecab": "Shoe Cabinet",
    "k_counter": "Kitchen Drawer",
    "k_shoecab": "Shoe Cabinet",
    "l_sofa": "Sofa Cushion",
    "l_tvcab": "TV Stand",
    "r_boxes": "Moving Boxes",
    "r_desk": "Desk Drawer",
    "r_dresser": "Pink Dresser",
    "r_laundry": "Laundry Basket",
    "r_ns": "Alarm Nightstand",
    "r_wardrobe": "Wardrobe",
    "st_boxes": "Moving Boxes",
    "st_desk": "Study Desk",
    "r_tv": "TV Stand",
    "r_sofa": "Sofa Cushion",
    "r_bedns": "Bedside Stand",
    "r_sofa_cush": "Sofa Cushion",
    "living_tv": "TV Stand",
    "living_sofa": "Sofa",
}
HINT_EN = {
    "k_shoecab": "Wedged between those stinky shoes, maybe…",
    "e_shoecab": "Wedged between those stinky shoes, maybe…",
    "l_tvcab": "Stashed in the cabinet under the TV.",
    "l_sofa": "Under the sofa cushion — nobody will look.",
    "r_dresser": "Top drawer of the pink dresser.",
    "bed_dresser": "Top drawer of the pink dresser.",
    "bed_ns_l": "Bedside stand drawer, next to the lamp.",
    "bed_ns_r": "Nightstand drawer with the alarm clock.",
    "r_ns": "Nightstand drawer with the alarm clock.",
    "r_wardrobe": "Hidden between clothes in the big wardrobe.",
    "bed_wardrobe": "Hidden between clothes in the big wardrobe.",
    "r_laundry": "Mixed into the laundry basket…",
    "bed_laundry": "Mixed into the laundry basket…",
    "b_vanity": "Under the sink cabinet?",
    "bath_vanity": "Under the bath vanity?",
    "r_desk": "Deep in the study desk drawer.",
    "st_desk": "Deep in the study desk drawer.",
    "r_boxes": "Moving boxes — haven't even opened them…",
    "st_boxes": "Moving boxes — haven't even opened them…",
    "k_counter": "Lower kitchen drawer.",
}

path = ROOT / "locales/en.json"
data = json.loads(path.read_text(encoding="utf-8"))
for pid, name in NAME_EN.items():
    data[f"spot.{pid}.name"] = name
for pid, hint in HINT_EN.items():
    data[f"spot.{pid}.hint"] = hint
# wipe leftover Korean hints in EN file
import re
for k, v in list(data.items()):
    if k.startswith("spot.") and k.endswith(".hint") and re.search(r"[가-힣]", str(v)):
        pid = k[len("spot.") : -len(".hint")]
        if pid in HINT_EN:
            data[k] = HINT_EN[pid]
        else:
            print("still korean hint", k, v)
path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print("en keys", len(data))
