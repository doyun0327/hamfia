"""1980년대 물건 31개를 게임 물건으로 등록 (그림 + 물건 데이터 + 이름 + 무작위 목록).

입력: build/items_1980/cut/{m,s}_NN.png (tools/items1980/cut_sheets.py 결과)
출력:
  assets/chapter1_1980s/items/<id>.png      (1~2px 배경 찌꺼기 지움)
  data/items/<id>.tres                      (크기·필요 마리 수·값·속도는 기존 물건 규칙과 같게)
  locales/{ko,en}.json  item.<id>.name
  scripts/data/item_pools.gd                (챕터 1 무작위 목록 S/M)
필요 마리 수 규칙 (기존 물건과 같음): S 가벼운 것 1 · S 조금 무거운 것 2 · M 3 · M 무거운 것 5
사용: python tools/items1980/register.py
"""
import json
from collections import deque
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
CUT = ROOT / "build" / "items_1980" / "cut"
ICONS = ROOT / "assets" / "chapter1_1980s" / "items"
DATA = ROOT / "data" / "items"

# (그림, id, 한국어, 영어, 필요 마리 수, 값)
ITEMS = [
    ("s_01", "pot", "양은냄비", "Aluminum Pot", 2, 60),
    ("s_02", "kettle", "주전자", "Kettle", 2, 60),
    ("s_03", "basket_green", "대나무 바구니", "Bamboo Basket", 2, 40),
    ("s_04", "basket_red", "고추 바구니", "Chili Basket", 2, 40),
    ("s_05", "matchbox", "성냥갑", "Matchbox", 1, 20),
    ("s_06", "soup_bowl", "국그릇", "Soup Bowl", 1, 30),
    ("s_07", "spoon", "숟가락", "Spoon", 1, 20),
    ("s_08", "check_cushion", "체크 방석", "Checkered Cushion", 1, 30),
    ("s_09", "gift_set", "종합선물세트", "Snack Gift Set", 2, 80),
    ("s_10", "cutting_board", "도마", "Cutting Board", 2, 40),
    ("s_11", "small_ladle", "작은 국자", "Small Ladle", 1, 20),
    ("s_12", "photo_frame", "가족사진 액자", "Family Photo", 2, 70),
    ("s_13", "dial_phone", "다이얼 전화기", "Dial Phone", 2, 120),
    ("s_14", "cassette", "카세트테이프", "Cassette Tape", 1, 50),
    ("s_15", "cassette2", "카세트테이프", "Cassette Tape", 1, 50),
    ("s_16", "back_scratcher", "효자손", "Back Scratcher", 1, 20),
    ("s_17", "yakgwa_plate", "약과 접시", "Yakgwa Plate", 1, 30),
    ("s_18", "floral_cushion", "꽃무늬 방석", "Floral Cushion", 2, 40),
    ("s_19", "ladle", "국자", "Ladle", 1, 30),
    ("s_20", "toothbrush_cup", "칫솔 컵", "Toothbrush Cup", 1, 20),
    ("s_21", "toothpaste", "치약", "Toothpaste", 1, 20),
    ("s_22", "bath_stool", "목욕탕 의자", "Bath Stool", 2, 30),
    ("m_01", "crt_tv", "브라운관 TV", "CRT TV", 5, 400),
    ("m_02", "radio", "카세트 라디오", "Boombox", 3, 200),
    ("m_03", "jagae_cabinet", "자개장", "Mother-of-Pearl Cabinet", 5, 500),
    ("m_04", "mantel_clock", "작은 괘종시계", "Small Pendulum Clock", 3, 150),
    ("m_05", "grandfather_clock", "괘종시계", "Pendulum Clock", 5, 300),
    ("m_06", "blanket", "꽃무늬 이불", "Floral Blanket", 3, 120),
    ("m_07", "vanity", "화장대", "Vanity", 3, 180),
    ("m_08", "lace_box", "레이스 덮개 함", "Lace-Covered Chest", 3, 150),
    ("m_09", "basin", "빨간 세면대", "Red Basin", 3, 100),
]
# 필요 마리 수 → (최대 마리 수, 기본 속도, 최대 속도) — 기존 물건에서
SPEED = {1: (2, 42.0, 58.0), 2: (4, 30.0, 48.0), 3: (5, 26.0, 42.0), 5: (8, 22.0, 38.0)}
# 등급(필요 마리 수)마다 값은 하나 (D73): 어떤 물건이 뽑혀도 판의 합계가 같아 추가 목표를 숫자로 고정할 수 있다
TIER = {1: "S1", 2: "S2", 3: "M3", 5: "M5"}
TIER_VALUE = {1: 30, 2: 60, 3: 150, 5: 300}


def clean(im):
    """6칸보다 작은 떨어진 점(배경 찌꺼기) 지우기"""
    px = im.load()
    w, h = im.size
    seen = set()
    for y in range(h):
        for x in range(w):
            if (x, y) in seen or not px[x, y][3]:
                continue
            comp, q = [], deque([(x, y)])
            seen.add((x, y))
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    n = (cx + dx, cy + dy)
                    if 0 <= n[0] < w and 0 <= n[1] < h and n not in seen and px[n][3]:
                        seen.add(n)
                        q.append(n)
            if len(comp) < 6:
                for p in comp:
                    px[p] = (0, 0, 0, 0)
    return im.crop(im.getbbox())


def main():
    ICONS.mkdir(parents=True, exist_ok=True)
    loc = {lang: json.loads((ROOT / "locales" / f"{lang}.json").read_text(encoding="utf-8")) for lang in ("ko", "en")}
    pools = {"S": [], "M": [], "S1": [], "S2": [], "M3": [], "M5": []}
    for src, iid, ko, en, crew, _ in ITEMS:
        value = TIER_VALUE[crew]
        size = "M" if src.startswith("m") else "S"
        im = clean(Image.open(CUT / f"{src}.png").convert("RGBA"))
        im.save(ICONS / f"{iid}.png")
        mx, base, top = SPEED[crew]
        (DATA / f"{iid}.tres").write_text("\n".join([
            '[gd_resource type="Resource" script_class="ItemData" format=3]', "",
            '[ext_resource type="Script" path="res://scripts/data/item_data.gd" id="1"]',
            f'[ext_resource type="Texture2D" path="res://assets/chapter1_1980s/items/{iid}.png" id="2"]', "",
            "[resource]", 'script = ExtResource("1")',
            f'id = "{iid}"', f'display_name = "{ko}"', 'icon = ExtResource("2")',
            f"value = {value}", f"min_carriers = {crew}", f"max_carriers = {mx}",
            f"base_speed = {base}", f"max_speed = {top}", f"size_class = {0 if size == 'S' else 1}", "",
        ]), encoding="utf-8")
        loc["ko"][f"item.{iid}.name"] = ko
        loc["en"][f"item.{iid}.name"] = en
        pools[size].append(iid)
        pools[TIER[crew]].append(iid)
    for lang, d in loc.items():
        (ROOT / "locales" / f"{lang}.json").write_text(json.dumps(dict(sorted(d.items())), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fmt = lambda xs: "[" + ", ".join(f'"{x}"' for x in xs) + "]"
    (ROOT / "scripts" / "data" / "item_pools.gd").write_text(f'''class_name ItemPools
extends RefCounted
## 챕터별 무작위 물건 목록 (D70). 판의 loot/hidden 항목에 "item" 대신 "pool": "S" 또는 "M" 을 쓰면
## 작전을 시작할 때마다 그 챕터 목록에서 하나를 뽑는다 (필수 목표 물건은 "item" 으로 고정).
## 등급 (D73): "S1"(1마리·30) "S2"(2마리·60) "M3"(3마리·150) "M5"(5마리·300). 같은 등급은 값이 같아 판 합계가 늘 같다.
## "S"·"M" 은 크기만 같은 전체 목록 (마리 수가 섞이므로 고정 목표 판에는 등급 목록을 쓴다).
## tools/items1980/register.py 가 만든다.

const POOLS := {{
	1: {{
		"S": {fmt(pools["S"])},
		"M": {fmt(pools["M"])},
		"S1": {fmt(pools["S1"])},
		"S2": {fmt(pools["S2"])},
		"M3": {fmt(pools["M3"])},
		"M5": {fmt(pools["M5"])},
	}},
}}


static func pool(chapter: int, size: String) -> Array:
	return POOLS.get(chapter, {{}}).get(size, [])
''', encoding="utf-8")
    print("registered", len(ITEMS), "S", len(pools["S"]), "M", len(pools["M"]))


if __name__ == "__main__":
    main()
