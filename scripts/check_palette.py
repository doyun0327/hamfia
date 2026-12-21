# -*- coding: utf-8 -*-
"""HAMFIA Chapter 2 palette check with optional AI-image preprocessing.

Does not modify Chapter 1 assets. Original input files are never overwritten.

Pipeline (when flags are set), in order:
  1. --remove-bg   near-white background -> alpha 0, saved as PNG
  2. --resize N    longest side to N px, Image.NEAREST
  3. --hard-alpha  alpha < 128 -> 0, else 255
  4. inspect       opaque pixels (alpha >= 128) against the .gpl palette
  5. --snap        map opaque pixels to the nearest palette color

Nearest-palette default is luma-weighted squared distance, not plain RGB:
  d = 2*dR^2 + 4*dG^2 + 3*dB^2
Green weighs most because the eye is most sensitive to it, so beige CRT plastic
and grey VHS metal are less likely to collapse onto the wrong value step.

Usage:
  python scripts/check_palette.py assets/chapter2_1990s
  python scripts/check_palette.py path/to/ai.jpg --remove-bg --resize 64 --hard-alpha --snap
"""
from __future__ import annotations

import argparse
import shutil
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PALETTE = ROOT / "tools" / "palette" / "hamfia_ch2_video_16.gpl"
DEFAULT_TARGET = ROOT / "assets" / "chapter2_1990s"
ALPHA_CUTOFF = 128
OUTLIER_MARK = (255, 0, 255, 255)
SKIP_SUFFIXES = ("_outliers.png", "_snapped.png", "_prepped.png")
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
TOP_HEX = 20
DEFAULT_BG_TOL = 18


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
    """Luma-weighted nearest color. See module docstring for the distance."""
    r, g, b = rgb
    best = palette[0]
    best_d = 1 << 62
    for pr, pg, pb in palette:
        dr, dg, db = r - pr, g - pg, b - pb
        d = 2 * dr * dr + 4 * dg * dg + 3 * db * db
        if d < best_d:
            best_d = d
            best = (pr, pg, pb)
            if d == 0:
                break
    return best


def is_generated(path: Path) -> bool:
    name = path.name.lower()
    return any(name.endswith(suf) for suf in SKIP_SUFFIXES)


def collect_images(target: Path) -> list[Path]:
    if target.is_file():
        if target.suffix.lower() not in IMAGE_EXTS or is_generated(target):
            return []
        return [target]
    if not target.is_dir():
        return []
    found: list[Path] = []
    for p in sorted(target.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in IMAGE_EXTS or is_generated(p):
            continue
        parts = {part.lower() for part in p.parts}
        if "backup" in parts or "_palette_backup" in parts:
            continue
        found.append(p)
    return found


def unique_opaque_colors(im: Image.Image) -> int:
    rgba = im.convert("RGBA")
    colors: set[tuple[int, int, int]] = set()
    px = rgba.load()
    w, h = rgba.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a >= ALPHA_CUTOFF:
                colors.add((r, g, b))
    return len(colors)


def is_near_white(r: int, g: int, b: int, tol: int) -> bool:
    floor = 255 - max(0, tol)
    return r >= floor and g >= floor and b >= floor


def remove_bg(im: Image.Image, tol: int) -> Image.Image:
    rgba = im.convert("RGBA")
    px = rgba.load()
    w, h = rgba.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < ALPHA_CUTOFF or is_near_white(r, g, b, tol):
                px[x, y] = (0, 0, 0, 0)
    return rgba


def resize_longest(im: Image.Image, longest: int) -> Image.Image:
    if longest <= 0:
        raise ValueError("--resize must be a positive integer")
    w, h = im.size
    side = max(w, h)
    if side == longest:
        return im
    scale = longest / side
    nw = max(1, int(round(w * scale)))
    nh = max(1, int(round(h * scale)))
    return im.resize((nw, nh), Image.NEAREST)


def apply_hard_alpha(im: Image.Image) -> Image.Image:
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
                px[x, y] = (r, g, b, 255 if a >= ALPHA_CUTOFF else a)
                continue
            mapped = cache.get(rgb)
            if mapped is None:
                mapped = nearest(rgb, palette)
                cache[rgb] = mapped
            px[x, y] = (*mapped, a)
    return rgba


def rel_of(src: Path, target: Path) -> Path:
    if target.is_file():
        return Path(src.name)
    try:
        return src.relative_to(target)
    except ValueError:
        return Path(src.name)


def backup_file(src: Path, backup_root: Path, target: Path) -> Path:
    dest = backup_root / rel_of(src, target)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    return dest


def out_path(src: Path, suffix: str, out_root: Path, target: Path) -> Path:
    rel = rel_of(src, target)
    dest = out_root / rel.parent / (src.stem + suffix)
    dest.parent.mkdir(parents=True, exist_ok=True)
    return dest


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Preprocess and check Chapter 2 images against a .gpl palette.")
    p.add_argument(
        "target",
        nargs="?",
        default=str(DEFAULT_TARGET),
        help="image file or folder (PNG/JPEG). default: assets/chapter2_1990s",
    )
    p.add_argument("--palette", default=str(DEFAULT_PALETTE), help="GIMP .gpl palette path")
    p.add_argument("--remove-bg", action="store_true", help="make near-white background transparent")
    p.add_argument(
        "--bg-tol",
        type=int,
        default=DEFAULT_BG_TOL,
        help=f"near-white tolerance 0-255 (default {DEFAULT_BG_TOL}); channel >= 255-tol",
    )
    p.add_argument("--resize", type=int, default=0, metavar="N", help="longest side to N px, nearest-neighbor")
    p.add_argument("--hard-alpha", action="store_true", help="force alpha to 0 or 255")
    p.add_argument("--snap", action="store_true", help="write *_snapped.png mapped to the palette")
    p.add_argument(
        "--backup-dir",
        default=str(ROOT / "build" / "palette_backup"),
        help="folder for original backups when writing outputs",
    )
    p.add_argument("--top", type=int, default=TOP_HEX, help="how many outlier HEX colors to list")
    p.add_argument(
        "--out",
        default=str(ROOT / "build" / "palette_check"),
        help="folder for prepped / outlier / snapped PNGs",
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

    images = collect_images(target)
    if not images:
        print(f"No image files to check in: {target}")
        print("Put Chapter 2 PNG/JPEG files in that folder, or pass a file / folder path.")
        return 0

    pal_set = set(palette)
    print(f"Palette: {palette_path} ({len(palette)} colors)")
    print(f"Target:  {target} ({len(images)} image)")
    print(f"Ignore:  alpha < {ALPHA_CUTOFF}")
    print("Snap:    luma-weighted d = 2*dR^2 + 4*dG^2 + 3*dB^2")
    flags = []
    if args.remove_bg:
        flags.append(f"remove-bg(tol={args.bg_tol})")
    if args.resize:
        flags.append(f"resize({args.resize})")
    if args.hard_alpha:
        flags.append("hard-alpha")
    if args.snap:
        flags.append("snap")
    print("Flags:   " + (", ".join(flags) if flags else "(inspect only)"))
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
    wrote_outputs = bool(args.snap or args.hard_alpha or args.remove_bg or args.resize)

    for src in images:
        try:
            im = Image.open(src)
            im.load()
        except OSError as exc:
            print(f"{src}: cannot read ({exc})")
            continue

        before_fmt = (im.format or src.suffix.lstrip(".")).upper()
        before_size = im.size
        before_mode = im.mode
        work = im.convert("RGBA")
        before_colors = unique_opaque_colors(work)

        if args.remove_bg:
            work = remove_bg(work, args.bg_tol)
        if args.resize:
            work = resize_longest(work, args.resize)
        if args.hard_alpha:
            work = apply_hard_alpha(work)

        prepped_colors = unique_opaque_colors(work)
        outliers, counts, mask = inspect_image(work, pal_set)
        unique_n = len(counts)
        total_outliers += outliers
        all_hex.update(counts)
        if outliers:
            files_with_outliers += 1

        rel = src if target.is_file() else src.relative_to(target)
        print(f"{rel}")
        print(f"  before: {before_fmt} {before_mode} {before_size[0]}x{before_size[1]}  unique opaque {before_colors}")
        print(f"  prepped: PNG RGBA {work.size[0]}x{work.size[1]}  unique opaque {prepped_colors}")
        print(f"  outlier pixels: {outliers}")
        print(f"  unique outlier colors: {unique_n}")
        if counts:
            top = counts.most_common(max(1, args.top))
            listed = ", ".join(f"{hex_of(rgb)} x{n}" for rgb, n in top)
            print(f"  top HEX: {listed}")

        if wrote_outputs:
            backup_file(src, backup_root, target)

        if args.remove_bg or args.resize or args.hard_alpha:
            prep_path = out_path(src, "_prepped.png", out_root, target)
            work.save(prep_path)
            print(f"  prepped: {prep_path}")

        mask_path = out_path(src, "_outliers.png", out_root, target)
        mask.save(mask_path)
        print(f"  mask: {mask_path}")

        if args.snap:
            snapped = snap_image(work, palette)
            snap_path = out_path(src, "_snapped.png", out_root, target)
            snapped.save(snap_path)
            after_colors = unique_opaque_colors(snapped)
            snap_outliers, _, _ = inspect_image(snapped, pal_set)
            print(f"  snapped: {snap_path}")
            print(
                f"  after:  PNG RGBA {snapped.size[0]}x{snapped.size[1]}  "
                f"unique opaque {after_colors}  outliers {snap_outliers}"
            )

        print()

    print("Summary")
    print(f"  files: {len(images)}")
    print(f"  files with outliers: {files_with_outliers}")
    print(f"  outlier pixels: {total_outliers}")
    print(f"  unique outlier colors: {len(all_hex)}")
    if all_hex:
        top = all_hex.most_common(max(1, args.top))
        print("  top HEX: " + ", ".join(f"{hex_of(rgb)} x{n}" for rgb, n in top))
    if wrote_outputs:
        print(f"  backups: {backup_root}")
        print(f"  outputs: {out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
