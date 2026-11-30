#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 113: el DIBUJO del conejo como 130 bits (10x13 sub-bloques de 15px).
Se decodifica row-major, col-major, y variantes; se prueba contra los 3 oraculos.
"""
import numpy as np, os, base64, hashlib, itertools
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
img = np.array(Image.open(os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")).convert("RGB"))
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
rojo=(r>150)&(g<90)&(b<90); fr=np.where(rojo.mean(axis=1)>0.5)[0]
img=img[:fr.min()]
gray=img.mean(axis=2)

# sub-grid del conejo: 15px por sub-bloque
gy0,gy1 = 30,40     # 10 filas
gx0,gx1 = 32,45     # 13 columnas
S=15
sub=np.zeros((gy1-gy0, gx1-gx0),dtype=int)
for i in range(gy1-gy0):
    for j in range(gx1-gx0):
        blk=gray[(gy0+i)*S:(gy0+i+1)*S, (gx0+j)*S:(gx0+j+1)*S]
        if blk.size: sub[i,j]=1 if blk.mean()<128 else 0

print("== dibujo del conejo (10x13 sub-bloques, 1=negro) ==")
for row in sub:
    print("  "+''.join('#' if v else '.' for v in row))

def bits_to_ascii(bits):
    n=len(bits)//8*8
    return ''.join(chr(int(bits[k:k+8],2)) for k in range(0,n,8))

row_bits = ''.join(str(v) for v in sub.flatten())
col_bits = ''.join(str(v) for v in sub.T.flatten())
print(f"\nrow-major ({len(row_bits)} bits) -> {bits_to_ascii(row_bits)!r}")
print(f"col-major ({len(col_bits)} bits) -> {bits_to_ascii(col_bits)!r}")
print(f"row inverso -> {bits_to_ascii(row_bits[::-1])!r}")
print(f"col inverso -> {bits_to_ascii(col_bits[::-1])!r}")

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
            d=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
            pt=d.update(ct)+d.finalize()
        except Exception: continue
        p=pt[-1]
        if 1<=p<=16 and pt[-p:]==bytes([p])*p: pt=pt[:-p]
        if len(pt)>8 and rt(pt)>0.85:
            print('*** HIT',l,md,pt[:150]); hits+=1

cands = {
 "row_bits":row_bits, "col_bits":col_bits,
 "row_ascii":bits_to_ascii(row_bits), "col_ascii":bits_to_ascii(col_bits),
 "row_rev":bits_to_ascii(row_bits[::-1]), "col_rev":bits_to_ascii(col_bits[::-1]),
 "row_hex":hex(int(row_bits,2))[2:], "col_hex":hex(int(col_bits,2))[2:],
}
# tambien: contar negros por fila y por columna
rowsum="".join(str(sum(row)) for row in sub)
colsum="".join(str(sum(sub[:,j])) for j in range(sub.shape[1]))
cands["rowsum"]=rowsum; cands["colsum"]=colsum
print(f"\nnegros por fila: {rowsum}")
print(f"negros por col : {colsum}")

for k,v in cands.items():
    for f in {v, v.lower(), hashlib.sha256(v.encode()).hexdigest()}:
        t(orc['salph'],f,'salph|'+k); t(orc['p32'],f,'p32|'+k); t(orc['cosmic'],f,'cosmic|'+k)
# como 4o ingrediente
yb=["72331477179103127151167191","BYYYBBBYBBB"]; ml=["6108766549978798108108736759668"]
lw=["lastwordsbeforearchichoice","theone"]
for a,b_,c_,e in itertools.product(yb,ml,lw,cands.values()):
    t(orc['cosmic'], hashlib.sha256((a+b_+c_+e).encode()).hexdigest(), 'cosmic4|'+e[:12])
print("HITS:",hits)
