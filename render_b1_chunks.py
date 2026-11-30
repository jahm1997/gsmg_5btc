#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

p = r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\SalPhaselonCosmicDuality.png'
im = Image.open(p).convert("L")
arr = np.array(im)

b1 = arr[7:23, :]
# Print in horizontal chunks of 100 pixels
for start_col in range(0, 668, 100):
    end_col = min(668, start_col + 100)
    print(f"\n--- Cols {start_col}..{end_col} ---")
    for row in b1:
        print("".join('#' if v < 160 else ' ' for v in row[start_col:end_col]))

