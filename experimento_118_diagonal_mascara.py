#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 118:
 A) la diagonal 7B/7N como mascara (14 bits) -> selecciones, 2x7-bit ASCII, indices planos.
 B) B/L/R = 2,12,18 aplicado a dbbi como posiciones repetidas/ciclicas.
"""
import numpy as np, os, json, base64, hashlib, itertools
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d=json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
dbbi=d["dbbi"]; faed=d["faed"]; abba1=d["abba1"]

img=np.array(Image.open(os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")).convert("RGB"))
r,g,b=img[...,0].astype(int),img[...,1].astype(int),img[...,2].astype(int)
rojo=(r>150)&(g<90)&(b<90); fr=np.where(rojo.mean(axis=1)>0.5)[0]; img=img[:fr.min()]
h,w=img.shape[:2];N=14;ch,cw=h/N,w/N
r,g,b=img[...,0].astype(int),img[...,1].astype(int),img[...,2].astype(int)
negro=(r<30)&(g<30)&(b<30)
def sl(i,j): return (slice(int(i*ch),int((i+1)*ch)),slice(int(j*cw),int((j+1)*cw)))
def diag_col(i):
    s=sl(i,i); return 'N' if negro[s].mean()>0.5 else 'W'
diag=[diag_col(i) for i in range(N)]
print("diagonal:",''.join(diag))
white=[i for i,c in enumerate(diag) if c=='W']
black=[i for i,c in enumerate(diag) if c=='N']
print("filas blancas:",white)
print("filas negras :",black)
print("indices planos blancos (15i):",[15*i for i in white])
print("indices planos negros  (15i):",[15*i for i in black])

bits=''.join('0' if c=='W' else '1' for c in diag)
print(f"diagonal bits: {bits}  2x7bit: {chr(int(bits[:7],2))!r} {chr(int(bits[7:],2))!r}")
print(f"  como entero: {int(bits,2)}  como hex: {hex(int(bits,2))}")

# ---------- A) candidatos de la diagonal ----------
cands={}
cands["diag_str"]=''.join(diag)
cands["diag_bits"]=bits
cands["diag_hex"]=hex(int(bits,2))[2:]
cands["diag_dec"]=str(int(bits,2))
cands["diag_2x7"]=chr(int(bits[:7],2))+chr(int(bits[7:],2))
cands["diag_2x7_rev"]=chr(int(bits[7:],2))+chr(int(bits[:7],2))
cands["white_rows"]=''.join(str(x) for x in white)
cands["black_rows"]=''.join(str(x) for x in black)
cands["white_flat"]=''.join(str(15*i) for i in white)
cands["black_flat"]=''.join(str(15*i) for i in black)
# selecciones de dbbi/faed en los indices planos
cands["dbbi_white"]=''.join(dbbi[(15*i)%len(dbbi)] for i in white)
cands["dbbi_black"]=''.join(dbbi[(15*i)%len(dbbi)] for i in black)
cands["faed_white"]=''.join(faed[(15*i)%len(faed)] for i in white)
cands["faed_black"]=''.join(faed[(15*i)%len(faed)] for i in black)
# diagonal como mascara sobre dbbi (14 posiciones ciclicas)
cands["dbbi_diagmask"]=''.join(dbbi[i] for i in range(len(dbbi)) if bits[i%14]=='1')
cands["dbbi_diagmask0"]=''.join(dbbi[i] for i in range(len(dbbi)) if bits[i%14]=='0')
# suma de filas
cands["white_sum"]=str(sum(white)); cands["black_sum"]=str(sum(black))

# ---------- B) B/L/R = 2,12,18 sobre dbbi ----------
blr=[2,12,18]
cands["blr_dbbi"]=''.join(dbbi[k%len(dbbi)] for k in blr)
cands["blr_dbbi_full"]=''.join(dbbi[(k*14)%len(dbbi)] for k in blr)
cands["blr_cells"]=''.join(dbbi[(k*15)%len(dbbi)] for k in blr)
cands["blr_rep"]=''.join(dbbi[k] for k in blr for _ in range(3))
cands["blr_101"]="101"
cands["blr_21812"]="21812"

# ---------- probar ----------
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

print(f"\n== {len(cands)} candidatos ==")
for k,v in cands.items():
    print(f"  {k:18} = {v[:60]!r}")
    for f in {v,v.lower(),hashlib.sha256(v.encode()).hexdigest()}:
        t(orc['salph'],f,'salph|'+k); t(orc['p32'],f,'p32|'+k); t(orc['cosmic'],f,'cosmic|'+k)
# como 4o ingrediente
yb=["72331477179103127151167191"]; ml=["6108766549978798108108736759668"]
lw=["lastwordsbeforearchichoice","theone"]
for a,b_,c_,e in itertools.product(yb,ml,lw,cands.values()):
    t(orc['cosmic'], hash_hex:=hashlib.sha256((a+b_+c_+e).encode()).hexdigest(), 'cosmic4|'+e[:12])
print("\nHITS:",hits)
