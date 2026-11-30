#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ataque adicional — estructura "HALF / BETTER HALF" sobre el payload witness (64B):
  - una mitad (32B) = clave AES-256, la otra = texto cifrado
  - o 64B = IV(16) || ciphertext(48), con la clave maestra 818af53d...
Si el descifrado da un escalar k tal que k·G == P, es la clave del premio.
"""
import hashlib
from ecdsa import SECP256k1
from Crypto.Cipher import AES

n = SECP256k1.order
G = SECP256k1.generator
PX = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
PY = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559

def is_key(k):
    if not (0 < k < n): return False
    P = k * G
    return P.x() == PX and P.y() == PY

def try_bytes_as_key(b, label):
    if len(b) != 32: return False
    k = int.from_bytes(b, 'big') % n
    if is_key(k):
        print(f"  🎉 ¡CLAVE! {label}: k={k:064x}")
        return True
    return False

WIT = bytes.fromhex(
    "0495c689eb5aef53f7fa1ef650c56eac1a0e1b590f2a82fe6ddb7484ece385b3"
    "7545eba470edae4316701263ce3abb194eca111d6107add0a30aab8bd77785f5")
wA, wB = WIT[:32], WIT[32:]
MASTER = bytes.fromhex("818af53daa3028449f125a2e4f47259ddf9b9d86e59ce6c4993a67ffd76bb402")
HERE = hashlib.sha256(b"hereismysecret").digest()

found = False

def dec(key, data, mode, iv=None):
    c = AES.new(key, mode) if iv is None else AES.new(key, mode, iv)
    return c.decrypt(data)

# 1) una mitad = clave, la otra = ciphertext (AES-256)
for kname, key, cname, ct in [
    ("wA", wA, "wB", wB),
    ("wB", wB, "wA", wA),
]:
    found |= try_bytes_as_key(dec(key, ct, AES.MODE_ECB), f"AES-ECB key={kname} ct={cname}")
    found |= try_bytes_as_key(dec(key, ct, AES.MODE_CBC, b"\x00"*16), f"AES-CBC(IV0) key={kname} ct={cname}")

# 2) 64B = IV(16) || ct(48)  con clave maestra o sha256(hereismysecret)
for kname, key in [("MASTER", MASTER), ("sha256(hereismysecret)", HERE)]:
    for ivoff in (0, 16):
        iv = WIT[ivoff:ivoff+16]
        ct = WIT[ivoff+16:] if ivoff == 0 else WIT[:ivoff]
        if len(iv) == 16 and len(ct) >= 16:
            pt = dec(key, ct, AES.MODE_CBC, iv)
            for off in range(0, len(pt)-31):
                found |= try_bytes_as_key(pt[off:off+32], f"IV@[{ivoff}] key={kname} pt[{off}:{off+32}]")

# 3) XOR de las mitades y variantes como clave
found |= try_bytes_as_key(bytes(a ^ b for a, b in zip(wA, wB)), "wA xor wB (bytes)")
found |= try_bytes_as_key(bytes(a ^ b for a, b in zip(wA, MASTER)), "wA xor MASTER")
found |= try_bytes_as_key(bytes(a ^ b for a, b in zip(wB, MASTER)), "wB xor MASTER")

# 4) ¿alguna mitad (o su XOR con master) es el SECRETO que luego se hashea?
for name, b in [("wA", wA), ("wB", wB), ("wA^wB", bytes(a^b for a,b in zip(wA,wB)))]:
    d = hashlib.sha256(b).digest()
    found |= try_bytes_as_key(d, f"sha256({name})")

print("\nResultado:", "🎉 ¡CLAVE ENCONTRADA!" if found else "ninguna estructura half/half revela la clave.")
