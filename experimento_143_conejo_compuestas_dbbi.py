#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 143: La Biyicción de las 13 Palabras de dbbi con las 13 Celdas Compuestas del Conejo (8k+7)
Analizando diferencias, sumas, productos y transformaciones modulares entre ambos conjuntos.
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

# Las 13 celdas compuestas del conejo (de las 24 celdas 8k+7):
comps_13 = [15, 39, 55, 63, 87, 95, 111, 119, 135, 143, 159, 175, 183]

# Las sumas totales y de primos de las 13 palabras de dbbi:
s13_tot = [27, 30, 32, 43, 30, 44, 29, 28, 26, 37, 28, 43, 25]
s13_prm = [8, 22, 14, 26, 30, 12, 4, 12, 20, 31, 15, 16, 24]

# Los 13 valores en LSB y MSB de las palabras de dbbi:
r13_lsb = [86, 126, 120, 124, 127, 25, 10, 83, 125, 126, 87, 82, 111]
r13_msb = [53, 63, 15, 31, 127, 76, 40, 101, 95, 63, 117, 37, 123]

candidates = set()

# 1. Operaciones directas elemento a elemento
for s_name, s_vals in [('tot', s13_tot), ('prm', s13_prm), ('lsb', r13_lsb), ('msb', r13_msb)]:
    diff_pos = [(c - s) for c, s in zip(comps_13, s_vals)]
    diff_neg = [(s - c) for c, s in zip(comps_13, s_vals)]
    sum_vals = [(c + s) for c, s in zip(comps_13, s_vals)]
    xor_vals = [(c ^ s) for c, s in zip(comps_13, s_vals)]
    mod26_vals = [(c + s) % 26 for c, s in zip(comps_13, s_vals)]
    mod128_vals = [(c + s) % 128 for c, s in zip(comps_13, s_vals)]
    
    for seq, label in [
        (diff_pos, "diff_pos"),
        (diff_neg, "diff_neg"),
        (sum_vals, "sum"),
        (xor_vals, "xor"),
        (mod26_vals, "mod26"),
        (mod128_vals, "mod128")
    ]:
        candidates.add("".join(str(x) for x in seq))
        candidates.add(",".join(str(x) for x in seq))
        candidates.add(" ".join(str(x) for x in seq))
        
        # Como texto ASCII (si son válidos)
        try:
            s_ascii = bytes([x % 128 for x in seq]).decode('ascii', errors='ignore')
            candidates.add(s_ascii)
        except:
            pass
            
        # Como letras A..Z
        w_let = "".join(chr(ord('A') + (x % 26)) for x in seq)
        candidates.add(w_let)
        candidates.add(w_let.lower())

# 2. Las 13 celdas compuestas en sí
candidates.add("".join(str(x) for x in comps_13))
candidates.add(",".join(str(x) for x in comps_13))
candidates.add(" ".join(str(x) for x in comps_13))

# 3. Hashes sha256 (shabef)
cands_with_sha = set(candidates)
for c in candidates:
    cands_with_sha.add(hashlib.sha256(c.encode()).hexdigest())

# 4. Cruces con thispassword y enter
for c in ["".join(str(x) for x in comps_13), "153955638795111119135143159175183"]:
    for token in ["enter", "thispassword", "yinyang"]:
        cands_with_sha.add(f"{c}{token}")
        cands_with_sha.add(f"{token}{c}")
        cands_with_sha.add(hashlib.sha256(f"{c}{token}".encode()).hexdigest())

print(f"Total candidatos evaluados en Exp 143: {len(cands_with_sha)}")

hits = 0
for cand in cands_with_sha:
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
                        print(f"\n[★★★ HIT VERIFICADO EN {tname} ({md}) ★★★]")
                        print(f"Cand: {cand[:80]}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:100]}")
                        hits += 1
            except Exception:
                pass

print(f"Experimento 143 finalizado. Total hits: {hits}")

