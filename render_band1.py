#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

p = r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\SalPhaselonCosmicDuality.png'
im = Image.open(p).convert("L")
arr = np.array(im)

b1 = arr[7:23, :]
dark_cols = np.where((b1 < 200).sum(axis=0) > 0)[0]
print("Band 1 x-range:", dark_cols.min(), dark_cols.max())

for row in arr[7:23:1, dark_cols.min():dark_cols.max()+1:1]:
    print("".join('#' if v < 160 else ' ' for v in row))

