#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OPCIONES 1 + 2
  (1) Harness de validación: dado k (o rango), ¿k·G == P (premio)?
  (2) Ataque a los fragmentos crudos: enteros directos, XOR, concat, y
      SHA256 / SHA3-256 / Keccak-256 / BLAKE2b de frases y combinaciones.
"""
import hashlib
import itertools
from ecdsa import SECP256k1
from Crypto.Hash import keccak, SHA3_256

n = SECP256k1.order
G = SECP256k1.generator
PX = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
PY = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559

def is_key(k):
    if not (0 < k < n):
        return False
    P = k * G
    return P.x() == PX and P.y() == PY

def try_k(k, label):
    if is_key(k):
        print(f"  🎉 ¡CLAVE ENCONTRADA! {label} -> k = {k:064x}")
        return True
    return False

def keccak256(b):
    k = keccak.new(digest_bits=256); k.update(b); return k.digest()

# ---------------------------------------------------------------------------
# Fragmentos crudos del puzzle
# ---------------------------------------------------------------------------
f_844e = "844e86a69a04eea672049e0e0e8612"          # 30 hex (blk 930318)
f_673b = "673b7b4b67571b1b4b"                        # 16 hex (blk 938175, +"-3.o")
WIT = ("0495c689eb5aef53f7fa1ef650c56eac1a0e1b590f2a82fe6ddb7484ece385b3"
       "7545eba470edae4316701263ce3abb194eca111d6107add0a30aab8bd77785f5")
w = bytes.fromhex(WIT)
wA, wB = w[:32], w[32:]

found = False

# --- (2a) enteros directos y aritmética sobre fragmentos ---
ints = {
    "844e86a6 (120bit)": int(f_844e, 16),
    "673b7b4b (64bit)":  int(f_673b, 16),
    "673b-3":            int(f_673b, 16) - 3,
    "673b+3":            int(f_673b, 16) + 3,
    "wA":                int.from_bytes(wA, 'big'),
    "wB":                int.from_bytes(wB, 'big'),
    "wA+wB":             (int.from_bytes(wA,'big') + int.from_bytes(wB,'big')) % n,
    "wA^wB":             (int.from_bytes(wA,'big') ^ int.from_bytes(wB,'big')),
    "844e ^ 673b":       int(f_844e, 16) ^ int(f_673b, 16),
    "concat(844e,673b)": int(f_844e + f_673b, 16),
    "concat(673b,844e)": int(f_673b + f_844e, 16),
    "concat(wA,wB) full": int.from_bytes(wA + wB, 'big'),
}
print("(2a) Enteros directos / aritmética de fragmentos:")
for lab, k in ints.items():
    if try_k(k % n, lab):
        found = True

# --- (2b) hashes de frases y combinaciones ---
phrases = [
    "hereismysecret", "THEMATRIXHASYOU", "thematrixhasyou", "causality",
    "Causality Transcended", "causalitytranscended", "Turing Complete",
    "turingcomplete", "SalPhaseIon", "salphaseion", "ALPHANOISES",
    "alphanoises", "secondanswer", "yourlastcommand", "theone", "iamtheone",
    "redpill", "entertherabbithole", "leavethematrix", "fanstoo",
    "isolveditwithanabacus", "bella ciao", "bellaciao", "ciao bella",
    "matrixsumlist", "enter", "lastwordsbeforearchichoice", "thispassword",
    "sha256", "matrixsumlistenterlastwordsbeforearchichoicethispassword",
    "itisonlywiththeheartthatoneseesrightly",
    "whatisessentialisinvisibletotheeye",
    "itisonlywiththeheartthatoneseesrightlywhatisessentialisinvisibletotheeye",
    "The answer is women", "theansweriswomen", "Happy late mothers day",
    "happylatemothersday", "halving", "HALVING", "GSMGJH", "GSMG", "theone",
    "From Neo", "fromneo", "fourfirsthintisyourlastcommand",
    "673b7b4b67571b1b4b", "844e86a69a04eea672049e0e0e8612",
    "673b7b4b67571b1b4b-3.o", "673b7b4b67571b1b4b-3.0",
]

# concatenar pares de frases (pistas compuestas tipo "secondanswerbc1q...")
extra = [
    "secondanswerbc1qks8zrshwmu3m8vgqdzwl2u8jjfgnvgjlezwqcd",
    "yourlastcommandbc1qks8zrshwmu3m8vgqdzwl2u8jjfgnvgjlezwqcd",
    "leavethematrixbc1qks8zrshwmu3m8vgqdzwl2u8jjfgnvgjlezwqcd",
    "FromN0EHalfABetterHalfBuiltItBellaCiao1_1Pi36y7LJugXwFNDVjR1p8p5JoB7eN5zSZ",
    "bc1qks8zrshwmu3m8vgqdzwl2u8jjfgnvgjlezwqcd",
    "1Pi36y7LJugXwFNDVjR1p8p5JoB7eN5zSZ",
]
phrases += extra

# bytes extra (payload witness crudo, fragmentos crudos) como input de hash
hash_inputs = [(p, p.encode()) for p in phrases]
hash_inputs += [
    ("f844e", bytes.fromhex(f_844e)),
    ("f673b", bytes.fromhex(f_673b)),
    ("witness64B", w),
    ("wA", wA), ("wB", wB),
    ("f844e||f673b", bytes.fromhex(f_844e + f_673b)),
]

print("\n(2b) Hashes de frases/fragmentos como clave privada (SHA256, SHA3, Keccak, BLAKE2b):")
checked = 0
for lab, b in hash_inputs:
    for hname, hf in [
        ("SHA256", lambda x: hashlib.sha256(x).digest()),
        ("BLAKE2b", lambda x: hashlib.blake2b(x, digest_size=32).digest()),
        ("SHA3-256", lambda x: SHA3_256.new(x).digest()),
        ("Keccak256", keccak256),
    ]:
        try:
            d = hf(b)
        except Exception:
            continue
        checked += 1
        if try_k(int.from_bytes(d, 'big') % n, f"{hname}({lab})"):
            found = True
        # doble hash
        d2 = hashlib.sha256(d).digest()
        checked += 1
        if try_k(int.from_bytes(d2, 'big') % n, f"SHA256({hname}({lab}))"):
            found = True

print(f"\nCandidatos probados: {checked + len(ints)}  |  Encontrado: {'SÍ 🎉' if found else 'no (ninguno es la clave del premio)'}")

# ---------------------------------------------------------------------------
# (1) Harness de barrido (demostración con rango pequeño)
# ---------------------------------------------------------------------------
print("\n(1) Harness de barrido (rango pequeño de demostración):")
def sweep(lo, hi):
    R = lo * G
    for k in range(lo, hi + 1):
        if R.x() == PX and R.y() == PY:
            return k
        R = R + G
    return None

k = sweep(1, 200_000)
print(f"  barrido 1..200000 -> {'¡clave! '+str(k) if k else 'sin resultado (como se esperaba)'}")
print("  (para rangos grandes usa tu C++ BSGS/Pollard-rho: este harness valida en O(1) cualquier k)")
