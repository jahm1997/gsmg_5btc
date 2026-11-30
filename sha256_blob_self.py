#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SHA256 del propio blob/ciphertext/salt como clave (directa y passphrase)."""
import base64, hashlib
from Crypto.Cipher import AES

SALPH = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")
salt = SALPH[8:16]; ct = SALPH[16:]
b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"

def ratio(b):
    return sum(1 for x in b if 32<=x<127)/max(1,len(b))

def evp(pw, salt, md='md5'):
    out=b""; d=b""
    while len(out)<48:
        d=hashlib.new(md, d+pw+salt).digest(); out+=d
    return out[:32], out[32:48]

def try_pass(pw, label):
    for md in ('md5','sha256'):
        k,iv=evp(pw.encode(), salt, md)
        pt=AES.new(k,AES.MODE_CBC,iv).decrypt(ct)
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)>8 and ratio(pt)>0.8:
            print(f"\n★★ [{label} kdf={md}] {pt.decode('utf-8','replace')}"); return True
    return False

def try_direct(key32, label):
    for iv in (b"\x00"*16, salt+b"\x00"*8, salt*2):
        try:
            pt = AES.new(key32, AES.MODE_CBC, iv).decrypt(ct)
            pad=pt[-1]
            if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
            if len(pt)>8 and ratio(pt)>0.8:
                print(f"\n★★ [direct {label}] {pt.decode('utf-8','replace')}"); return True
        except Exception: pass
    return False

# sha256 de componentes del blob
parts = {
    "sha256(ciphertext)": hashlib.sha256(ct).hexdigest(),
    "sha256(blob full)": hashlib.sha256(SALPH).hexdigest(),
    "sha256(salt)": hashlib.sha256(salt).hexdigest(),
    "sha256(ct+salt)": hashlib.sha256(ct+salt).hexdigest(),
    "sha256(base64)": hashlib.sha256(b64.encode()).hexdigest(),
}
for name, h in parts.items():
    print(f"{name} = {h[:32]}...")
    if try_pass(h, name): raise SystemExit
    if try_direct(hashlib.sha256(bytes.fromhex(h)).digest(), name): raise SystemExit
    # doble
    if try_pass(hashlib.sha256(h.encode()).hexdigest(), "dbl-"+name): raise SystemExit

# sha256 crudo (bytes) como clave directa
for name, data in [("ct", ct), ("blob", SALPH), ("salt", salt), ("ct+salt", ct+salt)]:
    k = hashlib.sha256(data).digest()
    if try_direct(k, name+"-raw-sha256"): raise SystemExit

print("\n(hecho: sin apertura)")
