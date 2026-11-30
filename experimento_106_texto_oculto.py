#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 106: leer el TEXTO oculto bajo la linea roja de puzzle.png.
Localiza bandas de pixeles oscuros y las renderiza a alta resolucion.
"""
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
print(f"region: {W}x{H} (y {start}..{h-1})")

gray = low.mean(axis=2)
dark = gray < 128
rows = dark.sum(axis=1)
# bandas con al menos 3 px oscuros
bands=[]
cur=None
for y in range(H):
    if rows[y] > 3:
        if cur is None: cur=[y,y]
        else: cur[1]=y
    else:
        if cur and (cur[1]-cur[0]) >= 6:
            bands.append(tuple(cur))
        cur=None
if cur and (cur[1]-cur[0])>=6: bands.append(tuple(cur))
print(f"bandas de texto detectadas: {bands}")

def render(y0,y1,label,width=200):
    sub = dark[y0:y1+1]
    # encontrar columnas con contenido
    cols = np.where(sub.sum(axis=0)>0)[0]
    if len(cols)==0: return
    x0,x1 = cols.min(), cols.max()
    sub = sub[:, x0:x1+1]
    sh, sw = sub.shape
    # reducir a 'width' columnas
    step = max(1, sw//width)
    print(f"\n===== {label}  (y {y0}..{y1} abs {y0+start}..{y1+start}, x {x0}..{x1}) =====")
    for row in sub:
        line = ''.join('#' if row[x] else ' ' for x in range(0,sw,step))
        print(line)

for i,(y0,y1) in enumerate(bands):
    render(y0,y1,f"banda {i}")
