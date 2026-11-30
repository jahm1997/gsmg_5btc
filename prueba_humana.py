#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prueba "humana": palabras simples y frases del mensaje como semilla de la clave."""
import hashlib
from ecdsa import SECP256k1
from Crypto.Hash import keccak, SHA3_256

n = SECP256k1.order
G = SECP256k1.generator
PX = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
PY = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559

def is_key(k):
    if not (0 < k < n): return False
    P = k * G
    return P.x() == PX and P.y() == PY

words = [
    # lo humano, simple
    "women", "woman", "mother", "mom", "wife", "bella", "bella ciao", "ciao bella",
    "love", "heart", "spoon", "neo", "oracle", "architect", "choice", "illusion",
    "abacus", "half", "betterhalf", "halfandbetterhalf", "better half",
    "theansweriswomen", "answer", "womanhood", "causality", "matrix",
    # frases exactas del mensaje descifrado
    "theprivatekeysbelongtohalfandbetterhalf",
    "theprivatekeysbelongtohalfandbetterhalfandtheyalsofundstolive",
    "theansweriswomen",
    "halfandbetterhalftheyalsofundstolive",
    "pleasejusthelpusbuildit",
]

found = False
for w in words:
    for hn, hf in [
        ("sha256", lambda x: hashlib.sha256(x).digest()),
        ("blake2b", lambda x: hashlib.blake2b(x, digest_size=32).digest()),
        ("sha3", lambda x: SHA3_256.new(x).digest()),
        ("keccak", lambda x: keccak.new(digest_bits=256, data=x).digest()),
    ]:
        k = int.from_bytes(hf(w.encode()), 'big') % n
        if is_key(k):
            print(f"🎉 CLAVE = {hn}('{w}')  ->  k={k:064x}")
            found = True
print("Resultado:", "🎉 ¡CLAVE ENCONTRADA!" if found else "ninguna palabra/frase simple es la clave.")
