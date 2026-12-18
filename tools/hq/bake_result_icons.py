"""Bake crisp pixel icons for the end-of-heist result board."""
from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "common" / "ui" / "hud"
N = (0, 0, 0, 0)
K = (30, 18, 14, 255)
G = (247, 210, 106, 255)
G2 = (220, 160, 60, 255)
W = (255, 240, 200, 255)
DIM = (70, 50, 42, 255)
DIM2 = (45, 32, 28, 255)
OK = (120, 200, 100, 255)
OK2 = (70, 140, 70, 255)
BAD = (255, 110, 95, 255)
BAD2 = (180, 60, 50, 255)


def blank(s: int = 16) -> Image.Image:
	return Image.new("RGBA", (s, s), N)


def put(img: Image.Image, pts: dict) -> None:
	px = img.load()
	for (x, y), c in pts.items():
		if 0 <= x < img.width and 0 <= y < img.height:
			px[x, y] = c


def star(filled: bool) -> Image.Image:
	"""16x16 chunky pixel star."""
	img = blank(16)
	# rough star silhouette (classic pixel star)
	mask = [
		"................",
		".......##.......",
		"......####......",
		"......####......",
		"################",
		".##############.",
		"..############..",
		"...##########...",
		"....########....",
		"...##########...",
		"..####....####..",
		".####......####.",
		"###..........###",
		"##............##",
		"#..............#",
		"................",
	]

	def solid(x: int, y: int) -> bool:
		return 0 <= y < 16 and 0 <= x < 16 and mask[y][x] == "#"

	p = {}
	for y, row in enumerate(mask):
		for x, ch in enumerate(row):
			if ch != "#":
				continue
			if filled:
				if y < 5 and x < 9:
					p[x, y] = W
				elif y >= 11 or x <= 1 or x >= 14:
					p[x, y] = G2
				else:
					p[x, y] = G
				for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
					nx, ny = x + dx, y + dy
					if 0 <= nx < 16 and 0 <= ny < 16 and not solid(nx, ny):
						p.setdefault((nx, ny), K)
			else:
				p[x, y] = DIM2
				for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
					nx, ny = x + dx, y + dy
					if 0 <= nx < 16 and 0 <= ny < 16 and not solid(nx, ny):
						p.setdefault((nx, ny), DIM)
	put(img, p)
	return img.resize((32, 32), Image.NEAREST)


def check() -> Image.Image:
	img = blank(16)
	p = {}
	# thick check mark
	pts = [(3, 8), (4, 9), (5, 10), (6, 11), (7, 10), (8, 9), (9, 8), (10, 7), (11, 6), (12, 5)]
	for x, y in pts:
		for ox, oy in ((0, 0), (1, 0), (0, 1), (1, 1)):
			p[x + ox, y + oy] = OK
		p[x, y] = OK2
	put(img, p)
	return img.resize((24, 24), Image.NEAREST)


def cross() -> Image.Image:
	img = blank(16)
	p = {}
	for i in range(4, 12):
		for ox, oy in ((0, 0), (1, 0), (0, 1)):
			p[i + ox, i + oy] = BAD
			p[i + ox, (15 - i) + oy] = BAD
		p[i, i] = BAD2
		p[i, 15 - i] = BAD2
	put(img, p)
	return img.resize((24, 24), Image.NEAREST)


def spark() -> Image.Image:
	"""Tiny sparkle for title."""
	img = blank(8)
	p = {
		(3, 0): G, (4, 0): G,
		(3, 1): W, (4, 1): W,
		(1, 3): G, (2, 3): W, (3, 3): W, (4, 3): W, (5, 3): G,
		(3, 5): W, (4, 5): W,
		(3, 6): G, (4, 6): G,
	}
	put(img, p)
	return img.resize((12, 12), Image.NEAREST)


def main() -> None:
	OUT.mkdir(parents=True, exist_ok=True)
	star(True).save(OUT / "result_star_on.png")
	star(False).save(OUT / "result_star_off.png")
	check().save(OUT / "result_check.png")
	cross().save(OUT / "result_cross.png")
	spark().save(OUT / "result_spark.png")
	print("wrote result pixel icons ->", OUT)


if __name__ == "__main__":
	main()
