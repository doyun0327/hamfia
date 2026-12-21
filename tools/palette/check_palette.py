# -*- coding: utf-8 -*-
"""HAMFIA palette check for Chapter 2 (1990s video room) PNG assets.

Reads a GIMP .gpl palette (default: hamfia_ch2_video_16.gpl next to this script).
Ignores pixels with alpha < 128. Does not scan or modify Chapter 1 assets unless
you pass that path yourself.

Usage:
  python tools/palette/check_palette.py assets/chapter2_1990s
  python tools/palette/check_palette.py path/to/sprite.png --palette tools/palette/hamfia_ch2_video_16.gpl
  python tools/palette/check_palette.py assets/chapter2_1990s --snap --hard-alpha
"""
from __future__ import annotations

import argparse
import shutil
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DEFAULT_PALETTE = HERE / "hamfia_ch2_video_16.gpl"
DEFAULT_TARGET = ROOT / "assets" / "chapter2_1990s"
ALPHA_CUTOFF = 128
OUTLIER_MARK = (255, 0, 255, 255)
SKIP_SUFFIXES = ("_outliers.png", "_snapped.png")
TOP_HEX = 20


def load_gpl(path: Path) -> list[tuple[int, int, int]]:
    if not path.is_file():
        raise FileNotFoundError(f"palette not found: {path}")
    colors: list[tuple[int, int, int]] = []
    text = path.read_text(encoding="utf-8")
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("GIMP Palette") or line.startswith("Name:") or line.startswith("Columns:"):
            continue
        parts = line.split()
        if len(parts) < 3:
            continue
        try:
            r, g, b = int(parts[0]), int(parts[1]), int(parts[2])
        except ValueError:
            continue
        if not all(0 <= v <= 255 for v in (r, g, b)):
            continue
        colors.append((r, g, b))
    if not colors:
        raise ValueError(f"no RGB colors in palette: {path}")
    # Keep order, drop duplicates.
    seen: set[tuple[int, int, int]] = set()
    unique: list[tuple[int, int, int]] = []
    for c in colors:
        if c not in seen:
            seen.add(c)
            unique.append(c)
    return unique


def hex_of(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def nearest(rgb: tuple[int, int, int], palette: list[tuple[int, int, int]]) -> tuple[int, int, int]:
    r, g, b = rgb
    best = palette[0]
    best_d = 1 << 30
    for pr, pg, pb in palette:
        d = (r - pr) * (r - pr) + (g - pg) * (g - pg) + (b - pb) * (b - pb)
        if d < best_d:
            best_d = d
            best = (pr, pg, pb)
            if d == 0:
                break
    return best


def is_generated(path: Path) -> bool:
    name = path.name.lower()
    return any(name.endswith(suf) for suf in SKIP_SUFFIXES)


def collect_pngs(target: Path) -> list[Path]:
    if target.is_file():
        if target.suffix.lower() != ".png":
            return []
        return [] if is_generated(target) else [target]
    if not target.is_dir():
        return []
    found: list[Path] = []
    for p in sorted(target.rglob("*.png")):
        if not p.is_file() or is_generated(p):
            continue
        parts = {part.lower() for part in p.parts}
        if "backup" in parts or "_palette_backup" in parts:
            continue
        found.append(p)
    return found


def apply_hard_alpha(im: Image.Image) -> Image.Image:
    rgba = im.convert("RGBA")
    px = rgba.load()
    w, h = rgba.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 0 if a < ALPHA_CUTOFF else 255)
    return rgba


def inspect_image(
    im: Image.Image, palette_set: set[tuple[int, int, int]]
) -> tuple[int, Counter[tuple[int, int, int]], Image.Image]:
    rgba = im.convert("RGBA")
    w, h = rgba.size
    src = rgba.load()
    mask = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dst = mask.load()
    counts: Counter[tuple[int, int, int]] = Counter()
    outliers = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = src[x, y]
            if a < ALPHA_CUTOFF:
                continue
            rgb = (r, g, b)
            if rgb not in palette_set:
                counts[rgb] += 1
                outliers += 1
                dst[x, y] = OUTLIER_MARK
    return outliers, counts, mask


def snap_image(im: Image.Image, palette: list[tuple[int, int, int]]) -> Image.Image:
    rgba = im.convert("RGBA")
    px = rgba.load()
    w, h = rgba.size
    cache: dict[tuple[int, int, int], tuple[int, int, int]] = {}
    pal_set = set(palette)
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < ALPHA_CUTOFF:
                continue
            rgb = (r, g, b)
            if rgb in pal_set:
                continue
            mapped = cache.get(rgb)
            if mapped is None:
                mapped = nearest(rgb, palette)
                cache[rgb] = mapped
            px[x, y] = (*mapped, a)
    return rgba


def backup_file(src: Path, backup_root: Path, target: Path) -> Path:
    if target.is_file():
        rel = Path(src.name)
    else:
        try:
            rel = src.relative_to(target)
        except ValueError:
            rel = Path(src.name)
    dest = backup_root / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    return dest


def out_path(src: Path, suffix: str, out_root: Path, target: Path) -> Path:
    if target.is_file():
        rel = Path(src.name)
    else:
        try:
            rel = src.relative_to(target)
        except ValueError:
            rel = Path(src.name)
    dest = out_root / rel.parent / (src.stem + suffix)
    dest.parent.mkdir(parents=True, exist_ok=True)
    return dest


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Check PNG colors against a HAMFIA .gpl palette.")
    p.add_argument(
        "target",
        nargs="?",
        default=str(DEFAULT_TARGET),
        help="PNG file or folder (default: assets/chapter2_1990s)",
    )
    p.add_argument(
        "--palette",
        default=str(DEFAULT_PALETTE),
        help="GIMP .gpl palette path",
    )
    p.add_argument("--snap", action="store_true", help="backup originals and write *_snapped.png")
    p.add_argument("--hard-alpha", action="store_true", help="force alpha to 0 or 255")
    p.add_argument(
        "--backup-dir",
        default=str(ROOT / "build" / "palette_backup"),
        help="folder for original backups when using --snap or --hard-alpha",
    )
    p.add_argument("--top", type=int, default=TOP_HEX, help="how many outlier HEX colors to list")
    p.add_argument(
        "--out",
        default=str(ROOT / "build" / "palette_check"),
        help="folder for *_outliers.png and *_snapped.png (kept out of assets/)",
    )
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    palette_path = Path(args.palette)
    if not palette_path.is_absolute():
        palette_path = (Path.cwd() / palette_path).resolve()
    try:
        palette = load_gpl(palette_path)
    except (OSError, ValueError) as exc:
        print(exc)
        return 1

    target = Path(args.target)
    if not target.is_absolute():
        target = (Path.cwd() / target).resolve()

    pngs = collect_pngs(target)
    if not pngs:
        print(f"No PNG files to check in: {target}")
        print("Put Chapter 2 sprites in that folder, or pass a PNG file / folder path.")
        return 0

    pal_set = set(palette)
    print(f"Palette: {palette_path} ({len(palette)} colors)")
    print(f"Target:  {target} ({len(pngs)} PNG)")
    print(f"Ignore:  alpha < {ALPHA_CUTOFF}")
    print()

    backup_root = Path(args.backup_dir)
    if not backup_root.is_absolute():
        backup_root = (Path.cwd() / backup_root).resolve()
    out_root = Path(args.out)
    if not out_root.is_absolute():
        out_root = (Path.cwd() / out_root).resolve()

    total_outliers = 0
    files_with_outliers = 0
    all_hex: Counter[tuple[int, int, int]] = Counter()

    for src in pngs:
        try:
            im = Image.open(src)
            im.load()
        except OSError as exc:
            print(f"{src}: cannot read ({exc})")
            continue

        work = im.convert("RGBA")
        if args.hard_alpha:
            work = apply_hard_alpha(work)

        outliers, counts, mask = inspect_image(work, pal_set)
        unique_n = len(counts)
        total_outliers += outliers
        all_hex.update(counts)
        if outliers:
            files_with_outliers += 1

        rel = src if target.is_file() else src.relative_to(target)
        print(f"{rel}")
        print(f"  outlier pixels: {outliers}")
        print(f"  unique outlier colors: {unique_n}")
        if counts:
            top = counts.most_common(max(1, args.top))
            listed = ", ".join(f"{hex_of(rgb)} x{n}" for rgb, n in top)
            print(f"  top HEX: {listed}")

        mask_path = out_path(src, "_outliers.png", out_root, target)
        mask.save(mask_path)
        print(f"  mask: {mask_path}")

        if args.snap or args.hard_alpha:
            backup_file(src, backup_root, target)

        if args.hard_alpha and not args.snap:
            hard_path = out_path(src, "_snapped.png", out_root, target)
            work.save(hard_path)
            print(f"  hard-alpha: {hard_path}")

        if args.snap:
            snapped = snap_image(work, palette)
            snap_path = out_path(src, "_snapped.png", out_root, target)
            snapped.save(snap_path)
            print(f"  snapped: {snap_path}")

        print()

    print("Summary")
    print(f"  files: {len(pngs)}")
    print(f"  files with outliers: {files_with_outliers}")
    print(f"  outlier pixels: {total_outliers}")
    print(f"  unique outlier colors: {len(all_hex)}")
    if all_hex:
        top = all_hex.most_common(max(1, args.top))
        print("  top HEX: " + ", ".join(f"{hex_of(rgb)} x{n}" for rgb, n in top))
    if args.snap or args.hard_alpha:
        print(f"  backups: {backup_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
