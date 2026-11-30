#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Análisis a nivel de PÍXEL de puzzle.png: ¿cuántas celdas tienen color (azul/amarillo)?"""
import numpy as np
from PIL import Image
from collections import Counter

img = np.array(Image.open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\puzzle.png").convert("RGB"))
h, w = img.shape[:2]
print(f"imagen: {w}x{h}")

r, g, b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)

# detectar franja roja (r alto, g/b bajos) para recortar
rojo = (r > 150) & (g < 90) & (b < 90)
filas_rojas = np.where(rojo.mean(axis=1) > 0.5)[0]
if len(filas_rojas):
    print(f"franja roja desde fila {filas_rojas.min()}")
    img = img[:filas_rojas.min()]
    h = img.shape[0]
    r, g, b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)

N = 14
ch, cw = h / N, w / N
print(f"grid recortado: {w}x{h}, celda ~{cw:.1f}x{ch:.1f}")

# condiciones de color
azul   = (r > 30) & (r < 100) & (g > 40) & (g < 110) & (b > 160)
amarillo = (r > 200) & (g > 200) & (b < 100)
negro  = (r < 30) & (g < 30) & (b < 30)
blanco = (r > 200) & (g > 200) & (b > 200)

def cell_mask(i, j):
    y0, y1 = int(i*ch), int((i+1)*ch)
    x0, x1 = int(j*cw), int((j+1)*cw)
    return slice(y0, y1), slice(x0, x1)

print("\nCeldas con píxeles de color (azul/amarillo), por celda:")
total_azul_cells = 0
total_amarillo_cells = 0
for i in range(N):
    row_info = []
    for j in range(N):
        s = cell_mask(i, j)
        na = azul[s].sum()
        ny = amarillo[s].sum()
        if na > 0 or ny > 0:
            kind = 'A' if na > ny else 'Y'
            if na > 0: total_azul_cells += 1
            if ny > 0: total_amarillo_cells += 1
            row_info.append(f"({i},{j}){kind}:{na}/{ny}")
    if row_info:
        print(f"  fila {i}: {' '.join(row_info)}")

print(f"\nTotal celdas con azul: {total_azul_cells}")
print(f"Total celdas con amarillo: {total_amarillo_cells}")
print(f"Total celdas con color: {total_azul_cells + total_amarillo_cells}")

# distribución global de píxeles
print("\nDistribución global de píxeles (clasificación):")
px = {'azul': int(azul.sum()), 'amarillo': int(amarillo.sum()),
      'negro': int(negro.sum()), 'blanco': int(blanco.sum())}
px['otro'] = int((~ (azul|amarillo|negro|blanco)).sum())
for k, v in sorted(px.items(), key=lambda x: -x[1]):
    print(f"  {k}: {v}")
