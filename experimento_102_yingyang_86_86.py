#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 102: el 'ying yang' como patron 86/86 del tablero 14x14.
Genera claves desde:
 - 172 celdas no coloreadas en orden row-major y col-major (negro=1/blanco=0 y inverso)
 - posiciones de las 86 negras (bytes, mod 256, concatenadas)
 - el ancla #FEFEFE (col-major 64 / row-major 103-104)
Prueba como 4o ingrediente de cosmic (con los otros 3) y como clave de salph_inner.
"""
import hashlib, base64, os, json, itertools
import numpy as np
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

img = np.array(Image.open(os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")).convert("RGB"))
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
rojo = (r>150)&(g<90)&(b<90); fr = np.where(rojo.mean(axis=1)>0.5)[0]
if len(fr): img = img[:fr.min()]
h,w = img.shape[:2]; N=14; ch,cw=h/N,w/N
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
BLUE=[(0,5),(1,2),(1,10),(2,7),(3,4),(4,1),(6,3),(7,0),(8,5),(9,2),(12,1),(13,2),(8,13),(11,8),(13,10)]
YELLOW=[(0,13),(4,9),(5,6),(5,10),(6,11),(7,12),(9,6),(10,7),(12,9)]
colored=set(BLUE+YELLOW)
negro=(r<30)&(g<30)&(b<30)
def sl(i,j): return (slice(int(i*ch),int((i+1)*ch)), slice(int(j*cw),int((j+1)*cw)))

cells_row=[]; cells_col=[]
for i in range(N):
    for j in range(N):
        if (i,j) not in colored:
            cells_row.append((i,j, 1 if negro[sl(i,j)].mean()>0.5 else 0))
for j in range(N):
    for i in range(N):
        if (i,j) not in colored:
            cells_col.append((i,j, 1 if negro[sl(i,j)].mean()>0.5 else 0))

def to_bytes(bits, pad=True):
    if pad:
        bits = bits + '0'*((8-len(bits)%8)%8)
    return bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8))

def to_hex(bits): return to_bytes(bits).hex()

bits_row = ''.join(str(x) for _,_,x in cells_row)
bits_col = ''.join(str(x) for _,_,x in cells_col)
inv_row = ''.join('1' if c=='0' else '0' for c in bits_row)
inv_col = ''.join('1' if c=='0' else '0' for c in bits_col)

print(f"172 celdas row-major: {len(bits_row)} bits -> {len(to_bytes(bits_row))} bytes")
print(f"  hex row : {to_hex(bits_row)}")
print(f"  hex col : {to_hex(bits_col)}")

# posiciones de las 86 negras
pos_row=[i for i,(_,_,v) in enumerate(cells_row) if v==1]
pos_col=[i for i,(_,_,v) in enumerate(cells_col) if v==1]
pos_as_bytes = bytes(p%256 for p in pos_row)
pos_as_hex = pos_as_bytes.hex()

yy = {
 "bits_row": bits_row,
 "bits_col": bits_col,
 "hex_row": to_hex(bits_row),
 "hex_col": to_hex(bits_col),
 "hex_row_inv": to_hex(inv_row),
 "hex_col_inv": to_hex(inv_col),
 "pos_row_hex": pos_as_hex,
 "pos_col_hex": bytes(p%256 for p in pos_col).hex(),
 "86": "86", "8686": "8686", "172": "172",
 "64": "64", "104": "104", "103": "103", "101010": "101010",
 "886644": "8866", "fe": "fefefe", "fefefe": "fefefe",
}
# sumas de filas/columnas de blancas y negras (ya validadas)
yy["filas_negras"]="58765643787767"; yy["cols_negras"]="78597535657667"
yy["filas_blancas"]="74677689546665"; yy["cols_blancas"]="64646797774775"
yy["negras_conc"]="5876564378776778597535657667"

# ---- oraculos ----
def load_o(fn):
    with open(os.path.join(BASE_DIR,fn),"rb") as f: d=f.read().strip()
    if d.startswith(b"Salted__"): return d
    try:
        x=base64.b64decode(d)
        if x.startswith(b"Salted__"): return x
    except Exception: pass
    return d
def evp(pw,salt,md):
    if isinstance(pw,str): pw=pw.encode()
    if isinstance(salt,str): salt=salt.encode()
    dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dtmp=b""; kiv=b""
    while len(kiv)<48:
        h=dg()
        if dtmp: h.update(dtmp)
        h.update(pw); h.update(salt); dtmp=h.digest(); kiv+=dtmp
    return kiv[:32],kiv[32:48]
def ratio(x): return sum(1 for c in x if 32<=c<=126 or c in (10,13))/max(1,len(x))

hits=0
oracles={n:load_o(f) for n,f in [("salph","ct_salphaseion.txt"),
                                 ("p32","ct_p32_trailing.txt"),
                                 ("cosmic","ct_cosmic.txt")]}

def try_key(name, val):
    global hits
    for form in {val, val.lower(), hashlib.sha256(val.encode()).hexdigest(),
                 hashlib.sha256(hashlib.sha256(val.encode()).digest()).hexdigest()}:
        for oname,oracle in oracles.items():
            salt=oracle[8:16]; ct=oracle[16:]
            for md in ("md5","sha256"):
                key,iv=evp(form,salt,md)
                try:
                    dec=Cipher(algorithms.AES(key),modes.CBC(iv),backend=default_backend()).decryptor()
                    pt=dec.update(ct)+dec.finalize()
                except Exception: continue
                pad=pt[-1]
                if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
                if len(pt)>8 and ratio(pt)>0.85:
                    print(f"\n*** HIT {oname} [yy={name}] [{md}] {pt[:250]!r}")
                    hits+=1

# 1) como clave directa de salph_inner / p32 / cosmic
for name,v in yy.items():
    try_key(name, v)

# 2) como 4o ingrediente de cosmic
yb=["72331477179103127151167191","BYYYBBBYBBB","23571113171923"]
ml=["6108766549978798108108736759668","610876654997879"]
lw=["lastwordsbeforearchichoice","theone","ciaobella"]
print("\nProbando como 4o ingrediente de cosmic...")
for a,bb,c,d in itertools.product(yb,ml,lw,list(yy.values())):
    concat=a+bb+c+d
    for form in (concat, hashlib.sha256(concat.encode()).hexdigest()):
        for oname,oracle in oracles.items():
            if oname!="cosmic": continue
            salt=oracle[8:16]; ct=oracle[16:]
            for md in ("md5","sha256"):
                key,iv=evp(form,salt,md)
                try:
                    dec=Cipher(algorithms.AES(key),modes.CBC(iv),backend=default_backend()).decryptor()
                    pt=dec.update(ct)+dec.finalize()
                except Exception: continue
                pad=pt[-1]
                if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
                if len(pt)>8 and ratio(pt)>0.85:
                    print(f"\n*** HIT cosmic [4to={d[:20]}] {pt[:250]!r}")
                    hits+=1
print(f"\nTOTAL HITS: {hits}")
