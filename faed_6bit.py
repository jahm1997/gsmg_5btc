#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""faed (570=95x6) con primos=1 -> 95 valores de 6 bits -> base64/ASCII."""
import json, base64, string

faed = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["faed"]
dbbi = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["dbbi"]

PRIMES = set('bceg')
def bits(s): return ''.join('1' if c in PRIMES else '0' for c in s)

# faed 95x6
fb = bits(faed)
print(f"faed: {len(faed)} chars -> {len(fb)} bits")
groups6 = [fb[i*6:(i+1)*6] for i in range(95)]
vals6 = [int(g,2) for g in groups6]
print(f"95 grupos de 6 bits -> valores: {vals6[:20]}...")

# 1) como base64 (6 bits -> base64 alphabet)
b64alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
b64str = ''.join(b64alphabet[v] for v in vals6)
print(f"base64: {b64str}")
# decodificar base64 (con padding)
try:
    dec = base64.b64decode(b64str + '='*((4-len(b64str)%4)%4))
    print(f"  base64 decode: {dec!r}")
    print(f"  ascii: {dec.decode('utf-8','replace')}")
except Exception as e:
    print(f"  base64 error: {e}")

# 2) como ASCII directo (valor + 32)
asc = ''.join(chr(v+32) for v in vals6)
print(f"\nASCII (+32): {asc[:100]!r}")

# 3) como A-Z (mod 26)
az = ''.join(string.ascii_uppercase[v % 26] for v in vals6)
print(f"A-Z mod26: {az[:100]}")

# también faed 114x5 y 190x3
for grp, name in [(5, "114x5"), (3, "190x3")]:
    n = 570 // grp
    gs = [fb[i*grp:(i+1)*grp] for i in range(n)]
    vs = [int(g,2) for g in gs]
    print(f"\n{name}: {n} valores (0-{2**grp-1}): {vs[:20]}...")

# dbbi también como 6-bit? (91 no es múltiplo de 6). Saltar.

# faed como 95x6 -> valores -> ¿interpretar como letras de salph_inner?
print("\n=== faed 6-bit como candidato de clave ===")
import hashlib
from Crypto.Cipher import AES
SALPH = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")
salt=SALPH[8:16]; ct=SALPH[16:]
def evp(pw,salt,md='md5'):
    out=b""; d=b""
    while len(out)<48:
        d=hashlib.new(md,d+pw+salt).digest(); out+=d
    return out[:32],out[32:48]
def ratio(b): return sum(1 for x in b if 32<=x<127)/max(1,len(b))
def try_pw(pw,lbl):
    for md in ('md5','sha256'):
        k,iv=evp(pw.encode(),salt,md); pt=AES.new(k,AES.MODE_CBC,iv).decrypt(ct)
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)>8 and ratio(pt)>0.8:
            print(f"\n★★ [{lbl}] {pt.decode('utf-8','replace')}"); return True
    return False
for lbl,pw in [("b64str", b64str), ("asc+32", asc), ("az", az),
               ("sha256(b64)", hashlib.sha256(b64str.encode()).hexdigest())]:
    if try_pw(pw, lbl): pass
print("(hecho faed)")
