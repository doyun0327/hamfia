# -*- coding: utf-8 -*-
"""문구 표 검사 (게임은 영어만). 실패하면 exit 1.

- locales/en.json 이 읽히고 빈 문구가 없는지
- 코드(.gd)에서 I18n.t("키") 로 쓰는 고정 키가 en.json 에 모두 있는지
  (키를 문자열 조합으로 만드는 곳 "spot.%s.name" 등은 검사하지 않는다)
- 한국어 표(locales/ko.json)가 다시 생기지 않았는지
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EN = ROOT / "locales" / "en.json"
KEY_RE = re.compile(r'I18n\.t\(\s*"([A-Za-z0-9_.]+)"')


def main() -> int:
    if not EN.exists():
        print(f"MISSING {EN}")
        return 1
    en = json.loads(EN.read_text(encoding="utf-8"))
    ok = True
    empty = [k for k, v in en.items() if str(v).strip() == ""]
    if empty:
        ok = False
        print(f"Empty text ({len(empty)}): {empty[:20]}")
    used = {}
    for f in ROOT.rglob("*.gd"):
        if ".godot" in f.parts or "build" in f.parts:
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.lstrip().startswith("#"):
                continue
            for m in KEY_RE.finditer(line):
                used.setdefault(m.group(1), f.relative_to(ROOT).as_posix())
    missing = sorted(k for k in used if k not in en)
    if missing:
        ok = False
        print(f"Used in code but not in en.json ({len(missing)}):")
        for k in missing[:40]:
            print(f"  {k}  ({used[k]})")
    extra = sorted(p.name for p in (ROOT / "locales").glob("*.json") if p.name not in ("en.json", "event_aliases.json"))
    if extra:
        ok = False
        print(f"Unexpected locale files (game is English only): {extra}")
    print(f"keys en={len(en)} used_in_code={len(used)}")
    print("LOCALES OK" if ok else "LOCALES FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
