#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 143: modelo de bigramas construido con el INGLES LIMPIO DEL AUTOR
(textos descifrados de fase2, fase3, fase3.2) + prosa de los docs.
Luego ascenso de coordenadas + basin-hopping sobre las 15 rotaciones.
"""
import base64, hashlib, os, math, random
from collections import Counter
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
def aes_dec(fn, pw):
    try:
        raw=open(os.path.join(BASE_DIR,fn),"rb").read().strip()
        try: blob=base64.b64decode(raw)
        except Exception: blob=raw
        if not blob.startswith(b"Salted__"): return b""
        salt=blob[8:16]; ct=blob[16:]
        for md in ("md5","sha256"):
            dg=hashlib.md5 if md=="md5" else hashlib.sha256
            dt=b"";kv=b""
            while len(kv)<48:
                h=dg()
                if dt: h.update(dt)
                h.update(pw.encode());h.update(salt);dt=h.digest();kv+=dt
            k,iv=kv[:32],kv[32:48]
            d=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
            p=d.update(ct)+d.finalize(); pad=p[-1]
            if 1<=pad<=16 and p[-pad:]==bytes([pad])*pad: p=p[:-pad]
            if sum(1 for x in p if 32<=x<127)/max(1,len(p))>0.3: return p
    except Exception: pass
    return b""

PW2="eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf"
PW3="1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
PW32="250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
texts=[]
for fn,pw in (("ct_phase2.txt",PW2),("ct_phase3.txt",PW3),("ct_phase32.txt",PW32)):
    p=aes_dec(fn,pw)
    print(f"{fn}: {len(p)} bytes descifrados")
    texts.append(p)

# bloque de 3.2
pt32=aes_dec("ct_phase32.txt",PW32)
hi=[i for i,b in enumerate(pt32) if b>127]
block=pt32[hi[0]:hi[-1]+1]
visible=pt32[:hi[0]]

corpus_parts=[visible.decode("latin1")]
for p in texts:
    corpus_parts.append(p.decode("latin1"))
for f in os.listdir(BASE_DIR):
    if f.endswith(".md"):
        corpus_parts.append(open(os.path.join(BASE_DIR,f),encoding="utf-8",errors="ignore").read())
corpus=''.join(c for c in " ".join(corpus_parts).upper() if 'A'<=c<='Z')
print(f"\ncorpus del autor+docs: {len(corpus)} letras")

bc=Counter(corpus[i:i+2] for i in range(len(corpus)-1)); tot=sum(bc.values())
BLOG={a+b: math.log((bc.get(a+b,0)+0.5)/(tot+0.5*676)) for a in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" for b in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
def score_bg(t):
    return sum(BLOG[t[i:i+2]] for i in range(len(t)-1))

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

random.seed(7)
best=([0]*P,-1e18)
for start in [[0]*P]+[[random.randrange(26) for _ in range(P)] for _ in range(40)]:
    r,s=ascent(start[:])
    if s>best[1]: best=(r[:],s); print(f"  nuevo best {s:.0f} {r}")
txt=render(best[0])
print(f"\n=== MEJOR score {best[1]:.0f} rots={best[0]} ===")
for i in range(0,len(txt),100): print("  "+txt[i:i+100])
EN=["THE","AND","YOU","THIS","THAT","FOR","NOT","ARE","WITH","ONE","HAVE","WILL","YOUR","FROM","THEY","THEN","WHAT","WHEN","MORE","SOME","JUST","ONLY","VERY","WERE","BEEN","THEIR","WOULD","COULD","SHOULD","RABBIT","KEY","PASSWORD","FIND","THINK","KNOW","MUST","WAKE","DESIGNED","POSITION","CONSCIOUSNESS"]
print("\npalabras:",[w for w in EN if w in txt])
