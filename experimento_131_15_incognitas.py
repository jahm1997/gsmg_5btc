#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 131: solo 15 incognitas.
 modelo: letra = ENG[(rank_col(simbolo) - k_col) mod 26]
 ascenso de coordenadas sobre k0..k14 con cuadrigramas + reinicios.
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
cnt=Counter(block); syms=sorted(cnt); idx={s:i for i,s in enumerate(syms)}
seq=[idx[b] for b in block]; N=len(seq); P=15
ENG="ETAOINSHRDLCUMWFGYPBVKJXQZ"
NS=len(syms)

# rank[j][s] = posicion del simbolo s en el ranking de frecuencias de la columna j
rank=[]
for j in range(P):
    c=Counter(seq[j::P])
    order=[s for s,_ in c.most_common()]
    order += [s for s in range(NS) if s not in order]
    r=[0]*NS
    for i,s in enumerate(order): r[s]=i
    rank.append(r)

# corpus
parts=[]
for f in ("gsmg_repo\\README.md","hj_docs_WALKTHROUGH.md","hj_docs_CREATOR-INTEL.md","hj_docs_CREATOR-LOG.md","hj_docs_MASTER-INDEX.md"):
    p_=os.path.join(BASE_DIR,f)
    if os.path.exists(p_): parts.append(open(p_,encoding="utf-8",errors="ignore").read())
corpus=''.join(c for c in "".join(parts).upper() if 'A'<=c<='Z')
qc=Counter(corpus[i:i+4] for i in range(len(corpus)-3)); tot=sum(qc.values())
def qlog(g): return math.log((qc.get(g,0)+0.01)/(tot+0.01*26**4))
# precalcular para velocidad
IDX={c:i for i,c in enumerate(ENG)}
def render(ks):
    out=[]
    for j in range(P):
        r=rank[j]; k=ks[j]
        mp=[ENG[(r[s]-k)%26] for s in range(NS)]
        out.append(''.join(mp[s] for s in seq[j::P]))
    res=['']*N
    for j,c in enumerate(out):
        for t,ch in enumerate(c): res[j+t*P]=ch
    return ''.join(res)
def score(t): return sum(qlog(t[i:i+4]) for i in range(len(t)-3))

best_ks=None; best_sc=-1e18; best_txt=None
random.seed(1)
starts=[[0]*P]
for _ in range(30): starts.append([random.randrange(26) for _ in range(P)])
for ks in starts:
    ks=list(ks); sc=score(render(ks))
    for _ in range(8):
        improved=False
        for j in range(P):
            cur=ks[j]; bj=sc; br=cur
            for r in range(26):
                if r==cur: continue
                ks[j]=r; s=score(render(ks))
                if s>bj: bj=s; br=r
            ks[j]=br
            if br!=cur: sc=bj; improved=True
        if not improved: break
    if sc>best_sc:
        best_sc=sc; best_ks=ks[:]; best_txt=render(ks)
print(f"mejor score: {best_sc:.0f}")
print(f"ks = {best_ks}")
print("\n=== TEXTO ===")
for i in range(0,len(best_txt),100):
    print("  "+best_txt[i:i+100])
words=["THE","AND","YOU","THIS","THAT","FOR","NOT","ARE","WITH","ONE","HAVE","WILL","YOUR","FROM","THEY","SALVATION"]
print("\npalabras:",[w for w in words if w in best_txt])
