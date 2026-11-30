#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Computar yellowblueprimes / yinyang desde el tablero 14x14 y los colores reales."""
import numpy as np
from PIL import Image

# ---------- 1) re-extraer las 24 celdas de color ----------
img = np.array(Image.open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\puzzle.png").convert("RGB"))
r, g, b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
rojo = (r > 150) & (g < 90) & (b < 90)
filas_rojas = np.where(rojo.mean(axis=1) > 0.5)[0]
if len(filas_rojas): img = img[:filas_rojas.min()]
h, w = img.shape[:2]
r, g, b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
N = 14; ch, cw = h/N, w/N
azul = (r>30)&(r<100)&(g>40)&(g<110)&(b>160)
amarillo = (r>200)&(g>200)&(b<100)
negro = (r<30)&(g<30)&(b<30)

blue_cells, yellow_cells = [], []
for i in range(N):
    for j in range(N):
        s = (slice(int(i*ch), int((i+1)*ch)), slice(int(j*cw), int((j+1)*cw)))
        na, ny = azul[s].sum(), amarillo[s].sum()
        if na > 5000: blue_cells.append((i,j))
        if ny > 5000: yellow_cells.append((i,j))
print(f"Azules: {len(blue_cells)} -> {sorted(blue_cells)}")
print(f"Amarillos: {len(yellow_cells)} -> {sorted(yellow_cells)}")

# ---------- 2) espiral antihoraria de Phase 0 (da la URL) ----------
def espiral_idx(N):
    """Devuelve dict (r,c)->índice 1..196 en la espiral antihoraria desde (0,0)."""
    idx = {}
    top, bottom, left, right = 0, N-1, 0, N-1
    k = 1
    while top <= bottom and left <= right:
        for i in range(top, bottom+1):        # baja
            idx[(i, left)] = k; k += 1
        left += 1
        for j in range(left, right+1):        # derecha
            idx[(bottom, j)] = k; k += 1
        bottom -= 1
        if left <= right:
            for i in range(bottom, top-1, -1): # sube
                idx[(i, right)] = k; k += 1
            right -= 1
        if top <= bottom:
            for j in range(right, left-1, -1): # izquierda
                idx[(top, j)] = k; k += 1
            top += 1
    return idx

sp = espiral_idx(N)
def is_prime(x):
    if x < 2: return False
    for d in range(2, int(x**0.5)+1):
        if x % d == 0: return False
    return True

# índices espiral de las celdas de color
colored = [(c, 'B') for c in blue_cells] + [(c, 'Y') for c in yellow_cells]
print("\nÍndices espiral (1..196) de cada celda de color:")
for c, col in sorted(colored, key=lambda x: sp[x[0]]):
    print(f"  ({c[0]},{c[1]}) {col} -> índice {sp[c]} {'★PRIMO' if is_prime(sp[c]) else ''}")

primes_colored = sorted(sp[c] for c, col in colored if is_prime(sp[c]))
print(f"\nÍndices PRIMOS entre las celdas de color: {primes_colored}")
print(f"Cantidad: {len(primes_colored)}")

# hipótesis A: concatenación de los índices primos (en orden espiral)
hypA = ''.join(str(x) for x in primes_colored)
print(f"Hipótesis A (concat índices primos): {hypA}")

# hipótesis B: máscara binaria blue=1/yellow=0 en orden espiral
ordered = sorted(colored, key=lambda x: sp[x[0]])
mask = ''.join('1' if col=='B' else '0' for c, col in ordered)
print(f"\nHipótesis B (máscara blue=1/yellow=0 en orden espiral):")
print(f"  24 bits: {mask}")
mask_hex = hex(int(mask,2))[2:].zfill(6)
print(f"  3 bytes: {mask_hex}")
mask_inv = ''.join('0' if col=='B' else '1' for c, col in ordered)
print(f"  invertido: {mask_inv} -> {hex(int(mask_inv,2))[2:].zfill(6)}")

# hipótesis C: hex de colores
print(f"\nHipótesis C: azul=3F48CC amarillo=FFF200 -> '3F48CCFFF200' / 'FFF2003F48CC'")

# ---------- 3) yinyang: patrón 86 negras vs 86 blancas ----------
print("\n=== YINYANG: patrón negro/blanco (172 celdas no-coloreadas) ===")
black_cells = []
white_cells = []
for i in range(N):
    for j in range(N):
        if (i,j) in blue_cells or (i,j) in yellow_cells:
            continue
        s = (slice(int(i*ch), int((i+1)*ch)), slice(int(j*cw), int((j+1)*cw)))
        if negro[s].mean() > 0.5:
            black_cells.append((i,j))
        else:
            white_cells.append((i,j))
print(f"Negras: {len(black_cells)}, Blancas: {len(white_cells)}")
# fila/col sums de negras (como candidato)
def fila_sums(cells):
    sums = [0]*N
    for r,c in cells: sums[r] += 1
    return ''.join(str(x) for x in sums)
def col_sums(cells):
    sums = [0]*N
    for r,c in cells: sums[c] += 1
    return ''.join(str(x) for x in sums)
print(f"Filas negras : {fila_sums(black_cells)}")
print(f"Cols  negras : {col_sums(black_cells)}")
print(f"Filas blancas: {fila_sums(white_cells)}")
print(f"Cols  blancas: {col_sums(white_cells)}")

# visualizar el patrón negro/blanco (para ver si forma un taijitu)
print("\nPatrón (N=negro, .=blanco, a=azul, y=amarillo):")
for i in range(N):
    row = ''
    for j in range(N):
        if (i,j) in blue_cells: row += 'a'
        elif (i,j) in yellow_cells: row += 'y'
        else:
            s = (slice(int(i*ch), int((i+1)*ch)), slice(int(j*cw), int((j+1)*cw)))
            row += 'N' if negro[s].mean() > 0.5 else '.'
    print(f"  {row}")
