#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 142 (RAPIDO): bigramas O(n) + hipotesis holandes.
 - puntuacion por bigramas ingleses (tabla precalculada, rapida)
 - ascenso sobre las 15 rotaciones, varios reinicios
 - el resultado se evalua con palabras INGLESAS y HOLANDESAS
 - ademas chi-cuadrado con frecuencias holandesas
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

# ---- bigramas ingleses del corpus local (rapido) ----
corpus=[]
for f in os.listdir(BASE_DIR):
    if f.endswith(".md"):
        corpus.append(open(os.path.join(BASE_DIR,f),encoding="utf-8",errors="ignore").read())
corpus=''.join(c for c in " ".join(corpus).upper() if 'A'<=c<='Z')
bc=Counter(corpus[i:i+2] for i in range(len(corpus)-1)); tot=sum(bc.values())
BLOG={}
for a in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    for b in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        BLOG[a+b]=math.log((bc.get(a+b,0)+0.5)/(tot+0.5*676))
def score_bg(t):
    s=0.0
    for i in range(len(t)-1): s+=BLOG[t[i:i+2]]
    return s

# precomputar letras de cada columna por rotacion
pre=[[None]*26 for _ in range(P)]
for j in range(P):
    r=ranks[j]
    for k in range(26):
        mp=[ENG[(r[s]-k)%26] for s in range(NS)]
        pre[j][k]=''.join(mp[x] for x in cols[j])
def render(rots):
    res=['']*N
    for j in range(P):
        c=pre[j][rots[j]]
        for t,ch in enumerate(c): res[j+t*P]=ch
    return ''.join(res)

def ascent(rots):
    sc=score_bg(render(rots))
    for _ in range(4):
        imp=False
        for j in range(P):
            cur=rots[j]; bj=sc; br=cur
            for r in range(26):
                if r==cur: continue
                rots[j]=r; s=score_bg(render(rots))
                if s>bj: bj=s; br=r
            rots[j]=br
            if br!=cur: sc=bj; imp=True
        if not imp: break
    return rots, sc

random.seed(1)
best=None; bsc=-1e18
starts=[[0]*P]+[[random.randrange(26) for _ in range(P)] for _ in range(25)]
for st in starts:
    r,s=ascent(st[:])
    if s>bsc: bsc=s; best=r[:]
txt=render(best)
print(f"mejor score bigramas: {bsc:.0f}  rots={best}")

NL=["DE","HET","EEN","VAN","EN","DAT","DIE","IS","NIET","ZIJN","VOOR","MET","OP","AAN","ER","MAAR","OM","HEM","DAN","ZOU","WAT","DIT","OOK","ALS","BIJ","NOG","TOT","JE","MIJ","KAN","MEER","WIJ","JULLIE","ZAL","HEEFT","HIJ","ZIJ","BEN","BENT","WORDT","NOOIT","ALTIJD","KONIJN","SLEUTEL","WACHTWOORD","VINDEN","DENKEN","WETEN","MOET","GAAN","KOMEN","ZEGGEN","DOEN","ZIEN"]
EN=["THE","AND","YOU","THIS","THAT","FOR","NOT","ARE","WITH","ONE","HAVE","WILL","YOUR","FROM","THEY","THEN","WHAT","WHEN","MORE","SOME","LIKE","JUST","ONLY","THEM","VERY","WERE","BEEN","THEIR","WOULD","COULD","SHOULD","RABBIT","KEY","PASSWORD","FIND","THINK","KNOW","MUST","GO","COME","SAY","DO","SEE"]
nlhits=[w for w in NL if w in txt]
enhits=[w for w in EN if w in txt]
print(f"\nholandes encontradas ({len(nlhits)}): {nlhits}")
print(f"ingles encontradas  ({len(enhits)}): {enhits}")
print("\n=== TEXTO ===")
for i in range(0,len(txt),100): print("  "+txt[i:i+100])
# chi2 con frecuencias holandesas vs inglesas por columna
NLT=[7.49,1.58,1.24,5.93,18.91,0.81,3.40,2.38,6.50,1.46,2.25,3.57,2.21,
     10.03,6.06,1.57,0.009,6.41,3.73,6.79,1.99,2.85,3.42,0.036,0.035,1.39]
ENT=[8.167,1.492,2.782,4.253,12.702,2.228,2.015,6.094,6.966,0.153,0.772,4.025,2.406,
     6.749,7.507,1.929,0.095,5.987,6.327,9.056,2.758,0.978,2.360,0.150,1.974,0.074]
AZ="ABCDEFGHIJKLMNOPQRSTUVWXYZ"
def chi2(t, freq):
    n=len(t); c=Counter(t)
    return sum((c.get(l,0)-freq[i]/100*n)**2/(freq[i]/100*n) for i,l in enumerate(AZ) if freq[i]>0)
print(f"\nchi2 del texto vs INGLES:  {chi2(txt,ENT):.0f}")
print(f"chi2 del texto vs HOLANDES:{chi2(txt,NLT):.0f}")
