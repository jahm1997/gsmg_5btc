#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 136: estimacion principled del alfabeto + 15 desplazamientos.
Si rank_j(s) = rangoIngles(s) - k_j + ruido, entonces:
  avg_rank[s] = mean_j rank_j(s)  estima el rango ingles
  M[s] = ENG[orden de avg_rank]
  k_j  = round(mean_s(rank_j(s) - M_rank[s])) mod 26
Refinado luego por ascenso de coordenadas con cuadrigramas LIMPIOS (solo prosa).
"""
import base64, hashlib, math, os, random, re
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
cnt=Counter(block); syms=sorted(cnt); sidx={s:i for i,s in enumerate(syms)}
seq=[sidx[b] for b in block]; NS=len(syms)
rank=[]
for j in range(P):
    c=Counter(seq[j::P]); order=[s for s,_ in c.most_common()]
    order += [s for s in range(NS) if s not in order]
    r=[0]*NS
    for i,s in enumerate(order): r[s]=i
    rank.append(r)

avg=[sum(rank[j][s] for j in range(P))/P for s in range(NS)]
order=sorted(range(NS), key=lambda s: avg[s])
M={}
for i,s in enumerate(order): M[s]=i   # posicion en ENG
ks=[]
for j in range(P):
    difs=[(rank[j][s]-M[s]) % 26 for s in range(NS)]
    # moda circular
    best=0;bestn=-1
    for c_ in range(26):
        n_=sum(1 for x in difs if min((x-c_)%26,(c_-x)%26)<=1)
        if n_>bestn: bestn=n_; best=c_
    ks.append((best+0)%26)
print("alfabeto estimado (simbolo->letra):")
print("   "+" ".join(f"{chr(syms[s])}:{ENG[M[s]]}" for s in range(NS)))
print("ks estimados:",ks)

def render(M, ks):
    res=['']*N
    for j in range(P):
        c=seq[j::P]; k=ks[j]
        for t,x in enumerate(c): res[j+t*P]=ENG[(M[x]-k)%26]
    return ''.join(res)

# corpus LIMPIO: solo lineas de prosa
lines=[]
for f in os.listdir(BASE_DIR):
    if not f.endswith(".md"): continue
    for ln in open(os.path.join(BASE_DIR,f),encoding="utf-8",errors="ignore"):
        s=ln.strip()
        if len(s)<40: continue
        if re.search(r'[0-9a-f]{16}', s): continue      # hex
        if '://' in s or 'gchq' in s: continue
        if s.startswith('|') or s.startswith('#'): continue
        lines.append(s)
corpus=''.join(c for c in " ".join(lines).upper() if 'A'<=c<='Z')
print(f"corpus limpio: {len(corpus)} letras")
qc=Counter(corpus[i:i+4] for i in range(len(corpus)-3)); tot=sum(qc.values())
def qlog(g): return math.log((qc.get(g,0)+0.01)/(tot+0.01*26**4))
def score(t): return sum(qlog(t[i:i+4]) for i in range(len(t)-3))

txt=render(M,ks)
print(f"\nscore: {score(txt):.0f}")
for i in range(0,400,100): print("  "+txt[i:i+100])

# ascenso de coordenadas
bestM=dict(M); bestk=ks[:]; bsc=score(txt)
for rounds in range(12):
    imp=False
    for j in range(P):
        cur=bestk[j]; bj=bsc; br=cur
        for r in range(26):
            if r==cur: continue
            bestk[j]=r; s=score(render(bestM,bestk))
            if s>bj: bj=s; br=r
        bestk[j]=br
        if br!=cur: bsc=bj; imp=True
    # swap de dos letras del alfabeto
    for _ in range(40):
        a,b_=random.sample(range(NS),2)
        M2=dict(bestM); M2[a],M2[b_]=M2[b_],M2[a]
        s=score(render(M2,bestk))
        if s>bsc: bsc=s; bestM=M2; imp=True
    if not imp: break
final=render(bestM,bestk)
print(f"\n=== FINAL score {bsc:.0f} ===")
for i in range(0,len(final),100): print("  "+final[i:i+100])
print("\nsha256(final):",hashlib.sha256(final.encode()).hexdigest())
