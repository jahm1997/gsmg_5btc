#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 141: basin-hopping masivo sobre las 15 rotaciones.
 Objetivo: puntuacion de palabras (arranca en el mejor conocido).
 Cientos de reinicios + perturbacion + ascenso de coordenadas.
"""
import base64, hashlib, os, re, math, random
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
ENG="ETAOINSHRDLCUMWFGYPBVKJXQZ"
AZ="ABCDEFGHIJKLMNOPQRSTUVWXYZ"
cnt=Counter(block); syms=sorted(cnt); sidx={s:i for i,s in enumerate(syms)}
seq=[sidx[b] for b in block]; NS=len(syms)
cols=[seq[j::P] for j in range(P)]
ranks=[]
for j in range(P):
    c=Counter(cols[j]); order=[s for s,_ in c.most_common()]
    order += [s for s in range(NS) if s not in order]
    r=[0]*NS
    for i,s in enumerate(order): r[s]=i
    ranks.append(r)

VOCAB=Counter()
for f in os.listdir(BASE_DIR):
    if not f.endswith(".md"): continue
    for w in re.findall(r"[A-Za-z]{3,14}", open(os.path.join(BASE_DIR,f),encoding="utf-8",errors="ignore").read()):
        VOCAB[w.upper()]+=1
VOCAB={w:c for w,c in VOCAB.items() if c>=3}
MAXL=max(len(w) for w in VOCAB)
def word_score(t):
    n=len(t); i=0; s=0.0
    while i<n:
        best=0.0; bl=0
        for L in range(3, min(MAXL,n-i)+1):
            w=t[i:i+L]
            if w in VOCAB:
                sc=math.log(VOCAB[w])*L
                if sc>best: best=sc; bl=L
        if bl: s+=best; i+=bl
        else: s-=1.0; i+=1
    return s
def render(rots):
    res=['']*N
    for j in range(P):
        r=ranks[j]; k=rots[j]
        mp=[ENG[(r[s]-k)%26] for s in range(NS)]
        for t,x in enumerate(cols[j]): res[j+t*P]=mp[x]
    return ''.join(res)
def ascent(rots, sc):
    improved=True
    while improved:
        improved=False
        for j in range(P):
            cur=rots[j]; bj=sc; br=cur
            for r in range(26):
                if r==cur: continue
                rots[j]=r; s=word_score(render(rots))
                if s>bj: bj=s; br=r
            rots[j]=br
            if br!=cur: sc=bj; improved=True
    return rots, sc

random.seed(42)
best=([0]*P, -1e18)
cur=list([0,0,0,0,0,0,23,22,2,0,23,0,24,1,0])
cur,sc=ascent(cur,word_score(render(cur)))
best=(cur[:],sc)
print(f"arranque: {sc:.0f}")
for it in range(300):
    trial=best[0][:]
    for _ in range(random.randint(1,3)):
        trial[random.randrange(P)]=random.randrange(26)
    trial,tsc=ascent(trial,word_score(render(trial)))
    if tsc>best[1]:
        best=(trial[:],tsc)
        print(f"  it{it}: nuevo best {tsc:.0f} rots={trial}")
txt=render(best[0])
print(f"\n=== MEJOR (score {best[1]:.0f}) rots={best[0]} ===")
for i in range(0,len(txt),100): print("  "+txt[i:i+100])
