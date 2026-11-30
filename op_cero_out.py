#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Implementar operaciones concretas: #FEFEFE@64, col-major 86/86, zero-out faed/dbbi,
y reproducir el método de decodificación a-i/o -> int -> hex -> ascii."""
import json, hashlib, base64
import numpy as np
from PIL import Image
from Crypto.Cipher import AES

# ---------- 0) verificar #FEFEFE y col-major ----------
img = np.array(Image.open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\puzzle.png").convert("RGB"))
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
rojo = (r>150)&(g<90)&(b<90); fr = np.where(rojo.mean(axis=1)>0.5)[0]
if len(fr): img = img[:fr.min()]
h,w = img.shape[:2]; N=14; ch,cw=h/N,w/N
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)

# celda (7,4) -> buscar pixel FEFEFE
def cell_slice(i,j): return (slice(int(i*ch),int((i+1)*ch)), slice(int(j*cw),int((j+1)*cw)))
fe = (r==254)&(g==254)&(b==254)
found = [(i,j) for i in range(N) for j in range(N) if fe[cell_slice(i,j)].sum()>0]
print(f"#FEFEFE en celdas: {found}")
if found:
    i,j = found[0]
    col_major = j*14 + i + 1
    row_major = i*14 + j + 1
    print(f"  #FEFEFE en ({i},{j}) -> col-major = {col_major}, row-major = {row_major}")

# clasificar celdas
BLUE=[(0,5),(1,2),(1,10),(2,7),(3,4),(4,1),(6,3),(7,0),(8,5),(9,2),(12,1),(13,2),(8,13),(11,8),(13,10)]
YELLOW=[(0,13),(4,9),(5,6),(5,10),(6,11),(7,12),(9,6),(10,7),(12,9)]
colored=set(BLUE+YELLOW)
negro=(r<30)&(g<30)&(b<30)
def is_black(i,j):
    s=cell_slice(i,j); return negro[s].mean()>0.5

# 172 celdas no-coloreadas en COLUMN-major
print("\n=== 172 celdas no-coloreadas en col-major ===")
order=[]
for c in range(N):
    for r in range(N):
        if (r,c) not in colored:
            order.append((r,c))
print(f"  total no-coloreadas: {len(order)}")
bits = ''.join('1' if is_black(r,c) else '0' for r,c in order)  # negro=1, blanco=0
print(f"  bits (negro=1): {bits}")
# posición de #FEFEFE en esta secuencia
if found:
    i,j=found[0]
    pos = order.index((i,j))+1
    print(f"  #FEFEFE en posición {pos} de la secuencia col-major")
# primeros 64 bits -> 8 bytes
first64 = bits[:64]
print(f"  primeros 64 bits: {first64}")
b64 = int(first64,2).to_bytes(8,'big')
print(f"  8 bytes hex: {b64.hex()}  ascii: {b64.decode('utf-8','replace')!r}")

# ---------- 1) reproducir método de decodificación a-i/o ----------
def decode_aio(s):
    m=dict(zip('abcdefghi','123456789')); m['o']='0'
    digits=''.join(m[c] for c in s)
    # decimal -> hex -> ascii
    n=int(digits,10)
    h=hex(n)[2:]
    if len(h)%2: h='0'+h
    asc=bytes.fromhex(h).decode('utf-8','replace')
    return digits, asc

agda="agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
digits, asc = decode_aio(agda)
print(f"\n=== verificación método agda ===")
print(f"  digits: {digits[:40]}...")
print(f"  decimal->hex->ascii: {asc!r}")
print(f"  (esperado: 'lastwordsbeforearchichoice')")

# ---------- 2) zero-out sobre faed y dbbi ----------
dbbi=json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["dbbi"]
faed=json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["faed"]

def zero_out(s, positions):
    chars=list(s)
    for p in positions:
        if 1<=p<=len(chars): chars[p-1]='o'
    return ''.join(chars)

# posiciones a zero-out: 64, 104, y 8k+7 (primos/posiciones de la diagonal)
positions=[]
for k in range(0, 100):
    v=8*k+7
    if v>1000: break
    positions.append(v)
positions += [64, 104]

for name, s in [("dbbi", dbbi), ("faed", faed)]:
    zo = zero_out(s, positions)
    digits, asc = decode_aio(zo)
    print(f"\n=== zero-out {name} (posiciones 64,104,8k+7 -> 'o') ===")
    print(f"  len {len(zo)}")
    print(f"  digits: {digits[:60]}...")
    print(f"  decodificado (decimal->hex->ascii): {asc[:80]!r}")
    # también sha256 del resultado
    print(f"  sha256(ascii): {hashlib.sha256(asc.encode()).hexdigest()[:40]}...")
