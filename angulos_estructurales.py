#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ángulos estructurales: dbbi como matriz 7x13 (row/col sums), faed como yin/yang binario."""
import json

bloques = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))
dbbi = bloques["dbbi"]; faed = bloques["faed"]

def a1z26(nums):
    s = ""
    for x in nums:
        if 1 <= x <= 26:
            s += chr(64 + x)
        else:
            s += f"[{x}]"
    return s

print("========== dbbi como matriz 7x13 (row/col sums) ==========")
for mname, m in [("a=1..i=9", dict(zip('abcdefghi','123456789'))),
                 ("a=0..i=8", dict(zip('abcdefghi','012345678')))]:
    vals = [int(m[c]) for c in dbbi]
    # 7 filas x 13 columnas
    rows = [vals[i*13:(i+1)*13] for i in range(7)]
    rsum = [sum(r) for r in rows]
    csum = [sum(rows[j][i] for j in range(7)) for i in range(13)]
    print(f"\n[{mname}]")
    print("  filas (7):", ' '.join(f"{x:2d}" for x in rsum), " -> a1z26:", a1z26(rsum))
    print("  cols  (13):", ' '.join(f"{x:2d}" for x in csum), " -> a1z26:", a1z26(csum))

print("\n========== faed como yin/yang binario (diversas divisiones) ==========")
def try_binary(block, label, zero_set):
    bits = ''.join('0' if c in zero_set else '1' for c in block)
    # alinear a 8 y decodificar
    pad = len(bits) % 8
    for drop in range(8):  # probar distintos offsets
        b2 = bits[drop:]
        txt = ''.join(chr(int(b2[i:i+8], 2)) for i in range(0, len(b2)-7, 8))
        pr = sum(1 for x in txt if x.isprintable())/max(1,len(txt))
        if pr > 0.8 and len(txt) >= 4:
            print(f"  [{label} offset={drop}] ({pr:.0%} imprimible): {txt[:100]!r}")
    # también invertido
    bits_i = ''.join('1' if c in zero_set else '0' for c in block)
    for drop in range(8):
        b2 = bits_i[drop:]
        txt = ''.join(chr(int(b2[i:i+8], 2)) for i in range(0, len(b2)-7, 8))
        pr = sum(1 for x in txt if x.isprintable())/max(1,len(txt))
        if pr > 0.8 and len(txt) >= 4:
            print(f"  [{label} INVERTIDO offset={drop}] ({pr:.0%}): {txt[:100]!r}")

for label, zs in [("a-e=0, f-i=1", set('abcde')),
                  ("a-d=0, e-i=1", set('abcd')),
                  ("a=0, resto=1", set('a')),
                  ("a,b=0, resto=1", set('ab')),
                  ("vocales? a,e,i=0", set('aei')),
                  ("a,c,e,g,i=0", set('acegi'))]:
    try_binary(faed, label, zs)
    try_binary(dbbi, label, zs)

print("\n========== faed como matriz (factorizaciones de 570) con row/col sums ==========")
for rows in [30, 19, 15, 38, 10, 57, 6, 95, 5, 114, 3, 190, 2, 285]:
    cols = 570 // rows
    vals = [int(dict(zip('abcdefghi','123456789'))[c]) for c in faed]
    grid = [vals[i*cols:(i+1)*cols] for i in range(rows)]
    rsum = [sum(r) for r in grid]
    csum = [sum(grid[j][i] for j in range(rows)) for i in range(cols)]
    ra = a1z26(rsum); ca = a1z26(csum)
    # mostrar solo si los sums son plausibles como letras (1-26)
    if all(1 <= x <= 26 for x in rsum):
        print(f"  {rows}x{cols} filas  -> {ra}")
    if all(1 <= x <= 26 for x in csum) and cols <= 26:
        print(f"  {rows}x{cols} columnas -> {ca}")
