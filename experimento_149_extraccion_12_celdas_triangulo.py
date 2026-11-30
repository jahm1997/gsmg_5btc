#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 149 (CORREGIDO): Extracción Quirúrgica de las 12 Celdas Coloreadas del Triángulo Superior (T_13 = 91)
Con las 12 coordenadas exactas en r < c:
(0,5), (0,13), (1,2), (1,4), (1,10), (2,7), (3,4), (3,6), (4,8), (5,6), (5,10), (6,11)
"""
import base64
import hashlib
from Crypto.Cipher import AES

def evp_openssl(passphrase: bytes, salt: bytes, md='sha256', key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i: h.update(d_i)
        h.update(passphrase); h.update(salt)
        d_i = h.digest(); d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Cargar oráculos
targets = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt')
]:
    with open(f'puzzles/gsmg_5btc/{fname}', 'rb') as f:
        raw = base64.b64decode(f.read().strip())
        targets[name] = (raw[8:16], raw[16:])

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
assert len(dbbi) == 91
std_map = {chr(ord('a') + i): i + 1 for i in range(9)}

upper_coords = [(r, c) for r in range(14) for c in range(r + 1, 14)]
assert len(upper_coords) == 91

# Matriz 14x14 poblada con dbbi:
M_chars = [['']*14 for _ in range(14)]
M_nums = [[0]*14 for _ in range(14)]
for idx, (r, c) in enumerate(upper_coords):
    M_chars[r][c] = dbbi[idx]
    M_nums[r][c] = std_map[dbbi[idx]]

# Las 12 celdas coloreadas estrictas en upper (r < c):
upper_colored_12 = [(0,5), (0,13), (1,2), (1,4), (1,10), (2,7), (3,4), (3,6), (4,8), (5,6), (5,10), (6,11)]

extracted_chars = [M_chars[r][c] for r, c in upper_coords if (r, c) in upper_colored_12]
extracted_nums = [M_nums[r][c] for r, c in upper_coords if (r, c) in upper_colored_12]
extracted_primes = [1 if c in 'bceg' else 0 for c in extracted_chars]

s_chars = "".join(extracted_chars)
s_nums = "".join(str(n) for n in extracted_nums)
s_primes = "".join(str(p) for p in extracted_primes)

print("="*60)
print(f"12 Celdas Coloreadas Estrictas en Triángulo Superior de dbbi:")
print(f"Letras extraídas: '{s_chars}'")
print(f"Dígitos:          {extracted_nums} (Suma = {sum(extracted_nums)})")
print(f"Máscara Primos:   {s_primes} (Total primos = {sum(extracted_primes)}/12)")
print("="*60)

candidates = set()

# 1. Cadenas directas y mayúsculas
for s in [s_chars, s_chars.upper(), s_nums, s_primes]:
    candidates.add(s)
    candidates.add(hashlib.sha256(s.encode()).hexdigest())

# 2. Lectura inversa
for s in [s_chars[::-1], s_chars[::-1].upper(), s_nums[::-1], s_primes[::-1]]:
    candidates.add(s)
    candidates.add(hashlib.sha256(s.encode()).hexdigest())

# 3. Suma total y transformaciones mod 26
s_sum = str(sum(extracted_nums))
candidates.add(s_sum)
candidates.add(hashlib.sha256(s_sum.encode()).hexdigest())

# 4. Modulo 26 en letras:
w_mod26 = "".join(chr(ord('A') + (n % 26)) for n in extracted_nums)
candidates.add(w_mod26)
candidates.add(w_mod26.lower())
candidates.add(hashlib.sha256(w_mod26.encode()).hexdigest())

# 5. Cruces con enter, thispassword, ciaobellao y shabef
base_tokens = [s_chars, s_nums, s_chars[::-1]]
for bt in base_tokens:
    h_bt = hashlib.sha256(bt.encode()).hexdigest()
    for kw in ["enter", "thispassword", "ciaobellao", "yinyang"]:
        candidates.add(f"{bt}{kw}")
        candidates.add(f"{kw}{bt}")
        candidates.add(f"{h_bt}{kw}")
        candidates.add(f"{kw}{h_bt}")
        candidates.add(hashlib.sha256(f"{bt}{kw}".encode()).hexdigest())
        candidates.add(hashlib.sha256(f"{h_bt}{kw}".encode()).hexdigest())

print(f"\nTotal candidatos evaluados en Exp 149 (12 exactas): {len(candidates)}")

hits = 0
for cand in candidates:
    pw = cand.encode('utf-8')
    for tname, (salt, ct) in targets.items():
        for md in ('sha256', 'md5'):
            try:
                k, iv = evp_openssl(pw, salt, md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.70 or len(clean) in (32, 64):
                        print(f"\n[★★★ ¡¡¡HIT CONFIRMADO EN {tname} ({md})!!! ★★★]")
                        print(f"Password: {cand}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean}")
                        hits += 1
            except Exception:
                pass

print(f"Experimento 149 finalizado. Total hits: {hits}")
