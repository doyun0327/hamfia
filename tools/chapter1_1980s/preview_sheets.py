# -*- coding: utf-8 -*-
"""chapter1_1980s 미리보기 2장 생성.
1) 기본 맵 (바닥+벽+그림자, 가구 없음)
2) 소품·아이템 전부 모아보기
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "assets" / "chapter1_1980s"
OUT = ROOT / "build" / "previews"
OUT.mkdir(parents=True, exist_ok=True)


def render_base_map() -> Path:
    data = json.loads((SRC / "map" / "map.json").read_text(encoding="utf-8"))
    T = int(data["tile_size"])
    W, H = int(data["width"]), int(data["height"])
    tileset = Image.open(SRC / "map" / data["tileset"]["image"]).convert("RGBA")
    cols = int(data["tileset"]["columns"])
    canvas = Image.new("RGBA", (W * T, H * T), (20, 14, 12, 255))

    def blit_tile(tid: int, x: int, y: int) -> None:
        if tid < 0:
            return
        sx, sy = (tid % cols) * T, (tid // cols) * T
        canvas.alpha_composite(tileset.crop((sx, sy, sx + T, sy + T)), (x * T, y * T))

    for y, row in enumerate(data["layers"]["floor"]):
        for x, tid in enumerate(row):
            blit_tile(int(tid), x, y)
    for y, row in enumerate(data["layers"]["walls"]):
        for x, tid in enumerate(row):
            blit_tile(int(tid), x, y)

    shadows = SRC / "map" / data.get("shadows", "shadows.png")
    if shadows.exists():
        sh = Image.open(shadows).convert("RGBA")
        if sh.size != canvas.size:
            sh = sh.resize(canvas.size, Image.NEAREST)
        canvas.alpha_composite(sh)

    # zone labels
    draw = ImageDraw.Draw(canvas)
    for name, room in data.get("rooms", {}).items():
        r = room["rect_tiles"]
        x0, y0, x1, y1 = r
        cx = ((x0 + x1) / 2.0) * T
        cy = ((y0 + y1) / 2.0) * T
        label = str(room.get("label", name))
        draw.text((cx - len(label) * 3, cy), label, fill=(251, 243, 230, 220))

    out = OUT / "chapter1_1980s_base_map.png"
    canvas.save(out)
    return out


def _pack(images: list[tuple[str, Image.Image]], title: str, cell_pad=8, cols=8) -> Image.Image:
    if not images:
        return Image.new("RGBA", (200, 80), (30, 20, 18, 255))
    # normalize cell size to max in row-ish packing by max dim capped
    max_w = max(im.width for _, im in images)
    max_h = max(im.height for _, im in images)
    # for very large rugs, allow bigger cells but not too huge sheet
    cell_w = min(max(max_w + cell_pad * 2, 48), 220)
    cell_h = min(max(max_h + cell_pad * 2 + 14, 64), 180)
    # if some images bigger than cell, scale down to fit
    fitted: list[tuple[str, Image.Image]] = []
    for name, im in images:
        scale = min(1.0, (cell_w - cell_pad * 2) / im.width, (cell_h - cell_pad * 2 - 14) / im.height)
        if scale < 1.0:
            nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
            im = im.resize((nw, nh), Image.NEAREST)
        fitted.append((name, im))

    rows = (len(fitted) + cols - 1) // cols
    header = 36
    sheet = Image.new("RGBA", (cols * cell_w, header + rows * cell_h), (28, 18, 16, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((12, 10), title, fill=(247, 210, 106, 255))
    for i, (name, im) in enumerate(fitted):
        r, c = divmod(i, cols)
        x0, y0 = c * cell_w, header + r * cell_h
        # checker bg
        for yy in range(y0, y0 + cell_h):
            for xx in range(x0, x0 + cell_w):
                if ((xx // 8) + (yy // 8)) % 2 == 0:
                    sheet.putpixel((xx, yy), (40, 28, 24, 255))
                else:
                    sheet.putpixel((xx, yy), (34, 22, 20, 255))
        px = x0 + (cell_w - im.width) // 2
        py = y0 + cell_pad
        sheet.alpha_composite(im, (px, py))
        draw.text((x0 + 4, y0 + cell_h - 14), name[:18], fill=(201, 185, 166, 255))
    return sheet


def render_assets_sheet() -> Path:
    props: list[tuple[str, Image.Image]] = []
    items: list[tuple[str, Image.Image]] = []
    for p in sorted((SRC / "map" / "props").glob("*.png")):
        props.append((p.stem, Image.open(p).convert("RGBA")))
    for p in sorted((SRC / "items").glob("*.png")):
        items.append((p.stem, Image.open(p).convert("RGBA")))

    prop_sheet = _pack(props, f"MAP PROPS ({len(props)})", cols=6)
    item_sheet = _pack(items, f"ITEMS ({len(items)})", cols=8, cell_pad=6)

    gap = 16
    w = max(prop_sheet.width, item_sheet.width)
    h = prop_sheet.height + gap + item_sheet.height
    out_im = Image.new("RGBA", (w, h), (22, 14, 12, 255))
    out_im.alpha_composite(prop_sheet, (0, 0))
    out_im.alpha_composite(item_sheet, (0, prop_sheet.height + gap))

    # also include tileset strip at bottom
    tileset = Image.open(SRC / "map" / "tileset.png").convert("RGBA")
    scale = min(1.0, w / tileset.width)
    tw, th = int(tileset.width * scale), int(tileset.height * scale)
    tileset = tileset.resize((tw, th), Image.NEAREST)
    final = Image.new("RGBA", (w, h + th + 40), (22, 14, 12, 255))
    final.alpha_composite(out_im, (0, 0))
    draw = ImageDraw.Draw(final)
    draw.text((12, h + 8), "TILESET", fill=(247, 210, 106, 255))
    final.alpha_composite(tileset, ((w - tw) // 2, h + 28))

    out = OUT / "chapter1_1980s_assets_sheet.png"
    final.save(out)
    return out


def main() -> None:
    a = render_base_map()
    b = render_assets_sheet()
    print(a)
    print(b)
    print("base", Image.open(a).size)
    print("assets", Image.open(b).size)


if __name__ == "__main__":
    main()
