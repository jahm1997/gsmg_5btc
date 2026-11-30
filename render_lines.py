#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

p = r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\SalPhaselonCosmicDuality.png'
im = Image.open(p).convert("L")
arr = np.array(im)

# Let's inspect the text under Salphaseion (y=119..320)
# and under Cosmic Duality (y=409..610)
print("--- Text under Salphaseion (first 3 lines) ---")
# Let's inspect line by line
for line_idx, (y1, y2) in enumerate([
    (119, 131), (134, 146), (149, 160)
]):
    print(f"Line {line_idx+1} (y={y1}..{y2}):")
    # print in 2 chunks
    for c_start in (0, 330):
        c_end = min(668, c_start + 338)
        for r in arr[y1:y2:2, c_start:c_end:2]:
            print("".join('#' if v < 160 else ' ' for v in r))
        print()

