#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 117: VALIDACION de dbbi(91) contra los triangulos de 91.
 1) tasa de acierto de dbbi (en varias reglas de bit) vs bits reales del
    triangulo superior/inferior, en varios ordenes. Baseline ~50%.
 2) cruces (xor, suma, etc.) de los mejores -> ASCII -> claves.
"""
import numpy as np, os, json, base64, hashlib, itertools
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d=json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
dbbi=d["dbbi"]

img=np.array(Image.open(os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")).convert("RGB"))
r,g,b=img[...,0].astype(int),img[...,1].astype(int),img[...,2].astype(int)
rojo=(r>150)&(g<90)&(b<90); fr=np.where(rojo.mean(axis=1)>0.5)[0]; img=img[:fr.min()]
h,w=img.shape[:2];N=14;ch,cw=h/N,w/N
r,g,b=img[...,0].astype(int),img[...,1].astype(int),img[...,2].astype(int)
negro=(r<30)&(g<30)&(b<30)
def sl(i,j): return (slice(int(i*ch),int((i+1)*ch)),slice(int(j*cw),int((j+1)*cw)))
def bit(i,j):
    s=sl(i,j)
    az=((r[s]>40)&(r[s]<100)&(b[s]>160)).mean()>0.3
    return 1 if (negro[s].mean()>0.5 or az) else 0
B=[[bit(i,j) for j in range(N)] for i in range(N)]

def spiral_order(N):
    idx=[]; top,bot,left,right=0,N-1,0,N-1
    while top<=bot and left<=right:
        for i in range(top,bot+1): idx.append((i,left))
        left+=1
        for j in range(left,right+1): idx.append((bot,j))
        bot-=1
        if left<=right:
            for i in range(bot,top-1,-1): idx.append((i,right))
            right-=1
        if top<=bot:
            for j in range(right,left-1,-1): idx.append((top,j))
            top+=1
    return idx

def cells_upper(order):
    return [(i,j) for (i,j) in order if j>i]
def cells_lower(order):
    return [(i,j) for (i,j) in order if j<i]
def cells_diag(order):
    return [(i,j) for (i,j) in order if j==i]

orders={
 "rowmajor": [(i,j) for i in range(N) for j in range(N)],
 "colmajor": [(i,j) for j in range(N) for i in range(N)],
 "rowmajor_rev": [(i,j) for i in range(N) for j in range(N)][::-1],
 "spiral": spiral_order(N),
}
M=dict(zip('abcdefghi','123456789'))
dvals=[int(M[c]) for c in dbbi]
rules={
 "odd": [v%2 for v in dvals],
 "ge5": [1 if v>=5 else 0 for v in dvals],
 "a0_par": [(v-1)%2 for v in dvals],
 "min3": [1 if v in (1,2,3) else 0 for v in dvals],
}

print("== tasa de acierto dbbi vs triangulos (baseline 50%) ==")
best=[]
for oname,order in orders.items():
    for tri,cells in (("up",cells_upper(order)),("lo",cells_lower(order))):
        actual=[B[i][j] for i,j in cells]
        for rname,db in rules.items():
            for inv in (0,1):
                cand=[1-x for x in db] if inv else db
                n=min(len(cand),len(actual))
                # probar tambien reverso
                for rev in (0,1):
                    c2=cand[::-1] if rev else cand
                    acc=sum(1 for a,bb in zip(c2[:n],actual[:n]) if a==bb)/n
                    best.append((acc,oname,tri,rname,inv,rev,n))
best.sort(reverse=True)
for acc,on,tri,rn,inv,rev,n in best[:12]:
    print(f"  {acc:.1%}  {on:12} {tri} regla={rn:7} inv={inv} rev={rev}  (n={n})")

# ---------- cruces de los mejores ----------
def bits2ascii(bits):
    n=len(bits)//8*8
    return ''.join(chr(int(bits[k:k+8],2)) for k in range(0,n,8))

cands={}
for acc,on,tri,rn,inv,rev,n in best[:6]:
    order=orders[on]; cells=cells_upper(order) if tri=="up" else cells_lower(order)
    actual=[B[i][j] for i,j in cells]
    db=rules[rn]; db=[1-x for x in db] if inv else db
    if rev: db=db[::-1]
    m=min(len(actual),len(db))
    for opname,op in (("xor",lambda a,b:a^b),("and",lambda a,b:a&b),("or",lambda a,b:a|b)):
        bits=''.join(str(op(a,b_)) for a,b_ in zip(actual[:m],db[:m]))
        cands[f"{on}_{tri}_{rn}_{inv}_{rev}_{opname}"]=bits2ascii(bits)
        cands[f"{on}_{tri}_{rn}_{inv}_{rev}_{opname}_bits"]=bits

print(f"\n== candidatos generados: {len(cands)} ==")
for k,v in list(cands.items())[:8]:
    print(f"  {k}: {v[:50]!r}")

# probar
def lo_o(fn):
    with open(os.path.join(BASE_DIR,fn),"rb") as f: x=f.read().strip()
    if x.startswith(b"Salted__"): return x
    try:
        y=base64.b64decode(x)
        if y.startswith(b"Salted__"): return y
    except Exception: pass
    return x
orc={'salph':lo_o("ct_salphaseion.txt"),'p32':lo_o("ct_p32_trailing.txt"),'cosmic':lo_o("ct_cosmic.txt")}
def evp(pw,salt,md='md5'):
    if isinstance(pw,str): pw=pw.encode()
    dg=hashlib.md5 if md=='md5' else hashlib.sha256
    dt=b'';kv=b''
    while len(kv)<48:
        h=dg()
        if dt: h.update(dt)
        h.update(pw);h.update(salt);dt=h.digest();kv+=dt
    return kv[:32],kv[32:48]
def rt(x): return sum(1 for c in x if 32<=c<=126 or c in (10,13))/max(1,len(x))
hits=0
def t(o,pw,l):
    global hits
    s=o[8:16];ct=o[16:]
    for md in ('md5','sha256'):
        k,iv=evp(pw,s,md)
        try:
            dd=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
            pt=dd.update(ct)+dd.finalize()
        except Exception: continue
        p=pt[-1]
        if 1<=p<=16 and pt[-p:]==bytes([p])*p: pt=pt[:-p]
        if len(pt)>8 and rt(pt)>0.85:
            print('*** HIT',l,md,pt[:150]); hits+=1

for k,v in cands.items():
    if not v: continue
    for f in {v,v.lower(),hashlib.sha256(v.encode()).hexdigest()}:
        t(orc['salph'],f,'salph|'+k); t(orc['p32'],f,'p32|'+k); t(orc['cosmic'],f,'cosmic|'+k)
print("HITS:",hits)
