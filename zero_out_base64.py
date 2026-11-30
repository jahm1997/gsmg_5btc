#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-out sobre el base64 de salph_inner (primos, pos 64, pos 104) -> SHA256 -> clave."""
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

def ratio(b):
    return sum(1 for x in b if 32<=x<127)/max(1,len(b))

def try_pw(pw, label):
    for md in ('md5','sha256'):
        k,iv=evp(pw.encode(), salt, md)
        pt=AES.new(k,AES.MODE_CBC,iv).decrypt(ct)
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)>8 and ratio(pt)>0.8:
            print(f"\n★★ [{label} kdf={md}] {pt.decode('utf-8','replace')}")
            return True
    return False

def is_prime(n):
    if n<2: return False
    for d in range(2,int(n**0.5)+1):
        if n%d==0: return False
    return True

# variantes de zero-out sobre el base64 (128 chars)
chars = list(b64)
N = len(chars)
prime_pos = [i for i in range(1,N+1) if is_prime(i)]      # 1-indexed primes
pos8k7 = [8*k+7 for k in range(0, 20) if 8*k+7 <= N]

variants = {
    "sin primos":      ''.join(c for i,c in enumerate(chars,1) if i not in prime_pos),
    "solo primos":     ''.join(c for i,c in enumerate(chars,1) if i in prime_pos),
    "sin pos64":       ''.join(c for i,c in enumerate(chars,1) if i != 64),
    "sin pos104":      ''.join(c for i,c in enumerate(chars,1) if i != 104),
    "sin 64 y 104":    ''.join(c for i,c in enumerate(chars,1) if i not in (64,104)),
    "sin 8k+7":        ''.join(c for i,c in enumerate(chars,1) if i not in pos8k7),
    "solo 8k+7":       ''.join(c for i,c in enumerate(chars,1) if i in pos8k7),
    "sin primos ni z": ''.join(c for i,c in enumerate(chars,1) if i not in prime_pos and c!='z'),
}

print("=== zero-out sobre base64 (128 chars) ===")
for name, v in variants.items():
    print(f"  {name}: len={len(v)} -> {v[:50]}")
    # probar: SHA256(v), doble, v crudo
    for lbl, pw in [
        (f"sha256({name})", hashlib.sha256(v.encode()).hexdigest()),
        (f"dbl({name})", hashlib.sha256(hashlib.sha256(v.encode()).digest()).hexdigest()),
        (f"raw({name})", v),
    ]:
        if try_pw(pw, lbl):
            raise SystemExit

# también zero-out sobre el ciphertext (80 bytes) y el salt
print("\n=== zero-out sobre el ciphertext (80 bytes) ===")
ct_chars = list(ct.hex())
for label, source in [("ct", ct.hex()), ("salt", salt.hex())]:
    L = len(source)
    pp = [i for i in range(1,L+1) if is_prime(i)]
    v = ''.join(c for i,c in enumerate(source,1) if i not in pp)
    if try_pw(hashlib.sha256(v.encode()).hexdigest(), f"sha256({label}-sinprimos)"):
        raise SystemExit

print("\n(hecho: sin apertura con zero-out)")
