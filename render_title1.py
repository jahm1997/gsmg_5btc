#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

p = r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\SalPhaselonCosmicDuality.png'
im = Image.open(p).convert("L")
arr = np.array(im)

# Let's save a zoomed ASCII or analyze the two titles:
# Title 1 is at y=60..84. Let's see how wide it is and print it character by character.
title1 = arr[60:84, :]
dark_cols = np.where((title1 < 200).sum(axis=0) > 0)[0]
print("Title 1 x-range:", dark_cols.min(), dark_cols.max())

# Let's print Title 1 nicely
for row in arr[60:84:1, dark_cols.min():dark_cols.max()+1:1]:
    print("".join('#' if v < 160 else ' ' for v in row))

