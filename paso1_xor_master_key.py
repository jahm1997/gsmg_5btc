#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 1 — Verificación de la "clave maestra XOR" (propuesta del Issue #69).

Comprueba de forma independiente:
  (a) XOR(SHA256(token)) de los 7 tokens  ==  clave 818af53d... ?
  (b) ¿esa clave descifra el blob AES de Salphaseion?
"""
import hashlib
import base64
from Crypto.Cipher import AES

# ----------------------------------------------------------------------------
# (a) Reproducción del XOR de SHA-256 de los 7 tokens (según Issue #69)
# ----------------------------------------------------------------------------
tokens = [
    "matrixsumlist",
    "enter",
    "lastwordsbeforearchichoice",   # ojo: ortografía "archichoice" exacta
    "thispassword",
    "matrixsumlist",
    "sha256",
    "theone",
]

CLAIMED_KEY = "818af53daa3028449f125a2e4f47259ddf9b9d86e59ce6c4993a67ffd76bb402"

print("=" * 72)
print("(a) XOR de SHA-256 de los 7 tokens")
print("=" * 72)
xor = bytes(32)
for i, t in enumerate(tokens, 1):
    d = hashlib.sha256(t.encode()).digest()
    print(f"  token {i}: {t!r:40} SHA256={d.hex()}")
    xor = bytes(a ^ b for a, b in zip(xor, d))

print(f"\n  XOR resultante : {xor.hex()}")
print(f"  CLAVE afirmada : {CLAIMED_KEY}")
print(f"  ¿COINCIDEN?    : {'SÍ ✅' if xor.hex() == CLAIMED_KEY else 'NO ❌'}")

# Probar variantes por si la ortografía/orden difiere
variants = {
    "theone -> TheOne": ["matrixsumlist","enter","lastwordsbeforearchichoice","thispassword","matrixsumlist","sha256","TheOne"],
    "theone -> the one": ["matrixsumlist","enter","lastwordsbeforearchichoice","thispassword","matrixsumlist","sha256","the one"],
    "archichoice -> archichoice corregido (archichoice)": ["matrixsumlist","enter","lastwordsbeforearchichoice","thispassword","matrixsumlist","sha256","theone"],
    "sin theone (6 tokens)": ["matrixsumlist","enter","lastwordsbeforearchichoice","thispassword","sha256","theone"],
    "7 unicos (sin duplicado matrixsumlist)": ["matrixsumlist","enter","lastwordsbeforearchichoice","thispassword","sha256","theone","???extra"],
}
print("\n  --- variantes ---")
for label, toks in variants.items():
    x = bytes(32)
    for t in toks:
        if t == "???extra":
            continue
        x = bytes(a ^ b for a, b in zip(x, hashlib.sha256(t.encode()).digest()))
    print(f"  {label:45} -> {x.hex()}  {'✅' if x.hex()==CLAIMED_KEY else ''}")

# ----------------------------------------------------------------------------
# (b) Descifrar el blob AES de Salphaseion (reconstruido del README)
# ----------------------------------------------------------------------------
# Blob base64 en dos mitades (el segmento "abba" -> "enter" va EMBEBIDO y se quita)
PART1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
PART2 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
BLOB_B64 = PART1 + PART2

print("\n" + "=" * 72)
print("(b) Descifrado del blob AES de Salphaseion")
print("=" * 72)

raw = base64.b64decode(BLOB_B64)
print(f"  blob base64 decodificado: {len(raw)} bytes")
print(f"  cabecera                : {raw[:8]!r} (debe ser b'Salted__')")
salt = raw[8:16]
ct = raw[16:]
print(f"  salt (8 bytes)          : {salt.hex()}")
print(f"  ciphertext              : {len(ct)} bytes")

def openssl_evp_bytes_to_key(passphrase: bytes, salt: bytes, key_len=32, iv_len=16):
    """Reproduce el KDF de `openssl enc` (EVP_BytesToKey, MD5)."""
    out = b""
    prev = b""
    while len(out) < key_len + iv_len:
        prev = hashlib.md5(prev + passphrase + salt).digest()
        out += prev
    return out[:key_len], out[key_len:key_len + iv_len]

def try_decrypt(key, iv, label):
    try:
        cipher = AES.new(key, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ct)
        # quitar padding PKCS#7
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            pt = pt[:-pad]
        printable = sum(1 for b in pt if 32 <= b < 127)
        ratio = printable / max(1, len(pt))
        txt = pt.decode('utf-8', errors='replace')
        print(f"\n  [{label}]")
        print(f"    key={key.hex()}")
        print(f"    iv ={iv.hex()}")
        print(f"    ratio imprimible = {ratio:.2%}")
        print(f"    texto ({len(pt)} bytes): {txt[:200]!r}")
        return pt
    except Exception as e:
        print(f"\n  [{label}] ERROR: {e}")
        return None

mk = bytes.fromhex(CLAIMED_KEY)

# Interpretación 1: clave directa (hex), IV = salt extendido a 16 con ceros
try_decrypt(mk, salt + b"\x00" * 8, "clave directa + IV=salt||0x00*8")
# Interpretación 2: clave directa, IV = 16 ceros
try_decrypt(mk, b"\x00" * 16, "clave directa + IV=0*16")
# Interpretación 3: openssl KDF con passphrase = clave hex (string)
k, iv = openssl_evp_bytes_to_key(CLAIMED_KEY.encode(), salt)
try_decrypt(k, iv, "openssl KDF (pass=hex de la clave)")
# Interpretación 4: openssl KDF con passphrase = concatenación de tokens
concat = "".join(tokens)
k, iv = openssl_evp_bytes_to_key(concat.encode(), salt)
try_decrypt(k, iv, f"openssl KDF (pass=concat tokens)")
# Interpretación 5: openssl KDF con passphrase = sha256(concat)
k, iv = openssl_evp_bytes_to_key(hashlib.sha256(concat.encode()).hexdigest().encode(), salt)
try_decrypt(k, iv, "openssl KDF (pass=sha256(concat))")
# Interpretación 6: clave directa con IV = salt en hex ascii (16 bytes)
try_decrypt(mk, salt.hex().encode()[:16], "clave directa + IV=salt.hex()[:16]")

print("\n" + "=" * 72)
print("RESULTADO PASO 1")
print("=" * 72)
if xor.hex() == CLAIMED_KEY:
    print("El XOR coincide con la clave afirmada (818af53d...).")
else:
    print("El XOR de los 7 tokens NO reproduce la clave afirmada.")
print("(El descifrado se evalúa arriba, línea por línea.)")
