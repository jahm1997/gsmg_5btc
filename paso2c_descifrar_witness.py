#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 2c — Intentar descifrar el payload "witness" (64 bytes) del OP_RETURN.
Payload = 0495c689...  (64 bytes, SIN cabecera "Salted__").
Prueba AES-256 (ECB/CBC) con las claves/contraseñas conocidas del puzzle.
"""
import hashlib
from Crypto.Cipher import AES

PAYLOAD = bytes.fromhex(
    "0495c689eb5aef53f7fa1ef650c56eac1a0e1b590f2a82fe6ddb7484ece385b3"
    "7545eba470edae4316701263ce3abb194eca111d6107add0a30aab8bd77785f5"
)

def sha(b): return hashlib.sha256(b).digest()

# Claves candidatas (32 bytes) derivadas de todo lo conocido
key_candidates = {
    "master_XOR_818af53d": bytes.fromhex("818af53daa3028449f125a2e4f47259ddf9b9d86e59ce6c4993a67ffd76bb402"),
    "sha256(hereismysecret)": sha(b"hereismysecret"),
    "sha256(THEMATRIXHASYOU)": sha(b"THEMATRIXHASYOU"),
    "sha256(causality)": sha(b"causality"),
    "phase3.2key_250f3772": bytes.fromhex("250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"),
    "phase3key_1a57c572": bytes.fromhex("1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"),
    "salphaseion_89727c59": bytes.fromhex("89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"),
    "sha256(secondanswer)": sha(b"secondanswer"),
    "sha256(yourlastcommand)": sha(b"yourlastcommand"),
    "sha256(theone)": sha(b"theone"),
    "sha256(betterhalf)": sha(b"betterhalf"),
    "sha256(half)": sha(b"half"),
}

IV_ZERO = b"\x00" * 16

def printable_ratio(b):
    if not b: return 0.0
    return sum(1 for x in b if 32 <= x < 127) / len(b)

def unpad(pt):
    if pt and 1 <= pt[-1] <= 16 and pt[-pt[-1]:] == bytes([pt[-1]]) * pt[-1]:
        return pt[:-pt[-1]]
    return pt

def try_dec(key, mode, iv, label):
    try:
        c = AES.new(key, mode, iv) if iv is not None else AES.new(key, mode)
        pt = unpad(c.decrypt(PAYLOAD))
        r = printable_ratio(pt)
        if r > 0.85:
            print(f"  *** POSIBLE TEXTO [{label}] ratio={r:.0%} -> {pt!r}")
            return True
        # también probar sin unpadding
        pt2 = c.decrypt(PAYLOAD)
        r2 = printable_ratio(pt2)
        if r2 > 0.85:
            print(f"  *** POSIBLE TEXTO (sin pad) [{label}] ratio={r2:.0%} -> {pt2!r}")
            return True
    except Exception as e:
        pass
    return False

print("Probando AES sobre el payload witness (64B):")
hits = 0
for name, key in key_candidates.items():
    if len(key) != 32:
        continue
    # ECB
    hits += try_dec(key, AES.MODE_ECB, None, f"{name}/ECB")
    # CBC IV=0
    hits += try_dec(key, AES.MODE_CBC, IV_ZERO, f"{name}/CBC-IV0")
    # CBC IV = primeros 16 bytes del propio payload
    hits += try_dec(key, AES.MODE_CBC, PAYLOAD[:16], f"{name}/CBC-IV=payload[:16]")

print(f"\nIntentos con resultado legible: {hits}")

# ¿El payload es un hash SHA-512 de alguna frase conocida?
print("\n¿SHA512 de alguna frase conocida == payload?")
phrases = ["hereismysecret", "THEMATRIXHASYOU", "causality", "secondanswer",
           "yourlastcommand", "matrixsumlistenterlastwordsbeforearchichoicethispassword",
           "GSMGJH", "theone", "iamtheone", "bella ciao", "bella"]
for p in phrases:
    if hashlib.sha512(p.encode()).digest() == PAYLOAD:
        print(f"  ¡SHA512({p!r}) coincide!")
print("  (ninguna coincide)" )
