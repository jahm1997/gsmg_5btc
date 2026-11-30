#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nuevas hipótesis para salph_inner: doble SHA256 del seed, santo/saint, mitades base64."""
import base64, hashlib
from Crypto.Cipher import AES

SALPH = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")
salt = SALPH[8:16]; ct = SALPH[16:]
b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"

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

seed = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
h1 = hashlib.sha256(seed.encode()).hexdigest()          # 89727c59...
h2 = hashlib.sha256(h1.encode()).hexdigest()            # doble
h2raw = hashlib.sha256(hashlib.sha256(seed.encode()).digest()).hexdigest()  # doble raw

cands = [
    h1, h2, h2raw,
    # santo/saint/salvation
    "santo", "santos", "saint", "saints", "salvation", "salvacion", "savior", "saviour",
    # mitades del base64
    b64[:64], b64[64:],
    hashlib.sha256(b64.encode()).hexdigest(),
    hashlib.sha256(b64[:64].encode()).hexdigest(),
    hashlib.sha256(b64[64:].encode()).hexdigest(),
    hashlib.sha256(hashlib.sha256(b64.encode()).digest()).hexdigest(),
    # enter/thispassword con doble hash
    hashlib.sha256(hashlib.sha256(b"thispassword").digest()).hexdigest(),
    hashlib.sha256(hashlib.sha256(b"enter").digest()).hexdigest(),
    hashlib.sha256(hashlib.sha256(b"enterthispassword").digest()).hexdigest(),
    # 'your last command'
    "ourfirsthintisyourlastcommand", "yourlastcommand", "lastcommand",
    hashlib.sha256(b"ourfirsthintisyourlastcommand").hexdigest(),
]
for c in cands:
    if try_pw(c, c[:40]): pass
print("\n(hecho)")
