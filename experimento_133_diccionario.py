#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 133: mismo modelo de rankings (15 incognitas) pero puntuando con
DICCIONARIO construido del corpus (mas robusto que cuadrigramas contaminados).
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
AZ="ABCDEFGHIJKLMNOPQRSTUVWXYZ"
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

# ---- diccionario ----
parts=[]
for f in os.listdir(BASE_DIR):
    if f.endswith(".md"):
        parts.append(open(os.path.join(BASE_DIR,f),encoding="utf-8",errors="ignore").read())
corpus=" ".join(parts).upper()
words=re.findall(r"[A-Z]{2,15}", corpus)
wc=Counter(words)
# solo palabras razonables
VOCAB={w:c for w,c in wc.items() if c>=2}
print(f"vocabulario: {len(VOCAB)} palabras")
MAXLEN=max(len(w) for w in VOCAB)
LOGP={w: math.log(c) for w,c in VOCAB.items()}

def word_score(t):
    n=len(t); i=0; s=0.0; hits=0
    while i<n:
        best=0; bl=0
        for L in range(2, min(MAXLEN,n-i)+1):
            w=t[i:i+L]
            if w in LOGP:
                sc=LOGP[w]
                if sc>best: best=sc; bl=L
        if bl:
            s+=best; hits+=1; i+=bl
        else:
            s-=0.5; i+=1
    return s

def render(ks):
    res=['']*N
    for j in range(P):
        r=rank[j]; k=ks[j]
        mp=[ENG[(r[s]-k)%26] for s in range(NS)]
        c=seq[j::P]
        for t,x in enumerate(c): res[j+t*P]=mp[x]
    return ''.join(res)

best=(-1e18,None,None)
random.seed(9)
starts=[[0]*P]
for _ in range(40): starts.append([random.randrange(26) for _ in range(P)])
for ks in starts:
    ks=list(ks); sc=word_score(render(ks))
    for _ in range(10):
        imp=False
        for j in range(P):
            cur=ks[j]; bj=sc; br=cur
            for r in range(26):
                if r==cur: continue
                ks[j]=r; s=word_score(render(ks))
                if s>bj: bj=s; br=r
            ks[j]=br
            if br!=cur: sc=bj; imp=True
        if not imp: break
    if sc>best[0]: best=(sc,ks[:],render(ks))
sc,ks,txt=best
print(f"\nscore diccionario: {sc:.1f}  ks={ks}")
print("\n=== TEXTO ===")
for i in range(0,len(txt),100): print("  "+txt[i:i+100])
