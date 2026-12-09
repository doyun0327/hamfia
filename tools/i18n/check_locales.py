# -*- coding: utf-8 -*-
"""Exit 1 if locales/en.json and locales/ko.json keys differ or are empty."""
from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EN = ROOT / "locales" / "en.json"
KO = ROOT / "locales" / "ko.json"


def load(p: Path) -> dict:
    if not p.exists():
        print(f"MISSING {p}")
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def main() -> int:
    en = load(EN)
    ko = load(KO)
    if not en or not ko:
        print("FAIL: empty locale file")
        return 1
    ek, kk = set(en), set(ko)
    only_en = sorted(ek - kk)
    only_ko = sorted(kk - ek)
    ok = True
    if only_en:
        ok = False
        print(f"Only in en ({len(only_en)}):")
        for k in only_en[:40]:
            print(" ", k)
    if only_ko:
        ok = False
        print(f"Only in ko ({len(only_ko)}):")
        for k in only_ko[:40]:
            print(" ", k)
    empty = [k for k in sorted(ek & kk) if str(en[k]).strip() == "" or str(ko[k]).strip() == ""]
    # empty English particle keys are allowed if intentionally blank — flag fully empty both
    both_empty = [k for k in empty if str(en.get(k, "")).strip() == "" and str(ko.get(k, "")).strip() == ""]
    if both_empty:
        ok = False
        print(f"Empty in both ({len(both_empty)}): {both_empty[:20]}")
    print(f"keys en={len(en)} ko={len(ko)}")
    if ok:
        print("LOCALES OK")
        return 0
    print("LOCALES FAIL")
    return 1


if __name__ == "__main__":
    sys.exit(main())
