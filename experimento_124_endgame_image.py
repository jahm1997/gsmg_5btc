#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 124: leer SalPhaselonCosmicDuality.png (imagen del endgame).
Detecta lineas de texto y las renderiza a alta resolucion.
"""
import numpy as np, os
from PIL import Image

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
p=os.path.join(BASE_DIR,"gsmg_repo","SalPhaselonCosmicDuality.png")
arr=np.array(Image.open(p).convert("RGB"))
H,W=arr.shape[:2]
g=arr.mean(axis=2)
dark=g<128
print(f"imagen {W}x{H}  pixeles oscuros={dark.sum()} ({dark.mean():.1%})")

rows=dark.sum(axis=1)
bands=[];cur=None
for y in range(H):
    if rows[y]>0:
        cur=[y,y] if cur is None else [cur[0],y]
    else:
        if cur and cur[1]-cur[0]>=4: bands.append(tuple(cur))
        cur=None
if cur and cur[1]-cur[0]>=4: bands.append(tuple(cur))
print(f"bandas de texto: {len(bands)}")
for i,(a,b) in enumerate(bands):
    cols=np.where(dark[a:b+1].sum(axis=0)>0)[0]
    print(f"  banda {i}: y {a}..{b} (alto {b-a+1})  x {cols.min()}..{cols.max()}")

# render de cada banda (recortada) a 1:1 en trozos de 160 px
for i,(a,b) in enumerate(bands):
    sub=dark[a:b+1]
    cols=np.where(sub.sum(axis=0)>0)[0]
    if len(cols)==0: continue
    x0,x1=cols.min(),cols.max()
    sub=sub[:,x0:x1+1]
    h,w=sub.shape
    print(f"\n===== BANDA {i} (y {a}..{b}, x {x0}..{x1}, {w}x{h}) =====")
    if h>40:
        print("   [alta, se renderiza reducida 2x]")
        step=2
        for r in range(0,h,step):
            line=sub[r:r+step].any(axis=0)
            print(''.join('#' if v else '.' for v in line[::step]))
    else:
        for row in sub:
            print(''.join('#' if v else '.' for v in row))
