#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 239: ATAQUE VIC STRADDLING CHECKERBOARD EN BASE-9 SOBRE DBBI/FAED
Y ANÁLISIS ESTRUCTURAL DE DIFF_FWD (PUENTE 4x16=64 Y RE-ALINEACIÓN M91)
==============================================================================
"""

import json
import itertools
import math
import base64
import hashlib
from collections import Counter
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

def test_oracle_hit(cand_bytes_or_str, label=""):
    if isinstance(cand_bytes_or_str, str):
        candidates = [cand_bytes_or_str.encode("utf-8"), cand_bytes_or_str.lower().encode("utf-8")]
    else:
        candidates = [cand_bytes_or_str]
    for cand in candidates:
        for oname, (salt, ct) in oracles.items():
            for md in ['md5', 'sha256']:
                k, iv = evp_kdf(cand, salt, md)
                try:
                    pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                        plain = pt[:-pad]
                        print(f"\n🔥🔥🔥 [ORACLE HIT {md.upper()}] Oracle: {oname} | Label: {label} | PT: {plain} 🔥🔥🔥")
                        return True
                except: pass
            if len(cand) in (16, 24, 32):
                for iv_opt in [bytes(16), salt + salt[:8]]:
                    try:
                        pt = AES.new(cand, AES.MODE_CBC, iv_opt[:16]).decrypt(ct)
                        pad = pt[-1]
                        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                            plain = pt[:-pad]
                            print(f"\n🔥🔥🔥 [ORACLE HIT Direct-AES] Oracle: {oname} | Label: {label} | PT: {plain} 🔥🔥🔥")
                            return True
                    except: pass
    return False

# Cargar bloques
with open("puzzles/gsmg_5btc/bloques_salphaseion.json", "r") as f:
    data = json.load(f)

dbbi = data["dbbi"]
faed = data["faed"]
assert len(dbbi) == 91
assert len(faed) == 570

m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
diff_fwd = "".join(chr(ord('a') + ((ord(dbbi[i]) - ord('a')) - (ord(m91[i]) - ord('A'))) % 26) for i in range(91))
assert diff_fwd[21:27] == "youwon"

head_21 = diff_fwd[:21]
youwon = diff_fwd[21:27]
tail_64 = diff_fwd[27:]
middle_16 = head_21[4:20]

print("=== INICIANDO EXPERIMENTO 239 ===")
print(f"diff_fwd: {diff_fwd}")
print(f"head_21:  {head_21} | middle_16: {middle_16}")
print(f"youwon:   {youwon}")
print(f"tail_64:  {tail_64} (len {len(tail_64)})")

# ==============================================================================
# VECTOR 1: VIC STRADDLING CHECKERBOARD EN BASE-9 SOBRE DBBI Y FAED
# ==============================================================================
print("\n" + "="*70)
print("VECTOR 1: STRADDLING CHECKERBOARD EN BASE-9 (PARSERS C(9,2) Y C(9,3))")
print("="*70)

def parse_straddling(stream, escape_set):
    tokens = []
    i = 0
    L = len(stream)
    while i < L:
        c = stream[i]
        if c in escape_set:
            if i + 1 < L:
                tokens.append(stream[i:i+2])
                i += 2
            else:
                tokens.append(c)
                i += 1
        else:
            tokens.append(c)
            i += 1
    return tokens

def index_of_coincidence(tokens):
    N = len(tokens)
    if N <= 1: return 0.0
    cnt = Counter(tokens)
    return sum(n * (n - 1) for n in cnt.values()) / (N * (N - 1))

letters = "abcdefghi"
# Evaluar todos los pares C(9,2) = 36
esc_pairs = list(itertools.combinations(letters, 2))
# Evaluar todos los tríos C(9,3) = 84
esc_trios = list(itertools.combinations(letters, 3))

v1_results = []

for esc in esc_pairs + esc_trios:
    esc_set = set(esc)
    tokens_dbbi = parse_straddling(dbbi, esc_set)
    ic_dbbi = index_of_coincidence(tokens_dbbi)
    num_unique = len(set(tokens_dbbi))
    
    # También en faed
    tokens_faed = parse_straddling(faed, esc_set)
    ic_faed = index_of_coincidence(tokens_faed)
    
    v1_results.append((ic_dbbi, len(tokens_dbbi), num_unique, esc, ic_faed, len(tokens_faed)))

# Ordenar por IC de dbbi
v1_results.sort(key=lambda x: x[0], reverse=True)
print(f"Total combinaciones de escape evaluadas: {len(v1_results)}")
print("Top 10 combinaciones con mayor Índice de Coincidencia (IC):")
for ic_d, n_d, u_d, esc, ic_f, n_f in v1_results[:10]:
    print(f"Escape {str(esc):<15} | dbbi tokens: {n_d:2d} (uniq {u_d:2d}, IC={ic_d:.4f}) | faed tokens: {n_f:3d} (IC={ic_f:.4f})")

# Caso canónico {'b', 'e'}:
canon_tokens = parse_straddling(dbbi, {'b', 'e'})
print(f"\nCaso canónico escapes {{'b', 'e'}}: {len(canon_tokens)} tokens (Exactamente 63 tokens = len(agda)!)")
print(f"Tokens: {' '.join(canon_tokens[:20])}...")

# ==============================================================================
# VECTOR 2: AUDITORÍA DE TAIL_64 (8x8, ESPIRAL, KNIGHT, BIFID)
# ==============================================================================
print("\n" + "="*70)
print("VECTOR 2: AUDITORÍA DE MATRIZ 8x8 SOBRE TAIL_64 (64 CHARS)")
print("="*70)

grid_8x8 = [list(tail_64[r*8:(r+1)*8]) for r in range(8)]
print("Matriz 8x8 de tail_64:")
for r in range(8):
    print(f"  Fila {r}: {' '.join(grid_8x8[r])}")

# 1. Lectura por columnas (8x8 transpuesta)
col_8x8 = "".join(grid_8x8[r][c] for c in range(8) for r in range(8))
print(f"Lectura Columnar 8x8: {col_8x8}")

# 2. Lectura en Espiral Horaria y Antihoraria
def spiral_read(m, cw=True):
    res = []
    top, bottom, left, right = 0, 7, 0, 7
    if cw:
        while top <= bottom and left <= right:
            for c in range(left, right + 1): res.append(m[top][c])
            top += 1
            for r in range(top, bottom + 1): res.append(m[r][right])
            right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1): res.append(m[bottom][c])
                bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1): res.append(m[r][left])
                left += 1
    else: # ccw
        while top <= bottom and left <= right:
            for r in range(top, bottom + 1): res.append(m[r][left])
            left += 1
            for c in range(left, right + 1): res.append(m[bottom][c])
            bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1): res.append(m[r][right])
                right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1): res.append(m[top][c])
                top += 1
    return "".join(res)

spiral_cw = spiral_read(grid_8x8, cw=True)
spiral_ccw = spiral_read(grid_8x8, cw=False)
print(f"Espiral Horaria (CW) 8x8:      {spiral_cw}")
print(f"Espiral Antihoraria (CCW) 8x8: {spiral_ccw}")

# 3. Boustrophedon (Serpiente horizontal y vertical)
snake_h = "".join("".join(grid_8x8[r] if r % 2 == 0 else grid_8x8[r][::-1]) for r in range(8))
snake_v = "".join("".join([grid_8x8[r][c] for r in (range(8) if c % 2 == 0 else range(7, -1, -1))]) for c in range(8))
print(f"Serpiente Horizontal (Boustrophedon): {snake_h}")
print(f"Serpiente Vertical:                   {snake_v}")

for label, cand in [("col_8x8", col_8x8), ("spiral_cw", spiral_cw), ("spiral_ccw", spiral_ccw), ("snake_h", snake_h), ("snake_v", snake_v)]:
    test_oracle_hit(cand, label)

# ==============================================================================
# VECTOR 3: EL PUENTE EXACTO 4 x 16 = 64 (middle_16 COMO CLAVE DE tail_64)
# ==============================================================================
print("\n" + "="*70)
print("VECTOR 3: PUENTE 4 x 16 = 64 (middle_16 COMO CLAVE)")
print("="*70)

# Dividir tail_64 en 4 filas de 16 caracteres
rows_4x16 = [tail_64[i*16:(i+1)*16] for i in range(4)]
for i, r in enumerate(rows_4x16):
    print(f"Fila {i} (16 chars): {r}")

ybp_16 = "yellowblueprimes"
diff_mid_ybp = "".join(chr(ord('a') + (ord(middle_16[i]) - ord(ybp_16[i])) % 26) for i in range(16))
beaufort_mid = "".join(chr(ord('a') + (ord(ybp_16[i]) - ord(middle_16[i])) % 26) for i in range(16))

keys_16 = {
    "middle_16": middle_16,
    "yellowblueprimes": ybp_16,
    "diff_mid_ybp": diff_mid_ybp,
    "beaufort_mid": beaufort_mid
}

v3_candidates = []

for k_name, key16 in keys_16.items():
    # 1. Operaciones directas fila por fila (Vigenère sub, add, Beaufort)
    for op_name, op_func in [
        ("vigenere_sub", lambda c, k: (ord(c) - ord(k)) % 26),
        ("vigenere_add", lambda c, k: (ord(c) - ord('a') + ord(k) - ord('a')) % 26),
        ("beaufort", lambda c, k: (ord(k) - ord(c)) % 26)
    ]:
        res_rows = []
        for row in rows_4x16:
            decoded_row = "".join(chr(ord('a') + op_func(row[j], key16[j])) for j in range(16))
            res_rows.append(decoded_row)
        full_64 = "".join(res_rows)
        v3_candidates.append((f"{k_name}_{op_name}", full_64))
        print(f"[{k_name}_{op_name}] Fila 0: {res_rows[0]} | Fila 1: {res_rows[1]}")

    # 2. Transposición columnar de 16 columnas según el orden de key16
    # Ordenar índices 0..15 según orden alfabético de key16
    sorted_cols = sorted(range(16), key=lambda x: key16[x])
    transposed_4x16 = "".join("".join(rows_4x16[r][c] for c in sorted_cols) for r in range(4))
    transposed_col_read = "".join("".join(rows_4x16[r][c] for r in range(4)) for c in sorted_cols)
    v3_candidates.append((f"{k_name}_transposed_rows", transposed_4x16))
    v3_candidates.append((f"{k_name}_transposed_cols", transposed_col_read))
    print(f"[{k_name}_transposed_rows] {transposed_4x16}")
    print(f"[{k_name}_transposed_cols] {transposed_col_read}")

# Testear todos los candidatos contra los oráculos
for lbl, cand in v3_candidates:
    test_oracle_hit(cand, lbl)

# ==============================================================================
# VECTOR 4: RE-ALINEACIÓN Y DESLIZAMIENTO DE LA MÁSCARA M_91
# ==============================================================================
print("\n" + "="*70)
print("VECTOR 4: DESLIZAMIENTO Y ROTACIÓN DE MÁSCARA M_91")
print("="*70)

# Cargar un vocabulario básico en inglés
english_words = {
    "yellow", "blue", "primes", "prime", "matrix", "sum", "list", "choice",
    "password", "yinyang", "secret", "rabbit", "oracle", "flower", "enter",
    "before", "archichoice", "sacred", "wisdom", "key", "wallet", "funds"
}

# 1. Rotaciones cíclicas de M_91 (0..90 shifts)
found_words = []
for shift in range(91):
    m_shifted = m91[shift:] + m91[:shift]
    diff_shifted = "".join(chr(ord('a') + ((ord(dbbi[i]) - ord('a')) - (ord(m_shifted[i]) - ord('A'))) % 26) for i in range(91))
    
    # Buscar palabras en diff_shifted
    for w in english_words:
        if w in diff_shifted:
            pos = diff_shifted.find(w)
            found_words.append((shift, w, pos, diff_shifted[max(0, pos-4):pos+len(w)+4]))

print(f"Rotaciones de M_91 evaluadas (91 shifts). Coincidencias encontradas: {len(found_words)}")
for shift, w, pos, ctx in found_words:
    print(f"  Shift {shift:2d} -> Palabra '{w}' en pos {pos:2d}: '{ctx}'")

# Probar shifts 0 (original), y cualquier shift que tenga palabra válida
for shift, w, pos, ctx in found_words:
    m_shifted = m91[shift:] + m91[:shift]
    diff_s = "".join(chr(ord('a') + ((ord(dbbi[i]) - ord('a')) - (ord(m_shifted[i]) - ord('A'))) % 26) for i in range(91))
    test_oracle_hit(diff_s, f"m91_shift_{shift}_{w}")

print("\n=== EXPERIMENTO 239 COMPLETADO ===")

