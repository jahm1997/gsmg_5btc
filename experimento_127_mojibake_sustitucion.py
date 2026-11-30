#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 127: romper la sustitucion del bloque mojibake de fase 3.2.
 ~1600 caracteres, ~25 simbolos. Frecuencia + recocido simulado con cuadrigramas.
 El corpus ingles sale del README y los docs del proyecto.
"""
import base64, hashlib, os, math, random
from collections import Counter
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
PW="250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"

raw=open(os.path.join(BASE_DIR,"ct_phase32.txt"),"rb").read().strip()
blob=base64.b64decode(raw)
salt=blob[8:16]; ct=blob[16:]
def evp(pw,salt,klen,ivlen,md):
    pw=pw.encode() if isinstance(pw,str) else pw
    dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dt=b"";kv=b""
    while len(kv)<klen+ivlen:
        h=dg()
        if dt: h.update(dt)
        h.update(pw);h.update(salt);dt=h.digest();kv+=dt
    return kv[:klen],kv[klen:klen+ivlen]
pt=None
for md in ("md5","sha256"):
    k,iv=evp(PW,salt,32,16,md)
    d=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
    p=d.update(ct)+d.finalize()
    pad=p[-1]
    if 1<=pad<=16 and p[-pad:]==bytes([pad])*pad: p=p[:-pad]
    if b"One for one" in p: pt=p; break
assert pt

# localizar el bloque raro
hi=[i for i,b in enumerate(pt) if b>127]
start=hi[0]; end=hi[-1]+1
block=pt[start:end]
print(f"bloque: bytes {start}..{end}  ({len(block)} caracteres)")
cnt=Counter(block)
print(f"simbolos distintos: {len(cnt)}")
print("frecuencias:")
for b_,n in cnt.most_common():
    print(f"   0x{b_:02x}  x{n:4d}  {n/len(block):.2%}")

# corpus ingles
corpus_parts=[]
for f in ("gsmg_repo\\README.md","hj_docs_WALKTHROUGH.md","hj_docs_CREATOR-INTEL.md","hj_docs_CREATOR-LOG.md"):
    p_=os.path.join(BASE_DIR,f)
    if os.path.exists(p_):
        corpus_parts.append(open(p_,encoding="utf-8",errors="ignore").read())
corpus="".join(corpus_parts).upper()
corpus=''.join(c for c in corpus if 'A'<=c<='Z')
print(f"\ncorpus: {len(corpus)} letras")
qc=Counter()
for i in range(len(corpus)-3): qc[corpus[i:i+4]]+=1
tot=sum(qc.values())
def qlog(g): return math.log((qc.get(g,0)+0.01)/(tot+0.01*26**4))

syms=[b_ for b_,_ in cnt.most_common()]
sym2idx={s:i for i,s in enumerate(syms)}
seq=[sym2idx[b_] for b_ in block]
AZ=list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")

def score(frm):
    t=''.join(frm[s] for s in seq)
    return sum(qlog(t[i:i+4]) for i in range(len(t)-3))

best=None; bestsc=-1e18
random.seed(7)
for restart in range(25):
    letters=AZ[:]; random.shuffle(letters)
    frm={s:letters[i] for i,s in enumerate(syms)}
    cur=score(frm)
    T=25.0
    for step in range(8000):
        a,b_=random.sample(range(len(syms)),2)
        sa,sb=syms[a],syms[b_]
        la,lb=frm[sa],frm[sb]
        frm[sa],frm[sb]=lb,la
        new=score(frm)
        dd=new-cur
        if dd>=0 or random.random()<math.exp(dd/max(T,1e-9)): cur=new
        else: frm[sa],frm[sb]=la,lb
        T*=0.9994
    if cur>bestsc: bestsc=cur; best=dict(frm)

plain=''.join(best[s] for s in seq)
print(f"\n=== MEJOR DESCIFRADO (score {bestsc:.0f}) ===")
for i in range(0,len(plain),100):
    print("  "+plain[i:i+100])
