#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

p = r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\SalPhaselonCosmicDuality.png'
im = Image.open(p).convert("L")
arr = np.array(im)

# Threshold: white background (255) vs text/diagram (dark)
# Find rows where there is non-white content
non_white_rows = np.where(arr < 200)[0]
y_min, y_max = non_white_rows.min(), non_white_rows.max()

# Print histogram of dark pixels per row
row_dark_count = (arr < 200).sum(axis=1)
bands = []
in_band = False
start_y = 0
for y in range(arr.shape[0]):
    if row_dark_count[y] > 5:
        if not in_band:
            in_band = True
            start_y = y
    else:
        if in_band:
            in_band = False
            bands.append((start_y, y))
if in_band:
    bands.append((start_y, arr.shape[0]))

print(f"Total bands detected: {len(bands)}")
for i, (y1, y2) in enumerate(bands):
    print(f"Band {i+1}: y = {y1} to {y2} (height {y2-y1})")

