#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
from PIL import Image
import numpy as np

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
p_img = os.path.join(BASE_DIR, "puzzle.png")
im = Image.open(p_img).convert("RGB")
w, h = im.size
print(f"puzzle.png: {w}x{h}")

# The grid is 14x14. Let's find the tile size and sample the center of each tile.
# 14x14 tiles
cw = w / 14.0
ch = h / 14.0

grid_colors = []
for r in range(14):
    row = []
    for c in range(14):
        # sample center
        x = int((c + 0.5) * cw)
        y = int((r + 0.5) * ch)
        pix = im.getpixel((x, y))
        # classify color: Black, White, Blue, Yellow
        R, G, B = pix
        if R < 50 and G < 50 and B < 50:
            color = 'K' # Black
        elif R > 200 and G > 200 and B > 200:
            color = 'W' # White
        elif B > 150 and R < 100:
            color = 'B' # Blue
        elif R > 200 and G > 200 and B < 100:
            color = 'Y' # Yellow
        else:
            color = '?'
        row.append(color)
    grid_colors.append(row)

print("Matriz 14x14 (K=Black, W=White, B=Blue, Y=Yellow):")
for r, row in enumerate(grid_colors):
    print(f"Row {r:2d}: " + " ".join(row))

# Let's count
from collections import Counter
flat = [c for row in grid_colors for c in row]
counts = Counter(flat)
print("\nConteo de celdas:", counts)

