#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probar salph_inner con claves derivadas de dbbi (zero-out primos/compuestos)
y anclajes #fefefe=104 / ASCII 127 / 'enter' offset 63."""
import base64, hashlib, json
from Crypto.Cipher import AES

SALPH = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")
salt = SALPH[8:16]; ct = SALPH[16:]

dbbi = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["dbbi"]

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
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        r=ratio(pt)
        if r>0.8:
            print(f"\n★★ POSIBLE [{label} kdf={md}] ratio={r:.0%}: {pt.decode('utf-8','replace')}")
            return True
    return False

# derivados de dbbi (zero-out)
def is_prime(n):
    if n<2: return False
    for d in range(2,int(n**0.5)+1):
        if n%d==0: return False
    return True
prime_chars = ''.join(dbbi[i-1] for i in range(1,92) if is_prime(i))
composite_chars = ''.join(dbbi[i-1] for i in range(1,92) if not is_prime(i) and i<=91)
# base-9 a número y a hex
def b9(s):  # a=1..i=9
    return ''.join(str('abcdefghi'.index(c)+1) for c in s)
def b9_hex(s):
    digits = b9(s)
    if not digits: return "0"
    # a=1..i=9 -> digitos 1..9 (biyectivo); tratar como base-10 sin cero
    n = int(digits, 10)
    h = hex(n)[2:]
    return h.zfill(len(h) + (len(h) % 2))

cands = [
    "bbbbbgaehgbhhfffccecebia", composite_chars, b9(prime_chars), b9(composite_chars),
    b9_hex(prime_chars), b9_hex(composite_chars),
    hashlib.sha256(prime_chars.encode()).hexdigest(),
    hashlib.sha256(composite_chars.encode()).hexdigest(),
    # anclajes
    "104", "101010", "42", "127", "DEL", "del", "fefefe", "#fefefe",
    "63", "127", "104101010", "101010104",
]
for c in cands:
    if try_pw(c, c[:45]):
        pass
print("\n(hecho: sin salida legible en salph_inner con estas claves)")
