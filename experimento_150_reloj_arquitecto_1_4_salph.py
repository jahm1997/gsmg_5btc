#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 150: La Hipótesis del Reloj y la Directriz del Arquitecto ("One for one, four for one")
1. Reloj de las 12 celdas: lectura en sentido horario (orden angular respecto al centro).
2. Directriz "One for one, four for one":
   - Coordenadas (1,1) y (4,1)/(1,4)
   - Patrón de saltos [1, 4, 1, 4...] en dbbi
   - Desplazamientos y sustituciones 1:1 y 4:1
"""
import base64
import hashlib
import math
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
upper_coords = [(r, c) for r in range(14) for c in range(r + 1, 14)]
upper_colored_12 = [(0,5), (0,13), (1,2), (1,4), (1,10), (2,7), (3,4), (3,6), (4,8), (5,6), (5,10), (6,11)]

# 1. Cadena del Reloj en sentido horario:
clock_data = []
for r, c in upper_colored_12:
    idx = upper_coords.index((r, c))
    ch = dbbi[idx]
    y = 6.5 - r
    x = c - 6.5
    ang = (math.degrees(math.atan2(x, y))) % 360
    clock_data.append((ang, ch))

clock_sorted = sorted(clock_data, key=lambda x: x[0])
clock_chars_cw = "".join(x[1] for x in clock_sorted) # ebigcgbhhbbe
clock_chars_ccw = clock_chars_cw[::-1] # ebbhhbgcgibe
clock_nums_cw = "".join(str(ord(c) - ord('a') + 1) for c in clock_chars_cw) # 529737288225
clock_nums_ccw = clock_nums_cw[::-1]

print("Cadena del Reloj Horario (CW):", clock_chars_cw)
print("Cadena del Reloj Antihorario (CCW):", clock_chars_ccw)
print("Dígitos Reloj CW:", clock_nums_cw)

# 2. Saltos "1 for 1, 4 for 1" en dbbi:
# A. Saltos alternados 1, 4, 1, 4...
saltos_1_4 = []
i = 0
step = 1
while i < len(dbbi):
    saltos_1_4.append(dbbi[i])
    i += step
    step = 4 if step == 1 else 1
s_saltos_1_4 = "".join(saltos_1_4)

# B. Saltos alternados 4, 1, 4, 1...
saltos_4_1 = []
i = 0
step = 4
while i < len(dbbi):
    saltos_4_1.append(dbbi[i])
    i += step
    step = 1 if step == 4 else 4
s_saltos_4_1 = "".join(saltos_4_1)

# C. Salto cada 5 letras (1 + 4 = 5)
s_every_5 = dbbi[::5]

# D. Frases literales del Arquitecto
arch_phrases = [
    "One for one, four for one.",
    "One for one, four for one",
    "one for one, four for one",
    "one for one four for one",
    "oneforonefourforone",
    "One for one", "one for one", "oneforone",
    "four for one", "fourforone",
    "1 for 1, 4 for 1", "1 for 1 4 for 1",
    "1:1 4:1", "1:1, 4:1", "1:1,4:1", "1141",
    "1414", "1,4", "(1,1)(4,1)", "(1,4)",
]

candidates = set()

# A. Reloj
for s in [clock_chars_cw, clock_chars_ccw, clock_nums_cw, clock_nums_ccw]:
    candidates.add(s)
    candidates.add(s.upper())
    candidates.add(hashlib.sha256(s.encode()).hexdigest())
    candidates.add(hashlib.sha256(s.upper().encode()).hexdigest())

# B. Saltos 1 y 4
for s in [s_saltos_1_4, s_saltos_4_1, s_every_5]:
    candidates.add(s)
    candidates.add(s.upper())
    candidates.add(hashlib.sha256(s.encode()).hexdigest())
    candidates.add(hashlib.sha256(s.upper().encode()).hexdigest())

# C. Frases literales
for ap in arch_phrases:
    candidates.add(ap)
    candidates.add(hashlib.sha256(ap.encode()).hexdigest())

# D. Cruces con enter, thispassword y ciaobellao
for base in [clock_chars_cw, clock_nums_cw, s_saltos_1_4, "1141"]:
    for kw in ["enter", "thispassword", "ciaobellao", "yinyang"]:
        candidates.add(f"{base}{kw}")
        candidates.add(f"{kw}{base}")
        candidates.add(hashlib.sha256(f"{base}{kw}".encode()).hexdigest())

print(f"\nTotal candidatos evaluados en Exp 150: {len(candidates)}")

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
                        print(f"Cand: {cand}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean}")
                        hits += 1
            except Exception:
                pass

print(f"Experimento 150 finalizado. Total hits: {hits}")

