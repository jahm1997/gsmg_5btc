#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 191: ZEROING OUT EN FAED (570) CON LA MASCARA ABBA1 (104)
Y LOS 104 PRIMOS EXACTOS.
"""
import json, hashlib, base64
from Crypto.Cipher import AES

def evp_bytes(password: bytes, salt: bytes, md: str, key_len=32, iv_len=16):
    out = b""
    prev = b""
    while len(out) < key_len + iv_len:
        h = hashlib.new(md)
        if prev:
            h.update(prev)
        h.update(password)
        h.update(salt)
        prev = h.digest()
        out += prev
    return out[:key_len], out[key_len:key_len + iv_len]

# Cargar oráculos
oracles = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt'),
    ('urlblob', 'ct_urlblob.txt')
]:
    with open(f'puzzles/gsmg_5btc/{fname}') as f:
        raw = base64.b64decode(f.read().strip())
        oracles[name] = (raw[16:], raw[8:16])

with open('puzzles/gsmg_5btc/bloques_salphaseion.json') as f:
    bloques = json.load(f)

faed = bloques['faed']
abba1 = bloques['abba1']

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_570 = [i for i in range(1, len(faed) + 1) if is_prime(i)]
digit_map = {c: str(i) for i, c in enumerate("abcdefghi", 1)}

candidates = set()

# 1. Las dos selecciones puras de letras
faed_primes_chars = "".join(faed[p-1] for p in primes_570)
sel_b = "".join(c for c, b in zip(faed_primes_chars, abba1) if b == 'b')
sel_a = "".join(c for c, b in zip(faed_primes_chars, abba1) if b == 'a')

for s in [sel_b, sel_a, faed_primes_chars]:
    candidates.add(s)
    candidates.add(hashlib.sha256(s.encode()).hexdigest())

# 2. Convertir sel_b y sel_a de base 10 a base 16 (hex) -> ASCII
for s, label in [(sel_b, "sel_b"), (sel_a, "sel_a"), (faed_primes_chars, "primes_104")]:
    digits = "".join(digit_map[c] for c in s)
    try:
        val = int(digits)
        h = hex(val)[2:]
        if len(h) % 2 != 0: h = '0' + h
        candidates.add(h)
        candidates.add(bytes.fromhex(h).decode('latin1', errors='ignore'))
        candidates.add(hashlib.sha256(h.encode()).hexdigest())
    except Exception:
        pass

# 3. Aplicar zeroed out en faed completo (570)
# Caso A: los 104 primos reemplazados por '0'
faed_z_all_primes = list(faed)
for p in primes_570:
    faed_z_all_primes[p-1] = '0'
str_A = "".join(faed_z_all_primes)

# Caso B: solo los primos donde abba1 == 'a' reemplazados por '0'
faed_z_abba_a = list(faed)
for p, b in zip(primes_570, abba1):
    if b == 'a':
        faed_z_abba_a[p-1] = '0'
str_B = "".join(faed_z_abba_a)

# Caso C: solo los primos donde abba1 == 'b' reemplazados por '0'
faed_z_abba_b = list(faed)
for p, b in zip(primes_570, abba1):
    if b == 'b':
        faed_z_abba_b[p-1] = '0'
str_C = "".join(faed_z_abba_b)

# Convertir a dígitos decimales y pasar a hex -> ASCII
for s, name in [(str_A, "all_primes_0"), (str_B, "abba_a_0"), (str_C, "abba_b_0")]:
    digits = "".join(digit_map.get(c, '0') for c in s)
    candidates.add(hashlib.sha256(digits.encode()).hexdigest())
    try:
        v = int(digits)
        h = hex(v)[2:]
        if len(h) % 2 != 0: h = '0' + h
        candidates.add(h)
        candidates.add(hashlib.sha256(h.encode()).hexdigest())
        # Tomar los primeros y ultimos 64 bytes de la decodificacion hex
        raw = bytes.fromhex(h)
        printable = sum(1 for b in raw if 32 <= b < 127) / len(raw)
        if printable > 0.50:
            print(f"[{name}] Hex->ASCII printable ratio: {printable*100:.1f}%")
            print(raw[:100])
    except Exception:
        pass

# Cruces con thispassword, lastwordsbeforearchichoice, yinyang
for c in list(candidates):
    candidates.add(f"{c}thispassword")
    candidates.add(f"thispassword{c}")

print(f"Total candidatos generados en Exp 191: {len(candidates)}")

hits = 0
for cand in candidates:
    pw_bytes = cand.encode('utf-8', errors='ignore')
    for oname, (ct_bytes, salt) in oracles.items():
        for md in ('md5', 'sha256'):
            try:
                key, iv = evp_bytes(pw_bytes, salt, md)
                cipher = AES.new(key, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct_bytes)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    unpad = pt[:-pad]
                    printable_ratio = sum(1 for b in unpad if 32 <= b < 127) / max(1, len(unpad))
                    if printable_ratio >= 0.70:
                        print(f"\n[★★★ HIT VERIFICADO ★★★]")
                        print(f"Oraculo: {oname} | KDF: {md} | Password: {cand[:60]}")
                        print("Contenido descifrado:")
                        print(unpad.decode('ascii', errors='replace'))
                        hits += 1
            except Exception:
                pass

print(f"\nFin Experimento 191. Hits verificados: {hits}")

