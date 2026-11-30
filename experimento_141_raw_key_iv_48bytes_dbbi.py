#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 141: Asalto con Clave (32B) e IV (16B) Crudos (48 Bytes Directos) sin KDF
Probando derivaciones de dbbi, las 11 celdas del conejo (suma 48), y la partición Fibonacci.
"""
import base64
import hashlib
from Crypto.Cipher import AES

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
std_map = {chr(ord('a') + i): i + 1 for i in range(9)}

# Construir pares de (Key 32B, IV 16B)
key_iv_pairs = []

# 1. Hashes directos de dbbi y sus particiones
h_dbbi = hashlib.sha256(dbbi.encode()).digest()
h_dbbi_hex = hashlib.sha256(dbbi.encode()).hexdigest().encode()

# Clave = sha256(dbbi), IV = primeros 16 bytes de sha256(h_dbbi) o ceros o salt
key_iv_pairs.append(("sha256(dbbi) + 16zeros", h_dbbi, bytes(16)))
key_iv_pairs.append(("sha256(dbbi) + sha256(sha256)[:16]", h_dbbi, hashlib.sha256(h_dbbi).digest()[:16]))

# 2. Las 11 celdas del conejo: 'bihbefdbcbe'
conejo_str = "bihbefdbcbe"
h_conejo = hashlib.sha256(conejo_str.encode()).digest()
key_iv_pairs.append(("sha256(conejo) + 16zeros", h_conejo, bytes(16)))
key_iv_pairs.append(("sha256(conejo) + sha256(sha256)[:16]", h_conejo, hashlib.sha256(h_conejo).digest()[:16]))

# 3. Primos de dbbi (61 bits) complementados a 48 bytes
# Generar secuencias de bytes numéricos de dbbi (91 bytes de valores 1..9):
nums_dbbi = bytes([std_map[c] for c in dbbi])
key_iv_pairs.append(("dbbi_nums[:32] + dbbi_nums[32:48]", nums_dbbi[:32], nums_dbbi[32:48]))
key_iv_pairs.append(("dbbi_nums[48:80] + dbbi_nums[80:96]", nums_dbbi[48:80], nums_dbbi[80:91].ljust(16, b'\x00')))

# 4. Los 13 valores de la matriz 13x7 repetidos o extendidos a 48 bytes:
r13_lsb = bytes([86, 126, 120, 124, 127, 25, 10, 83, 125, 126, 87, 82, 111])
r13_msb = bytes([53, 63, 15, 31, 127, 76, 40, 101, 95, 63, 117, 37, 123])

# Repetir hasta 48 bytes
r13_lsb_48 = (r13_lsb * 4)[:48]
r13_msb_48 = (r13_msb * 4)[:48]
key_iv_pairs.append(("r13_lsb_48 (Key 32B, IV 16B)", r13_lsb_48[:32], r13_lsb_48[32:]))
key_iv_pairs.append(("r13_msb_48 (Key 32B, IV 16B)", r13_msb_48[:32], r13_msb_48[32:]))

# Sin el 127 (DEL)
r13_no_del = bytes([b for b in r13_lsb if b != 127]) # 12 bytes
r13_no_del_48 = (r13_no_del * 4)[:48]
key_iv_pairs.append(("r13_no_del_48", r13_no_del_48[:32], r13_no_del_48[32:]))

# 5. La clave 'matrixsumlist' (13 bytes) + 'yellowblueprimes' + 'ciaobellao'
for base_word in ["matrixsumlist", "yellowblueprimes", "ciaobellao", "thispassword"]:
    h_w = hashlib.sha256(base_word.encode()).digest()
    key_iv_pairs.append((f"sha256({base_word}) + 16zeros", h_w, bytes(16)))
    key_iv_pairs.append((f"sha256({base_word}) + sha(h)[:16]", h_w, hashlib.sha256(h_w).digest()[:16]))

print(f"Total pares de Key/IV evaluados: {len(key_iv_pairs)}")

hits = 0
for desc, key, iv in key_iv_pairs:
    for tname, (salt, ct) in targets.items():
        # Probar con IV dado y con salt como IV (o salt extendido)
        ivs_to_test = [iv, salt + salt]
        for current_iv in ivs_to_test:
            try:
                cipher = AES.new(key, AES.MODE_CBC, current_iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.70 or len(clean) in (32, 64):
                        print(f"\n[★★★ HIT VERIFICADO DIRECTO EN {tname} ★★★]")
                        print(f"Desc: {desc}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:100]}")
                        hits += 1
            except Exception:
                pass

print(f"Experimento 141 finalizado. Total hits: {hits}")

