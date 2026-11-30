#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extraer la secuencia de color en 8k+7 (Ulam) y los primos -> yellowblueprimes."""
BLUE = [(0,5),(1,2),(1,10),(2,7),(3,4),(4,1),(6,3),(7,0),(8,5),(9,2),(12,1),(13,2),(8,13),(11,8),(13,10)]
YELLOW = [(0,13),(4,9),(5,6),(5,10),(6,11),(7,12),(9,6),(10,7),(12,9)]

def ulam_ccw(rows, cols, cr, cc):
    pos = [(cr, cc)]
    dirs = [(0,1),(-1,0),(0,-1),(1,0)]  # antihoraria: derecha, arriba, izquierda, abajo
    step=1; r,c=cr,cc
    while len(pos)<rows*cols:
        for di in range(4):
            dr,dc=dirs[di]
            for _ in range(step):
                r+=dr; c+=dc
                if 0<=r<rows and 0<=c<cols: pos.append((r,c))
            if di%2==1: step+=1
    return pos

sp = ulam_ccw(14,14,7,6)
pos_of = {p: i+1 for i,p in enumerate(sp)}  # (r,c) -> numero Ulam 1..196

# color en cada posición 8k+7 (k=0..23)
colors = []
for k in range(24):
    num = 8*k + 7
    # encontrar la celda (r,c) con ese número
    cell = [p for p,n in pos_of.items() if n==num][0]
    c = 'B' if cell in BLUE else ('Y' if cell in YELLOW else '?')
    colors.append(c)

seq = ''.join(colors)
print(f"Secuencia de color en 8k+7 (k=0..23): {seq}")
print(f"  Azules: {seq.count('B')}, Amarillas: {seq.count('Y')}")

def is_prime(n):
    if n<2: return False
    for d in range(2,int(n**0.5)+1):
        if n%d==0: return False
    return True

# primos entre las posiciones 8k+7
print("\nPosiciones 8k+7 (k=0..23) y su primalidad/color:")
primes = []
for k in range(24):
    num = 8*k+7
    p = is_prime(num)
    if p: primes.append(num)
    mark = '★PRIMO' if p else ''
    print(f"  k={k:2d} -> {num:3d} {colors[k]} {mark}")

print(f"\nPrimos entre las posiciones: {primes}")
print(f"Concatenados: {''.join(str(p) for p in primes)}")
# k-values primos (los k donde 8k+7 es primo)
kprimes = [k for k in range(24) if is_prime(8*k+7)]
print(f"k primos: {kprimes}")
print(f"Colores en k primos: {''.join(colors[k] for k in kprimes)}")
# secuencia binaria (B=1, Y=0) de los 24
bits = ''.join('1' if c=='B' else '0' for c in colors)
print(f"\nBinario (B=1,Y=0) en orden k=0..23: {bits} = 0x{int(bits,2):06X}")
# solo las posiciones primas -> binario
prime_bits = ''.join('1' if colors[k]=='B' else '0' for k in kprimes)
print(f"Binario de solo posiciones primas: {prime_bits} = 0x{int(prime_bits,2):X}")
