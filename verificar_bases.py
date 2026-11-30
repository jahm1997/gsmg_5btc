#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verificación independiente: colores reales de puzzle.png + posiciones primas de dbbi."""
import json
import numpy as np
from PIL import Image
from collections import Counter

# ---------- 1) Colores reales de puzzle.png ----------
img = np.array(Image.open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\puzzle.png").convert("RGB"))
h, w = img.shape[:2]
print(f"puzzle.png: {w}x{h}")

N = 14
ch, cw = h / N, w / N

# color dominante por celda (muestreo centro 60%)
def cell_color(i, j):
    y0, y1 = int((i+0.2)*ch), int((i+0.8)*ch)
    x0, x1 = int((j+0.2)*cw), int((j+0.8)*cw)
    px = img[y0:y1, x0:x1].reshape(-1, 3)
    # redondear a colores canónicos
    c = Counter(map(tuple, px))
    return c.most_common(1)[0][0]

grid = [[cell_color(i, j) for j in range(N)] for i in range(N)]
print("\nColores únicos en el grid (muestreo por celda):")
allc = Counter()
for row in grid:
    for c in row:
        allc[c] += 1
for c, n in allc.most_common():
    print(f"  {c}  x{n}")

# posiciones de celdas NO negro/blanco (de color)
colored = []
for i in range(N):
    for j in range(N):
        r, g, b = grid[i][j]
        # "color" = no es negro ni blanco puro (canales no monocromos)
        if not (r == g == b):
            colored.append((i, j, grid[i][j]))
print(f"\nCeldas con color (no monocromas): {len(colored)}")
# clasificar azul (b dominante) vs amarillo (r,g altos, b bajo)
blues, yellows = [], []
for i, j, c in colored:
    r, g, b = c
    if b > 150 and r < 120:
        blues.append((i, j, c))
    else:
        yellows.append((i, j, c))
print(f"  Azules: {len(blues)}")
for x in blues: print(f"    ({x[0]},{x[1]}) {x[2]}")
print(f"  Amarillos: {len(yellows)}")
for x in yellows: print(f"    ({x[0]},{x[1]}) {x[2]}")

# ---------- 2) dbbi: posiciones primas y bloques compuestos ----------
bloques = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))
dbbi = bloques["dbbi"]
print(f"\n========== dbbi ({len(dbbi)}) ==========")
print("dbbi:", dbbi)

def is_prime(n):
    if n < 2: return False
    for d in range(2, int(n**0.5)+1):
        if n % d == 0: return False
    return True

primes = [i for i in range(1, 92) if is_prime(i)]
print(f"\nPrimos en 1..91: {len(primes)} -> {primes}")
# caracteres en posiciones primas (1-indexed)
prime_chars = ''.join(dbbi[p-1] for p in primes)
print(f"Caracteres en posiciones primas: {prime_chars}")

# bloques compuestos entre primos (runs de no-primos entre primos consecutivos)
blocks = []
for a, b in zip(primes, primes[1:]):
    run = dbbi[a:b-1]  # índices a+1 .. b-1 (1-indexed -> 0-indexed)
    blocks.append(run)
# también el bloque antes del primer primo (índice 1) y después del último (90,91)
before = dbbi[:primes[0]-1]
after = dbbi[primes[-1]:]
print(f"\nBloque antes del primer primo (idx 1): '{before}' (len {len(before)})")
print(f"Bloques entre primos consecutivos ({len(blocks)}):")
lens = []
for i, blk in enumerate(blocks):
    lens.append(len(blk))
    print(f"  {primes[i]}-{primes[i+1]}: '{blk}' (len {len(blk)})")
print(f"Bloque después del último primo (90,91): '{after}' (len {len(after)})")
print(f"\nLongitudes de bloques entre primos: {lens}")
