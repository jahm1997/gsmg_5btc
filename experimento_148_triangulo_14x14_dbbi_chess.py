#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 148: El Tablero Triangular 14x14 de dbbi (T_13 = 91) y el Asalto Geométrico de Ajedrez Budista
El triángulo superior de una matriz 14x14 tiene exactamente 91 celdas (14*13/2 = 91 = len(dbbi)).
Proyección de dbbi en M14, sumas simétricas, máscara de ajedrez (Rc6) y shabef.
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
std_map = {chr(ord('a') + i): i + 1 for i in range(9)}
dbbi_nums = [std_map[c] for c in dbbi]
dbbi_primes = [1 if c in 'bceg' else 0 for c in dbbi]

# 91 coordenadas del triángulo superior (r < c)
upper_coords = [(r, c) for r in range(14) for c in range(r + 1, 14)]
assert len(upper_coords) == 91

# Matriz 14x14 con dbbi en el triángulo superior
M_nums = [[0]*14 for _ in range(14)]
M_primes = [[0]*14 for _ in range(14)]
for idx, (r, c) in enumerate(upper_coords):
    M_nums[r][c] = dbbi_nums[idx]
    M_primes[r][c] = dbbi_primes[idx]

# Matriz simétrica (reflejo en el triángulo inferior)
M_sym = [[0]*14 for _ in range(14)]
for r in range(14):
    for c in range(14):
        if r < c:
            M_sym[r][c] = M_nums[r][c]
            M_sym[c][r] = M_nums[r][c]

# 1. Sumas de filas y columnas
row_sums_nums = [sum(M_nums[r]) for r in range(14)]
col_sums_nums = [sum(M_nums[r][c] for r in range(14)) for c in range(14)]
row_sums_sym = [sum(M_sym[r]) for r in range(14)]

row_sums_primes = [sum(M_primes[r]) for r in range(14)]
col_sums_primes = [sum(M_primes[r][c] for r in range(14)) for c in range(14)]

candidates = set()

# A. Sumas generadas como secuencias de matrixsumlist
for seq, label in [
    (row_sums_nums, "row_nums"),
    (col_sums_nums, "col_nums"),
    (row_sums_sym, "sym_nums"),
    (row_sums_primes, "row_primes"),
    (col_sums_primes, "col_primes"),
    (row_sums_nums + col_sums_nums, "row_col_nums"),
    (row_sums_primes + col_sums_primes, "row_col_primes"),
]:
    candidates.add("".join(str(x) for x in seq))
    candidates.add(",".join(str(x) for x in seq))
    candidates.add(" ".join(str(x) for x in seq))
    candidates.add(hashlib.sha256("".join(str(x) for x in seq).encode()).hexdigest())

# B. Coordenadas de Ajedrez: Rey en c6 (col 2, fila 5 en 0-based, o col 3, fila 6 en 1-based)
# En el triángulo superior, c6 cae en:
# Si row=5, col=2 -> triángulo inferior. Su reflejo en upper es (2, 5).
# En M_nums[2][5]:
idx_2_5 = upper_coords.index((2, 5))
char_at_c6 = dbbi[idx_2_5]
print(f"Coordenada reflejada de c6 en dbbi upper: índice {idx_2_5}, letra '{char_at_c6}'")

# Movimientos del Rey desde (2, 5): 8 vecinos
king_moves = [
    (1, 4), (1, 5), (1, 6),
    (2, 4),         (2, 6),
    (3, 4), (3, 5), (3, 6)
]
king_chars = []
for r, c in king_moves:
    if (r, c) in upper_coords:
        king_chars.append(dbbi[upper_coords.index((r, c))])
s_king = "".join(king_chars)
print(f"Letras alrededor de c6 (Rey): '{s_king}'")
candidates.add(s_king)
candidates.add(hashlib.sha256(s_king.encode()).hexdigest())

# C. Frases canónicas del Sad Board y Ajedrez de Fase 3.2
chess_tokens = [
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
    "a fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "as wide as the first one seen",
    "aswideasthefirstoneseen",
    "fubcd-king", "oracle-queen", "sad board", "sadboard",
    "Kc6", "kc6", "Rc6", "rc6",
    "King c6", "king c6",
]

for ct in chess_tokens:
    candidates.add(ct)
    candidates.add(hashlib.sha256(ct.encode()).hexdigest())
    # Cruces con enter y thispassword
    candidates.add(f"{ct}thispassword")
    candidates.add(f"thispassword{ct}")
    candidates.add(hashlib.sha256(f"{ct}thispassword".encode()).hexdigest())

print(f"\nTotal candidatos evaluados en Exp 148: {len(candidates)}")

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

print(f"Experimento 148 finalizado. Total hits: {hits}")

