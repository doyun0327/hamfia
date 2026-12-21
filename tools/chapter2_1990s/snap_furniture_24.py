# -*- coding: utf-8 -*-
"""Snap Chapter 2 furniture photos to the 24-color palette.

Color-only for images that are already pixel art. Non-pixel images are
nearest/box pixelated first, then snapped. Originals are never overwritten.
Chapter 1 assets are not touched.

python tools/chapter2_1990s/snap_furniture_24.py
"""
from __future__ import annotations

import colorsys
from collections import Counter, deque
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PALETTE_PATH = ROOT / "tools" / "palette" / "hamfia_video_24.gpl"
OUT_FULL = ROOT / "build" / "ch2_furniture_24"
OUT_MAP = ROOT / "assets" / "chapter2_1990s" / "map" / "props"
ALPHA_CUTOFF = 128

PALETTE = [
    (24, 26, 38),
    (37, 42, 61),
    (58, 70, 77),
    (90, 107, 110),
    (105, 100, 90),
    (153, 145, 126),
    (199, 190, 153),
    (234, 224, 189),
    (59, 40, 34),
    (102, 70, 56),
    (77, 84, 102),
    (59, 122, 158),
    (79, 138, 107),
    (168, 59, 74),
    (212, 165, 89),
    (140, 54, 92),
    (247, 232, 208),
    (224, 145, 69),
    (163, 88, 41),
    (224, 126, 135),
    (255, 209, 84),
    (242, 92, 147),
    (255, 77, 77),
    (84, 216, 240),
]
PAL_SET = set(PALETTE)

# Warm cardboard / straw has no muted mid-tan in the 24. Nearest grey
# turns those faces blue-grey, so warm pixels stay on the warm ramp.
WARM_RAMP = [
    (247, 232, 208),
    (234, 224, 189),
    (199, 190, 153),
    (212, 165, 89),
    (224, 145, 69),
    (163, 88, 41),
    (102, 70, 56),
    (59, 40, 34),
    (24, 26, 38),
]

SOURCES = {
    "cardboard_boxes": Path(
        r"C:\Users\Administrator\.cursor\projects\c-Users-Administrator-Desktop-HAMFIA\assets\____-b8e689cc-379f-46d4-afbf-1cc5ab908405.png"
    ),
    "desk_fan": Path(
        r"C:\Users\Administrator\.cursor\projects\c-Users-Administrator-Desktop-HAMFIA\assets\___-7a84eb1c-361b-4475-af58-54e63cef520b.png"
    ),
    "doormat": Path(
        r"C:\Users\Administrator\.cursor\projects\c-Users-Administrator-Desktop-HAMFIA\assets\____-d6777709-ebc4-42ff-9df8-68a0ab138524.png"
    ),
    "desk_phone": Path(
        r"C:\Users\Administrator\.cursor\projects\c-Users-Administrator-Desktop-HAMFIA\assets\___-9c2114a7-c2f0-4b6e-9155-9551d27d5fc7.png"
    ),
    "umbrella_stand": Path(
        r"C:\Users\Administrator\.cursor\projects\c-Users-Administrator-Desktop-HAMFIA\assets\__-2611a308-1532-4acd-904b-98469baa95e1.png"
    ),
    "office_chair": Path(
        r"C:\Users\Administrator\.cursor\projects\c-Users-Administrator-Desktop-HAMFIA\assets\__-4f442524-526e-4b92-b1be-af14079998d6.png"
    ),
}

# Already chunky pixel art, stored as a 4x nearest upscale.
ALREADY_PIXEL = {"cardboard_boxes", "desk_phone", "office_chair"}

# Map sprite size: height for upright props, width for the floor mat.
MAP_SIZE = {
    "cardboard_boxes": ("h", 108),
    "desk_fan": ("h", 88),
    "doormat": ("w", 120),
    "desk_phone": ("h", 64),
    "umbrella_stand": ("h", 104),
    "office_chair": ("h", 106),
}


def _luma_dist(rgb: tuple[int, int, int], pal: tuple[int, int, int]) -> int:
    dr, dg, db = rgb[0] - pal[0], rgb[1] - pal[1], rgb[2] - pal[2]
    return 2 * dr * dr + 4 * dg * dg + 3 * db * db


def _is_warm(rgb: tuple[int, int, int]) -> bool:
    h, s, _v = colorsys.rgb_to_hsv(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255)
    # Cardboard and straw sit around hue 0.06-0.12. True red stays below that
    # so umbrellas keep #A83B4A instead of collapsing onto brown.
    return s >= 0.22 and 0.045 <= h <= 0.14


def _hue_family(rgb: tuple[int, int, int]) -> list[tuple[int, int, int]] | None:
    """Keep saturated umbrella cloth on its own hue instead of mesh grey."""
    h, s, _v = colorsys.rgb_to_hsv(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255)
    if s < 0.28:
        return None
    if h < 0.045 or h >= 0.96:
        return [(168, 59, 74), (255, 77, 77), (224, 126, 135), (242, 92, 147)]
    if 0.16 <= h < 0.20:
        return [(255, 209, 84), (212, 165, 89), (224, 145, 69)]
    if 0.20 <= h < 0.45:
        return [(79, 138, 107), (58, 70, 77), (37, 42, 61)]
    if 0.48 <= h < 0.70:
        return [(59, 122, 158), (84, 216, 240), (77, 84, 102), (58, 70, 77)]
    if 0.72 <= h < 0.95:
        return [(140, 54, 92), (242, 92, 147), (224, 126, 135)]
    return None


def _pick(rgb: tuple[int, int, int], choices: list[tuple[int, int, int]]) -> tuple[int, int, int]:
    best = choices[0]
    best_d = 1 << 30
    for pal in choices:
        d = _luma_dist(rgb, pal)
        if d < best_d:
            best_d = d
            best = pal
    return best


def nearest(rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    return _pick(rgb, WARM_RAMP if _is_warm(rgb) else PALETTE)


def nearest_cloth(rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    family = _hue_family(rgb)
    if family is not None:
        return _pick(rgb, family)
    return nearest(rgb)


def hard_alpha(im: Image.Image) -> Image.Image:
    rgba = im.convert("RGBA")
    px = rgba.load()
    w, h = rgba.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < ALPHA_CUTOFF:
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = (r, g, b, 255)
    return rgba


def keep_largest(im: Image.Image) -> Image.Image:
    """Drop the corner sparkle and loose specks. Keep the furniture mass."""
    rgba = im.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    seen = [[False] * w for _ in range(h)]
    best: list[tuple[int, int]] = []
    for y in range(h):
        for x in range(w):
            if seen[y][x] or px[x, y][3] < ALPHA_CUTOFF:
                continue
            q = deque([(x, y)])
            seen[y][x] = True
            cells: list[tuple[int, int]] = []
            while q:
                cx, cy = q.popleft()
                cells.append((cx, cy))
                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and px[nx, ny][3] >= ALPHA_CUTOFF:
                        seen[ny][nx] = True
                        q.append((nx, ny))
            if len(cells) > len(best):
                best = cells
    keep = set(best)
    for y in range(h):
        for x in range(w):
            if (x, y) not in keep:
                px[x, y] = (0, 0, 0, 0)
    return rgba


def snap(im: Image.Image) -> Image.Image:
    rgba = im.convert("RGBA")
    px = rgba.load()
    w, h = rgba.size
    cache: dict[tuple[int, int, int], tuple[int, int, int]] = {}
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < ALPHA_CUTOFF:
                px[x, y] = (0, 0, 0, 0)
                continue
            rgb = (r, g, b)
            if rgb not in PAL_SET:
                mapped = cache.get(rgb)
                if mapped is None:
                    mapped = nearest(rgb)
                    cache[rgb] = mapped
                rgb = mapped
            px[x, y] = (*rgb, 255)
    return rgba


def crop_opaque(im: Image.Image, pad: int = 1) -> Image.Image:
    rgba = im.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    minx, miny, maxx, maxy = w, h, -1, -1
    for y in range(h):
        for x in range(w):
            if px[x, y][3] >= ALPHA_CUTOFF:
                minx = min(minx, x)
                miny = min(miny, y)
                maxx = max(maxx, x)
                maxy = max(maxy, y)
    if maxx < 0:
        return rgba
    minx = max(0, minx - pad)
    miny = max(0, miny - pad)
    maxx = min(w - 1, maxx + pad)
    maxy = min(h - 1, maxy + pad)
    return rgba.crop((minx, miny, maxx + 1, maxy + 1))


def recover_native(im: Image.Image, scale: int = 4) -> Image.Image:
    """Majority color of each upscale block. The pixel drawing stays."""
    rgba = im.convert("RGBA")
    w, h = rgba.size
    nw, nh = w // scale, h // scale
    out = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    src = rgba.load()
    dst = out.load()
    need = (scale * scale) // 2
    for y in range(nh):
        for x in range(nw):
            counts: Counter[tuple[int, int, int]] = Counter()
            opaque = 0
            for yy in range(scale):
                for xx in range(scale):
                    r, g, b, a = src[x * scale + xx, y * scale + yy]
                    if a >= ALPHA_CUTOFF:
                        opaque += 1
                        counts[(r, g, b)] += 1
            if opaque >= need and counts:
                dst[x, y] = (*counts.most_common(1)[0][0], 255)
    return out


def fit_size(im: Image.Image, mode: str, value: int) -> tuple[int, int]:
    w, h = im.size
    if mode == "h":
        nh = value
        nw = max(1, round(w * nh / h))
    else:
        nw = value
        nh = max(1, round(h * nw / w))
    return nw, nh


def resize_pixel(im: Image.Image, size: tuple[int, int], resample: int) -> Image.Image:
    return im.resize(size, resample)


def pixelate_cloth(im: Image.Image, size: tuple[int, int]) -> Image.Image:
    """Downsample so a canopy block keeps its cloth color, not the mesh line."""
    src = im.convert("RGBA")
    sw, sh = src.size
    tw, th = size
    sp = src.load()
    out = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    dp = out.load()
    for y in range(th):
        y0 = int(y * sh / th)
        y1 = max(y0 + 1, int((y + 1) * sh / th))
        for x in range(tw):
            x0 = int(x * sw / tw)
            x1 = max(x0 + 1, int((x + 1) * sw / tw))
            cloth: Counter[tuple[int, int, int]] = Counter()
            other: Counter[tuple[int, int, int]] = Counter()
            opaque = 0
            total = 0
            for yy in range(y0, min(sh, y1)):
                for xx in range(x0, min(sw, x1)):
                    total += 1
                    r, g, b, a = sp[xx, yy]
                    if a < ALPHA_CUTOFF:
                        continue
                    opaque += 1
                    mapped = nearest_cloth((r, g, b))
                    if _hue_family((r, g, b)) is not None or _is_warm((r, g, b)):
                        cloth[mapped] += 1
                    else:
                        other[mapped] += 1
            if total == 0 or opaque * 2 < total:
                continue
            if cloth and sum(cloth.values()) * 3 >= opaque:
                dp[x, y] = (*cloth.most_common(1)[0][0], 255)
            elif other:
                dp[x, y] = (*other.most_common(1)[0][0], 255)
            elif cloth:
                dp[x, y] = (*cloth.most_common(1)[0][0], 255)
    return out


def unique_opaque(im: Image.Image) -> int:
    px = im.load()
    w, h = im.size
    colors = set()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a >= ALPHA_CUTOFF:
                colors.add((r, g, b))
    return len(colors)


def outliers(im: Image.Image) -> int:
    px = im.load()
    w, h = im.size
    n = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a >= ALPHA_CUTOFF and (r, g, b) not in PAL_SET:
                n += 1
    return n


def median_run(im: Image.Image) -> float:
    px = im.load()
    w, h = im.size
    runs: list[int] = []
    for y in range(0, h, max(1, h // 24)):
        run = 1
        prev = px[0, y]
        for x in range(1, w):
            c = px[x, y]
            if c == prev:
                run += 1
            else:
                if prev[3] >= ALPHA_CUTOFF:
                    runs.append(run)
                run = 1
                prev = c
        if prev[3] >= ALPHA_CUTOFF:
            runs.append(run)
    if not runs:
        return 0
    runs.sort()
    return float(runs[len(runs) // 2])


def process_one(name: str, src: Path) -> None:
    raw = Image.open(src).convert("RGBA")
    before_colors = unique_opaque(raw)
    cleaned = keep_largest(hard_alpha(raw))
    cropped = crop_opaque(cleaned, pad=0)

    if name in ALREADY_PIXEL:
        # Color only. Snap first, then recover the native 4x pixel grid.
        snapped = snap(cleaned)
        native = recover_native(snapped, 4)
        converted = crop_opaque(keep_largest(hard_alpha(native)), pad=1)
        pixelated = False
    else:
        # Pixelate the cropped object, then snap. Longest side keeps the
        # drawing readable: fan grille, mat weave, umbrella mesh.
        cw, ch = cropped.size
        longest = {"desk_fan": 160, "doormat": 192, "umbrella_stand": 200}[name]
        if cw >= ch:
            tw, th = longest, max(1, round(ch * longest / cw))
        else:
            th, tw = longest, max(1, round(cw * longest / ch))
        if name == "umbrella_stand":
            pix = pixelate_cloth(cropped, (tw, th))
            converted = hard_alpha(pix)
        else:
            # Mat weave is high-frequency; nearest keeps the strands.
            # The fan averages first so thin grille wires do not drop out.
            resample = Image.Resampling.NEAREST if name == "doormat" else Image.Resampling.BOX
            pix = resize_pixel(cropped, (tw, th), resample)
            pix = hard_alpha(pix)
            converted = snap(pix)
        converted = crop_opaque(converted, pad=1)
        pixelated = True

    OUT_FULL.mkdir(parents=True, exist_ok=True)
    full_path = OUT_FULL / f"{name}.png"
    converted.save(full_path)

    OUT_MAP.mkdir(parents=True, exist_ok=True)
    map_path = OUT_MAP / f"{name}.png"
    converted.save(map_path)

    print(
        f"{name}: before unique {before_colors}  "
        f"pixelated {pixelated}  {converted.size[0]}x{converted.size[1]} "
        f"colors {unique_opaque(converted)} outliers {outliers(converted)} "
        f"run {median_run(converted):.0f}"
    )
    print(f"  {map_path}")


def main() -> None:
    missing = [str(p) for p in SOURCES.values() if not p.is_file()]
    if missing:
        raise SystemExit("missing source:\n" + "\n".join(missing))
    # Palette file is the documented 24-color set. Confirm it matches.
    text = PALETTE_PATH.read_text(encoding="utf-8")
    found = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[0].isdigit():
            found.append((int(parts[0]), int(parts[1]), int(parts[2])))
    if found != PALETTE:
        raise SystemExit("hamfia_video_24.gpl does not match the snap palette")
    for name, src in SOURCES.items():
        process_one(name, src)


if __name__ == "__main__":
    main()
