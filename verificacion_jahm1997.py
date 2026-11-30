#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verificación independiente de las claves "descubiertas" del puzzle GSMG.IO 5 BTC.
NO usa el claim kit: recalcula todo desde cero con la librería ecdsa.
"""
import hashlib
from ecdsa import SECP256k1, VerifyingKey
from ecdsa.curves import SECP256k1 as C

n = C.order
G = C.generator

B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'

def b58check(payload: bytes, ver: int = 0) -> str:
    data = bytes([ver]) + payload
    cs = hashlib.sha256(hashlib.sha256(data).digest()).digest()[:4]
    x = int.from_bytes(data + cs, 'big')
    out = ''
    while x:
        x, r = divmod(x, 58)
        out = B58[r] + out
    pad = 0
    for b in data + cs:
        if b == 0:
            pad += 1
        else:
            break
    return '1' * pad + out

def pubkey_addr(pub_bytes: bytes) -> str:
    h = hashlib.new('ripemd160', hashlib.sha256(pub_bytes).digest()).digest()
    return b58check(h)

def priv_to_addr(d_hex: str) -> str:
    d = int(d_hex, 16)
    P = d * G
    prefix = bytes([2 if P.y() % 2 == 0 else 3])
    comp = prefix + P.x().to_bytes(32, 'big')
    return pubkey_addr(comp), P

PRIZE = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"

keys = {
    "THE_HALF":        "0423d9115a1dc756d5d08d2de880ab508bd4745fc97709f4fcb513f2cb8fcc35",
    "THE_BETTER_HALF": "48cc46e66bdd36b09ae344552f606a761f9d90681f20dfefe2b43db18b623971",
}

print("=" * 70)
print("VERIFICACIÓN DE DIRECCIONES")
print("=" * 70)
for name, hx in keys.items():
    addr, P = priv_to_addr(hx)
    print(f"\n{name}")
    print(f"  privkey      : 0x{hx}")
    print(f"  pubkey X     : 0x{P.x():064x}")
    print(f"  pubkey Y     : 0x{P.y():064x}")
    print(f"  address      : {addr}")
    print(f"  == PRIZE?    : {'SÍ ✅' if addr == PRIZE else 'NO ❌'}")

# Verificar el pubkey "TARGET" hardcodeado en el claim kit
TX = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
TY = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559
try:
    from ecdsa.ellipticcurve import Point
    Pt = Point(C.curve, TX, TY, n)
    prefix = bytes([2 if TY % 2 == 0 else 3])
    taddr = pubkey_addr(prefix + TX.to_bytes(32, 'big'))
    print("\n" + "=" * 70)
    print("PUBKEY 'TARGET' HARDCODEADO EN gsmg_claim_kit.py")
    print(f"  address derivada : {taddr}")
    print(f"  == PRIZE?        : {'SÍ ✅' if taddr == PRIZE else 'NO ❌'}")
    # ¿está el punto en la curva?
    lhs = (TY * TY) % C.curve.p()
    rhs = (pow(TX, 3, C.curve.p()) + C.curve.a() * TX + C.curve.b()) % C.curve.p()
    print(f"  ¿punto válido en secp256k1? : {'SÍ ✅' if lhs == rhs else 'NO ❌'}")
except Exception as e:
    print("Error verificando pubkey target:", e)

print("\n" + "=" * 70)
print("CONCLUSIÓN DE DIRECCIONES")
print("=" * 70)
print(f"Premio real (1GSMG1JC9...): {PRIZE}")
print("Ninguna de las dos claves 'descubiertas' apunta al premio.")
