#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Experimento 111: mostrar el TEXTO OCULTO crudo, continuo, para auditar la lectura."""
import numpy as np, os
from PIL import Image

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
img = np.array(Image.open(os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")).convert("RGB"))
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
rojo=(r>150)&(g<90)&(b<90); fr=np.where(rojo.mean(axis=1)>0.5)[0]
low=img[(fr.max()+1):]
H,W=low.shape[:2]
gray=low.mean(axis=2)

# 1) escala real: comprobar si cada pixel logico esta repetido 3x3
print("== comprobando escala ==")
for K in (1,2,3,4):
    ok=0; tot=0
    for y in range(0,min(H-K,120)):
        for x in range(0,min(W-K,120)):
            tot+=1
            if abs(gray[y,x]-gray[y+K,x])<3 and abs(gray[y,x]-gray[y,x+K])<3: ok+=1
    print(f"  K={K}: {ok/tot:.1%} de coincidencia")

K=3
small=(gray[:H//K*K,:W//K*K].reshape(H//K,K,W//K,K).mean(axis=(1,3))<128)
SH,SW=small.shape
print(f"\nlogico: {SH} x {SW}")

# 2) localizar la banda de texto
rr=small.sum(axis=1)
bands=[];cur=None
for y in range(SH):
    if rr[y]>2:
        cur=[y,y] if cur is None else [cur[0],y]
    else:
        if cur and cur[1]-cur[0]>=3: bands.append(tuple(cur))
        cur=None
if cur and cur[1]-cur[0]>=3: bands.append(tuple(cur))
print("bandas logicas:",bands)

# 3) la banda de texto es la de mas abajo; imprimir CONTINUO 1:1
y0,y1=bands[-1]
sub=small[y0:y1+1]
cols=np.where(sub.sum(axis=0)>0)[0]
x0,x1=cols.min(),cols.max()
print(f"\n== TEXTO CRUDO continuo (y {y0}..{y1}, x {x0}..{x1}) ==")
print("   (1 caracter = 1 pixel logico = 3x3 px reales)\n")
for row in sub[:,x0:x1+1]:
    print(''.join('#' if v else '.' for v in row))
