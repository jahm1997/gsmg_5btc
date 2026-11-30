#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 2b (análisis) — Analizar el payload de 64 bytes del OP_RETURN "witness".
Payload = "GSMGJH " (7 bytes) + 64 bytes hex.
Comprobar si los 64 bytes contienen la clave privada del premio (o sus mitades).
"""
import hashlib
from ecdsa import SECP256k1

n = SECP256k1.order
G = SECP256k1.generator

# Punto público del premio (extraído en paso 2a)
PX = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
PY = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559

FULL_HEX = "47534d474a48200495c689eb5aef53f7fa1ef650c56eac1a0e1b590f2a82fe6ddb7484ece385b37545eba470edae4316701263ce3abb194eca111d6107add0a30aab8bd77785f5"

raw = bytes.fromhex(FULL_HEX)
print(f"Longitud total: {len(raw)} bytes")
print(f"Prefijo ASCII  : {raw[:7]!r}")
payload = raw[7:]
print(f"Payload        : {len(payload)} bytes")
print(f"payload hex    : {payload.hex()}")

# Partir en dos mitades de 32 bytes
if len(payload) == 64:
    h1 = payload[:32]
    h2 = payload[32:]
    print(f"\nmitad A (32B)  : {h1.hex()}")
    print(f"mitad B (32B)  : {h2.hex()}")

    def addr(d):
        P = d * G
        pre = bytes([2 if P.y() % 2 == 0 else 3])
        h = hashlib.new('ripemd160', hashlib.sha256(pre + P.x().to_bytes(32,'big')).digest()).digest()
        B58='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
        data=b'\x00'+h; cs=hashlib.sha256(hashlib.sha256(data).digest()).digest()[:4]
        x=int.from_bytes(data+cs,'big'); o=''
        while x: x,r=divmod(x,58); o=B58[r]+o
        return '1'*(len(data+cs)-len((data+cs).lstrip(b'\x00')))+o, (P.x(), P.y())

    def is_prize(d):
        if d == 0: return False
        P = d * G
        return P.x() == PX and P.y() == PY

    dA = int.from_bytes(h1, 'big') % n
    dB = int.from_bytes(h2, 'big') % n

    cands = {
        "d = mitad A": dA,
        "d = mitad B": dB,
        "d = A+B mod n": (dA + dB) % n,
        "d = A xor B": (int.from_bytes(h1,'big') ^ int.from_bytes(h2,'big')) % n,
        "d = SHA256(payload)": int.from_bytes(hashlib.sha256(payload).digest(),'big') % n,
        "d = SHA256(A||B concat)": int.from_bytes(hashlib.sha256(h1+h2).digest(),'big') % n,
    }
    print("\n--- ¿alguna combinación es la clave del premio? ---")
    for label, d in cands.items():
        print(f"  {label:28} -> {'SÍ ✅ ¡ES LA CLAVE!' if is_prize(d) else 'no'}")

    # ¿El payload es la pubkey descomprimida del premio?
    print("\n--- ¿el payload es la pubkey del premio? ---")
    if payload[:1] == b'\x04' and len(payload) == 65:
        print("  (payload de 64B no puede ser pubkey 04+X+Y que mide 65B)")
    print(f"  premio X = {PX:064x}")
    print(f"  premio Y = {PY:064x}")
    print(f"  payload A == X? {h1.hex() == f'{PX:064x}'}")
    print(f"  payload B == Y? {h2.hex() == f'{PY:064x}'}")

    # mostrar direcciones de A y B por si acaso
    for lbl, d in [("mitad A", dA), ("mitad B", dB)]:
        if d != 0:
            a, _ = addr(d)
            print(f"  dirección de {lbl}: {a}")
