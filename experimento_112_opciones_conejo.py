#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 112: opciones del conejo.
- indices planos reales de las 7 celdas del conejo (row-major y col-major, 0 y 1-indexed)
- el ojo (7,6) = 104 ??
- las 7 celdas como mascara sobre dbbi y faed
- todo como clave de los 3 oraculos y como 4o ingrediente
"""
import numpy as np, os, json, hashlib, base64, itertools
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d=json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
dbbi, faed = d["dbbi"], d["faed"]

# celdas del conejo segun HALLAZGO_VISUAL_HUMANO
RABBIT=[(6,6),(6,7),(7,6),(7,7),(7,8),(7,9),(8,6)]
COUNT ={(6,6):4,(6,7):9,(7,6):6,(7,7):3,(7,8):9,(7,9):4,(8,6):2}

print("== indices de las celdas del conejo ==")
row_idx=[]; col_idx=[]
for (i,j) in RABBIT:
    r0=i*14+j; c0=j*14+i
    row_idx.append(r0); col_idx.append(c0)
    print(f"  ({i},{j}) count={COUNT[(i,j)]}  row-major0={r0} (1-idx {r0+1})  col-major0={c0} (1-idx {c0+1})")
print("  row1 =", [x+1 for x in row_idx])
print("  col1 =", [x+1 for x in col_idx])

# mascara sobre dbbi y faed
def sel(s, idxs):
    return ''.join(s[k % len(s)] for k in idxs)
print("\n== selecciones sobre dbbi/faed ==")
for name, idxs in [("row0",row_idx),("col0",col_idx),
                   ("row1",[x+1 for x in row_idx]),("col1",[x+1 for x in col_idx])]:
    print(f"  {name} dbbi: {sel(dbbi,idxs)}   faed: {sel(faed,idxs)}")

# candidatos
cands={}
for name, idxs in [("row0",row_idx),("col0",col_idx),("row1",[x+1 for x in row_idx]),("col1",[x+1 for x in col_idx])]:
    cands[f"sel_dbbi_{name}"]=sel(dbbi,idxs)
    cands[f"sel_faed_{name}"]=sel(faed,idxs)
cands["vec_7"]="4963942"
cands["vec_7_letters"]="difcidb"
cands["vec_4_letters"]="difc"
cands["eye_104"]="104"
cands["eye_714"]="714"
cands["eye_0x714"]="0x714"
cands["eye_1812"]="1812"
cands["eye_21"]="21"
cands["flat_all"]="".join(str(x) for x in row_idx)
cands["flat_all1"]="".join(str(x+1) for x in row_idx)
cands["flats_78_10"]="90,91,104,105,106,107,118"
cands["rabbit_bit"]="RABBIT"
cands["rab_bit"]="RABBIT"
cands["segment_row8"]="".join(str(x) for x in [0,0,0,0,0,1,0,0])

def load_o(fn):
    with open(os.path.join(BASE_DIR,fn),"rb") as f: x=f.read().strip()
    if x.startswith(b"Salted__"): return x
    try:
        y=base64.b64decode(x)
        if y.startswith(b"Salted__"): return y
    except Exception: pass
    return x
oracles={n:load_o(f) for n,f in [("salph","ct_salphaseion.txt"),("p32","ct_p32_trailing.txt"),("cosmic","ct_cosmic.txt")]}
def evp(pw,salt,md="md5"):
    if isinstance(pw,str): pw=pw.encode()
    dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dtmp=b"";kiv=b""
    while len(kiv)<48:
        h=dg()
        if dtmp: h.update(dtmp)
        h.update(pw);h.update(salt);dtmp=h.digest();kiv+=dtmp
    return kiv[:32],kiv[32:48]
def ratio(x): return sum(1 for c in x if 32<=c<=126 or c in (10,13))/max(1,len(x))
hits=0
def t(o,pw,label):
    global hits
    salt=o[8:16]; ct=o[16:]
    for md in ("md5","sha256"):
        k,iv=evp(pw,salt,md)
        try:
            dec=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
            pt=dec.update(ct)+dec.finalize()
        except Exception: continue
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)>8 and ratio(pt)>0.85:
            print(f"*** HIT {label} [{md}] {pt[:150]!r}"); hits+=1

print(f"\n== probando {len(cands)} candidatos del conejo ==")
for k,v in cands.items():
    for form in {v, v.lower(), hashlib.sha256(v.encode()).hexdigest()}:
        t(oracles["salph"], form, f"salph|{k}")
        t(oracles["p32"], form, f"p32|{k}")
        t(oracles["cosmic"], form, f"cosmic|{k}")

# como 4o ingrediente
yb=["72331477179103127151167191","BYYYBBBYBBB"]
ml=["6108766549978798108108736759668"]
lw=["lastwordsbeforearchichoice","theone"]
n=0
for a,b_,c_,e in itertools.product(yb,ml,lw,cands.values()):
    for sep in (""," "):
        concat=f"{a}{sep}{b_}{sep}{c_}{sep}{e}"; n+=1
        t(oracles["cosmic"], hash_hex:=hashlib.sha256(concat.encode()).hexdigest(), f"cosmic4|{e[:14]}")
print(f"  4to ingrediente: {n} combinaciones")
print("HITS:",hits)
