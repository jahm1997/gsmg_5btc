#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Experimento 107: leer el texto oculto submuestreando 7x (la imagen esta escalada)."""
import numpy as np, os
from PIL import Image

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
img = np.array(Image.open(os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")).convert("RGB"))
h,w = img.shape[:2]
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
rojo=(r>150)&(g<90)&(b<90)
filas=np.where(rojo.mean(axis=1)>0.5)[0]
start = (filas.max()+1) if len(filas) else 1047
low = img[start:]
H,W = low.shape[:2]
gray = low.mean(axis=2)

# detectar el periodo de repeticion en filas
rows = (gray<128).sum(axis=1)
period=None
for p in range(2,12):
    ok = all(abs(rows[i]-rows[i+p])<=2 for i in range(0,min(H-p,200)))
    if ok:
        period=p; break
print(f"periodo de filas detectado: {period}")

K = period or 7
print(f"submuestreando {K}x  -> {H//K} x {W//K}")
small = (gray[:H//K*K, :W//K*K].reshape(H//K,K,W//K,K).mean(axis=(1,3)) < 128)

def show(y0,y1,label):
    sub=small[y0:y1]
    cols=np.where(sub.sum(axis=0)>0)[0]
    if len(cols)==0: return
    x0,x1=cols.min(),cols.max()
    print(f"\n===== {label}  (small y {y0}..{y1}, x {x0}..{x1}) =====")
    for row in sub[:,x0:x1+1]:
        print(''.join('#' if v else '.' for v in row))

# dividir en bandas horizontales
rr = small.sum(axis=1)
bands=[]; cur=None
for y in range(len(rr)):
    if rr[y]>2:
        cur=[y,y] if cur is None else [cur[0],y]
    else:
        if cur and cur[1]-cur[0]>=2: bands.append(tuple(cur))
        cur=None
if cur and cur[1]-cur[0]>=2: bands.append(tuple(cur))
print(f"bandas: {bands}")
for i,(y0,y1) in enumerate(bands):
    show(y0,y1+1,f"banda {i}")
