# -*- coding: utf-8 -*-
import re
import pathlib

root = pathlib.Path(__file__).resolve().parents[2]
for p in sorted((root / "data/items").glob("*.tres")):
    t = p.read_text(encoding="utf-8")
    mid = re.search(r'id = "([^"]+)"', t)
    name = re.search(r'display_name = "([^"]+)"', t)
    print("ITEM", mid.group(1) if mid else p.stem, "|", name.group(1) if name else "")
for p in sorted((root / "data/stages").glob("*.tres")):
    t = p.read_text(encoding="utf-8")
    mid = re.search(r'id = "([^"]+)"', t)
    name = re.search(r'display_name = "([^"]+)"', t)
    place = re.search(r'place_name = "([^"]+)"', t)
    desc = re.search(r'description = "([^"]+)"', t)
    print(
        "STAGE",
        mid.group(1) if mid else p.stem,
        "|",
        name.group(1) if name else "",
        "|",
        place.group(1) if place else "",
        "|",
        desc.group(1) if desc else "",
    )
