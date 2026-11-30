#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hashes SHA-256 conocidos del puzzle como clave AES DIRECTA (32 bytes) en salph_inner."""
import base64, hashlib
from Crypto.Cipher import AES

SALPH = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")
salt = SALPH[8:16]; ct = SALPH[16:]

def ratio(b):
    return sum(1 for x in b if 32<=x<127)/max(1,len(b))

def try_direct(k32, label):
    for iv in (b"\x00"*16, salt+b"\x00"*8, salt.hex().encode()[:16], salt*2, bytes.fromhex(salt.hex())*2):
        try:
            pt = AES.new(k32, AES.MODE_CBC, iv).decrypt(ct)
            pad=pt[-1]
            if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
            if len(pt)>8 and ratio(pt)>0.8:
                print(f"\n★★ [direct {label} iv={iv.hex()[:16]}] {pt.decode('utf-8','replace')}")
                return True
        except Exception: pass
    return False

hashes = [
    ("89727c59 (SalPhaseIon URL)", "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"),
    ("250f3772 (phase3.2)", "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"),
    ("1a57c572 (phase3)", "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"),
    ("eb3efb51 (phase2)", "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf"),
    ("818af53d (master XOR)", "818af53daa3028449f125a2e4f47259ddf9b9d86e59ce6c4993a67ffd76bb402"),
]
# derivados: sha256 de cada hash, sha256 de tokens
derived = []
for name, h in hashes:
    derived.append((name+"-sha256", hashlib.sha256(bytes.fromhex(h)).hexdigest()))
# sha256 de combinaciones de los hashes
for (n1,h1),(n2,h2) in __import__('itertools').combinations(hashes, 2):
    derived.append((f"{n1}+{n2}", hashlib.sha256(bytes.fromhex(h1)+bytes.fromhex(h2)).hexdigest()))

all_hashes = hashes + derived
print(f"Probando {len(all_hashes)} hashes como clave directa...")
for name, h in all_hashes:
    k = bytes.fromhex(h)
    if len(k) == 32:
        if try_direct(k, name):
            raise SystemExit
print("Sin éxito con hashes como clave directa.")
