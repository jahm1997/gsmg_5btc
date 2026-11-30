#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 153: salph_inner password = sha256(los 3 ingredientes CONOCIDOS).
 Razonamiento: yinyang es la SALIDA de salph_inner, luego su entrada son los
 otros 3 ingredientes (yellowblueprimes, matrixsumlist, lastwordsbeforearchichoice).
"""
import base64, hashlib, itertools, os

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
SALPH="U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
blob=base64.b64decode(SALPH); salt=blob[8:16]; ct=blob[16:]
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
def evp(pw,salt,md):
    if isinstance(pw,str): pw=pw.encode()
    dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dt=b"";kv=b""
    while len(kv)<48:
        h=dg()
        if dt: h.update(dt)
        h.update(pw);h.update(salt);dt=h.digest();kv+=dt
    return kv[:32],kv[32:48]
def ratio(b): return sum(1 for x in b if 32<=x<=126 or x in (10,13))/max(1,len(b))
hits=0
def dec(pw,label):
    global hits
    for md in ("md5","sha256"):
        k,iv=evp(pw,salt,md)
        try:
            d=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
            pt=d.update(ct)+d.finalize()
        except Exception: continue
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)==64 and ratio(pt)>0.85:
            print(f"\n🎉 HIT passphrase={pw!r} KDF={md}")
            print(f"    plaintext 64B: {pt!r}")
            print(f"    texto: {pt.decode('utf-8','replace')}")
            hits+=1

yb=["72331477179103127151167191","233147127","77179103151167191"]
ml=["6108766549978798108108736759668","610876654997879","8108108736759668",
    "610876654997879 8108108736759668"]
lw=["theone","ciaobella","lastwordsbeforearchichoice"]
seps=[""," ",".", "-"]

print("=== sha256(3 ingredientes) como password de salph_inner ===")
n=0
for a,b_,c_ in itertools.product(yb,ml,lw):
    for sep in seps:
        for order in itertools.permutations([a,b_,c_]):
            concat=sep.join(order); n+=1
            dec(hashlib.sha256(concat.encode()).hexdigest(), f"sha256({order})")
            dec(hashlib.sha256(concat.lower().encode()).hexdigest(), f"sha256(lower)")
print(f"  probadas {n} combinaciones")
print("HITS:",hits)
