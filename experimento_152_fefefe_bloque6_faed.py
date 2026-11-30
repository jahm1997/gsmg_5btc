#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 152: El Bloque de 6 Letras de #FEFEFE en faed (egdebh / iicecb) y el Ancla 64 de salph_inner
faed tiene 570 letras = 95 bloques de 6 letras (uno por cada celda '0' de Génesis).
La celda única #FEFEFE (r=7, c=4):
- En Col-major (#24 de las 95 celdas '0', celda #64 del tablero): bloque 'egdebh' (574528)
- En Row-major (#52 de las 95 celdas '0', celda #104 del tablero): bloque 'iicecb' (993532)
- En Espiral Phase 0 (#77/95): 'eieeec' (595553)
- En Espiral Ulam (#12/95): 'eifgbf' (596726)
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

std_map = {chr(ord('a') + i): i + 1 for i in range(9)}

blocks_fefefe = [
    ("col64_egdebh", "egdebh"),
    ("row104_iicecb", "iicecb"),
    ("sp0_eieeec", "eieeec"),
    ("ulam_eifgbf", "eifgbf"),
]

candidates = set()

for b_name, b_str in blocks_fefefe:
    # 1. Letras directas y mayúsculas
    candidates.add(b_str)
    candidates.add(b_str.upper())
    candidates.add(hashlib.sha256(b_str.encode()).hexdigest())
    candidates.add(hashlib.sha256(b_str.upper().encode()).hexdigest())
    
    # 2. Como números
    b_num = "".join(str(std_map[c]) for c in b_str)
    candidates.add(b_num)
    candidates.add(hashlib.sha256(b_num.encode()).hexdigest())
    
    # 3. Como binario de primos (b, c, e, g = 1, resto = 0)
    b_primes = "".join('1' if c in 'bceg' else '0' for c in b_str)
    candidates.add(b_primes)
    candidates.add(str(int(b_primes, 2)))
    candidates.add(hashlib.sha256(b_primes.encode()).hexdigest())
    
    # 4. Cruces con 64, 104, #FEFEFE, enter y thispassword
    for anchor in ["64", "104", "fefefe", "FEFEFE", "101010"]:
        candidates.add(f"{b_str}{anchor}")
        candidates.add(f"{anchor}{b_str}")
        candidates.add(f"{b_num}{anchor}")
        candidates.add(hashlib.sha256(f"{b_str}{anchor}".encode()).hexdigest())
        candidates.add(hashlib.sha256(f"{anchor}{b_str}".encode()).hexdigest())
    
    for kw in ["enter", "thispassword", "ciaobellao", "yinyang"]:
        candidates.add(f"{b_str}{kw}")
        candidates.add(f"{kw}{b_str}")
        candidates.add(hashlib.sha256(f"{b_str}{kw}".encode()).hexdigest())
        candidates.add(hashlib.sha256(f"{b_num}{kw}".encode()).hexdigest())

# Cruce especial: egdebh + iicecb (columna + fila de #FEFEFE)
candidates.add("egdebhiicecb")
candidates.add("iicecbegdebh")
candidates.add(hashlib.sha256("egdebhiicecb".encode()).hexdigest())
candidates.add(hashlib.sha256("iicecbegdebh".encode()).hexdigest())

print(f"Total candidatos evaluados en Exp 152: {len(candidates)}")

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

print(f"Experimento 152 finalizado. Total hits: {hits}")

