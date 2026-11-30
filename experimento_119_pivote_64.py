#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 119: el 64 como PIVOTE sobre salph_inner.
 - permutaciones de las dos mitades de 64 (base64 y bytes)
 - rotaciones del ciphertext de 80 bytes
 - todas con la lista de claves canonicas, AES-128/192/256 CBC/ECB, KDF md5/sha256
"""
import base64, hashlib, itertools
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

S = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
print("len base64:", len(S))
assert len(S)==128

def evp(pw, salt, klen, ivlen, md):
    dg = hashlib.md5 if md=="md5" else hashlib.sha256
    dt=b""; kv=b""
    while len(kv) < klen+ivlen:
        h=dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt=h.digest(); kv+=dt
    return kv[:klen], kv[klen:klen+ivlen]

def ratio(b): return sum(1 for x in b if 32<=x<=126 or x in (10,13))/max(1,len(b))

hits=[]
def try_all(blob, label, keys):
    if len(blob) < 17: return
    salt = blob[8:16]; ct = blob[16:]
    if len(ct)==0 or len(ct)%16: return
    for pw in keys:
        for md in ("md5","sha256"):
            for klen in (16,24,32):
                for mode_name in ("cbc","ecb"):
                    key, iv = evp(pw.encode() if isinstance(pw,str) else pw, salt, klen, 16, md)
                    try:
                        if mode_name=="cbc":
                            dec=Cipher(algorithms.AES(key),modes.CBC(iv),backend=default_backend()).decryptor()
                        else:
                            dec=Cipher(algorithms.AES(key),modes.ECB(),backend=default_backend()).decryptor()
                        pt=dec.update(ct)+dec.finalize()
                    except Exception: continue
                    pad=pt[-1]
                    if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
                    if len(pt)>8 and ratio(pt)>0.85:
                        m=f"*** HIT {label} pw={pw!r} {md} k{klen} {mode_name} -> {pt[:200]!r}"
                        print(m); hits.append(m)

# ---- variantes base64 ----
h1, h2 = S[:64], S[64:]
b64_variants = {
 "orig": S,
 "swap_halves": h2+h1,
 "rev_h1": h1[::-1]+h2,
 "rev_h2": h1+h2[::-1],
 "rev_both": h1[::-1]+h2[::-1],
 "rev_all": S[::-1],
 "swap_rev": h2[::-1]+h1[::-1],
}
blobs={}
for name, s in b64_variants.items():
    try:
        bl = base64.b64decode(s)
        blobs[name]=bl
        print(f"  {name:14} -> {len(bl)} bytes, salted={bl.startswith(b'Salted__')}")
    except Exception as e:
        print(f"  {name:14} -> error {e}")

# ---- variantes de los 80 bytes de ciphertext ----
orig = base64.b64decode(S)
hdr, salt, ct = orig[:8], orig[8:16], orig[16:]
print(f"\nheader={hdr} salt={salt.hex()} ct={len(ct)} bytes")
c80 = {
 "orig": ct,
 "swap40": ct[40:]+ct[:40],
 "rev": ct[::-1],
 "rot64": ct[64%len(ct):]+ct[:64%len(ct)],
 "rot16": ct[16:]+ct[:16],
}
for name, c in c80.items():
    blobs[f"ct_{name}"]=hdr+salt+c

# ---- claves canonicas ----
keys = ["thispassword","enter","matrixsumlist","lastwordsbeforearchichoice",
        "salvation","theone","ciaobella","yinyang","yingyang","1687liam","lyam",
        "gsmg","globallysupportingmygeneration","purplepill","candyflipping",
        "1812","rabbit","rabbit1812","thematrixhasyou","followthewhiterabbit",
        "betterhalf","lucy","believe","decentraland","salphaseion","cosmicduality",
        "dbbi","faed","abba1","shabef","anstoo","ourfirsthintisyourlastcommand",
        "seedisplanted","theseedisplanted","entertherabbithole","1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa","matrix","neo","oracle","architect",
        "half","betterhalf","5btc","5","196","91","64","104","13","7","95","86"]
print(f"\nclaves: {len(keys)}   blobs: {len(blobs)}")
for bname, bl in blobs.items():
    try_all(bl, bname, keys)
print(f"\nTOTAL HITS: {len(hits)}")
if not hits:
    print("(ninguna permutacion del 64 abrio nada)")
