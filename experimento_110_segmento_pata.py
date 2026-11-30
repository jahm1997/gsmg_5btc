#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 110: verificar el segmento pata(7,4) -> madriguera(7,12).
- indices espirales reales de (7,4) y (7,12)
- bits reales de la fila 7 desde la imagen
- phi(196)
- prueba de los derivados como yinyang y como clave
"""
import numpy as np, os, json, hashlib, base64
from PIL import Image

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
img = np.array(Image.open(os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")).convert("RGB"))
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
rojo=(r>150)&(g<90)&(b<90); fr=np.where(rojo.mean(axis=1)>0.5)[0]
img=img[:fr.min()]
h,w=img.shape[:2]; N=14; ch,cw=h/N,w/N
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
negro=(r<30)&(g<30)&(b<30)
def sl(i,j): return (slice(int(i*ch),int((i+1)*ch)), slice(int(j*cw),int((j+1)*cw)))

# matriz binaria real (1 = negro/azul)
M=[]
for i in range(N):
    row=[]
    for j in range(N):
        s=sl(i,j)
        blk = negro[s].mean()>0.5
        azul = ((r[s]>40)&(r[s]<100)&(b[s]>160)).mean()>0.3
        row.append(1 if (blk or azul) else 0)
    M.append(row)
print("Fila 7 (imagen):", M[7])
print("Fila 7 cols 5..12:", ''.join(map(str,M[7][5:13])), "-> 0x%02X"%int(''.join(map(str,M[7][5:13])),2))
print("Fila 7 cols 4..11:", ''.join(map(str,M[7][4:12])), "-> 0x%02X"%int(''.join(map(str,M[7][4:12])),2))

# espiral fase 0
def spiral_idx(N):
    idx={}; top,bot,left,right=0,N-1,0,N-1; k=1
    while top<=bot and left<=right:
        for i in range(top,bot+1): idx[(i,left)]=k; k+=1
        left+=1
        for j in range(left,right+1): idx[(bot,j)]=k; k+=1
        bot-=1
        if left<=right:
            for i in range(bot,top-1,-1): idx[(i,right)]=k; k+=1
            right-=1
        if top<=bot:
            for j in range(right,left-1,-1): idx[(top,j)]=k; k+=1
            top+=1
    return idx
sp=spiral_idx(N)
i74=sp[(7,4)]; i712=sp[(7,12)]
print(f"\nspiral (7,4)={i74}  (7,12)={i712}  diferencia={abs(i74-i712)}")
print(f"(0-indexed: {i74-1} y {i712-1}, diferencia {abs(i74-i712)})")
import math
def phi(n):
    x=n; res=n; p=2
    while p*p<=x:
        if x%p==0:
            while x%p==0: x//=p
            res-=res//p
        p+=1
    if x>1: res-=res//x
    return res
print(f"phi(196)={phi(196)}")

# bits a lo largo de la espiral entre los dos indices
order=[None]*197
for pos,k in sp.items(): order[k]=pos
seg=[]
a,bb=min(i74,i712),max(i74,i712)
for k in range(a,bb+1):
    pos=order[k]
    if pos is None: continue
    i,j=pos
    seg.append(str(M[i][j]))
seg=''.join(seg)
print(f"\nsegmento espiral ({len(seg)} bits): {seg}")
print(f"como ascii (8 bits): ", end="")
for k in range(0,len(seg)//8*8,8):
    print(chr(int(seg[k:k+8],2)),end="")
print()

# ---------- prueba como yinyang / clave ----------
d=json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
def load_o(fn):
    with open(os.path.join(BASE_DIR,fn),"rb") as f: x=f.read().strip()
    if x.startswith(b"Salted__"): return x
    try:
        y=base64.b64decode(x)
        if y.startswith(b"Salted__"): return y
    except Exception: pass
    return x
oracles={n:load_o(f) for n,f in [("salph","ct_salphaseion.txt"),("p32","ct_p32_trailing.txt"),("cosmic","ct_cosmic.txt")]}
def evp(pw,salt,md="md5"):
    if isinstance(pw,str): pw=pw.encode()
    dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dtmp=b"";kiv=b""
    while len(kiv)<48:
        h=dg()
        if dtmp: h.update(dtmp)
        h.update(pw);h.update(salt);dtmp=h.digest();kiv+=dtmp
    return kiv[:32],kiv[32:48]
def ratio(x): return sum(1 for c in x if 32<=c<=126 or c in (10,13))/max(1,len(x))
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
hits=0
def t(o,pw,label):
    global hits
    salt=o[8:16]; ct=o[16:]
    for md in ("md5","sha256"):
        k,iv=evp(pw,salt,md)
        try:
            dec=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
            pt=dec.update(ct)+dec.finalize()
        except Exception: continue
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)>8 and ratio(pt)>0.85:
            print(f"*** HIT {label} [{md}] {pt[:150]!r}"); hits+=1

cands = ["0x44","44","D","0x22","22",'"',seg,seg[:84],
         "seedispla","seedisplanted","es eed ispla",
         str(i74),str(i712),"84","163","79","1812","0x714"]
for c in cands:
    t(oracles["salph"], c, f"salph|{c[:20]}")
    t(oracles["p32"], c, f"p32|{c[:20]}")
    t(oracles["cosmic"], c, f"cosmic|{c[:20]}")
# como 4o ingrediente
import itertools
yb=["72331477179103127151167191","BYYYBBBYBBB"]
ml=["6108766549978798108108736759668"]
lw=["lastwordsbeforearchichoice","theone"]
for a,b_,c_,e in itertools.product(yb,ml,lw,cands):
    concat=a+b_+c_+e
    t(oracles["cosmic"], hashlib.sha256(concat.encode()).hexdigest(), f"cosmic4|{e[:16]}")
print("HITS:",hits)
