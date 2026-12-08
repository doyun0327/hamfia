"""원본 소품 미리보기 시트 (검토용)."""
import sys
from PIL import Image
import props, pal
out = sys.argv[1]; scale = int(sys.argv[2]) if len(sys.argv) > 2 else 2
names = sys.argv[3].split(",") if len(sys.argv) > 3 else list(props.PROPS)
ims = []
for n in names:
    s = props.PROPS[n][0]()
    ims.append(s.image().convert("RGBA"))
maxw = 1400
x = y = 8; rowh = 0; pos = []
for im in ims:
    w, h = im.width * scale, im.height * scale
    if x + w > maxw:
        x = 8; y += rowh + 8; rowh = 0
    pos.append((x, y)); x += w + 8; rowh = max(rowh, h)
sheet = Image.new("RGBA", (maxw, y + rowh + 8), (226, 200, 160, 255))
for im, (px, py) in zip(ims, pos):
    sheet.alpha_composite(im.resize((im.width * scale, im.height * scale), Image.NEAREST), (px, py))
sheet.save(out)
print(sheet.size)
