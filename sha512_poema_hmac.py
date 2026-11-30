#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SHA-512/384/224 + poema completo + HMAC como claves de salph_inner."""
import base64, hashlib, hmac
from Crypto.Cipher import AES

SALPH = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")
salt = SALPH[8:16]; ct = SALPH[16:]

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

def try_direct(k32, label):
    for iv in (b"\x00"*16, salt+b"\x00"*8):
        try:
            pt=AES.new(k32,AES.MODE_CBC,iv).decrypt(ct)
            pad=pt[-1]
            if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
            if len(pt)>8 and ratio(pt)>0.8:
                print(f"\n★★ [direct {label}] {pt.decode('utf-8','replace')}"); return True
        except Exception: pass
    return False

# candidatos base
base = ["thispassword","enter","salvation","santo","santa","sanctus","saint",
        "matrixsumlist","lastwordsbeforearchichoice","theone","causality","neo",
        "yellowblueprimes","yinyang","yingyang","lucy","gsmg","purple",
        "ourfirsthintisyourlastcommand","yourlastcommand","firsthint","lastcommand",
        "anstoo","shabefanstoo","shabef","sha256","globallysupportingmygeneration",
        "helpusbuildit","whiterabbit","alice","lsd","candyflipping",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "818af53daa3028449f125a2e4f47259ddf9b9d86e59ce6c4993a67ffd76bb402",
        "BYYYBBBYBBB","72331477179103127151167191","610876654997879"]

# poema
poem = [
    "rosesarewhitebutoftenred",
    "roses are white but often red",
    "yellowhasanumberandsodoesblue",
    "yellow has a number and so does blue",
    "gobacktothefirstpuzzlepiece",
    "go back to the first puzzle piece",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "itmighthaveshownyouonlyonedoor",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "hushhush",
    "therabbitsnest",
    "rabbitsnest",
    "whiterabbit",
    "followthewhiterabbit",
]

cands = set()
for w in base + poem:
    cands.add(w)
    for hname, hf in [("sha256", hashlib.sha256), ("sha512", hashlib.sha512),
                      ("sha384", hashlib.sha384), ("sha224", hashlib.sha224),
                      ("sha1", hashlib.sha1)]:
        cands.add(hf(w.encode()).hexdigest())
# HMAC-SHA256 (key=thispassword, msg=variantes)
for w in base + poem:
    cands.add(hmac.new(b"thispassword", w.encode(), hashlib.sha256).hexdigest())
    cands.add(hmac.new(w.encode(), b"thispassword", hashlib.sha256).hexdigest())

print(f"Probando {len(cands)} candidatos (sha256/512/384/224/sha1 + HMAC + poema)...")
found=False
for c in cands:
    if try_pass(c, c[:40]): found=True; break

if not found:
    print("\nProbando sha512/384/224 como clave directa...")
    for w in base + poem:
        for hf in (hashlib.sha512, hashlib.sha384, hashlib.sha224):
            k = hf(w.encode()).digest()
            # sha512/384/224 -> truncar a 32 bytes
            k32 = k[:32]
            if try_direct(k32, w[:30]+"/"+hf().name): found=True; break
        if found: break

if not found:
    print("Sin éxito con SHA-512/384/224, poema, HMAC.")
