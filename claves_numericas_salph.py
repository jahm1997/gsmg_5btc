#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""salph_inner con claves numéricas derivadas del salto 8, residuo 7, 64=2^6, 128=2^7."""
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

# claves numéricas / índice / descomposición
cands = ["8","7","87","78","64","128","2","6","26","62","16","4",
         "2^6","2^7","8k7","8*7","56","15","71","7mod8","87","64","127",
         "6","2x2x2x2x2x2","222222","64.64","7.15","7,15",
         # sha256 de las claves
         hashlib.sha256(b"64").hexdigest(), hashlib.sha256(b"8").hexdigest(),
         hashlib.sha256(b"7").hexdigest(), hashlib.sha256(b"87").hexdigest(),
         hashlib.sha256(b"8k7").hexdigest(), hashlib.sha256(b"8*7").hexdigest(),
         # los primos 8k+7
         "72331477179103127151167191", "233147127", "77179103151167191",
         # enter/thispassword con offset 64
         "64enter", "enter64", "64thispassword", "thispassword64",
]
for c in cands:
    try_pw(c, c[:40])
print("\n(hecho)")
