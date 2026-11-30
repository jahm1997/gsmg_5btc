#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 114: 
 A) geometria 14x14: diagonal (7 blancas / 7 negras), triangulos de 91.
 B) dbbi.split('b') -> 26 partes -> alfabeto.
 Construir sustitucion a partir de las partes y probar.
"""
import numpy as np, os, json, base64, hashlib, itertools, string
from PIL import Image

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d=json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
dbbi=d["dbbi"]

# ---------- A) geometria ----------
img = np.array(Image.open(os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")).convert("RGB"))
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
rojo=(r>150)&(g<90)&(b<90); fr=np.where(rojo.mean(axis=1)>0.5)[0]
img=img[:fr.min()]
h,w=img.shape[:2]; N=14; ch,cw=h/N,w/N
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
negro=(r<30)&(g<30)&(b<30); blanco=(r>200)&(g>200)&(b>200)
def sl(i,j): return (slice(int(i*ch),int((i+1)*ch)), slice(int(j*cw),int((j+1)*cw)))
diag=[]
for i in range(N):
    s=sl(i,i)
    diag.append('N' if negro[s].mean()>0.5 else ('B' if blanco[s].mean()>0.5 else '?'))
print("== diagonal principal ==")
print("  "+''.join(diag))
print(f"  negras={diag.count('N')} blancas={diag.count('B')} otras={diag.count('?')}")
print(f"  triangulos: 14*13/2 = {14*13//2}; 91+14+91 = {91+14+91}")

# ---------- B) dbbi.split('b') ----------
print(f"\n== dbbi ==")
print(f"  longitud={len(dbbi)}  'b' aparece={dbbi.count('b')}")
parts = dbbi.split('b')
print(f"  partes={len(parts)}")
for i,p in enumerate(parts,1):
    ch_=string.ascii_uppercase[i-1] if i<=26 else '?'
    print(f"   {ch_} [{i:2d}] len={len(p):2d}  {p!r}")

# ---------- C) construir alfabeto desde las partes ----------
# hipotesis: cada parte da un valor -> orden del alfabeto
def val(p):
    if not p: return 0
    return int(''.join(str('abcdefghi'.index(c)+1) for c in p))
vals=[val(p) for p in parts]
print(f"\nvalores: {vals}")
print(f"longitudes: {[len(p) for p in parts]}")
print(f"suma longitudes: {sum(len(p) for p in parts)} (+ {dbbi.count('b')} = {sum(len(p) for p in parts)+dbbi.count('b')})")

# ranking de valores -> alfabeto
order=sorted(range(26), key=lambda i: (len(parts[i]), vals[i]))
alpha_rank=''.join(string.ascii_uppercase[i] for i in order)
print(f"\nalfabeto por (longitud,valor): {alpha_rank}")

order2=sorted(range(26), key=lambda i: vals[i])
alpha_val=''.join(string.ascii_uppercase[i] for i in order2)
print(f"alfabeto por valor:            {alpha_val}")

# ---------- D) decodificar los 54 tokens con esos alfabetos ----------
M=dict(zip('abcdefghi','123456789'))
digs=[int(M[c]) for c in dbbi]
S={2,3,5,7}; toks=[]; i=0
while i<len(digs):
    dd=digs[i]
    if dd in S and i+1<len(digs): toks.append(dd*10+digs[i+1]); i+=2
    else: toks.append(dd); i+=1
uniq=sorted(set(toks))
def dec(alpha):
    mp=dict(zip(uniq,alpha))
    return ''.join(mp[t] for t in toks)
for name,a in [("rank",alpha_rank),("val",alpha_val)]:
    print(f"\ntokens con alfabeto {name}: {dec(a)}")

# ---------- E) probar contra oraculos ----------
def lo(fn):
    with open(os.path.join(BASE_DIR,fn),"rb") as f: x=f.read().strip()
    if x.startswith(b"Salted__"): return x
    try:
        y=base64.b64decode(x)
        if y.startswith(b"Salted__"): return y
    except Exception: pass
    return x
orc={'salph':lo("ct_salphaseion.txt"),'p32':lo("ct_p32_trailing.txt"),'cosmic':lo("ct_cosmic.txt")}
def evp(pw,salt,md='md5'):
    if isinstance(pw,str): pw=pw.encode()
    dg=hashlib.md5 if md=='md5' else hashlib.sha256
    dt=b'';kv=b''
    while len(kv)<48:
        h=dg()
        if dt: h.update(dt)
        h.update(pw);h.update(salt);dt=h.digest();kv+=dt
    return kv[:32],kv[32:48]
def rt(x): return sum(1 for c in x if 32<=c<=126 or c in (10,13))/max(1,len(x))
hits=0
def t(o,pw,l):
    global hits
    s=o[8:16];ct=o[16:]
    for md in ('md5','sha256'):
        k,iv=evp(pw,s,md)
        try:
            from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
            from cryptography.hazmat.backends import default_backend
            dd=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
            pt=dd.update(ct)+dd.finalize()
        except Exception: continue
        p=pt[-1]
        if 1<=p<=16 and pt[-p:]==bytes([p])*p: pt=pt[:-p]
        if len(pt)>8 and rt(pt)>0.85:
            print('*** HIT',l,md,pt[:150]); hits+=1

cands={}
cands["diag"]=''.join(diag)
cands["parts_concat"]=''.join(parts)
cands["vals"]=''.join(str(v) for v in vals)
cands["lens"]=''.join(str(len(p)) for p in parts)
cands["rank"]=alpha_rank; cands["val_alpha"]=alpha_val
for name,a in [("rank",alpha_rank),("val",alpha_val)]:
    cands[f"tok_{name}"]=dec(a)
for k,v in cands.items():
    for f in {v,v.lower(),hashlib.sha256(v.encode()).hexdigest()}:
        t(orc['salph'],f,'salph|'+k); t(orc['p32'],f,'p32|'+k); t(orc['cosmic'],f,'cosmic|'+k)
print("\nHITS:",hits)
