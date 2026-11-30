#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

p = r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\SalPhaselonCosmicDuality.png'
im = Image.open(p).convert("L")
arr = np.array(im)

title2 = arr[350:374, :]
dark_cols = np.where((title2 < 200).sum(axis=0) > 0)[0]
print("Title 2 x-range:", dark_cols.min(), dark_cols.max())

for row in arr[350:374:1, dark_cols.min():dark_cols.max()+1:1]:
    print("".join('#' if v < 160 else ' ' for v in row))

