#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 190: EL ISOMORFISMO 15/9 DE LOS 24 PRIMOS DE DBBI
Zeroing out las 15 primas vs las 9 compuestas en base 10 -> base 16 -> ASCII
y decodificación directa contra los 4 oráculos AES.
"""
import hashlib, base64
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

# Los 24 caracteres de dbbi en las 24 posiciones primas
s24 = "bbbbbgaehgbhhfffccecebia"
prime_digits = set('bceg') # 2, 3, 5, 7 (15 caracteres)
comp_digits = set('ahfi')  # 1, 8, 6, 9 (9 caracteres)

digit_map = {c: str(i) for i, c in enumerate("abcdefghi", 1)}

candidates = set()

# Caso 1: Los 24 primos con las 9 compuestas puestas a 0 (zeroed out)
d1 = "".join(digit_map[c] if c in prime_digits else '0' for c in s24)
candidates.add(d1)

# Caso 2: Los 24 primos con las 15 primas puestas a 0 (zeroed out)
d2 = "".join('0' if c in prime_digits else digit_map[c] for c in s24)
candidates.add(d2)

# Caso 3: Convertir a hex desde base 10 (método agda/cfob)
for num_str in [d1, d2, "".join(digit_map[c] for c in s24)]:
    try:
        val = int(num_str)
        h = hex(val)[2:]
        if len(h) % 2 != 0: h = '0' + h
        candidates.add(h)
        raw = bytes.fromhex(h)
        candidates.add(raw.decode('latin1', errors='ignore'))
        candidates.add(raw.decode('ascii', errors='ignore'))
    except Exception:
        pass

# Caso 4: En dbbi completo (91 chars), zero out de las 9 compuestas en posiciones primas
with open('puzzles/gsmg_5btc/bloques_salphaseion.json') as f:
    import json
    dbbi = json.load(f)['dbbi']

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_91 = [i for i in range(1, 92) if is_prime(i)]

# Reemplazar con 0 en dbbi las posiciones primas que tienen dígitos compuestos
dbbi_z1 = list(dbbi)
for p in primes_91:
    if dbbi_z1[p-1] not in prime_digits:
        dbbi_z1[p-1] = '0' # zeroed out
dbbi_z1_str = "".join(digit_map.get(c, '0') for c in dbbi_z1)
candidates.add(dbbi_z1_str)
try:
    v = int(dbbi_z1_str)
    h = hex(v)[2:]
    if len(h) % 2 != 0: h = '0' + h
    candidates.add(h)
    candidates.add(bytes.fromhex(h).decode('latin1', errors='ignore'))
except Exception:
    pass

# Reemplazar con 0 en dbbi las posiciones primas que tienen dígitos primos
dbbi_z2 = list(dbbi)
for p in primes_91:
    if dbbi_z2[p-1] in prime_digits:
        dbbi_z2[p-1] = '0' # zeroed out
dbbi_z2_str = "".join(digit_map.get(c, '0') for c in dbbi_z2)
candidates.add(dbbi_z2_str)
try:
    v = int(dbbi_z2_str)
    h = hex(v)[2:]
    if len(h) % 2 != 0: h = '0' + h
    candidates.add(h)
    candidates.add(bytes.fromhex(h).decode('latin1', errors='ignore'))
except Exception:
    pass

# Eliminar (DEL/ASCII 127) las posiciones primas (deja 67 chars compuestos)
comp_67 = "".join(dbbi[i-1] for i in range(1, 92) if not is_prime(i))
candidates.add(comp_67)
candidates.add(hashlib.sha256(comp_67.encode()).hexdigest())

# Probar también sobre los 24 caracteres crudos
candidates.add(s24)
candidates.add(hashlib.sha256(s24.encode()).hexdigest())

# Cruces con thispassword y enter
for c in list(candidates):
    if len(c) > 0:
        candidates.add(hashlib.sha256(c.encode()).hexdigest())
        candidates.add(f"{c}thispassword")
        candidates.add(f"thispassword{c}")

print(f"Total candidatos generados: {len(candidates)}")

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

print(f"\nFin Experimento 190. Hits verificados: {hits}")

