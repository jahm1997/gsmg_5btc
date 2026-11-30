#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 158: el OJO #FEFEFE (7,4) = 'frente a tus ojos'.
 - valor exacto del pixel (254 = 0xFE)
 - vecindad 3x3 y 5x5 (bits negro/blanco/color)
 - indices plano 64 (col-major) y 102/103/104 (row-major)
 - la celda #FEFEFE como dato: 254, 0xFE, FEFEFE, y su relacion con 'faed' (f,a,e,d)
 Todo como passphrase de salph_inner / p32 / cosmic.
"""
import numpy as np, os, base64, hashlib, itertools
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
img=np.array(Image.open(os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")).convert("RGB"))
r,g,b=img[...,0].astype(int),img[...,1].astype(int),img[...,2].astype(int)
rojo=(r>150)&(g<90)&(b<90); fr=np.where(rojo.mean(axis=1)>0.5)[0]
img=img[:fr.min()]
h,w=img.shape[:2];N=14;ch,cw=h/N,w/N
r,g,b=img[...,0].astype(int),img[...,1].astype(int),img[...,2].astype(int)
negro=(r<30)&(g<30)&(b<30)
def sl(i,j): return (slice(int(i*ch),int((i+1)*ch)),slice(int(j*cw),int((j+1)*cw)))
def cell(i,j):
    s=sl(i,j)
    rgb=img[s].mean(axis=(0,1))
    az=((r[s]>40)&(r[s]<100)&(b[s]>160)).mean()>0.3
    am=((r[s]>200)&(g[s]>200)&(b[s]<100)).mean()>0.3
    fe=(abs(rgb[0]-254)<3 and abs(rgb[1]-254)<3 and abs(rgb[2]-254)<3)
    if fe: return 'FE'
    if az: return 'B'
    if am: return 'Y'
    return 'N' if negro[s].mean()>0.5 else 'W'

print("=== vecindad 5x5 alrededor del ojo (7,4) ===")
for i in range(5,10):
    print("  "+''.join(cell(i,j) for j in range(2,9)))
print(f"\ncelda (7,4) = {cell(7,4)}")
# valor RGB exacto del pixel central de (7,4)
s=sl(7,4)
px=img[int(7*ch)+ch//2, int(4*cw)+cw//2]
print(f"pixel central (7,4): {px}")

# vecindad como bits (negro=1, blanco/fe=0), 3x3 y 5x5
def bits3():
    out=[]
    for i in range(6,9):
        for j in range(3,6):
            c=cell(i,j)
            out.append('1' if c in ('N','B') else '0')
    return ''.join(out)
def bits5():
    out=[]
    for i in range(5,10):
        for j in range(2,9):
            c=cell(i,j)
            out.append('1' if c in ('N','B') else '0')
    return ''.join(out)
b3=bits3(); b5=bits5()
print(f"\n3x3 bits (N/B=1): {b3}  = 0x{int(b3,2):03X} = {int(b3,2)}")
print(f"5x5 bits (N/B=1): {b5}  = {int(b5,2)}")

cands={
 "fe": "254", "fe_hex": "fe", "fefefe": "fefefe", "0xfe": "0xfe",
 "eye64": "64", "eye_64": "64", "fe64": "fe64", "64fe": "64fe",
 "faed": "faed", "6154": "6154", "fe_faed": "fefaed",
 "b3": b3, "b3_int": str(int(b3,2)), "b5": b5,
 "eye_row104": "104", "eye_row103": "103", "eye_102": "102",
 "254254254": "254254254", "16711422": "16711422",
 "faed254": "faed254", "fefefefaed": "fefefefaed",
}
# cargar oraculos
def load_o(fn):
    x=open(os.path.join(BASE_DIR,fn),"rb").read().strip()
    if x.startswith(b"Salted__"): return x
    try:
        y=base64.b64decode(x)
        if y.startswith(b"Salted__"): return y
    except Exception: pass
    return x
orc={'salph':load_o("ct_salphaseion.txt"),'p32':load_o("ct_p32_trailing.txt"),'cosmic':load_o("ct_cosmic.txt")}
def evp(pw,salt,md):
    if isinstance(pw,str): pw=pw.encode()
    dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dt=b"";kv=b""
    while len(kv)<48:
        h=dg()
        if dt: h.update(dt)
        h.update(pw);h.update(salt);dt=h.digest();kv+=dt
    return kv[:32],kv[32:48]
def rt(b): return sum(1 for x in b if 32<=x<=126 or x in (10,13))/max(1,len(b))
hits=0
def dec(o,pw,l):
    global hits
    salt=o[8:16];ct=o[16:]
    for md in ("md5","sha256"):
        k,iv=evp(pw,salt,md)
        try:
            d=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
            pt=d.update(ct)+d.finalize()
        except Exception: continue
        p=pt[-1]
        if 1<=p<=16 and pt[-p:]==bytes([p])*p: pt=pt[:-p]
        if len(pt)>8 and rt(pt)>0.85:
            print(f"*** HIT {l} [{md}] {pt[:200]!r}"); hits+=1
for k,v in cands.items():
    for f in {v,v.lower(),hashlib.sha256(v.encode()).hexdigest()}:
        dec(orc['salph'],f,'salph|'+k); dec(orc['p32'],f,'p32|'+k); dec(orc['cosmic'],f,'cosmic|'+k)
print("HITS:",hits)
