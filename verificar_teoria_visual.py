#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verificar la teoría visual: diagonales, espiral Ulam (8k+7), z en pos 64, split 64+64."""
import base64

BLUE = [(0,5),(1,2),(1,10),(2,7),(3,4),(4,1),(6,3),(7,0),(8,5),(9,2),(12,1),(13,2),(8,13),(11,8),(13,10)]
YELLOW = [(0,13),(4,9),(5,6),(5,10),(6,11),(7,12),(9,6),(10,7),(12,9)]

# 1) diagonales
print("=== 1) Estructuras de línea ===")
def diagonals(cells, color):
    # agrupar por c - r (diagonal / pendiente +1) y por c + r (antidiagonal)
    from collections import defaultdict
    d1 = defaultdict(list); d2 = defaultdict(list)
    for r,c in cells:
        d1[c-r].append((r,c)); d2[c+r].append((r,c))
    print(f"{color}:")
    for k in sorted(d1):
        if len(d1[k]) >= 3:
            print(f"  diagonal c-r={k} ({len(d1[k])}): {sorted(d1[k])}")
    for k in sorted(d2):
        if len(d2[k]) >= 3:
            print(f"  antidiagonal c+r={k} ({len(d2[k])}): {sorted(d2[k])}")
diagonals(YELLOW, "Amarillas")
diagonals(BLUE, "Azules")
# rayo azul específico (Δr=-1, Δc=+3)
print("  rayo azul (4,1)->(3,4)->(2,7)->(1,10):", all((r,c) in BLUE for r,c in [(4,1),(3,4),(2,7),(1,10)]))

# 2) Espiral Ulam centrada en (7,6), horaria y antihoraria
print("\n=== 2) Espiral Ulam centrada en (7,6) ===")
def ulam(rows, cols, cr, cc, clockwise):
    pos = [(cr, cc)]
    dirs = [(0,1),(1,0),(0,-1),(-1,0)] if clockwise else [(0,1),(-1,0),(0,-1),(1,0)]
    step=1; r,c=cr,cc
    while len(pos)<rows*cols:
        for di in range(4):
            dr,dc=dirs[di]
            for _ in range(step):
                r+=dr; c+=dc
                if 0<=r<rows and 0<=c<cols: pos.append((r,c))
            if di%2==1: step+=1
    return pos

for name, cw in [("horaria", True), ("antihoraria", False)]:
    sp = ulam(14,14,7,6,cw)
    # número (1-indexado) de cada celda de color
    idx = {p:i+1 for i,p in enumerate(sp)}
    nums = sorted(idx[(r,c)] for r,c in BLUE+YELLOW)
    residues = [n%8 for n in nums]
    print(f"\n  {name}: índices de las 24 celdas de color:")
    print(f"    {nums}")
    print(f"    residuos mod 8: {residues}")
    print(f"    ¿todos iguales? {len(set(residues))==1} -> {set(residues)}")

# 3) split 64+64 y z en posición 64
print("\n=== 3) salph_inner: split 64+64 y z en pos 64 ===")
b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
print(f"  longitud base64: {len(b64)}")
print(f"  primera mitad (64): {b64[:64]}")
print(f"  última char de la 1ª mitad: '{b64[63]}' (posición 64)")
print(f"  segunda mitad (64): {b64[64:]}")
print(f"  'z' en pos 64: {'SÍ' if b64[63]=='z' else 'NO'}")
# 64 = 2^6
print(f"  64 = 2^6 ; 128 = 2^7")
# la 'z' separadora en la sopa
print(f"\n  (En la sopa, las 'z' separadoras están en las posiciones de chunk: dbbi(91)+abba1(104)+faed(570)=765 -> z en 766, etc.)")
