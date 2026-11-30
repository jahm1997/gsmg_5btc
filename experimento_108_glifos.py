#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Experimento 108: segmentar los glifos del texto oculto y listarlos uno a uno."""
import numpy as np, os
from PIL import Image

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
img = np.array(Image.open(os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")).convert("RGB"))
h,w = img.shape[:2]
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
rojo=(r>150)&(g<90)&(b<90)
filas=np.where(rojo.mean(axis=1)>0.5)[0]
start=(filas.max()+1) if len(filas) else 1047
low=img[start:]; H,W=low.shape[:2]
gray=low.mean(axis=2)

# detectar escala: buscar el primer factor k tal que la imagen sea k-veces repetida
def period_rows(gray):
    rows=(gray<128).sum(axis=1)
    for p in range(2,10):
        m=min(H-p,300)
        if all(abs(rows[i]-rows[i+p])<=1 for i in range(m)):
            return p
    return 1
K=period_rows(gray)
print("escala detectada:",K)
small=(gray[:H//K*K,:W//K*K].reshape(H//K,K,W//K,K).mean(axis=(1,3))<128)
SH,SW=small.shape
print("small:",SH,"x",SW)

# filas con texto
rr=small.sum(axis=1)
bands=[]; cur=None
for y in range(SH):
    if rr[y]>2:
        cur=[y,y] if cur is None else [cur[0],y]
    else:
        if cur and cur[1]-cur[0]>=3: bands.append(tuple(cur))
        cur=None
if cur and cur[1]-cur[0]>=3: bands.append(tuple(cur))
print("bandas:",bands)

def glyphs(y0,y1,label):
    sub=small[y0:y1+1]
    colsum=sub.sum(axis=0)
    # segmentar por columnas vacias
    segs=[]; s=None
    for x in range(SW):
        if colsum[x]>0:
            s=[x,x] if s is None else [s[0],x]
        else:
            if s is not None: segs.append(tuple(s)); s=None
    if s is not None: segs.append(tuple(s))
    print(f"\n##### {label}: y {y0}..{y1}, {len(segs)} glifos")
    for i,(x0,x1) in enumerate(segs):
        g=sub[:,x0:x1+1]
        print(f"--- glifo {i} (x {x0}..{x1}, w={x1-x0+1})")
        for row in g:
            print("   "+''.join('#' if v else '.' for v in row))

for i,(y0,y1) in enumerate(bands):
    glyphs(y0,y1,f"banda {i}")
