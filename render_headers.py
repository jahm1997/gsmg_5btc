#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

p = r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\SalPhaselonCosmicDuality.png'
im = Image.open(p).convert("L")
arr = np.array(im)

def render_ascii(y1, y2, x1=0, x2=None, step_x=2, step_y=2):
    if x2 is None: x2 = arr.shape[1]
    slice_arr = arr[y1:y2:step_y, x1:x2:step_x]
    chars = " #"[::1]
    for row in slice_arr:
        print("".join('#' if val < 160 else ' ' for val in row))

print("=== BAND 1 (y=7..22) ===")
render_ascii(7, 23, 0, 668, step_x=2, step_y=1)

print("\n=== BAND 2 (y=60..83) ===")
render_ascii(60, 84, 0, 668, step_x=2, step_y=1)

print("\n=== BAND 18 (y=350..373) ===")
render_ascii(350, 374, 0, 668, step_x=2, step_y=1)

