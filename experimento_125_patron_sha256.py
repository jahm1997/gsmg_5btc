#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 125: PATRON DOCUMENTADO -> password = sha256(concat de ingredientes, lowercase, sin espacios).
Tokens de la sopa de SalPhaseIon. Todas las permutaciones de todos los subconjuntos (2..6).
Testigo: salph_inner, p32_trailing, cosmic.  AES-256-CBC, -a, KDF md5 (openssl -pass pass).
"""
import base64, hashlib, itertools, os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_o(fn):
    with open(os.path.join(BASE_DIR,fn),"rb") as f: x=f.read().strip()
    if x.startswith(b"Salted__"): return x
    try:
        y=base64.b64decode(x)
        if y.startswith(b"Salted__"): return y
    except Exception: pass
    return x
orc={'salph':load_o("ct_salphaseion.txt"),'p32':load_o("ct_p32_trailing.txt"),'cosmic':load_o("ct_cosmic.txt")}

TOK = ["matrixsumlist","lastwordsbeforearchichoice","thispassword",
       "ourfirsthintisyourlastcommand","enter","anstoo"]

def evp(pw,salt,klen=32,ivlen=16,md="md5"):
    if isinstance(pw,str): pw=pw.encode()
    if isinstance(salt,str): salt=salt.encode()
    dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dt=b"";kv=b""
    while len(kv)<klen+ivlen:
        h=dg()
        if dt: h.update(dt)
        h.update(pw);h.update(salt);dt=h.digest();kv+=dt
    return kv[:klen],kv[klen:klen+ivlen]

def ratio(b): return sum(1 for x in b if 32<=x<=126 or x in (10,13))/max(1,len(b))

def dec(o, pw):
    salt=o[8:16]; ct=o[16:]
    for md in ("md5","sha256"):
        key,iv=evp(pw,salt,32,16,md)
        try:
            d=Cipher(algorithms.AES(key),modes.CBC(iv),backend=default_backend()).decryptor()
            pt=d.update(ct)+d.finalize()
        except Exception: continue
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)>8 and ratio(pt)>0.85: return pt, md
    return None,None

hits=0; tried=0
seen=set()
for r in range(2,7):
    for perm in itertools.permutations(TOK, r):
        s="".join(perm).lower()
        if s in seen: continue
        seen.add(s)
        pw=hashlib.sha256(s.encode()).hexdigest()
        for oname,o in orc.items():
            tried+=1
            pt,md=dec(o,pw)
            if pt:
                print(f"*** HIT {oname} md={md}")
                print(f"    concat = {s}")
                print(f"    sha256 = {pw}")
                print(f"    plain  = {pt[:300]!r}")
                hits+=1
print(f"\nprobadas {tried} desencripciones ({len(seen)} concatenaciones unicas x 3 oraculos)")
print("HITS:",hits)
