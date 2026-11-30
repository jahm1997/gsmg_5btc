#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 129: ROMPER el bloque de 1539 bytes.
Hallazgo: periodo = 15 (IC 0.0645 a periodo 15 y en todos sus multiplos).
 => Vigenere/Beaufort de clave 15.
Ataque: (1) matching de frecuencias por columna; (2) recocido sobre la permutacion
global simbolo->letra + los 15 desplazamientos, con cuadrigramas.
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
cnt=Counter(block)
syms=sorted(cnt)                      # orden por valor de byte
idx={s:i for i,s in enumerate(syms)}
seq=[idx[b] for b in block]
N=len(seq); P=15
print(f"bloque {N} bytes, {len(syms)} simbolos, periodo {P}")

ENG="ETAOINSHRDLCUMWFGYPBVKJXQZ"
# ---------- 1) matching de frecuencias por columna ----------
out=[]
for j in range(P):
    col=seq[j::P]
    c=Counter(col)
    ranked=[s for s,_ in c.most_common()]
    mp={}
    for i,s in enumerate(ranked):
        mp[s]=ENG[i] if i<len(ENG) else '?'
    for s in range(len(syms)):
        mp.setdefault(s,'?')
    out.append(mp)
plain=''.join(out[i%P][seq[i]] for i in range(N))
print("\n=== intento 1: matching de frecuencias por columna ===")
for i in range(0,min(600,len(plain)),100):
    print("  "+plain[i:i+100])

# ---------- 2) recocido sobre permutacion global + 15 shifts ----------
corpus_parts=[]
for f in ("gsmg_repo\\README.md","hj_docs_WALKTHROUGH.md","hj_docs_CREATOR-INTEL.md","hj_docs_CREATOR-LOG.md"):
    p_=os.path.join(BASE_DIR,f)
    if os.path.exists(p_): corpus_parts.append(open(p_,encoding="utf-8",errors="ignore").read())
corpus=''.join(c for c in "".join(corpus_parts).upper() if 'A'<=c<='Z')
qc=Counter(corpus[i:i+4] for i in range(len(corpus)-3)); tot=sum(qc.values())
def qlog(g): return math.log((qc.get(g,0)+0.01)/(tot+0.01*26**4))
AZ=list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
LI={c:i for i,c in enumerate(AZ)}
seq_cols=[seq[j::P] for j in range(P)]

def render(perm, shifts):
    # perm: lista de 26 indices -> letra base; shifts: 15 ints
    out=[]
    for j in range(P):
        col=seq_cols[j]; sh=shifts[j]; pb=perm
        out.append(''.join(AZ[(pb[s]+sh)%26] for s in col))
    # reintercalar
    res=['']*N
    for j,c in enumerate(out):
        for k,ch in enumerate(c): res[j+k*P]=ch
    return ''.join(res)

def score(t): return sum(qlog(t[i:i+4]) for i in range(len(t)-3))

best_txt="";best_sc=-1e18
random.seed(3)
for restart in range(20):
    perm=list(range(26)); random.shuffle(perm)
    shifts=[random.randrange(26) for _ in range(P)]
    cur=score(render(perm,shifts)); T=30.0
    for step in range(9000):
        if random.random()<0.5:
            a,b_=random.sample(range(26),2); perm[a],perm[b_]=perm[b_],perm[a]
            new=score(render(perm,shifts))
            if new>=cur or random.random()<math.exp((new-cur)/max(T,1e-9)): cur=new
            else: perm[a],perm[b_]=perm[b_],perm[a]
        else:
            a=random.randrange(P); old=shifts[a]
            shifts[a]=(old+random.choice([1,-1,2,-2]))%26
            new=score(render(perm,shifts))
            if new>=cur or random.random()<math.exp((new-cur)/max(T,1e-9)): cur=new
            else: shifts[a]=old
        T*=0.9995
    if cur>best_sc:
        best_sc=cur;best_txt=render(perm,shifts)
print(f"\n=== intento 2: recocido (score {best_sc:.0f}) ===")
for i in range(0,800,100):
    print("  "+best_txt[i:i+100])
# palabras
words=["THE","AND","YOU","THIS","THAT","FOR","NOT","ARE","WITH","ONE","HIS","HER","FROM","HAVE","WILL","YOUR"]
print("\npalabras encontradas:",[w for w in words if w in best_txt])
