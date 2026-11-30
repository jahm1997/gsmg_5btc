#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Re-descifrar salph_inner (salt 3ab585348552415d) con KDF CORRECTO.
Clave candidata principal: thispassword (O3), enter (O2), y combinaciones del poema.
Se busca texto 'salvation-themed' o que contenga 'ying yang'."""
import base64, hashlib
from Crypto.Cipher import AES

SALPH = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")
salt = SALPH[8:16]; ct = SALPH[16:]
print(f"salph_inner: salt={salt.hex()} ciphertext={len(ct)}B")

def evp(pw, salt, md='md5'):
    out=b""; d=b""
    while len(out)<48:
        d=hashlib.new(md, d+pw+salt).digest(); out+=d
    return out[:32], out[32:48]

def ratio(b):
    return sum(1 for x in b if 32<=x<127)/max(1,len(b))

def try_pw(pw, label):
    for md in ('md5','sha256'):
        k,iv=evp(pw.encode(), salt, md)
        pt=AES.new(k,AES.MODE_CBC,iv).decrypt(ct)
        pad=pt[-1]
        valid = (1<=pad<=16 and pt[-pad:]==bytes([pad])*pad)
        if valid: pt=pt[:-pad]
        r=ratio(pt)
        if r>0.8:
            print(f"\n★★ POSIBLE [{label} kdf={md}] ratio={r:.0%} ({len(pt)}B):")
            print(pt.decode('utf-8','replace'))
            return True
    return False

cands = [
    "thispassword", "enter", "enterthispassword", "thispasswordenter",
    "matrixsumlist", "lastwordsbeforearchichoice",
    "matrixsumlistenterlastwordsbeforearchichoicethispassword",
    "sha256", "anstoo", "sha256anstoo", "shabefanstoo",
    "lastwordsbeforearchichoice", "this password", "theone",
    # poema
    "roses are white but often red", "rosesarewhitebutoftenred",
    "yellow has a number and so does blue", "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiece",
    "yellowblueprimes", "yinyang", "yingyang",
    # sha256 de las principales
    hashlib.sha256(b"thispassword").hexdigest(),
    hashlib.sha256(b"enter").hexdigest(),
    hashlib.sha256(b"this password").hexdigest(),
    hashlib.sha256(b"enterthispassword").hexdigest(),
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
]

found=False
for c in cands:
    if try_pw(c, c[:45]): found=True

if not found:
    print("\nNinguna clave candidata descifró salph_inner (KDF correcto).")
