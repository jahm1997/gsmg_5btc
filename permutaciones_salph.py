#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TODAS las permutaciones de las 4 palabras de SalPhaseIon como clave de salph_inner."""
import base64, hashlib, itertools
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

tokens = ["matrixsumlist","enter","lastwordsbeforearchichoice","thispassword"]
found=False; total=0
for perm in itertools.permutations(tokens):
    concat = ''.join(perm)
    for variant, pw in [
        ("raw", concat),
        ("sha256", hashlib.sha256(concat.encode()).hexdigest()),
        ("dbl", hashlib.sha256(hashlib.sha256(concat.encode()).digest()).hexdigest()),
    ]:
        total += 1
        if try_pw(pw, f"{concat[:45]}/{variant}"):
            found=True; break
    if found: break

if not found:
    print(f"Probadas {total} variantes (24 permutaciones × raw/sha256/doble) -> sin abrir salph_inner.")
    # con separadores también
    for perm in itertools.permutations(tokens):
        for sep in ('.','-','_',' '):
            concat = sep.join(perm)
            total += 1
            if try_pw(hashlib.sha256(concat.encode()).hexdigest(), f"sep='{sep}' {concat[:40]}"):
                found=True; break
        if found: break
    if not found:
        print(f"Con separadores tampoco. Total probado: {total}")
