"""가구 재제작 시안 비교 이미지 (기존 맵·에셋은 바꾸지 않는다).

1) build/screens/furniture_restyle_compare.png : 가구별 기존 ↔ 새 시안 (같은 크기로 2배 확대)
2) build/screens/furniture_restyle_in_room.png : 맵 일부를 기존 / 새 시안으로 각각 그린 비교

새 시안은 16px 밀도로 찍은 그림(build/restyle/*_16.png)을 nearest 로 2배 해서 기존과 같은 자리에 놓는다.
사용: python tools/house_art/restyle_compare.py
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
MAP = ROOT / "assets" / "chapter2_house" / "map"
NEW = ROOT / "build" / "restyle"
OUT = ROOT / "build" / "screens"
ITEMS = [("sofa_back", "소파"), ("wardrobe", "옷장"), ("desk", "책상"), ("dresser", "서랍장"), ("shoe_cabinet", "신발장")]
BG = (236, 214, 178, 255)
INK = (59, 36, 23, 255)


def font(size):
    for p in ("C:/Windows/Fonts/malgunbd.ttf", "C:/Windows/Fonts/malgun.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def new_2x(name):
    im = Image.open(NEW / f"{name}_16.png").convert("RGBA")
    return im.resize((im.width * 2, im.height * 2), Image.NEAREST)


def side_by_side():
    S = 2  # 보기 배율 (둘 다 같은 배율)
    f_t, f_s = font(26), font(18)
    rows = []
    for name, label in ITEMS:
        old = Image.open(MAP / "props" / f"{name}.png").convert("RGBA")
        new = new_2x(name)
        rows.append((label, old.resize((old.width * S, old.height * S), Image.NEAREST), new.resize((new.width * S, new.height * S), Image.NEAREST)))
    col_w = max(max(o.width, n.width) for _, o, n in rows) + 40
    H = 110 + sum(max(o.height, n.height) + 70 for _, o, n in rows)
    W = 140 + col_w * 2
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((24, 20), "가구 그래픽 재제작 시안 (같은 크기, 2배 확대해서 보기)", font=f_t, fill=INK)
    d.text((140, 66), "기존 (32px 밀도, 수식 음영)", font=f_s, fill=INK)
    d.text((140 + col_w, 66), "새 시안 (16px 밀도 도트 → 2배)", font=f_s, fill=INK)
    y = 110
    for label, o, n in rows:
        h = max(o.height, n.height)
        d.text((24, y + h // 2 - 12), label, font=f_t, fill=INK)
        sheet.alpha_composite(o, (140, y + h - o.height))
        sheet.alpha_composite(n, (140 + col_w, y + h - n.height))
        y += h + 70
    OUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT / "furniture_restyle_compare.png")
    return sheet.size


def render_map(override):
    data = json.loads((MAP / "map.json").read_text(encoding="utf-8"))
    T = data["tile_size"]
    img = Image.new("RGBA", (data["width"] * T, data["height"] * T), (40, 32, 34, 255))
    ts = Image.open(MAP / "tileset.png").convert("RGBA")
    cols = data["tileset"]["columns"]
    for layer in ("floor", "walls"):
        for y, row in enumerate(data["layers"][layer]):
            for x, i in enumerate(row):
                if i >= 0:
                    img.alpha_composite(ts.crop(((i % cols) * T, (i // cols) * T, (i % cols + 1) * T, (i // cols + 1) * T)), (x * T, y * T))

    def sprite(o):
        name = Path(o["sprite"]).stem
        if name in override:
            # 새 시안: 내용 왼쪽 위를 기존 내용 왼쪽 위에 맞춘다 (기존 여백 1px, 새 여백 1px×2)
            return override[name], (o["x"] + 1 - 2, o["y"] + 1 - 2)
        return Image.open(MAP / o["sprite"]).convert("RGBA"), (o["x"], o["y"])

    for layer in ("wall_decor", "rugs"):
        for o in data["objects"]:
            if o["layer"] == layer:
                im, p = sprite(o)
                img.alpha_composite(im, p)
    img.alpha_composite(Image.open(MAP / "shadows.png").convert("RGBA"))
    for o in sorted((o for o in data["objects"] if o["layer"] == "objects"), key=lambda o: o["sort_y"]):
        im, p = sprite(o)
        img.alpha_composite(im, p)
    return img


def in_room():
    old = render_map({})
    new = render_map({name: new_2x(name) for name, _ in ITEMS})
    crops = [("침실 (서랍장·옷장)", (24, 24, 524, 330)), ("서재 (책상)", (860, 24, 1384, 280)),
             ("현관·거실 (신발장·소파)", (24, 760, 940, 1160))]
    f_t, f_s = font(26), font(20)
    S = 2
    parts = []
    for label, box in crops:
        o = old.crop(box).resize(((box[2] - box[0]) * S, (box[3] - box[1]) * S), Image.NEAREST)
        n = new.crop(box).resize(((box[2] - box[0]) * S, (box[3] - box[1]) * S), Image.NEAREST)
        parts.append((label, o, n))
    W = max(o.width + n.width for _, o, n in parts) + 60
    H = 70 + sum(o.height + 60 for _, o, n in parts)
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((20, 18), "맵 안에서 비교 — 왼쪽 기존 / 오른쪽 새 시안 (나머지 가구는 그대로)", font=f_t, fill=INK)
    y = 70
    for label, o, n in parts:
        d.text((20, y), label, font=f_s, fill=INK)
        sheet.alpha_composite(o, (20, y + 34))
        sheet.alpha_composite(n, (40 + o.width, y + 34))
        y += o.height + 60
    sheet.save(OUT / "furniture_restyle_in_room.png")
    return sheet.size


if __name__ == "__main__":
    print("compare:", side_by_side())
    print("in room:", in_room())
