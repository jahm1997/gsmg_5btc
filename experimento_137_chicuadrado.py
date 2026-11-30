#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 137: resolver el bloque por CHI-CUADRADO.
 Modelo: C_i = A[P_i] + k_{i mod 15}  (mod 26)
 Objetivo: minimizar sum_j min_k chi2(columna_j despues de A y k) vs frecuencias inglesas.
 Recocido sobre la permutacion A (26 variables); k_j optima por fuerza bruta.
"""
import base64, hashlib, math, random, os
from collections import Counter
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
N=len(block); P=15
AZ="ABCDEFGHIJKLMNOPQRSTUVWXYZ"
# frecuencias del ingles (%)
EF=[8.167,1.492,2.782,4.253,12.702,2.228,2.015,6.094,6.966,0.153,0.772,4.025,2.406,
    6.749,7.507,1.929,0.095,5.987,6.327,9.056,2.758,0.978,2.360,0.150,1.974,0.074]
cnt=Counter(block); syms=sorted(cnt); sidx={s:i for i,s in enumerate(syms)}
seq=[sidx[b] for b in block]; NS=len(syms)
cols=[seq[j::P] for j in range(P)]
colfreq=[Counter(c) for c in cols]
sizes=[len(c) for c in cols]
TOT=[EF[i]/100.0 for i in range(26)]

def chi2_col(j, perm, k):
    # perm[s] = letra base (0..25); letra final = (perm[s]+k)%26
    cf=colfreq[j]; n=sizes[j]
    obs=[0]*26
    for s,c in cf.items(): obs[(perm[s]+k)%26]+=c
    return sum((obs[t]-TOT[t]*n)**2/(TOT[t]*n) for t in range(26) if TOT[t]>0)

def objective(perm):
    tot=0.0; ks=[]
    for j in range(P):
        best=1e18; bk=0
        for k in range(26):
            v=chi2_col(j,perm,k)
            if v<best: best=v; bk=k
        tot+=best; ks.append(bk)
    return tot, ks

def render(perm, ks):
    res=['']*N
    for j in range(P):
        c=cols[j]; k=ks[j]
        for t,x in enumerate(c): res[j+t*P]=AZ[(perm[x]+k)%26]
    return ''.join(res)

best_sc=1e18; best_perm=None; best_ks=None
random.seed(4)
for restart in range(12):
    perm=list(range(26)); random.shuffle(perm)
    sc,ks=objective(perm); T=50.0
    for step in range(4000):
        a,b_=random.sample(range(26),2)
        perm[a],perm[b_]=perm[b_],perm[a]
        ns,nk=objective(perm)
        if ns<=sc or random.random()<math.exp((sc-ns)/max(T,1e-9)):
            sc,ks=ns,nk
        else:
            perm[a],perm[b_]=perm[b_],perm[a]
        T*=0.9985
    if sc<best_sc: best_sc=sc; best_perm=perm[:]; best_ks=ks[:]
    print(f"  restart {restart}: chi2={sc:.1f}")

txt=render(best_perm,best_ks)
print(f"\nmejor chi2: {best_sc:.1f}")
print(f"alfabeto: "+" ".join(f"{chr(syms[s])}->{AZ[best_perm[s]]}" for s in range(NS)))
print(f"ks: {best_ks}")
print("\n=== TEXTO ===")
for i in range(0,len(txt),100): print("  "+txt[i:i+100])
words=["THE","AND","YOU","THIS","THAT","FOR","NOT","ARE","WITH","ONE","HAVE","WILL","YOUR","FROM","THEY","THEN","SALVATION"]
print("\npalabras:",[w for w in words if w in txt])
