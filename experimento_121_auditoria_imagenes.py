#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 121: auditoria de TODAS las imagenes oficiales del repo.
Busca regiones ocultas (fuera del contenido principal), texto, y anomalias.
"""
import numpy as np, os, glob
from PIL import Image
from collections import Counter

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
repo = os.path.join(BASE_DIR,"gsmg_repo")
files = sorted(glob.glob(os.path.join(repo,"*.png"))+glob.glob(os.path.join(repo,"*.jpg")))
print(f"imagenes encontradas: {len(files)}\n")

for f in files:
    name=os.path.basename(f)
    try:
        im=Image.open(f); W,H=im.size
        mode=im.mode
    except Exception as e:
        print(f"{name}: error {e}"); continue
    arr=np.array(im.convert("RGB"))
    print(f"=== {name}  {W}x{H}  mode={mode}  {os.path.getsize(f)} bytes")
    # colores dominantes
    flat=arr.reshape(-1,3)
    cnt=Counter(map(tuple,flat))
    top=cnt.most_common(4)
    print(f"    colores dominantes: "+", ".join(f"{c}x{n}" for c,n in top))
    # filas/columnas completamente uniformes al final (posible zona muerta)
    g=arr.mean(axis=2)
    row_uniform=[abs(g[y].max()-g[y].min())<3 for y in range(H)]
    col_uniform=[abs(g[:,x].max()-g[:,x].min())<3 for x in range(W)]
    # ultima fila con contenido
    last_row=max([y for y in range(H) if not row_uniform[y]] or [-1])
    last_col=max([x for x in range(W) if not col_uniform[x]] or [-1])
    first_row=min([y for y in range(H) if not row_uniform[y]] or [0])
    print(f"    contenido: filas {first_row}..{last_row} de {H}, columnas hasta {last_col} de {W}")
    if last_row < H-30:
        print(f"    *** {H-1-last_row} filas vacias al final (posible zona)")
    if last_col < W-30:
        print(f"    *** {W-1-last_col} columnas vacias a la derecha (posible zona)")
    # detectar bandas de "franja" de color puro (como la linea roja)
    for y in range(H):
        row=arr[y]
        if len(set(map(tuple,row.tolist())))<=2 and not np.all(row[0]==255):
            c=tuple(row[0])
            print(f"    linea de color puro en y={y}: {c}")
            break
    print()
