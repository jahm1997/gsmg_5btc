#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prueba: reordenar los 24 caracteres primos de dbbi según la posición espiral
de las 24 celdas de color (15 azules + 9 amarillas), decodificando por separado."""
import json

dbbi = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["dbbi"]

# 24 celdas de color verificadas (fila, col) — 0-indexed
BLUE = [(0,5),(1,2),(1,10),(2,7),(3,4),(4,1),(6,3),(7,0),(8,5),(9,2),(12,1),(13,2),(8,13),(11,8),(13,10)]
YELLOW = [(0,13),(4,9),(5,6),(5,10),(6,11),(7,12),(9,6),(10,7),(12,9)]
assert len(BLUE) == 15 and len(YELLOW) == 9, "conteo de colores"

colored = [(r, c, 'B') for r, c in BLUE] + [(r, c, 'Y') for r, c in YELLOW]

# espiral horaria desde el centro (7,6) sobre 14x14
def spiral_order(rows, cols, cr, cc, clockwise=True):
    pos = [(cr, cc)]
    dirs = [(0,1),(1,0),(0,-1),(-1,0)] if clockwise else [(0,1),(-1,0),(0,-1),(1,0)]
    step = 1; r, c = cr, cc
    while len(pos) < rows*cols:
        for di in range(4):
            dr, dc = dirs[di]
            for _ in range(step):
                r += dr; c += dc
                if 0 <= r < rows and 0 <= c < cols:
                    pos.append((r, c))
            if di % 2 == 1:
                step += 1
    return pos

# también espiral antihoraria
sp_cw = spiral_order(14, 14, 7, 6, clockwise=True)
sp_ccw = spiral_order(14, 14, 7, 6, clockwise=False)

# 24 caracteres primos de dbbi (en orden de primo ascendente)
primes = [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89]
prime_chars = [dbbi[p-1] for p in primes]  # 24 chars

def index_in_spiral(pos, spiral):
    return spiral.index(pos)

for name, spiral in [("horaria (7,6)", sp_cw), ("antihoraria (7,6)", sp_ccw)]:
    print(f"\n===== Espiral {name} =====")
    # ordenar las 24 celdas de color por su índice en la espiral
    ordered = sorted(colored, key=lambda x: index_in_spiral(x[:2], spiral))
    # mapear prime_chars[i] -> ordered[i]
    blue_chars = ''.join(prime_chars[i] for i,(r,c,col) in enumerate(ordered) if col == 'B')
    yellow_chars = ''.join(prime_chars[i] for i,(r,c,col) in enumerate(ordered) if col == 'Y')
    print(f"  orden de celdas (color): {''.join(col for _,_,col in ordered)}")
    print(f"  blue   ({len(blue_chars)}): {blue_chars}")
    print(f"  yellow ({len(yellow_chars)}): {yellow_chars}")

# bloques compuestos (24) en el orden definido por el usuario: [before, 22 entre-primos, after]
primes_blocks_runs = []
for a, b in zip(primes, primes[1:]):
    primes_blocks_runs.append(dbbi[a:b-1])
blocks = [dbbi[:primes[0]-1]] + [x for x in primes_blocks_runs if x] + [dbbi[primes[-1]:]]
blocks = [b for b in blocks if b]  # quitar vacíos
print(f"\nBloques compuestos ({len(blocks)}):")
for i, b in enumerate(blocks):
    print(f"  {i}: '{b}' ({len(b)})")
# longitud total de bloques + primos = 24 + 91? verifico
total_chars = sum(len(b) for b in blocks) + len(prime_chars)
print(f"  total chars (bloques {sum(len(b) for b in blocks)} + primos {len(prime_chars)}) = {total_chars} (debe ser 91)")
