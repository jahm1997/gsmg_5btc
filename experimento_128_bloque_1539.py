#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 128: el bloque de 1539 bytes (26 simbolos, distribucion PLANA).
 - Beaufort / Vigenere sobre el alfabeto de 26 simbolos con varias claves
 - transformaciones de byte (xor, nibble, low5)
 - recocido simulado corregido (por si fuera sustitucion)
"""
import base64, hashlib, os, math, random
from collections import Counter
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
PW="250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
raw=open(os.path.join(BASE_DIR,"ct_phase32.txt"),"rb").read().strip()
blob=base64.b64decode(raw); salt=blob[8:16]; ct=blob[16:]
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
hi=[i for i,b in enumerate(pt) if b>127]
block=pt[hi[0]:hi[-1]+1]
cnt=Counter(block)
syms=[b for b,_ in cnt.most_common()]
idx={s:i for i,s in enumerate(syms)}
seq=[idx[b] for b in block]
print(f"bloque {len(block)} bytes, {len(syms)} simbolos")

AZ=list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
keys=["THEMATRIXHASYOU","FUBCDORA","ORACLEQUEEN","MATRIX","NEO","CAUSALITY",
      "SAFENET","LUNA","HSM","KEYMAKER","ARCHITECT","SALVATION","THIS PASSWORD",
      "LASTWORDSBEFOREARCHICHOICE","MATRIXSUMLIST","ENTRE"]

def trans(seq,key,mode):
    k=[AZ.index(c) for c in key.upper() if c in AZ]
    out=[]
    for i,s in enumerate(seq):
        kk=k[i%len(k)]
        if mode=="beau": v=(kk-s)%26
        elif mode=="vig": v=(s-kk)%26
        else: v=(s+kk)%26
        out.append(AZ[v])
    return ''.join(out)

print("\n=== Beaufort/Vigenere sobre 26 simbolos ===")
for k_ in keys:
    for mode in ("beau","vig","sum"):
        t=trans(seq,k_,mode)
        # puntuar: palabras inglesas
        words=["THE","AND","YOU","WILL","THIS","THAT","FOR","NOT","ARE","WITH","ONE","HIS","HER","FROM","HAVE"]
        sc=sum(1 for w in words if w in t)
        if sc>=2:
            print(f"  [{sc}] {mode}:{k_} -> {t[:120]}")

# ---------- transformaciones de byte ----------
print("\n=== transformaciones de byte -> ascii ===")
def show(name, data):
    printable=sum(1 for b in data if 32<=b<127)/max(1,len(data))
    if printable>0.9:
        print(f"  {name} ({printable:.0%}): {data[:120]!r}")
for x in (0x20,0x40,0x80,0xC0,0x41,0x61,0x10,0x0F):
    show(f"xor 0x{x:02x}", bytes(b^x for b in block))
    show(f"add 0x{x:02x}", bytes((b+x)&0xFF for b in block))
    show(f"sub 0x{x:02x}", bytes((b-x)&0xFF for b in block))
show("low4", bytes(b&0x0F for b in block))
show("low5", bytes(b&0x1F for b in block))
show("high", bytes(b>>4 for b in block))
show("bitrev", bytes(int(f"{b:08b}"[::-1],2) for b in block))

# ---------- recocido corregido ----------
corpus_parts=[]
for f in ("gsmg_repo\\README.md","hj_docs_WALKTHROUGH.md","hj_docs_CREATOR-INTEL.md"):
    p_=os.path.join(BASE_DIR,f)
    if os.path.exists(p_): corpus_parts.append(open(p_,encoding="utf-8",errors="ignore").read())
corpus=''.join(c for c in "".join(corpus_parts).upper() if 'A'<=c<='Z')
qc=Counter(corpus[i:i+4] for i in range(len(corpus)-3)); tot=sum(qc.values())
def qlog(g): return math.log((qc.get(g,0)+0.01)/(tot+0.01*26**4))
def score(letters):
    t=''.join(letters[s] for s in seq)
    return sum(qlog(t[i:i+4]) for i in range(len(t)-3))
best=None;bsc=-1e18
random.seed(11)
for restart in range(15):
    letters=AZ[:]; random.shuffle(letters)
    cur=score(letters); T=25.0
    for step in range(6000):
        a,b_=random.sample(range(len(syms)),2)
        letters[a],letters[b_]=letters[b_],letters[a]
        new=score(letters); dd=new-cur
        if dd>=0 or random.random()<math.exp(dd/max(T,1e-9)): cur=new
        else: letters[a],letters[b_]=letters[b_],letters[a]
        T*=0.9994
    if cur>bsc: bsc=cur; best=letters[:]
plain=''.join(best[s] for s in seq)
print(f"\n=== recocido (score {bsc:.0f}) ===")
print("  "+plain[:200])
