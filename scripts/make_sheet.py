"""Build a labeled contact sheet from a list of images.

Usage: python make_sheet.py out.jpg img1.png "Label 1" img2.png "Label 2" ...
Images are resized to a common column width; labels are drawn beneath each cell.
"""
from PIL import Image, ImageDraw, ImageFont
import sys

out = sys.argv[1]
items = sys.argv[2:]
imgs, labels = [], []
for i in range(0, len(items), 2):
    imgs.append(items[i])
    labels.append(items[i + 1])

COL_W = 640
cells = []
for p in imgs:
    im = Image.open(p).convert("RGB")
    r = COL_W / im.width
    im = im.resize((COL_W, int(im.height * r)))
    cells.append(im)

COL_H = max(c.height for c in cells)
LABEL_H = 56
cols = 2 if len(cells) > 4 else 2
rows = (len(cells) + cols - 1) // cols
W = cols * COL_W + (cols + 1) * 16
H = rows * (COL_H + LABEL_H) + (rows + 1) * 16
sheet = Image.new("RGB", (W, H), (24, 24, 28))
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 26)
except Exception:
    font = ImageFont.load_default()

for idx, (cell, label) in enumerate(zip(cells, labels)):
    r, c = divmod(idx, cols)
    x = 16 + c * (COL_W + 16)
    y = 16 + r * (COL_H + LABEL_H + 16)
    sheet.paste(cell, (x, y))
    draw.text((x + 4, y + COL_H + 10), label, fill=(240, 240, 240), font=font)

sheet.save(out, quality=88)
print("sheet saved:", out)
