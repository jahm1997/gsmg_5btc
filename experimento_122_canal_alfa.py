#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 122: el CANAL ALFA de puzzle.png (RGBA).
 - distribucion de alfa, valores unicos
 - RGB de los pixeles transparentes (imagen oculta clasica)
 - render ASCII de la capa alfa
 - extraccion de datos de la capa alfa
"""
import numpy as np, os
from PIL import Image
from collections import Counter

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
p=os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")
im=Image.open(p)
print("mode:",im.mode,"size:",im.size)
arr=np.array(im.convert("RGBA"))
H,W=arr.shape[:2]
alpha=arr[...,3]
print(f"\nalfa: min={alpha.min()} max={alpha.max()} unicos={len(np.unique(alpha))}")
cnt=Counter(alpha.flatten().tolist())
print("valores de alfa mas comunes:",cnt.most_common(10))

if alpha.min()==alpha.max()==255:
    print("\n>>> ALFA COMPLETAMENTE OPACO: no hay datos en transparencia.")
else:
    print("\n>>> HAY ALFA NO OPACO!")
    trans = alpha < 255
    print(f"pixeles no opacos: {trans.sum()}")
    # RGB de los transparentes
    if trans.sum():
        rgb_t = arr[trans][:,:3]
        print("colores RGB de los pixeles no opacos (top):")
        c2=Counter(map(tuple,rgb_t.tolist()))
        for c,n in c2.most_common(8): print("   ",c,"x",n)
        ys,xs=np.where(trans)
        print(f"bbox de lo no-opaco: x {xs.min()}..{xs.max()}  y {ys.min()}..{ys.max()}")
    # render de la capa alfa reducida
    K=max(1,W//100)
    a2=alpha[::K,::K]
    chars=" .:-=+*#%@"
    print("\n--- alfa (reducido) ---")
    for row in a2:
        print(''.join(chars[min(9,int(v/256*10))] for v in row))

# tambien: RGB donde alfa=0 (imagen oculta bajo transparencia)
z=(alpha==0)
print(f"\npixeles con alfa=0: {z.sum()}")
if z.sum()>0:
    rgbz=arr[z][:,:3]
    c3=Counter(map(tuple,rgbz.tolist()))
    print("colores RGB con alfa=0 (top):",c3.most_common(5))
    if len(c3)>1:
        print(">>> VARIOS colores bajo alfa=0 -> posible imagen oculta")
