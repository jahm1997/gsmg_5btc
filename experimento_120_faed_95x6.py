#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 120: faed (570 = 6 x 95) agrupado por las 95 celdas-cero.
 95 grupos de 6 letras -> valor -> ASCII / letras. Varias reglas.
"""
import numpy as np, os, json, base64, hashlib, itertools
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d=json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
faed=d["faed"]; dbbi=d["dbbi"]
print("faed:",len(faed))

img=np.array(Image.open(os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")).convert("RGB"))
r,g,b=img[...,0].astype(int),img[...,1].astype(int),img[...,2].astype(int)
rojo=(r>150)&(g<90)&(b<90); fr=np.where(rojo.mean(axis=1)>0.5)[0]; img=img[:fr.min()]
h,w=img.shape[:2];N=14;ch,cw=h/N,w/N
r,g,b=img[...,0].astype(int),img[...,1].astype(int),img[...,2].astype(int)
negro=(r<30)&(g<30)&(b<30)
def sl(i,j): return (slice(int(i*ch),int((i+1)*ch)),slice(int(j*cw),int((j+1)*cw)))
def cell(i,j):
    s=sl(i,j)
    az=((r[s]>40)&(r[s]<100)&(b[s]>160)).mean()>0.3
    am=((r[s]>200)&(g[s]>200)&(b[s]<100)).mean()>0.3
    if az: return 'A'
    if am: return 'Y'
    return 'N' if negro[s].mean()>0.5 else 'W'
board=[[cell(i,j) for j in range(N)] for i in range(N)]
zeros=[(i,j) for i in range(N) for j in range(N) if board[i][j] in ('W','Y')]
print("celdas-cero:",len(zeros),"(blancas+amarillas)")
assert len(zeros)==95, len(zeros)

groups=[faed[k*6:(k+1)*6] for k in range(95)]
V={'a':1,'b':2,'c':3,'d':4,'e':5,'f':6,'g':7,'h':8,'i':9}
def sval(g): return sum(V[c] for c in g)
def cat(g): return int(''.join(str(V[c]) for c in g))

sums=[sval(g) for g in groups]
cats=[cat(g) for g in groups]
print("\nprimeros 10 grupos:",groups[:10])
print("sumas (1..54):",sums[:20])
print("max suma:",max(sums),"min:",min(sums))
print("cat primeros:",cats[:5])

def to_ascii(vals, mod=None):
    out=[]
    for v in vals:
        x = v if mod is None else v%mod
        out.append(chr(x) if 32<=x<127 else '·')
    return ''.join(out)

cands={}
cands["sum_ascii"]=to_ascii(sums)
cands["cat_ascii"]=to_ascii([c%128 for c in cats])
cands["sum_mod26"]=''.join(chr(65+(s%26)) for s in sums)
cands["sum_mod27"]=''.join(chr(64+(s%27)) if s%27 else '·' for s in sums)
cands["cat_mod26"]=''.join(chr(65+(c%26)) for c in cats)
cands["sums_raw"]=''.join(str(s) for s in sums)
cands["cats_raw"]=''.join(str(c) for c in cats)
# bits: suma par/impar -> 95 bits
cands["sum_bits"]=''.join('1' if s%2 else '0' for s in sums)
cands["cat_bits"]=''.join('1' if c%2 else '0' for c in cats)
# cada grupo -> 1 letra: la que mas aparece
from collections import Counter
cands["mode_letter"]=''.join(Counter(g).most_common(1)[0][0] for g in groups)
# diferencias
diffs=[sums[i+1]-sums[i] for i in range(len(sums)-1)]
cands["diffs_ascii"]=to_ascii([x%128 for x in diffs])

print("\n== candidatos ==")
for k,v in cands.items():
    print(f"  {k:14} = {v[:70]!r}")

# probar
def lo_o(fn):
    with open(os.path.join(BASE_DIR,fn),"rb") as f: x=f.read().strip()
    if x.startswith(b"Salted__"): return x
    try:
        y=base64.b64decode(x)
        if y.startswith(b"Salted__"): return y
    except Exception: pass
    return x
orc={'salph':lo_o("ct_salphaseion.txt"),'p32':lo_o("ct_p32_trailing.txt"),'cosmic':lo_o("ct_cosmic.txt")}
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
            dd=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
            pt=dd.update(ct)+dd.finalize()
        except Exception: continue
        p=pt[-1]
        if 1<=p<=16 and pt[-p:]==bytes([p])*p: pt=pt[:-p]
        if len(pt)>8 and rt(pt)>0.85:
            print('*** HIT',l,md,pt[:150]); hits+=1

for k,v in cands.items():
    if not v: continue
    for f in {v,v.lower(),hashlib.sha256(v.encode()).hexdigest()}:
        t(orc['salph'],f,'salph|'+k); t(orc['p32'],f,'p32|'+k); t(orc['cosmic'],f,'cosmic|'+k)
yb=["72331477179103127151167191"]; ml=["6108766549978798108108736759668"]
lw=["lastwordsbeforearchichoice"]
for a,b_,c_,e in itertools.product(yb,ml,lw,cands.values()):
    t(orc['cosmic'], hashlib.sha256((a+b_+c_+e).encode()).hexdigest(), 'cosmic4|'+e[:12])
print("\nHITS:",hits)
