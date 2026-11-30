#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prueba de los candidatos visuales de Ulam y z=64 contra salph_inner (80B)
"""
import base64, hashlib
from Crypto.Cipher import AES

SALPH_B64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
blob = base64.b64decode(SALPH_B64)
salt = blob[8:16]
ct = blob[16:]

def evp(pw: bytes, salt: bytes, md='md5'):
    out = b""; d_i = b""
    while len(out) < 48:
        d_i = hashlib.new(md, d_i + pw + salt).digest()
        out += d_i
    return out[:32], out[32:48]

def check(pw_bytes, label):
    for md in ('md5', 'sha256'):
        k, iv = evp(pw_bytes, salt, md)
        pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad])*pad:
            pt = pt[:-pad]
            pr = sum(1 for x in pt if 32 <= x < 127 or x in (9, 10, 13)) / len(pt)
            if pr > 0.70 and len(pt) > 5:
                print(f"\n★★★ ¡¡¡DESCIFRADO SALPH_INNER!!! [{label} kdf={md}]")
                print(pt.decode('utf-8', 'replace'))
                return True
    return False

cands = [
    "72331477179103127151167191",
    "23314712777179103151167191",
    "77179103151167191233147127",
    "233147127", "77179103151167191",
    "100010011101110011111101",
    "89dcfd", "89DCFD", "0x89dcfd", "0x89DCFD",
    "10001110111", "477", "0x477", "1143",
    "BYYYBBBYBBB", "byyybbbybbb",
    "64", "2^6", "16", "4", "2",
    "64 64", "64+64", "z64", "64z",
    "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue",
    "enter", "thispassword", "theone", "ciaobella"
]

found = False
for c in cands:
    if check(c.encode("utf-8"), f"RAW:{c}"):
        found = True; break
    h_raw = hashlib.sha256(c.encode("utf-8")).digest()
    if check(h_raw, f"SHA_RAW:{c}"):
        found = True; break
    h_hex = hashlib.sha256(c.encode("utf-8")).hexdigest().encode("utf-8")
    if check(h_hex, f"SHA_HEX:{c}"):
        found = True; break

if not found:
    print("Salph_inner sigue cerrado con candidatos Ulam directos.")

