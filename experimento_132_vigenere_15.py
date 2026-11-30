#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 132: modelo Vigenere estandar sobre el alfabeto de simbolos.
 plain(i) = AZ[(sym_idx(i) - k_{i mod 15}) mod 26]
 con sym_idx = orden por valor de byte  y  tambien orden por frecuencia.
 ascenso de coordenadas + reinicios + cuadrigramas.
"""
import base64, hashlib, math, os, random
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

parts=[]
for f in ("gsmg_repo\\README.md","hj_docs_WALKTHROUGH.md","hj_docs_CREATOR-INTEL.md","hj_docs_CREATOR-LOG.md"):
    p_=os.path.join(BASE_DIR,f)
    if os.path.exists(p_): parts.append(open(p_,encoding="utf-8",errors="ignore").read())
corpus=''.join(c for c in "".join(parts).upper() if 'A'<=c<='Z')
qc=Counter(corpus[i:i+4] for i in range(len(corpus)-3)); tot=sum(qc.values())
def qlog(g): return math.log((qc.get(g,0)+0.01)/(tot+0.01*26**4))
def score(t): return sum(qlog(t[i:i+4]) for i in range(len(t)-3))

def solve(seq, label, trials=40):
    cols=[seq[j::P] for j in range(P)]
    def render(ks):
        res=['']*N
        for j in range(P):
            k=ks[j]
            c=cols[j]
            for t,s in enumerate(c): res[j+t*P]=AZ[(s-k)%26]
        return ''.join(res)
    best=(-1e18,None,None)
    random.seed(5)
    starts=[[0]*P]
    for _ in range(trials): starts.append([random.randrange(26) for _ in range(P)])
    for ks in starts:
        ks=list(ks); sc=score(render(ks))
        for _ in range(10):
            imp=False
            for j in range(P):
                cur=ks[j]; bj=sc; br=cur
                for r in range(26):
                    if r==cur: continue
                    ks[j]=r; s=score(render(ks))
                    if s>bj: bj=s; br=r
                ks[j]=br
                if br!=cur: sc=bj; imp=True
            if not imp: break
        if sc>best[0]: best=(sc,ks[:],render(ks))
    sc,ks,txt=best
    key="".join(AZ[k] for k in ks)
    print(f"\n=== {label}: score {sc:.0f}  key={key}")
    for i in range(0,400,100): print("  "+txt[i:i+100])
    words=["THE","AND","YOU","THIS","THAT","FOR","NOT","ARE","WITH","ONE","HAVE","WILL","YOUR","FROM","THEY","SALVATION","THEN"]
    print("  palabras:",[w for w in words if w in txt])
    return sc,txt,key

# orden por byte
syms_b=sorted(set(block)); ib={s:i for i,s in enumerate(syms_b)}
solve([ib[b] for b in block], "alfabeto orden-byte")
# orden por frecuencia global
cnt=Counter(block); syms_f=[s for s,_ in cnt.most_common()]
iff={s:i for i,s in enumerate(syms_f)}
solve([iff[b] for b in block], "alfabeto orden-frecuencia")
