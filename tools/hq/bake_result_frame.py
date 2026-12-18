"""Bake a 9-slice pixel wood frame for the result board outer border."""
from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "common" / "ui" / "hud" / "result_frame_9.png"

# palette
N = (0, 0, 0, 0)
INK = (30, 18, 14, 255)
DARK = (90, 64, 48, 255)
MID = (169, 120, 70, 255)      # c9a06a-ish
LIT = (210, 170, 110, 255)
FILL = (42, 29, 26, 255)       # panel fill (won't show much with content margins)


def main() -> None:
	# 24x24 9-slice: margins 8px each side
	s = 24
	m = 8
	img = Image.new("RGBA", (s, s), N)
	px = img.load()

	def setp(x: int, y: int, c: tuple) -> None:
		if 0 <= x < s and 0 <= y < s:
			px[x, y] = c

	# fill center (will be stretched)
	for y in range(m, s - m):
		for x in range(m, s - m):
			setp(x, y, FILL)

	# double border ring
	for i in range(s):
		# outer ink
		setp(i, 0, INK)
		setp(i, s - 1, INK)
		setp(0, i, INK)
		setp(s - 1, i, INK)
		# mid wood
		setp(i, 1, MID)
		setp(i, s - 2, MID)
		setp(1, i, MID)
		setp(s - 2, i, MID)
		# inner lit / dark sandwich
		setp(i, 2, LIT)
		setp(i, s - 3, DARK)
		setp(2, i, LIT)
		setp(s - 3, i, DARK)
		# inner ink
		setp(i, 3, INK)
		setp(i, s - 4, INK)
		setp(3, i, INK)
		setp(s - 4, i, INK)

	# corner flourishes (L-notch + rivet) — mockup style
	def corner(ox: int, oy: int, fx: int, fy: int) -> None:
		# step notch outside corner
		setp(ox + fx * 0, oy + fy * 0, INK)
		setp(ox + fx * 1, oy + fy * 0, LIT)
		setp(ox + fx * 0, oy + fy * 1, LIT)
		setp(ox + fx * 2, oy + fy * 0, MID)
		setp(ox + fx * 0, oy + fy * 2, MID)
		# rivet / stud
		setp(ox + fx * 4, oy + fy * 4, INK)
		setp(ox + fx * 5, oy + fy * 4, DARK)
		setp(ox + fx * 4, oy + fy * 5, DARK)
		setp(ox + fx * 5, oy + fy * 5, LIT)
		setp(ox + fx * 4, oy + fy * 4, MID)

	corner(0, 0, 1, 1)
	corner(s - 1, 0, -1, 1)
	corner(0, s - 1, 1, -1)
	corner(s - 1, s - 1, -1, -1)

	# scale 2x for crisp HQ-size borders
	img2 = img.resize((s * 2, s * 2), Image.NEAREST)
	OUT.parent.mkdir(parents=True, exist_ok=True)
	img2.save(OUT)
	print("wrote", OUT, img2.size)


if __name__ == "__main__":
	main()
