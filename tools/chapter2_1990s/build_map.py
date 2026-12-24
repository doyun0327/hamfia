# -*- coding: utf-8 -*-
"""Chapter 2 (1990s video tape room) base map: floor + walls, no props yet.

Colours and structure follow the user's isometric reference: speckled beige
terrazzo hall, two amber-carpet booths on the left with a dim passage between
them, cream walls with a light cream top, brown rim and an orange-brown
baseboard, a short partition on the right. Composition follows chapter 1:
a full 26x19 rectangle with no empty space, every tile is a room, walls are
thin dark-brown strips (cap tiles), interior doorways are open gaps.
Drawn top-down at 32 px per tile with the same wall rules as chapter 1
(tools/house1980/build_map.py): wall cells get a "cap" tile (top surface),
the 3 floor rows under a wall get "face" tiles (96 px wall face), both solid.

python tools/chapter2_1990s/build_map.py
  -> assets/chapter2_1990s/map/tileset.png   (floor + cap + face tiles, 10 columns)
  -> assets/chapter2_1990s/map/shadows.png   (soft wall shadows on the floor)
  -> assets/chapter2_1990s/map/map.json      (chapter-1 format, objects empty)
  -> build/screens/ch2_map_preview.png       (2x preview)
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "chapter2_1990s" / "map"
PREVIEW = ROOT / "build" / "screens" / "ch2_map_preview.png"

T = 32
COLS = 10
MW, MH = 21, 21


def h(s: str) -> tuple[int, int, int, int]:
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


# Palette sampled from the reference.
PAL = {
    # terrazzo hall
    "tz_hi": h("ddd4c2"), "tz": h("cabfac"), "tz_mid": h("b9ad98"), "tz_dk": h("a2957f"), "tz_deep": h("857862"),
    # sunlight on terrazzo
    "sun_hi": h("eee5c8"), "sun": h("e0d6b5"),
    # amber booth carpet
    "cp_hi": h("dcb46a"), "cp": h("d0a457"), "cp_dk": h("b98a40"), "cp_deep": h("9c6f32"),
    # dim passage tile
    "cr_hi": h("948670"), "cr": h("81735a"), "cr_dk": h("6a5d48"),
    # vent / mat metal + rubber
    "mt_hi": h("8f8a7a"), "mt": h("636055"), "mt_dk": h("3d3a33"),
    # walls
    "wl_hi": h("eee7bc"), "wl_lt": h("e7dbaf"), "wl": h("e0d2a9"), "wl_sh": h("cfb98c"),
    "cap_dk": h("5e4030"),
    "rim": h("795d47"), "line": h("4e3424"),
    "bb_hi": h("c47d3e"), "bb": h("a8652f"), "bb_dk": h("7f4721"),
    # dark red-brown wood wainscot (2nd reference)
    "wd_hi": h("a8653f"), "wd": h("935533"), "wd_dk": h("6e3920"),
    # glass + metal frames for the window and the glass entrance door
    "fr_hi": h("c4c6bf"), "fr": h("999788"), "fr_dk": h("5a5a52"),
    "gl_hi": h("e4f2f2"), "gl": h("a9cfd6"), "gl_dk": h("7fa9b4"),
}
BG = h("2b3338")


def new(w=T, hh=T) -> Image.Image:
    return Image.new("RGBA", (w, hh), (0, 0, 0, 0))


def rect(im, x, y, w, hh, c):
    for yy in range(max(0, y), min(im.height, y + hh)):
        for xx in range(max(0, x), min(im.width, x + w)):
            im.putpixel((xx, yy), c)


# ---------------------------------------------------------------- floor tiles
def speckle(im, rng, base, chips):
    for y in range(im.height):
        for x in range(im.width):
            r, c, acc = rng.random(), base, 0.0
            for col, p in chips:
                acc += p
                if r < acc:
                    c = col
                    break
            im.putpixel((x, y), c)


def bevel(im, hi, grout):
    for i in range(T):
        im.putpixel((i, 0), hi); im.putpixel((0, i), hi)
        im.putpixel((i, T - 1), grout); im.putpixel((T - 1, i), grout)


def terrazzo(seed, stain=False):
    rng = random.Random(seed)
    im = new()
    speckle(im, rng, PAL["tz"], [(PAL["tz_hi"], 0.07), (PAL["tz_mid"], 0.05),
                                (PAL["tz_dk"], 0.035), (PAL["tz_deep"], 0.008)])
    if stain:
        cx, cy = rng.randint(11, 20), rng.randint(11, 20)
        rx, ry = rng.randint(7, 10), rng.randint(5, 8)
        for y in range(2, T - 2):
            for x in range(2, T - 2):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if (d < 0.25 or (d < 1.0 and (x + y) % 2 == 0)) and im.getpixel((x, y)) in (PAL["tz"], PAL["tz_hi"]):
                    im.putpixel((x, y), PAL["tz_mid"])
    bevel(im, PAL["tz_hi"], PAL["tz_dk"])
    return im


def sunlit(seed, half=None):
    rng = random.Random(seed)
    im = terrazzo(seed)
    lit = new()
    speckle(lit, rng, PAL["sun"], [(PAL["sun_hi"], 0.12), (PAL["tz"], 0.06), (PAL["tz_mid"], 0.02)])
    bevel(lit, PAL["sun_hi"], PAL["tz_mid"])
    for y in range(T):
        for x in range(T):
            s = x + y
            if half is None or (half == "lr" and s > T - 1) or (half == "ul" and s < T - 1):
                im.putpixel((x, y), lit.getpixel((x, y)))
            elif half and s == T - 1 and x % 2 == 0:
                im.putpixel((x, y), PAL["sun"])
    return im


def carpet(seed):
    rng = random.Random(seed)
    im = new()
    speckle(im, rng, PAL["cp"], [(PAL["cp_hi"], 0.05), (PAL["cp_dk"], 0.05), (PAL["cp_deep"], 0.006)])
    for y in range(1, T, 4):
        for x in range(T):
            if (x + y // 4) % 3 == 0 and im.getpixel((x, y)) == PAL["cp"]:
                im.putpixel((x, y), PAL["cp_dk"])
    return im


def passage(seed):
    rng = random.Random(seed)
    im = new()
    speckle(im, rng, PAL["cr"], [(PAL["cr_hi"], 0.08), (PAL["cr_dk"], 0.10)])
    bevel(im, PAL["cr_hi"], PAL["cr_dk"])
    return im


def vent(seed):
    im = terrazzo(seed)
    x0, y0, w, hh = 5, 8, 22, 16
    for y in range(y0, y0 + hh):
        for x in range(x0, x0 + w):
            if x in (x0, x0 + w - 1) or y in (y0, y0 + hh - 1):
                c = PAL["mt_hi"] if (x == x0 or y == y0) else PAL["mt_dk"]
            else:
                c = PAL["mt_dk"] if (y - y0) % 3 else PAL["mt"]
                if (y - y0) % 3 == 0 and x == x0 + 1:
                    c = PAL["mt_hi"]
            im.putpixel((x, y), c)
    rect(im, x0 + 1, y0 + hh, w, 1, PAL["tz_mid"])
    rect(im, x0 + w, y0 + 1, 1, hh - 1, PAL["tz_mid"])
    return im


def mat(side):
    im = terrazzo(900 + (side == "r"))
    xa, xb = (3, T - 1) if side == "l" else (0, T - 4)
    for y in range(4, T - 3):
        for x in range(xa, xb + 1):
            if y in (4, T - 4) or (side == "l" and x == xa) or (side == "r" and x == xb):
                c = PAL["mt_hi"] if y == 4 or (side == "l" and x == xa) else PAL["mt"]
            else:
                c = PAL["mt"] if x % 3 else PAL["mt_dk"]
            im.putpixel((x, y), c)
    rect(im, xa + 1, T - 3, xb - xa + 1, 1, PAL["tz_mid"])
    return im


FLOORS = [
    ("terrazzo_a", lambda: terrazzo(11)), ("terrazzo_b", lambda: terrazzo(12)), ("terrazzo_c", lambda: terrazzo(13)),
    ("terrazzo_stain_a", lambda: terrazzo(21, True)), ("terrazzo_stain_b", lambda: terrazzo(22, True)),
    ("sun", lambda: sunlit(31)), ("sun_edge_lr", lambda: sunlit(32, "lr")), ("sun_edge_ul", lambda: sunlit(33, "ul")),
    ("carpet_a", lambda: carpet(41)), ("carpet_b", lambda: carpet(42)),
    ("passage_a", lambda: passage(51)), ("passage_b", lambda: passage(52)),
    ("vent", lambda: vent(61)), ("mat_l", lambda: mat("l")), ("mat_r", lambda: mat("r")),
]


# ----------------------------------------------------------------- wall tiles
def cap_tile(mask):
    """Wall top (like chapter 1): dark brown with fine grain lines and a lighter
    rim on every side that meets floor. mask bits: 1 above, 2 right, 4 below, 8 left."""
    t = new()
    rect(t, 0, 0, T, T, PAL["line"])
    for y in range(2, T, 6):
        rect(t, 0, y, T, 1, PAL["cap_dk"])
    for bit, r in ((1, (0, 0, T, 3)), (4, (0, T - 3, T, 3)), (8, (0, 0, 3, T)), (2, (T - 3, 0, 3, T))):
        if mask & bit:
            rect(t, *r, PAL["rim"])
    return t


def face_strip():
    """96 px wall face (2nd reference): cream pinstripe wallpaper on top,
    dark rail, red-brown grooved wood wainscot, dark baseboard."""
    s = new(T, 96)
    rect(s, 0, 0, T, 96, PAL["wl"])
    rect(s, 0, 0, T, 1, PAL["line"])
    rect(s, 0, 1, T, 2, PAL["wl_hi"])
    for x in range(0, T, 8):                  # pinstripe wallpaper
        rect(s, x + 2, 3, 2, 49, PAL["wl_lt"])
        rect(s, x + 6, 3, 1, 49, PAL["wl_sh"])
    rect(s, 0, 50, T, 2, PAL["wl_sh"])        # shade under the rail
    rect(s, 0, 52, T, 1, PAL["line"])         # rail
    rect(s, 0, 53, T, 2, PAL["wd_hi"])
    rect(s, 0, 55, T, 2, PAL["wd_dk"])
    rect(s, 0, 57, T, 31, PAL["wd"])          # wood wainscot, grooves every 4 px
    for x in range(0, T, 4):
        rect(s, x, 57, 1, 31, PAL["wd_dk"])
        rect(s, x + 1, 57, 1, 31, PAL["wd_hi"])
    rect(s, 0, 88, T, 1, PAL["line"])         # baseboard
    rect(s, 0, 89, T, 5, PAL["bb_dk"])
    rect(s, 0, 89, T, 1, PAL["bb"])
    rect(s, 0, 94, T, 2, PAL["line"])
    return s


ENDS = ["", "l", "r", "lr"]


def face_tiles(end):
    s = face_strip()
    if "l" in end:
        rect(s, 0, 0, 1, 96, PAL["line"]); rect(s, 1, 1, 2, 51, PAL["wl_sh"])
    if "r" in end:
        rect(s, T - 1, 0, 1, 96, PAL["line"]); rect(s, T - 3, 1, 2, 51, PAL["wl_sh"])
    return [s.crop((0, k * T, T, (k + 1) * T)) for k in range(3)]


# --------------------------------------------------------------------- layout
ROOMS = {  # name: (x0, y0, x1, y1) floor rect in tiles, label, floor kind (2nd reference layout)
    "booth_a": ((1, 1, 7, 9), "Booth A", "carpet"),
    "booth_b": ((1, 11, 7, 19), "Booth B", "carpet"),
    "hall": ((9, 1, 19, 19), "Rental hall", "terrazzo"),
}
DOORS = [  # 2-tile doorways in the x=8 wall between each booth and the hall (open, no wall face)
    {"rect_tiles": [8, 5, 8, 6], "room": "booth_a"},
    {"rect_tiles": [8, 15, 8, 16], "room": "booth_b"},
]
PARTITIONS = []
VENTS = []
WINDOW = (3, 1)       # tile of the window's left edge on booth A's top wall face
GLASS_DOOR = (14, 1)  # tile of the glass entrance door's left edge on the hall's top wall face


def window_sprite():
    """2-tile wide sliding window: metal frame, two panes, light streaks."""
    w, hh = 56, 30
    im = new(w, hh)
    rect(im, 0, 0, w, hh, PAL["fr_dk"])
    rect(im, 1, 1, w - 2, hh - 2, PAL["fr"])
    rect(im, 1, 1, w - 2, 1, PAL["fr_hi"])
    for x0 in (4, w // 2 + 1):
        rect(im, x0, 4, w // 2 - 5, hh - 8, PAL["gl"])
        rect(im, x0, 4, w // 2 - 5, 1, PAL["fr_dk"])
        for k in range(6):  # diagonal glare
            im.putpixel((x0 + 3 + k, 5 + hh - 10 - k), PAL["gl_hi"])
            im.putpixel((x0 + 6 + k, 5 + hh - 10 - k), PAL["gl_hi"])
        rect(im, x0, hh - 5, w // 2 - 5, 1, PAL["gl_dk"])
    rect(im, w // 2 - 1, 2, 2, hh - 4, PAL["fr_dk"])
    rect(im, w // 2 - 4, hh // 2 - 2, 1, 4, PAL["fr_dk"])
    rect(im, 0, hh - 1, w, 1, PAL["line"])
    return im


def glass_door_sprite():
    """Double glass entrance door, standing on the baseboard (3 tiles wide band, 84 px tall)."""
    w, hh = 72, 86
    im = new(w, hh)
    rect(im, 0, 0, w, hh, PAL["fr_dk"])
    rect(im, 2, 2, w - 4, hh - 2, PAL["fr"])
    rect(im, 2, 2, w - 4, 1, PAL["fr_hi"])
    half = (w - 4) // 2
    for x0 in (2, 2 + half):
        rect(im, x0 + 3, 5, half - 6, hh - 12, PAL["gl"])
        rect(im, x0 + 3, 5, half - 6, 1, PAL["fr_dk"])
        rect(im, x0 + 3, hh - 8, half - 6, 1, PAL["gl_dk"])
        for k in range(18):  # glare streaks
            y = 10 + hh - 30 - k * 3 // 2
            if 6 <= y < hh - 9:
                im.putpixel((x0 + 6 + k // 2, y), PAL["gl_hi"])
                im.putpixel((x0 + 9 + k // 2, y), PAL["gl_hi"])
    rect(im, 2 + half - 1, 2, 2, hh - 2, PAL["fr_dk"])          # centre seam
    rect(im, 2 + half - 5, 40, 2, 12, PAL["fr_dk"])             # handles
    rect(im, 2 + half + 3, 40, 2, 12, PAL["fr_dk"])
    rect(im, 2 + half - 5, 40, 1, 12, PAL["fr_hi"])
    rect(im, 2 + half + 3, 40, 1, 12, PAL["fr_hi"])
    return im


def build_grid():
    g = [["#"] * MW for _ in range(MH)]
    for name, ((x0, y0, x1, y1), _, _) in ROOMS.items():
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = name
    for x0, y0, x1, y1 in PARTITIONS:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = "#"
    for d in DOORS:
        x0, y0, x1, y1 = d["rect_tiles"]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = d["room"]
    # walls with no floor around them (8 neighbours) become void: thin walls, dark outside.
    void = []
    for y in range(MH):
        for x in range(MW):
            if g[y][x] == "#" and not any(
                0 <= x + dx < MW and 0 <= y + dy < MH and g[y + dy][x + dx] not in ("#", "V")
                for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                void.append((x, y))
    for x, y in void:
        g[y][x] = "V"
    return g


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)

    tiles, ids = [], {}
    for name, f in FLOORS:
        ids[("floor", name)] = len(tiles); tiles.append(f())
    for m in range(16):
        ids[("cap", m)] = len(tiles); tiles.append(cap_tile(m))
    for e in ENDS:
        for k, t in enumerate(face_tiles(e)):
            ids[("face", e, k)] = len(tiles); tiles.append(t)
    rows = (len(tiles) + COLS - 1) // COLS
    sheet = new(COLS * T, rows * T)
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % COLS) * T, (i // COLS) * T))
    sheet.save(OUT / "tileset.png")

    g = build_grid()
    kind = {n: k for n, (_, _, k) in ROOMS.items()}
    kind.update({"booth_a": "carpet", "booth_b": "carpet"})

    def wall(x, y):
        return not (0 <= x < MW and 0 <= y < MH) or g[y][x] in ("#", "V")

    def cap(x, y):
        return not (0 <= x < MW and 0 <= y < MH) or g[y][x] == "#"

    def face_index(x, y):
        for k in range(1, 4):
            if wall(x, y - k):
                return k - 1
        return None

    door_cells = {(x, y) for d in DOORS for x in range(d["rect_tiles"][0], d["rect_tiles"][2] + 1)
                  for y in range(d["rect_tiles"][1], d["rect_tiles"][3] + 1)}
    rng = random.Random(2)
    floor = [[-1] * MW for _ in range(MH)]
    walls = [[-1] * MW for _ in range(MH)]
    coll = [[0] * MW for _ in range(MH)]
    for y in range(MH):
        for x in range(MW):
            if 0 <= x < MW and g[y][x] == "V":
                coll[y][x] = 1
                continue
            if wall(x, y):
                m = 0
                for bit, (dx, dy) in ((1, (0, -1)), (2, (1, 0)), (4, (0, 1)), (8, (-1, 0))):
                    if not cap(x + dx, y + dy):
                        m |= bit
                walls[y][x] = ids[("cap", m)]
                coll[y][x] = 1
                continue
            k = kind[g[y][x]]
            if k == "carpet":
                name = "carpet_" + rng.choice("ab")
            elif k == "passage":
                name = "passage_" + rng.choice("ab")
            else:
                name = "terrazzo_" + ("stain_" + rng.choice("ab") if rng.random() < 0.05 else rng.choice("abc"))
            floor[y][x] = ids[("floor", name)]
            fi = None if (x, y) in door_cells else face_index(x, y)
            if fi is not None:
                def is_face(xx):
                    return not wall(xx, y) and face_index(xx, y) is not None
                end = ("l" if not wall(x - 1, y) and not is_face(x - 1) else "") + \
                      ("r" if not wall(x + 1, y) and not is_face(x + 1) else "")
                walls[y][x] = ids[("face", end, fi)]
                coll[y][x] = 1

    # sunlight from the window on the top wall (x 16..18): one diagonal beam falling down-left.
    for y in range(4, 9):
        for x in range(9, MW):
            if wall(x, y) or kind.get(g[y][x]) != "terrazzo" or walls[y][x] >= 0:
                continue
            s = x + y
            if 17 <= s <= 20:
                floor[y][x] = ids[("floor", "sun")]
            elif s == 16:
                floor[y][x] = ids[("floor", "sun_edge_lr")]
            elif s == 21:
                floor[y][x] = ids[("floor", "sun_edge_ul")]
    for x, y in VENTS:
        floor[y][x] = ids[("floor", "vent")]

    # wall decor props: window on booth A's wall, glass entrance door on the hall's wall
    (OUT / "props").mkdir(exist_ok=True)
    win, gd = window_sprite(), glass_door_sprite()
    win.save(OUT / "props" / "ch2_window.png")
    gd.save(OUT / "props" / "ch2_glass_door.png")
    objects = []
    face_bottom = 4 * T - 2  # wall face covers rows 1..3; props stand on the baseboard line
    for oid, spr, im, (tx, ty), y, room in (
        ("w_window1", "props/ch2_window.png", win, WINDOW, WINDOW[1] * T + 14, "booth_a"),
        ("w_glassdoor1", "props/ch2_glass_door.png", gd, GLASS_DOOR, face_bottom - gd.height, "hall"),
    ):
        x = tx * T + (2 * T - im.width) // 2
        objects.append({"id": oid, "sprite": spr, "x": x, "y": y, "w": im.width, "h": im.height, "scale": 1.0,
                        "layer": "wall_decor", "kind": "wall", "sort_y": y + im.height, "collision": [],
                        "walk_under": False, "room": room})
    phone_path = OUT / "props" / "desk_phone.png"
    if phone_path.exists():
        phone = Image.open(phone_path)
        objects.append({"id": "d_deskphone1", "sprite": "props/desk_phone.png",
                        "x": 490, "y": 220, "w": phone.width, "h": phone.height, "scale": 1.0,
                        "layer": "objects", "kind": "furniture", "sort_y": 220 + phone.height,
                        "collision": [[568, 350, 84, 16]], "walk_under": False, "room": "hall"})
    boxes_path = OUT / "props" / "cardboard_boxes.png"
    if boxes_path.exists():
        boxes = Image.open(boxes_path)
        bx, by = 300, 410
        objects.append({"id": "d_boxes1", "sprite": "props/cardboard_boxes.png",
                        "x": bx, "y": by, "w": boxes.width, "h": boxes.height, "scale": 1.0,
                        "layer": "objects", "kind": "furniture", "sort_y": by + boxes.height,
                        "collision": [[bx + 12, by + boxes.height - 22, boxes.width - 24, 16]],
                        "walk_under": False, "room": "hall"})
    cabinet_path = OUT / "props" / "drawer_cabinet.png"
    if cabinet_path.exists():
        cabinet = Image.open(cabinet_path)
        cx, cy = 296, 176
        objects.append({"id": "d_cabinet1", "sprite": "props/drawer_cabinet.png",
                        "x": cx, "y": cy, "w": cabinet.width, "h": cabinet.height, "scale": 1.0,
                        "layer": "objects", "kind": "furniture", "sort_y": cy + cabinet.height,
                        "collision": [[cx + 48, cy + cabinet.height - 18, cabinet.width - 64, 14]],
                        "walk_under": False, "room": "hall"})
    table_path = OUT / "props" / "side_table.png"
    if table_path.exists():
        table = Image.open(table_path)
        tx, ty = 486, 400
        objects.append({"id": "d_side_table1", "sprite": "props/side_table.png",
                        "x": tx, "y": ty, "w": table.width, "h": table.height, "scale": 1.0,
                        "layer": "objects", "kind": "furniture", "sort_y": ty + table.height,
                        "collision": [[tx + 40, ty + table.height - 16, table.width - 56, 12]],
                        "walk_under": False, "room": "hall"})
    # booth end shelves: closed art, swapped to *_open when searched
    for oid, spr, x, y, room in (
        ("d_shelf_new", "vhs_shelf_new.png", 54, 100, "booth_a"),
        ("d_shelf_hongkong", "vhs_shelf_hongkong.png", 50, 404, "booth_b"),
    ):
        shelf_path = OUT / "props" / spr
        if shelf_path.exists():
            shelf = Image.open(shelf_path)
            objects.append({"id": oid, "sprite": "props/" + spr,
                            "x": x, "y": y, "w": shelf.width, "h": shelf.height, "scale": 1.0,
                            "layer": "objects", "kind": "furniture", "sort_y": y + shelf.height,
                            "collision": [[x + 8, y + shelf.height - 16, max(12, shelf.width - 16), 12]],
                            "walk_under": False, "room": room})
    # hall bulletin board: intact sheet, swapped to the torn sheet when searched
    board_path = OUT / "props" / "bulletin_board.png"
    if board_path.exists():
        board = Image.open(board_path)
        bx, by = 296, 30
        objects.append({"id": "d_bulletin1", "sprite": "props/bulletin_board.png",
                        "x": bx, "y": by, "w": board.width, "h": board.height, "scale": 1.0,
                        "layer": "objects", "kind": "furniture", "sort_y": by + board.height,
                        "collision": [], "walk_under": False, "room": "hall"})

    # soft shadows: below wall faces / caps and to the right of vertical walls.
    sh = Image.new("RGBA", (MW * T, MH * T), (0, 0, 0, 0))
    dark = [(0, 0, 0, 70), (0, 0, 0, 45), (0, 0, 0, 22)]
    for y in range(MH):
        for x in range(MW):
            if coll[y][x]:
                continue
            if y > 0 and coll[y - 1][x]:
                for i, c in enumerate(dark):
                    rect(sh, x * T, y * T + i * 2, T, 2, c)
            if x > 0 and cap(x - 1, y):
                for i, c in enumerate(dark):
                    rect(sh, x * T + i * 2, y * T, 2, T, c)
    sh.save(OUT / "shadows.png")

    hall = ROOMS["hall"][0]
    data = {
        "name": "video_1990",
        "label": "1990s video tape room (Chapter 2)",
        "asset_dir": "res://assets/chapter2_1990s/map/",
        "tile_size": T, "width": MW, "height": MH,
        "tileset": {"image": "tileset.png", "columns": COLS, "count": len(tiles)},
        "layers": {"floor": floor, "walls": walls},
        "shadows": "shadows.png",
        "collision_tiles": coll,
        "rooms": {n: {"label": lbl, "zone": n, "rect_tiles": list(r), "floor": k}
                  for n, (r, lbl, k) in ROOMS.items()},
        "zones": {"booth_a": "Booth A", "booth_b": "Booth B", "hall": "Rental hall"},
        "doors": DOORS,
        "cap_tiles": {"h": ids[("cap", 1 | 4)], "v": ids[("cap", 2 | 8)]},
        # placeholder exit / spawn near the bottom-right exit (the exit door prop comes later)
        "exit_rect": [17 * T, 18 * T, 2 * T, 2 * T],
        "spawn": [18 * T, 18 * T + 16],
        "hide_spots": [], "patrol": [],
        "draw_order": ["floor", "walls", "wall_decor", "rugs", "shadows", "objects(sort_y)"],
        "objects": objects,
    }
    (OUT / "map.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # preview: floor -> shadows -> walls on the dark background
    img = Image.new("RGBA", (MW * T, MH * T), BG)
    for layer in (floor,):
        for y in range(MH):
            for x in range(MW):
                if layer[y][x] >= 0:
                    img.alpha_composite(tiles[layer[y][x]], (x * T, y * T))
    img.alpha_composite(sh)
    for y in range(MH):
        for x in range(MW):
            if walls[y][x] >= 0:
                img.alpha_composite(tiles[walls[y][x]], (x * T, y * T))
    for o in objects:
        sprite = Image.open(OUT / o["sprite"]).convert("RGBA")
        img.alpha_composite(sprite, (o["x"], o["y"]))
    img.resize((img.width * 2, img.height * 2), Image.NEAREST).save(PREVIEW)

    used = set()
    for t in tiles:
        used |= {p for p in t.getdata() if p[3]}
    print(f"tiles={len(tiles)} colours={len(used)} map={MW}x{MH}")


if __name__ == "__main__":
    main()
