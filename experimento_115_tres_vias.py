#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 115: las 3 vias del split('b').
 1) longitudes [0..6] como secuencia
 2) las 3 partes vacias B=2, L=12, R=18 sobre el tablero
 3) las 26 partes como tabla/checkerboard
Todo contra los 3 oraculos.
"""
import numpy as np, os, json, base64, hashlib, string, itertools
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d=json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
dbbi=d["dbbi"]
parts=dbbi.split('b')
lens=[len(p) for p in parts]

# tablero real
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

print("longitudes:",lens)
print("suma longitudes:",sum(lens))

# ---------- 1) longitudes ----------
cands={}
cands["lens_digits"]=''.join(str(x) for x in lens)
cands["lens_letters"]=''.join(chr(64+x) if 1<=x<=26 else '?' for x in lens)
# acumuladas
acc=[];t=0
for x in lens: t+=x; acc.append(t)
cands["acc"]=''.join(str(x) for x in acc)
cands["acc_mod26"]=''.join(chr(65+(x%26)) for x in acc)
# longitudes +1 como letras (0->A..6->G)
cands["lens_A0"]=''.join(chr(65+x) for x in lens)
# permutacion: orden de longitudes
order=sorted(range(26), key=lambda i:(lens[i],i))
cands["perm_alpha"]=''.join(string.ascii_uppercase[i] for i in order)

# ---------- 2) B=2 L=12 R=18 sobre el tablero ----------
print("\n== posiciones 2, 12, 18 ==")
for k in (2,12,18):
    rm=(k//14,k%14); cm=(k%14,k//14)
    print(f"  k={k}: row-major {rm} bit={bit(*rm)}  |  col-major {cm} bit={bit(*cm)}")
rm_bits=''.join(str(bit(k//14,k%14)) for k in (2,12,18))
cm_bits=''.join(str(bit(k%14,k//14)) for k in (2,12,18))
print(f"  bits row-major: {rm_bits}   col-major: {cm_bits}")
cands["blr_rowbits"]=rm_bits; cands["blr_colbits"]=cm_bits
cands["blr"]="BLR"; cands["blr_num"]="21218"; cands["blr_num2"]="2,12,18"
# simetricos
cands["blr_sym"]="".join(f"{196-k}" for k in (2,12,18))

# ---------- 3) las 26 partes como tabla ----------
def val(p):
    if not p: return 0
    return int(''.join(str('abcdefghi'.index(c)+1) for c in p))
vals=[val(p) for p in parts]
cands["parts_vals"]=''.join(str(v) for v in vals)
cands["parts_vals_mod26"]=''.join(chr(65+(v%26)) for v in vals)
cands["parts_concat"]=''.join(parts)
# cada parte -> su letra si es 1 digito
single=''.join(p if len(p)==1 else '?' for p in parts)
cands["parts_single"]=single
# prefijos comunes
cands["parts_first"]=''.join(p[0] if p else '?' for p in parts)

# ---------- probar ----------
def lo(fn):
    with open(os.path.join(BASE_DIR,fn),"rb") as f: x=f.read().strip()
    if x.startswith(b"Salted__"): return x
    try:
        y=base64.b64decode(x)
        if y.startswith(b"Salted__"): return y
    except Exception: pass
    return x
orc={'salph':lo("ct_salphaseion.txt"),'p32':lo("ct_p32_trailing.txt"),'cosmic':lo("ct_cosmic.txt")}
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
# como 4o ingrediente
yb=["72331477179103127151167191","BYYYBBBYBBB"]; ml=["6108766549978798108108736759668"]
lw=["lastwordsbeforearchichoice","theone"]
for a,b_,c_,e in itertools.product(yb,ml,lw,cands.values()):
    t(orc['cosmic'], hash_hex:=hashlib.sha256((a+b_+c_+e).encode()).hexdigest(), 'cosmic4|'+e[:12])
print("HITS:",hits)
