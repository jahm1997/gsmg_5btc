#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 238: ATAQUE BIGINT BASE-9 EXHAUSTIVO (HOMOLOGÍA AGDA/CFOB)
====================================================================
Fundamento Matemático:
- cfob (29 chars Base-10) -> 12 bytes 'thispassword'
- agda (63 chars Base-10) -> 26 bytes 'lastwordsbeforearchichoice'
- dbbi (91 chars Base-9)  -> 36 bytes (288.46 bits)
- faed (570 chars Base-9) -> 226 bytes (1806.85 bits)

9! = 362,880 permutaciones evaluadas por precomputación de pesos posicionales:
W_c = sum(9**(L - 1 - k) for k in indices(c))
N = sum(digit(c) * W_c for c in {a..i})
"""

import json
import itertools
import time
import base64
import hashlib
from Crypto.Cipher import AES

# Cargar oráculos
def load_oracle(fname):
    with open(f"puzzles/gsmg_5btc/{fname}", "r") as f:
        data = base64.b64decode(f.read().strip())
        return data[8:16], data[16:]

oracles = {
    "salph_inner": load_oracle("ct_salphaseion.txt"),
    "p32_trailing": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt")
}

def evp_kdf(password: bytes, salt: bytes, md_name='md5'):
    out = b""
    prev = b""
    while len(out) < 48:
        h = hashlib.new(md_name)
        if prev:
            h.update(prev)
        h.update(password)
        h.update(salt)
        prev = h.digest()
        out += prev
    return out[:32], out[32:48]

def test_oracle_hit(cand_bytes, label=""):
    for oname, (salt, ct) in oracles.items():
        for md in ['md5', 'sha256']:
            k, iv = evp_kdf(cand_bytes, salt, md)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                    plain = pt[:-pad]
                    print(f"\n🔥🔥🔥 [ORACLE HIT {md.upper()}] Oracle: {oname} | Label: {label} | PT: {plain} 🔥🔥🔥")
                    return True
            except: pass
        if len(cand_bytes) in (16, 24, 32):
            for iv_opt in [bytes(16), salt + salt[:8]]:
                try:
                    pt = AES.new(cand_bytes, AES.MODE_CBC, iv_opt[:16]).decrypt(ct)
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                        plain = pt[:-pad]
                        print(f"\n🔥🔥🔥 [ORACLE HIT Direct-AES] Oracle: {oname} | Label: {label} | PT: {plain} 🔥🔥🔥")
                        return True
                except: pass
    return False

# Cargar bloques auténticos
with open("puzzles/gsmg_5btc/bloques_salphaseion.json", "r") as f:
    data = json.load(f)

dbbi = data["dbbi"]
faed = data["faed"]
assert len(dbbi) == 91
assert len(faed) == 570

letters = "abcdefghi"

print(f"=== INICIANDO EXPERIMENTO 238: BARRIDO BIGINT BASE-9 ===")
print(f"dbbi (91 chars) | faed (570 chars)")

# ==============================================================================
# VECTOR 1: BARRIDO EXHAUSTIVO DE LAS 9! (362,880) PERMUTACIONES EN BASE-9
# ==============================================================================
print("\n" + "="*70)
print("VECTOR 1: EVALUACIÓN DE 362,880 PERMUTACIONES (PRECOMPUTED WEIGHTS)")
print("="*70)

def precompute_weights(s, base=9):
    L = len(s)
    W = {c: 0 for c in letters}
    for k, c in enumerate(s):
        W[c] += base ** (L - 1 - k)
    return [W[c] for c in letters]

t0 = time.time()
weights_dbbi_b9 = precompute_weights(dbbi, base=9)
print(f"Pesos posicionales de dbbi en Base 9 precomputados en {time.time()-t0:.4f}s.")

# Claves de enmascaramiento para Vector 2
keys_raw = [
    b"thispassword",
    b"lastwordsbeforearchichoice",
    b"matrixsumlist",
    b"enter",
    b"youwon",
    b"yellowblueprimes"
]

def make_stream(k_bytes, L=36):
    rep = (k_bytes * (L // len(k_bytes) + 1))[:L]
    return rep

mask_streams = [make_stream(k, 36) for k in keys_raw]
for k in keys_raw:
    h = hashlib.sha256(k).digest()
    mask_streams.append(make_stream(h, 36))

print(f"Preparados {len(mask_streams)} streams de enmascaramiento XOR/sub (36 bytes).")

# Evaluación masiva
count_tested = 0
best_direct = []
best_masked = []

t_start = time.time()
for perm in itertools.permutations(range(9)):
    count_tested += 1
    # N = dot product
    N = sum(d * w for d, w in zip(perm, weights_dbbi_b9))
    if N == 0:
        continue
    
    # Big-endian bytes (36 o 37)
    byte_len = (N.bit_length() + 7) // 8
    if byte_len in (35, 36, 37):
        b_raw = N.to_bytes(byte_len, "big")
        # Direct check
        alpha_count = sum(1 for b in b_raw if (97 <= b <= 122) or (65 <= b <= 90) or (48 <= b <= 57) or b == 32)
        if alpha_count >= 28: # >= 75%
            best_direct.append((alpha_count, byte_len, perm, b_raw))
            if alpha_count >= 32:
                print(f"🔥 Candidato Directo Alto ({alpha_count}/{byte_len}): {b_raw}")
                test_oracle_hit(b_raw, f"direct_perm_{perm}")
        
        # Mask check (XOR con los streams)
        if byte_len == 36:
            for s_idx, stream in enumerate(mask_streams):
                b_xor = bytes(b ^ k for b, k in zip(b_raw, stream))
                alpha_xor = sum(1 for b in b_xor if (97 <= b <= 122) or b == 32)
                if alpha_xor >= 28:
                    best_masked.append((alpha_xor, s_idx, perm, b_xor))
                    if alpha_xor >= 32:
                        print(f"🔥 Candidato XOR Alto ({alpha_xor}/36, stream {s_idx}): {b_xor}")
                        test_oracle_hit(b_xor, f"xor_perm_{perm}_s{s_idx}")

t_end = time.time()
print(f"362,880 permutaciones evaluadas en {t_end - t_start:.2f} segundos ({count_tested/(t_end-t_start):.0f} perms/sec).")
print(f"Mejores candidatos directos encontrados (>=28 chars alfanuméricos): {len(best_direct)}")
print(f"Mejores candidatos enmascarados XOR (>=28 chars minúsculas/espacio): {len(best_masked)}")

if best_direct:
    best_direct.sort(key=lambda x: x[0], reverse=True)
    for a, bl, p, b in best_direct[:5]:
        print(f"  Direct [{p}]: {a}/{bl} | {b}")

if best_masked:
    best_masked.sort(key=lambda x: x[0], reverse=True)
    for a, s, p, b in best_masked[:5]:
        print(f"  Masked s{s} [{p}]: {a}/36 | {b}")

# ==============================================================================
# VECTOR 3: TRANSPOSICIÓN MATRICIAL ANTES DEL BIGINT (7x13, 13x7, REVERSA, ESPIRAL)
# ==============================================================================
print("\n" + "="*70)
print("VECTOR 3: TRANSPOSICIONES MATRICIALES EN BASE-9")
print("="*70)

transpositions = {
    "dbbi_reverse": dbbi[::-1],
    "7x13_col_reading": "".join(dbbi[r*13 + c] for c in range(13) for r in range(7)),
    "13x7_col_reading": "".join(dbbi[r*7 + c] for c in range(7) for r in range(13)),
}

for t_label, t_str in transpositions.items():
    w_t = precompute_weights(t_str, base=9)
    # Probar orden canónico d=0..a=8, a=0..i=8, inv
    canonical_perms = [
        ("first_app", (8, 1, 5, 0, 6, 3, 7, 4, 2)), # d=0, b=1, i=2, f=3, h=4, c=5, e=6, g=7, a=8 -> for a,b,c,d,e,f,g,h,i
        ("a0_i8", tuple(range(9))),
        ("inv_a8_i0", tuple(range(8, -1, -1))),
    ]
    for p_name, perm in canonical_perms:
        N = sum(d * w for d, w in zip(perm, w_t))
        byte_len = (N.bit_length() + 7) // 8
        if byte_len in (35, 36, 37):
            b_raw = N.to_bytes(byte_len, "big")
            alpha = sum(1 for b in b_raw if (97 <= b <= 122) or (65 <= b <= 90) or (48 <= b <= 57) or b == 32)
            txt = "".join(chr(b) if 32 <= b <= 126 else "." for b in b_raw)
            print(f"[{t_label} | {p_name}] Alpha: {alpha}/{byte_len} | Text: '{txt}'")
            if alpha >= 25:
                test_oracle_hit(b_raw, f"{t_label}_{p_name}")

# ==============================================================================
# VECTOR 4: BASE-10 CON DÍGITOS 1..9 (HOMOLOGÍA LITERAL CON AGDA/CFOB)
# ==============================================================================
print("\n" + "="*70)
print("VECTOR 4: INTERPRETACIÓN EN BASE-10 (HOMOLOGÍA AGDA/CFOB SIN 'o')")
print("="*70)

# En agda/cfob: a=1, b=2, c=3, d=4, e=5, f=6, g=7, h=8, i=9
map_b10_standard = {c: str(i + 1) for i, c in enumerate(letters)}
digs_b10 = "".join(map_b10_standard[c] for c in dbbi)
N_b10 = int(digs_b10)

byte_len_b10 = (N_b10.bit_length() + 7) // 8
b_raw_b10 = N_b10.to_bytes(byte_len_b10, "big")
txt_b10 = "".join(chr(b) if 32 <= b <= 126 else "." for b in b_raw_b10)
alpha_b10 = sum(1 for b in b_raw_b10 if (97 <= b <= 122) or (65 <= b <= 90) or (48 <= b <= 57) or b == 32)

print(f"dbbi en Base 10 estándar: {byte_len_b10} bytes | Alpha: {alpha_b10}/{byte_len_b10} | Text: '{txt_b10}'")

# Probar XOR con thispassword y lastwords repetidos
for k_label, k_bytes in [("thispassword", b"thispassword"), ("lastwords", b"lastwordsbeforearchichoice"), ("matrixsumlist", b"matrixsumlist")]:
    mask = make_stream(k_bytes, byte_len_b10)
    b_xor_b10 = bytes(b ^ m for b, m in zip(b_raw_b10, mask))
    alpha_xor_b10 = sum(1 for b in b_xor_b10 if (97 <= b <= 122) or (65 <= b <= 90) or b == 32)
    txt_xor_b10 = "".join(chr(b) if 32 <= b <= 126 else "." for b in b_xor_b10)
    print(f"dbbi Base 10 XOR {k_label}: Alpha: {alpha_xor_b10}/{byte_len_b10} | Text: '{txt_xor_b10}'")
    if alpha_xor_b10 >= 26:
        test_oracle_hit(b_xor_b10, f"b10_xor_{k_label}")

# Probar restando repunit de 1s (desplazamiento a 0..8 en decimal):
repunit_91 = int("1" * 91)
N_b10_sub = N_b10 - repunit_91
byte_len_sub = (N_b10_sub.bit_length() + 7) // 8
b_sub = N_b10_sub.to_bytes(byte_len_sub, "big")
alpha_sub = sum(1 for b in b_sub if (97 <= b <= 122) or (65 <= b <= 90) or (48 <= b <= 57) or b == 32)
txt_sub = "".join(chr(b) if 32 <= b <= 126 else "." for b in b_sub)
print(f"dbbi Base 10 menos repunit 1s (38 bytes): Alpha: {alpha_sub}/{byte_len_sub} | Text: '{txt_sub}'")

print("\n=== EXPERIMENTO 238 FINALIZADO ===")

