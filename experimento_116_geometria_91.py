#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 116: la geometria 91 + 14 + 91 = 196.
 - bits reales del triangulo superior (91), diagonal (14), triangulo inferior (91)
 - contraste con dbbi (91 chars)
 - cruces como claves e ingrediente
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
negro=(r<30)&(g<30)&(b<30); blanco=(r>200)&(g>200)&(b>200)
def sl(i,j): return (slice(int(i*ch),int((i+1)*ch)),slice(int(j*cw),int((j+1)*cw)))
def col(i,j):
    s=sl(i,j)
    az=((r[s]>40)&(r[s]<100)&(b[s]>160)).mean()>0.3
    am=((r[s]>200)&(g[s]>200)&(b[s]<100)).mean()>0.3
    if az: return 'A'
    if am: return 'Y'
    return 'N' if negro[s].mean()>0.5 else 'W'
board=[[col(i,j) for j in range(N)] for i in range(N)]

up=[];lo_=[];diag=[]
for i in range(N):
    for j in range(N):
        if j>i: up.append(board[i][j])
        elif j<i: lo_.append(board[i][j])
        else: diag.append(board[i][j])
print(f"superior={len(up)} diagonal={len(diag)} inferior={len(lo_)}")
print("diagonal:",''.join(diag))
print("up:",''.join(up))
print("lo:",''.join(lo_))

M=dict(zip('abcdefghi','123456789'))
dvals=[int(M[c]) for c in dbbi]
dv=''.join(str(x) for x in dvals)
print(f"\ndbbi valores ({len(dv)} digitos): {dv[:60]}...")

# conversion de colores a bits (N=1, W=0, A=1, Y=0)
def tobits(s): return ''.join('1' if c in 'NA' else '0' for c in s)
up_b=tobits(''.join(up)); lo_b=tobits(''.join(lo_)); dg_b=tobits(''.join(diag))
print(f"up bits : {up_b[:60]}...")
print(f"lo bits : {lo_b[:60]}...")
print(f"dg bits : {dg_b}")

cands={}
cands["up"]=''.join(up); cands["lo"]=''.join(lo_); cands["diag"]=''.join(diag)
cands["up_bits"]=up_b; cands["lo_bits"]=lo_b; cands["dg_bits"]=dg_b
cands["up_lo"]=''.join(up)+''.join(lo_)
cands["lo_up"]=''.join(lo_)+''.join(up)
cands["diag_up_lo"]=''.join(diag)+''.join(up)+''.join(lo_)
# comparar dbbi con up (91)
diff=''.join('1' if a!=b else '0' for a,b in zip(up_b,dv))
cands["diff_up_dbbi"]=diff
cands["up_bits_plus_dv"]=up_b+dv
# ascii de bits
def bits2ascii(bits):
    n=len(bits)//8*8
    return ''.join(chr(int(bits[k:k+8],2)) for k in range(0,n,8))
cands["up_ascii"]=bits2ascii(up_b); cands["lo_ascii"]=bits2ascii(lo_b)
cands["up_dg_ascii"]=bits2ascii(up_b+dg_b)
cands["lo_dg_ascii"]=bits2ascii(lo_b+dg_b)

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

print(f"\n== probando {len(cands)} candidatos ==")
for k,v in cands.items():
    for f in {v,v.lower(),hashlib.sha256(v.encode()).hexdigest()}:
        t(orc['salph'],f,'salph|'+k); t(orc['p32'],f,'p32|'+k); t(orc['cosmic'],f,'cosmic|'+k)
yb=["72331477179103127151167191","BYYYBBBYBBB"]; ml=["6108766549978798108108736759668"]
lw=["lastwordsbeforearchichoice","theone"]
for a,b_,c_,e in itertools.product(yb,ml,lw,cands.values()):
    t(orc['cosmic'], hash_hex:=hashlib.sha256((a+b_+c_+e).encode()).hexdigest(), 'cosmic4|'+e[:12])
print("HITS:",hits)
