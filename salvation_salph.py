#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""salph_inner con 'salvation' y palabras derivadas (SalPhaseIon ≈ salvation, C22)."""
import base64, hashlib
from Crypto.Cipher import AES

SALPH = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")
salt = SALPH[8:16]; ct = SALPH[16:]

def evp(pw, salt, md='md5'):
    out=b""; d=b""
    while len(out)<48:
        d=hashlib.new(md, d+pw+salt).digest(); out+=d
    return out[:32], out[32:48]

def try_pw(pw, label):
    for md in ('md5','sha256'):
        k,iv=evp(pw.encode(), salt, md)
        pt=AES.new(k,AES.MODE_CBC,iv).decrypt(ct)
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)>8 and sum(1 for x in pt if 32<=x<127)/len(pt)>0.8:
            print(f"\n★★ [{label} kdf={md}] {pt.decode('utf-8','replace')}")
            return True
    return False

cands = ["salvation","salvation","Salvation","SALVATION","salvat","saved","savior",
         "salv","savetheone","salvationtheone","theonesalvation",
         "yingyang","ying yang","yinyang","yin yang",
         "salvationishere","salvationlieswithin",
         hashlib.sha256(b"salvation").hexdigest(),
         hashlib.sha256(b"salphaseion").hexdigest(),
         hashlib.sha256(b"salvationtheme").hexdigest(),
         hashlib.sha256(b"yingyang").hexdigest(),
         hashlib.sha256(b"ying yang").hexdigest(),
]
found=False
for c in cands:
    if try_pw(c, c[:40]): found=True
if not found:
    print("Sin éxito con 'salvation' y derivados en salph_inner.")
