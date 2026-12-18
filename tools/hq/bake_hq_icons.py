"""Bake HQ menu pixel icons + hamster face crop for HQ UI."""
from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "assets" / "common" / "ui"
SIZE = 16

# palette (RGBA)
K = (40, 28, 24, 255)       # outline
W = (251, 243, 230, 255)    # cream
S = (180, 140, 90, 255)     # steel / wood mid
M = (120, 90, 70, 255)      # mid brown
G = (247, 210, 106, 255)    # gold
R = (200, 70, 60, 255)      # red accent
B = (90, 140, 200, 255)     # blue steel
C = (160, 110, 70, 255)     # canvas tent
N = (0, 0, 0, 0)


def blank() -> Image.Image:
	return Image.new("RGBA", (SIZE, SIZE), N)


def put(img: Image.Image, pixels: dict[tuple[int, int], tuple]) -> None:
	px = img.load()
	for (x, y), c in pixels.items():
		if 0 <= x < SIZE and 0 <= y < SIZE:
			px[x, y] = c


def icon_swords() -> Image.Image:
	"""Crossed swords for Ops Room."""
	img = blank()
	p = {}
	# blade 1 (\)
	for i in range(2, 14):
		p[i, i] = W
		p[i - 1, i] = B
		p[i, i - 1] = B
	# blade 2 (/)
	for i in range(2, 14):
		x, y = 15 - i, i
		p[x, y] = W
		p[x + 1, y] = B
		p[x, y - 1] = B
	# hilts
	for x, y in [(3, 11), (4, 12), (11, 11), (10, 12), (2, 12), (12, 12)]:
		p[x, y] = R
	for x, y in [(3, 12), (4, 13), (11, 12), (10, 13)]:
		p[x, y] = K
	# outline tips
	p[2, 2] = K
	p[13, 2] = K
	put(img, p)
	return img


def icon_tent() -> Image.Image:
	"""Small tent for Crew Hall (1px inset so button crop doesn't clip peak)."""
	img = blank()
	p = {}
	# tent triangle — leave 1px pad on all sides
	for y in range(4, 13):
		half = y - 3
		x0 = 8 - half
		x1 = 7 + half
		x0 = max(2, x0)
		x1 = min(13, x1)
		for x in range(x0, x1 + 1):
			p[x, y] = C if (x + y) % 2 == 0 else (140, 95, 55, 255)
		p[x0, y] = K
		p[x1, y] = K
	# peak
	p[7, 3] = K
	p[8, 3] = K
	# door
	for y in range(8, 13):
		p[7, y] = K
		p[8, y] = (60, 40, 30, 255)
	# ground
	for x in range(3, 13):
		p[x, 13] = M
	put(img, p)
	return img


def icon_trophy() -> Image.Image:
	"""Golden trophy for Vault."""
	img = blank()
	p = {}
	# cup
	for y in range(3, 9):
		for x in range(5, 11):
			p[x, y] = G
		p[4, y] = K
		p[11, y] = K
	for x in range(5, 11):
		p[x, 2] = K
		p[x, 9] = K
	# handles
	p[3, 4] = G
	p[3, 5] = G
	p[2, 5] = K
	p[12, 4] = G
	p[12, 5] = G
	p[13, 5] = K
	# stem + base
	for y in range(10, 12):
		p[7, y] = G
		p[8, y] = G
	for x in range(4, 12):
		p[x, 12] = G
		p[x, 13] = K
	# shine
	p[6, 4] = W
	put(img, p)
	return img


def icon_gear() -> Image.Image:
	"""Cogwheel for Upgrade Gear."""
	img = blank()
	p = {}
	# teeth around circle
	teeth = [
		(7, 1), (8, 1), (10, 2), (11, 2), (13, 4), (14, 5), (14, 7), (14, 8),
		(13, 10), (11, 12), (10, 13), (8, 14), (7, 14), (5, 13), (4, 12),
		(2, 10), (1, 8), (1, 7), (2, 5), (4, 3), (5, 2),
	]
	for x, y in teeth:
		p[x, y] = M
		p[x, y + 1 if y < 14 else y] = S
	# solid body disc
	for y in range(3, 13):
		for x in range(3, 13):
			dx, dy = x - 7.5, y - 7.5
			if dx * dx + dy * dy <= 22:
				p[x, y] = S
			if 12 <= dx * dx + dy * dy <= 22:
				p[x, y] = M
	# hub hole
	for y in range(6, 10):
		for x in range(6, 10):
			p[x, y] = K
	p[7, 7] = (55, 42, 35, 255)
	p[8, 7] = (55, 42, 35, 255)
	p[7, 8] = (55, 42, 35, 255)
	p[8, 8] = (55, 42, 35, 255)
	# rim highlight
	p[5, 5] = W
	p[6, 4] = W
	put(img, p)
	return img


def icon_seed() -> Image.Image:
	"""Sunflower seed for currency."""
	img = blank()
	p = {}
	for y in range(3, 13):
		for x in range(5, 11):
			p[x, y] = (90, 60, 30, 255)
	for y in range(4, 12):
		p[6, y] = (50, 30, 15, 255)
		p[9, y] = (130, 95, 50, 255)
	p[7, 5] = W
	p[8, 6] = (40, 25, 12, 255)
	for x in range(5, 11):
		p[x, 3] = K
		p[x, 12] = K
	put(img, p)
	return img


def bake_atlas() -> Path:
	icons = [icon_swords(), icon_tent(), icon_trophy(), icon_gear(), icon_seed()]
	atlas = Image.new("RGBA", (SIZE * len(icons), SIZE), N)
	for i, ic in enumerate(icons):
		atlas.paste(ic, (i * SIZE, 0), ic)
	# 2x for crisp HQ buttons while keeping nearest neighbor look
	atlas2 = atlas.resize((atlas.width * 2, atlas.height * 2), Image.NEAREST)
	path = OUT_DIR / "hq_menu_icons.png"
	atlas2.save(path)
	print("wrote", path, atlas2.size)
	return path


def bake_hamster_face() -> Path:
	src = ROOT / "assets" / "common" / "hamster" / "mcp" / "hamster_leader_32.png"
	im = Image.open(src).convert("RGBA")
	# head crop (ears through scarf top)
	face = im.crop((2, 0, 26, 18)).copy()
	# punch near-black background to transparent
	px = face.load()
	for y in range(face.height):
		for x in range(face.width):
			r, g, b, a = px[x, y]
			if a > 0 and r < 18 and g < 18 and b < 18:
				px[x, y] = (0, 0, 0, 0)
	# 여백을 넉넉히 둬서 귀·스카프가 버튼에서 잘리지 않게
	sq = Image.new("RGBA", (28, 28), N)
	sq.paste(face, (2, 3), face)
	out = sq.resize((32, 32), Image.NEAREST)
	path = OUT_DIR / "hq_hamster_face.png"
	out.save(path)
	print("wrote", path, out.size, "bbox", out.getbbox())
	return path


if __name__ == "__main__":
	OUT_DIR.mkdir(parents=True, exist_ok=True)
	bake_atlas()
	bake_hamster_face()
