#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 144: crib-drag corregido para 15 sustituciones INDEPENDIENTES.
 Test: en cada columna, los pares (simbolo -> letra) del crib deben ser biyeccion parcial.
 Violaciones 0 => crib valido.
"""
import base64, hashlib, os, re
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
PW="250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
blob=base64.b64decode(open(os.path.join(BASE_DIR,"ct_phase32.txt"),"rb").read().strip())
salt=blob[8:16]; ct=blob[16:]
def evp(pw,salt,md):
    pw=pw.encode(); dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dt=b"";kv=b""
    while len(kv)<48:
        h=dg()
        if dt: h.update(dt)
        h.update(pw);h.update(salt);dt=h.digest();kv+=dt
    return kv[:32],kv[32:48]
pt=None
for md in ("md5","sha256"):
    k,iv=evp(PW,salt,md)
    d=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
    p=d.update(ct)+d.finalize(); pad=p[-1]
    if 1<=pad<=16 and p[-pad:]==bytes([pad])*pad: p=p[:-pad]
    if b"One for one" in p: pt=p;break
hi=[i for i,b in enumerate(pt) if b>127]
block=pt[hi[0]:hi[-1]+1]
visible=pt[:hi[0]].decode("latin1")
N=len(block); P=15
AZ="ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def violations(crib, off):
    # por columna: simbolo->letra y letra->simbolo deben ser unicos
    maps={j:{} for j in range(P)}
    rev={j:{} for j in range(P)}
    v=0; used=0
    for i,ch in enumerate(crib):
        if ch not in AZ: continue
        pos=off+i
        if pos>=N: break
        j=pos%P; s=block[pos]; used+=1
        if s in maps[j]:
            if maps[j][s]!=ch: v+=1
        else:
            maps[j][s]=ch
        if ch in rev[j]:
            if rev[j][ch]!=s: v+=1
        else:
            rev[j][ch]=s
    return v, used, maps

# cribs
cribs=[("visible_447","".join(c for c in visible.upper() if c in AZ))]
for f in os.listdir(BASE_DIR):
    if not f.endswith(".md"): continue
    t=open(os.path.join(BASE_DIR,f),encoding="utf-8",errors="ignore").read()
    for m in re.findall(r"[A-Za-z][A-Za-z ,.'\"\-]{120,600}", t):
        s="".join(c for c in m.upper() if c in AZ)
        if len(s)>=120: cribs.append((f[:16]+"|"+s[:14], s))
print(f"cribs: {len(cribs)}")

best=[]
for name,crib in cribs:
    L=min(len(crib),500)
    for off in range(0, min(N, 300)):
        v,used,_=violations(crib[:L], off)
        if v==0 and used>200:
            best.append((name,off,used))
            print(f"  *** 0 VIOLACIONES: {name} off={off} chars={used}")
best.sort(key=lambda x:-x[2])
print(f"\ncandidatos con 0 violaciones: {len(best)}")
for b in best[:5]: print("  ",b)
if best:
    name,off,_=best[0]
    crib=None
    for n2,c2 in cribs:
        if n2==name: crib=c2; break
    v,used,maps=violations(crib[:500], off)
    print(f"\nmapeo obtenido en {used} posiciones. Simbolos mapeados por columna:")
    for j in range(P):
        print(f"  col{j:2d}: {len(maps[j])} simbolos -> {''.join(chr(k)+':'+maps[j][k]+' ' for k in list(maps[j])[:8])}")
