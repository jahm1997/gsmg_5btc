#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probar salph_inner con llaves derivadas de: col-major 64 bits, zero-out faed/dbbi,
y sus SHA256/doble-SHA256, combinadas con thispassword/enter."""
import base64, hashlib, json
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

# datos derivados
first64_hex = "66e397d92e5f16cd"
colbits = ("0110011011100011100101111101100100101110010111110001011011001101"
           "0001010011010010000100010100010011110001001100100010101110011100"
           "11011010011001001100100110001011111010011001")
full_hex = hex(int(colbits,2))[2:].zfill(44)

dbbi=json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["dbbi"]
faed=json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["faed"]
def zero_out(s, positions):
    c=list(s)
    for p in positions:
        if 1<=p<=len(c): c[p-1]='o'
    return ''.join(c)
positions=[8*k+7 for k in range(0,80)]+[64,104]
def digits_of(s):
    m=dict(zip('abcdefghi','123456789')); m['o']='0'
    return ''.join(m[x] for x in s)
dbbi_digits = digits_of(zero_out(dbbi, positions))
faed_digits = digits_of(zero_out(faed, positions))

base_vals = [
    first64_hex, full_hex,
    dbbi_digits, faed_digits,
    dbbi_digits[:40], faed_digits[:40],
]
# combinaciones y hashes
cands = set()
for v in base_vals:
    cands.add(v)
    cands.add(hashlib.sha256(v.encode()).hexdigest())
    cands.add(hashlib.sha256(hashlib.sha256(v.encode()).digest()).hexdigest())  # doble
    for suffix in ["thispassword","enter","theone","lastwordsbeforearchichoice"]:
        cands.add(hashlib.sha256((v+suffix).encode()).hexdigest())
        cands.add(hashlib.sha256((suffix+v).encode()).hexdigest())
        cands.add(hashlib.sha256(hashlib.sha256((v+suffix).encode()).digest()).hexdigest())

print(f"Probando {len(cands)} llaves derivadas contra salph_inner...")
found=False
for c in cands:
    if try_pw(c, c[:40]): found=True
if not found:
    print("Sin éxito en salph_inner con las llaves derivadas de col-major/zero-out.")
