#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 130: calibrar las 15 columnas por ROTACION de la orden de frecuencias.
 - col0 fija el alfabeto (rank -> ETAOIN...)
 - col j: buscar la rotacion que alinea su ranking con el de col0
 - refinamiento final con cuadrigramas
"""
import base64, hashlib, math, os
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
AZ="ABCDEFGHIJKLMNOPQRSTUVWXYZ"
cols=[seq[j::P] for j in range(P)]
ranks=[]
for j in range(P):
    c=Counter(cols[j])
    r=[s for s,_ in c.most_common()]
    r += [s for s in range(len(syms)) if s not in r]
    ranks.append(r)

# alinear cada columna con la orden de la columna de mayor IC
def align_score(rj, r0, rot):
    # simbolo rj[i] deberia coincidir con r0[(i+rot)%26]
    return sum(1 for i in range(26) if rj[i]==r0[(i+rot)%26])
base=0
best_rots=[]
for j in range(P):
    sc_=[(align_score(ranks[j],ranks[base],rot),rot) for rot in range(26)]
    sc_.sort(reverse=True)
    best_rots.append(sc_[0][1])
print("rotaciones alineadas:",best_rots)

# construir con la rotacion
maps=[]
for j in range(P):
    rot=best_rots[j]
    mp={}
    for i,s in enumerate(ranks[j]):
        mp[s]=ENG[(i-rot)%26]
    maps.append(mp)
plain=''.join(maps[i%P][seq[i]] for i in range(N))
print("\n=== alineado por rotacion ===")
for i in range(0,700,100):
    print("  "+plain[i:i+100])

# ---------- refinamiento con cuadrigramas ----------
corpus_parts=[]
for f in ("gsmg_repo\\README.md","hj_docs_WALKTHROUGH.md","hj_docs_CREATOR-INTEL.md","hj_docs_CREATOR-LOG.md"):
    p_=os.path.join(BASE_DIR,f)
    if os.path.exists(p_): corpus_parts.append(open(p_,encoding="utf-8",errors="ignore").read())
corpus=''.join(c for c in "".join(corpus_parts).upper() if 'A'<=c<='Z')
qc=Counter(corpus[i:i+4] for i in range(len(corpus)-3)); tot=sum(qc.values())
def qlog(g): return math.log((qc.get(g,0)+0.01)/(tot+0.01*26**4))

# refinar: probar todas las 26 rotaciones GLOBALES + ajuste fino por columna
def render(rots):
    m=[]
    for j in range(P):
        mp={}
        for i,s in enumerate(ranks[j]): mp[s]=ENG[(i-rots[j])%26]
        m.append(mp)
    res=['']*N
    for i in range(N): res[i]=m[i%P][seq[i]]
    return ''.join(res)
def score(t): return sum(qlog(t[i:i+4]) for i in range(len(t)-3))

best=list(best_rots); bsc=score(render(best))
print(f"\nscore inicial: {bsc:.0f}")
improved=True
it=0
while improved and it<6:
    improved=False; it+=1
    for j in range(P):
        cur=best[j]; bestj=cur; bj=bsc
        for r in range(26):
            if r==cur: continue
            trial=best[:]; trial[j]=r
            s=score(render(trial))
            if s>bj: bj=s; bestj=r
        if bestj!=cur:
            best[j]=bestj; bsc=bj; improved=True
final=render(best)
print(f"score final: {bsc:.0f}   rots={best}")
print("\n=== FINAL ===")
for i in range(0,len(final),100):
    print("  "+final[i:i+100])

# como clave: sha256 del texto
print("\n--- posibles claves ---")
for name,txt in (("final",final),("lower",final.lower()),("clean",''.join(c for c in final.lower() if c.isalpha()))):
    print(f"  {name}: sha256={hashlib.sha256(txt.encode()).hexdigest()}")
