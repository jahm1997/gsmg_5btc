#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verificar las estructuras: 13x7 (P13/C13/LSB86), corridas primos/compuestos, 570=6x95."""
import json

dbbi = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["dbbi"]
faed = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["faed"]

# regla: primos {b,c,e,g} -> 1, compuestos -> 0
PRIMES = set('bceg')
def bit(c): return '1' if c in PRIMES else '0'

# 1) dbbi = 91 = 13x7
bits = ''.join(bit(c) for c in dbbi)
blocks = [bits[i*7:(i+1)*7] for i in range(13)]
P_msb = [int(b,2) for b in blocks]
P_lsb = [int(b[::-1],2) for b in blocks]
C_msb = [127 - x for x in P_msb]
C_lsb = [127 - x for x in P_lsb]

print("=== dbbi como 13 bloques de 7 bits (primos=1) ===")
for i in range(13):
    print(f"  blk{i:2d} '{blocks[i]}' MSB={P_msb[i]:3d} LSB={P_lsb[i]:3d} C_MSB={C_msb[i]:3d} C_LSB={C_lsb[i]:3d}")

print(f"\nP_13 (MSB)   = {P_msb}")
print(f"C_13 (MSB)   = {C_msb}")
print(f"P_13_rev(LSB)= {P_lsb}")
print(f"C_13_rev(LSB)= {C_lsb}")
print(f"\n¿P_13 MSB == [53,63,15,31,127,76,40,101,95,63,117,37,123]? {P_msb==[53,63,15,31,127,76,40,101,95,63,117,37,123]}")
print(f"¿P_13_rev empieza en 86? {P_lsb[0]==86}")

# 2) corridas de primos/compuestos
def runs(s):
    if not s: return 0
    cur = 'p' if s[0] in PRIMES else 'c'
    n = 1
    for c in s[1:]:
        t = 'p' if c in PRIMES else 'c'
        if t != cur:
            n += 1; cur = t
    return n

print(f"\n=== corridas ===")
print(f"dbbi: {runs(dbbi)} corridas totales (primos+compuestos)")
# contar corridas de primos y compuestos por separado
def count_runs(s):
    pr=cr=0; prev=None
    for c in s:
        t='p' if c in PRIMES else 'c'
        if t!=prev:
            if t=='p': pr+=1
            else: cr+=1
            prev=t
    return pr, cr
dpr,dcr = count_runs(dbbi); fpr,fcr = count_runs(faed)
print(f"dbbi: {dpr} corridas primas + {dcr} corridas compuestas = {dpr+dcr}")
print(f"faed: {fpr} corridas primas + {fcr} corridas compuestas = {fpr+fcr}")
print(f"¿dbbi 20/20? {dpr==20 and dcr==20}")
print(f"¿faed 141/141? {fpr==141 and fcr==141}")

# 3) 570 = 6x95
print(f"\n=== 570 = 6 x 95? {570==6*95}")
print(f"95 = 86 blancas + 9 amarillas = {86+9}")
print(f"91 = 13 x 7? {91==13*7}")
