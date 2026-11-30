#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 105: la region BAJO la linea roja de puzzle.png (y>1061).
'beware that the rabbits nest may contain a whole lot more'.
Render ASCII + colores + busqueda de texto/datos.
"""
import numpy as np, os
from PIL import Image
from collections import Counter

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
path = os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")
img = np.array(Image.open(path).convert("RGB"))
h,w = img.shape[:2]
print(f"imagen: {w}x{h}")

# localizar franja roja
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
rojo=(r>150)&(g<90)&(b<90)
filas=np.where(rojo.mean(axis=1)>0.5)[0]
print(f"filas rojas: {filas.min() if len(filas) else None}..{filas.max() if len(filas) else None}")

start = (filas.max()+1) if len(filas) else 1047
low = img[start:]
print(f"region inferior: y={start}..{h-1}  -> {low.shape[0]}x{low.shape[1]} px")

# colores presentes
flat = low.reshape(-1,3)
cnt = Counter(map(tuple, flat))
print(f"colores distintos: {len(cnt)}")
for c,n in cnt.most_common(12):
    print(f"   {c}  x{n}")

# render ASCII reducido (ancho 96)
TW=96
step = max(1, low.shape[1]//TW)
small = low[::step, ::step]
lum = small.mean(axis=2)
chars = " .:-=+*#%@"
lines=[]
for row in lum:
    lines.append(''.join(chars[min(len(chars)-1, int(v/256*len(chars)))] for v in row))
print("\n--- render ASCII (y>red line) ---")
for ln in lines:
    print(ln)
