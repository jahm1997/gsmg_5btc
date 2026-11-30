#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 139: CRIB-DRAG con consistencia lineal (union-find con potenciales).
 Modelo: A[letra] + k[col] = C  (mod 26)  =>  A[letra] - B[col] = C  con B=-k.
 Si el crib es correcto, el sistema es consistente -> se resuelve y se decodifica todo.
 Cribs: texto plano visible de la fase 3.2 + frases largas de los docs.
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
start=hi[0]
block=pt[hi[0]:hi[-1]+1]
visible=pt[:start].decode("latin1")
N=len(block); P=15
# alfabeto: simbolos ordenados por byte
syms=sorted(set(block)); sidx={s:i for i,s in enumerate(syms)}
C=[sidx[b] for b in block]
AZ="ABCDEFGHIJKLMNOPQRSTUVWXYZ"; LI={c:i for i,c in enumerate(AZ)}

class DSU:
    def __init__(s,n): s.p=list(range(n)); s.w=[0]*n
    def find(s,x):
        if s.p[x]==x: return x,0
        r,acc=s.find(s.p[x])
        s.w[x]=(s.w[x]+acc)%26
        s.p[x]=r
        return r,s.w[x]
    def union(s,a,b,w):
        ra,wa=s.find(a); rb,wb=s.find(b)
        if ra==rb: return (wa-wb)%26==w%26
        s.p[ra]=rb; s.w[ra]=(w+wb-wa)%26
        return True

def consistent(crib, off):
    # nodos 0..25 letras, 26..40 columnas
    d=DSU(41)
    for i,ch in enumerate(crib):
        if ch not in LI: continue
        pos=off+i
        if pos>=N: break
        col=pos%P
        if not d.union(LI[ch],26+col,C[pos]): return False
    return True

# ---- cribs ----
cribs=[]
vis="".join(c for c in visible.upper() if c in LI)
cribs.append(("visible_texto_plano",vis))
# frases largas de los docs
for f in os.listdir(BASE_DIR):
    if not f.endswith(".md"): continue
    txt=open(os.path.join(BASE_DIR,f),encoding="utf-8",errors="ignore").read()
    for m in re.findall(r"[A-Za-z][A-Za-z ,.'\"\-]{60,400}", txt):
        s="".join(c for c in m.upper() if c in LI)
        if len(s)>=60: cribs.append((f[:20]+":"+s[:18],s))
print(f"cribs: {len(cribs)}")
best=[]
for name,crib in cribs:
    if len(crib)<40: continue
    for off in range(0, min(N, 400)):
        if consistent(crib[:60], off):
            best.append((name,off,len(crib)))
            print(f"  CONSISTENTE: {name} off={off}")
print(f"\nconsistentes: {len(best)}")

# ---- si hay alguno, resolver y decodificar ----
if best:
    name,off,_=best[0]
    crib=dict(cribs)[name] if name in dict(cribs) else None
    for n2,c2 in cribs:
        if n2==name: crib=c2;break
    d=DSU(41)
    ok=True
    for i,ch in enumerate(crib):
        if ch not in LI: continue
        pos=off+i
        if pos>=N: break
        if not d.union(LI[ch],26+pos%P,C[pos]): ok=False;break
    A=[None]*26
    for L in range(26):
        r,w=d.find(L)
        A[L]=w%26
    # rellenar letras no vistas por eliminacion
    used=[a for a in A if a is not None]
    print("A parcial:",{ch:A[LI[ch]] for ch in AZ if A[LI[ch]] is not None})
print("fin")
