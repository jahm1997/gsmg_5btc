#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 147 (terreno nuevo 3): esteganografia LSB en las 6 imagenes.
 - plano LSB de cada canal -> bits -> ASCII (buscar texto)
 - render del plano LSB como imagen (buscar estructura)
"""
import numpy as np, os, glob
from PIL import Image

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
repo=os.path.join(BASE_DIR,"gsmg_repo")
files=sorted(glob.glob(os.path.join(repo,"*.png"))+glob.glob(os.path.join(repo,"*.jpg")))
print(f"imagenes: {len(files)}\n")

for f in files:
    name=os.path.basename(f)
    try:
        im=Image.open(f).convert("RGB")
        arr=np.array(im)
    except Exception as e:
        print(f"{name}: {e}"); continue
    H,W=arr.shape[:2]
    print(f"=== {name} ({W}x{H}) ===")
    for ci,cn in enumerate("RGB"):
        plane=arr[...,ci]&1
        bits=''.join('1' if v else '0' for v in plane.flatten())
        # 1) como ASCII (primeros bytes)
        def bits_ascii(bits):
            return ''.join(chr(int(bits[i:i+8],2)) for i in range(0,len(bits)-7,8) if 32<=int(bits[i:i+8],2)<127)
        asc=bits_ascii(bits)
        # 2) entropia del plano LSB
        ones=plane.sum()
        ratio=ones/plane.size
        print(f"  {cn}: LSB 1s={ratio:.3f}  (aleatorio≈0.5)  primeras 40 letras ASCII: {asc[:40]!r}")
        # si hay algo no-aleatorio, mostrar mas
        if not (0.45<ratio<0.55):
            print(f"     *** LSB NO aleatorio en {cn} ***")
            print(f"     ascii(200): {asc[:200]!r}")
    # LSB combinado RGB intercalado
    inter=[]
    for i in range(min(H*W, 4000)):
        for ci in range(3):
            inter.append('1' if (arr.reshape(-1,3)[i,ci]&1) else '0')
    inter=''.join(inter)
    print(f"  RGB-intercalado ascii(120): {bits_ascii(inter)[:120]!r}")
    print()
