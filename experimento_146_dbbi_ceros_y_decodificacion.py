#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 146: Decodificacion de dbbi (91 chars) con la regla de ceros y primos
(fefefe = 101010 / 'some characters need to be zeroed out').
Probando:
1. Primes {b, c, e, g} -> 0, non-primes {a, d, f, h, i} -> 1,4,6,8,9
2. Letras individuales como cero: b->0, e->0, etc.
3. Posiciones primas (indices primos) reemplazadas por 0
4. Insercion de ceros en indices primos
5. Conversion Decimal -> Hex -> ASCII (metodo agda/cfob)
6. Pruebas criptograficas de cada resultado contra salph_inner, p32_trailing y cosmic
"""
import base64, binascii, hashlib, os, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

ORACLES = {}
for fn in ["ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt", "ct_urlblob.txt"]:
    path = os.path.join(BASE_DIR, fn)
    if os.path.exists(path):
        raw = open(path, "rb").read().strip()
        try: blob = base64.b64decode(raw)
        except Exception: blob = raw
        if blob.startswith(b"Salted__") and len(blob) >= 32:
            salt = blob[8:16]
            ct = blob[16:]
            ORACLES[fn] = (salt, ct)

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""
    kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_oracle(pw_candidate):
    passwords = {pw_candidate}
    h = hashlib.sha256(pw_candidate.encode("utf-8", errors="ignore")).hexdigest()
    passwords.add(h)

    for pw in passwords:
        for fn, (salt, ct) in ORACLES.items():
            for md in ("sha256", "md5"):
                k, iv = evp(pw, salt, md)
                d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                try:
                    p = d.update(ct) + d.finalize()
                    pad = p[-1]
                    if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                        pt = p[:-pad]
                        printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                        ratio = printable / max(1, len(pt))
                        if ratio >= 0.70:
                            print(f"\n*** ¡EXITO LEGIBLE! Oracle: {fn}, md: {md}, pw: {pw[:30]}... ***")
                            print(f"Plaintext: {pt}")
                            return True
                        if any(pt.startswith(pfx) for pfx in [b"5", b"K", b"L"]) and ratio > 0.4:
                            print(f"\n*** ¡CANDIDATO WIF! Oracle: {fn}, pt: {pt} ***")
                except Exception:
                    pass
    return False

def int_hex_ascii(digits_str):
    try:
        val = int(digits_str)
        h = hex(val)[2:]
        if len(h) % 2 != 0:
            h = "0" + h
        raw = binascii.unhexlify(h)
        printable = sum(1 for b in raw if 32 <= b < 127)
        ratio = printable / max(1, len(raw))
        text = raw.decode("utf-8", errors="replace")
        return raw, text, ratio
    except Exception:
        return None, "", 0.0

DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
print(f"dbbi cargado: longitud {len(DBBI)}")

STD_MAP = {'a':'1','b':'2','c':'3','d':'4','e':'5','f':'6','g':'7','h':'8','i':'9'}
PRIMES = {'b', 'c', 'e', 'g'}
COMPOSITES = {'a', 'd', 'f', 'h', 'i'}

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

results = []

# Caso 1: Primos {b,c,e,g} mapeados a 0
m1 = dict(STD_MAP)
for p in PRIMES: m1[p] = '0'
d1 = "".join(m1[ch] for ch in DBBI)
r1, t1, rat1 = int_hex_ascii(d1)
print(f"Caso 1 (Primos->0): ratio {rat1:.2f}, text: '{t1}'")
test_oracle(d1)
if t1: test_oracle(t1)

# Caso 2: Cada letra como 0 (individualmente)
for ch in "abcdefghi":
    m = dict(STD_MAP)
    m[ch] = '0'
    d = "".join(m[c] for c in DBBI)
    r, t, rat = int_hex_ascii(d)
    if rat > 0.5:
        print(f"Caso 2 (Letra '{ch}'->0): ratio {rat:.2f}, text: '{t}'")
    test_oracle(d)
    if t: test_oracle(t)

# Caso 3: Regla fefefe is 101010 como binario:
# Non-primes -> 1, Primes -> 0
b_np1 = "".join('1' if ch in COMPOSITES else '0' for ch in DBBI)
# Primes -> 1, Non-primes -> 0
b_p1 = "".join('1' if ch in PRIMES else '0' for ch in DBBI)

for b_str, name in [(b_np1, "Non-prime=1, Prime=0"), (b_p1, "Prime=1, Non-prime=0")]:
    # Como int -> hex -> ascii
    r, t, rat = int_hex_ascii(b_str)
    # Como bytes de 8 bits (primeros 88 bits = 11 bytes)
    chunks8 = [b_str[i:i+8] for i in range(0, 88, 8)]
    raw8 = bytes([int(c, 2) for c in chunks8])
    chunks7 = [b_str[i:i+7] for i in range(0, 91, 7)] # 91 = 13 * 7
    raw7 = bytes([int(c, 2) for c in chunks7])
    print(f"Caso 3 ({name}):")
    print(f"  8-bit (11 bytes): {raw8}")
    print(f"  7-bit (13 bytes): {raw7}")
    test_oracle(b_str)
    test_oracle(raw8.decode("latin1", errors="ignore"))
    test_oracle(raw7.decode("latin1", errors="ignore"))

# Caso 4: Indices primos reemplazados por '0'
for idx_base in (0, 1):
    chars4 = list(DBBI)
    for i in range(len(chars4)):
        idx = i + idx_base
        if is_prime(idx):
            chars4[i] = '0'
    # Mapear las demas letras a std
    d4 = "".join(STD_MAP.get(c, '0') for c in chars4)
    r4, t4, rat4 = int_hex_ascii(d4)
    print(f"Caso 4 (Indices primos base-{idx_base} -> 0): ratio {rat4:.2f}, text: '{t4}'")
    test_oracle(d4)
    if t4: test_oracle(t4)

# Caso 5: Indices no-primos reemplazados por '0'
for idx_base in (0, 1):
    chars5 = list(DBBI)
    for i in range(len(chars5)):
        idx = i + idx_base
        if not is_prime(idx):
            chars5[i] = '0'
    d5 = "".join(STD_MAP.get(c, '0') for c in chars5)
    r5, t5, rat5 = int_hex_ascii(d5)
    print(f"Caso 5 (Indices compuestos base-{idx_base} -> 0): ratio {rat5:.2f}, text: '{t5}'")
    test_oracle(d5)
    if t5: test_oracle(t5)

# Caso 6: Zeros INSERTADOS en posiciones primas
# En las posiciones de primos pequeños {2, 3, 5, 7} o en todos los primos
chars6 = list(DBBI)
# Insercion en primos 2, 3, 5, 7
for p in sorted([2, 3, 5, 7], reverse=True):
    chars6.insert(p, 'o') # 'o' = 0
d6 = "".join(STD_MAP.get(c, '0') for c in chars6)
r6, t6, rat6 = int_hex_ascii(d6)
print(f"Caso 6 (Insercion de 0 en 2,3,5,7): ratio {rat6:.2f}, text: '{t6}'")
test_oracle(d6)
if t6: test_oracle(t6)

# Caso 7: dbbi en su matriz 7x13
# Transpuesta (13x7) y leida por columnas
mat = [DBBI[i*13:(i+1)*13] for i in range(7)]
cols = ["".join(mat[r][c] for r in range(7)) for c in range(13)]
dbbi_cols = "".join(cols)
for ch in ("b", "e"):
    m = dict(STD_MAP)
    m[ch] = '0'
    d = "".join(m.get(c, '0') for c in dbbi_cols)
    r, t, rat = int_hex_ascii(d)
    print(f"Caso 7 (Columnas 7x13 con '{ch}'->0): ratio {rat:.2f}, text: '{t}'")
    test_oracle(d)
    if t: test_oracle(t)

print("\nFin de Experimento 146.")

