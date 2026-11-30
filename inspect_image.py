#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

p = r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\SalPhaselonCosmicDuality.png'
im = Image.open(p)
arr = np.array(im)
print("Shape:", arr.shape)

# Distinct colors
unique_colors = len(np.unique(arr.reshape(-1, 3), axis=0))
print("Unique colors:", unique_colors)

# Check vertical color profile to locate the text bands
# Average brightness per row
row_means = arr.mean(axis=(1, 2))
print("Row means min/max:", row_means.min(), row_means.max())

# Find dark/light alternating horizontal bands
for y in range(0, arr.shape[0], 20):
    row = arr[y, :, :]
    print(f"y={y:3d}: mean={row.mean():.1f}, center pixel={arr[y, arr.shape[1]//2]}")

