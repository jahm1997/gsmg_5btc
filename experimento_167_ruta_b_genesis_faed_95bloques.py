#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 167: Ruta B — La Geometría de Génesis sobre faed (570 letras / 95 celdas cero = 6 letras/celda).
Análisis Topológico y Criptoanalítico de los 95 Bloques de 6 Letras sobre el Tablero Génesis 14x14:
- Asignación biyectiva de los 95 bloques a las 95 celdas '0'.
- Lectura en Row-Major, Column-Major, Espiral Fase 0 (Inwards), Espiral Ulam (Outwards) y Diagonales.
- Extracción de las 6 pistas paralelas (tracks 0..5 de 95 caracteres c/u).
- Extracción de ventanas centradas en la celda ancla #FEFEFE (r=7, c=4).
- Evaluación simultánea sobre salph_inner (80B) y ct_p32_trailing.txt (80B).

GSMG.IO 5 BTC Puzzle - Strict Compliance
"""

import os
import sys
import json
import base64
import hashlib
from Crypto.Cipher import AES

def load_oracle(fn):
    p = os.path.join("puzzles/gsmg_5btc", fn)
    raw = open(p, "rb").read().strip()
    data = base64.b64decode(raw)
    assert data[:8] == b"Salted__"
    return data[8:16], data[16:]

salph_salt, salph_ct = load_oracle("ct_salphaseion.txt")
p32_salt, p32_ct = load_oracle("ct_p32_trailing.txt")

oracles = {
    "salph_inner (80B)": (salph_salt, salph_ct),
    "p32_trailing (80B)": (p32_salt, p32_ct),
}

def openssl_kdf(password_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    digest_mod = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = digest_mod(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# 1. Cargar faed canónico
data_salph = json.load(open("puzzles/gsmg_5btc/bloques_salphaseion.json"))
faed = data_salph["faed"]
assert len(faed) == 570, f"Error: len(faed) = {len(faed)}"

blocks_95 = [faed[i*6:(i+1)*6] for i in range(95)]

# 2. Matriz Génesis 14x14
grid = [
    [0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 0],
    [1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1],
    [1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1],
    [0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1],
    [0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0],
    [1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1],
    [1, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0],
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1],
    [1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1],
    [1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1],
    [1, 1, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0],
    [0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1]
]

# Órdenes de recorrido del tablero completo
coords_row_major = [(r, c) for r in range(14) for c in range(14)]
coords_col_major = [(r, c) for c in range(14) for r in range(14)]

# Espiral hacia adentro (Fase 0)
coords_spiral_in = []
visited = set()
r, c, dr, dc = 0, 0, 0, 1
for _ in range(196):
    coords_spiral_in.append((r, c))
    visited.add((r, c))
    nr, nc = r + dr, c + dc
    if not (0 <= nr < 14 and 0 <= nc < 14 and (nr, nc) not in visited):
        dr, dc = dc, -dr # Girar 90 grados a la derecha
        nr, nc = r + dr, c + dc
    r, c = nr, nc

coords_spiral_out = list(reversed(coords_spiral_in))

# Extraer solo las coordenadas donde grid[r][c] == 0
def get_zero_coords(coord_list):
    return [pos for pos in coord_list if grid[pos[0]][pos[1]] == 0]

zeros_row = get_zero_coords(coords_row_major)
zeros_col = get_zero_coords(coords_col_major)
zeros_spin = get_zero_coords(coords_spiral_in)
zeros_spout = get_zero_coords(coords_spiral_out)

assert len(zeros_row) == 95
assert len(zeros_col) == 95
assert len(zeros_spin) == 95
assert len(zeros_spout) == 95

# Construcción de Candidatos
candidates = set()

# A) Lectura de bloques reordenados
traversals = {
    "row_major": zeros_row,
    "col_major": zeros_col,
    "spiral_in": zeros_spin,
    "spiral_out": zeros_spout
}

# Modelo 1: faed fue escrito en row_major, mapeamos a tablero y leemos en otro orden
cell_to_block_row = {zeros_row[i]: blocks_95[i] for i in range(95)}

for tname, order in traversals.items():
    reordered_blocks = [cell_to_block_row[pos] for pos in order]
    full_str = "".join(reordered_blocks)
    candidates.add(full_str)
    
    # Modelo 1.1: 6 pistas paralelas (tracks)
    for track_idx in range(6):
        track_str = "".join(b[track_idx] for b in reordered_blocks)
        candidates.add(track_str)
        candidates.add(track_str[:32])
        candidates.add(track_str[:64])
        candidates.add(track_str[-32:])
        candidates.add(track_str[-64:])
        
    # Modelo 1.2: Primeras y últimas letras
    fl_str = "".join(b[0] + b[-1] for b in reordered_blocks)
    candidates.add(fl_str)
    candidates.add(fl_str[:32])
    candidates.add(fl_str[:64])

# Modelo 2: faed fue escrito en spiral_in, mapeamos a tablero y leemos en row_major/col_major
cell_to_block_spin = {zeros_spin[i]: blocks_95[i] for i in range(95)}
for tname, order in traversals.items():
    reordered_blocks = [cell_to_block_spin[pos] for pos in order]
    full_str = "".join(reordered_blocks)
    candidates.add(full_str)
    for track_idx in range(6):
        track_str = "".join(b[track_idx] for b in reordered_blocks)
        candidates.add(track_str)
        candidates.add(track_str[:32])
        candidates.add(track_str[:64])

# Modelo 3: Ventanas alrededor de la celda ancla (7, 4) [#FEFEFE]
fefefe_pos = (7, 4)
for tname, order in traversals.items():
    idx = order.index(fefefe_pos)
    blocks_order = [cell_to_block_row[pos] for pos in order]
    # Ventana de 5, 8, 10 bloques alrededor del ancla
    for win_size in [5, 8, 11]:
        start = max(0, idx - win_size // 2)
        end = min(95, start + win_size)
        win_str = "".join(blocks_order[start:end])
        candidates.add(win_str)
        if len(win_str) >= 32:
            candidates.add(win_str[:32])
            candidates.add(win_str[:64])

# Modelo 4: Reducción numérica de dígitos (a..i -> 1..9)
std_map = {chr(ord('a') + i): str(i + 1) for i in range(9)}
num_candidates = set()
for c in list(candidates):
    if all(ch in std_map for ch in c):
        num_str = "".join(std_map[ch] for ch in c)
        num_candidates.add(num_str)
candidates.update(num_candidates)

# Modelo 5: Cruce con thispassword y ybp (479484)
cruces = set()
for c in list(candidates):
    if len(c) in (6, 12, 16, 24, 32, 64):
        cruces.add(f"479484{c}")
        cruces.add(f"{c}479484")
        cruces.add(f"thispassword{c}")
        cruces.add(f"{c}thispassword")
candidates.update(cruces)

# Modos criptográficos: raw, sha256_hex, sha256_upper, md5
final_tested = set()
for c in candidates:
    final_tested.add(c)
    final_tested.add(c.lower())
    final_tested.add(c.upper())
    b = c.encode("utf-8")
    h256 = hashlib.sha256(b).hexdigest()
    final_tested.add(h256)
    final_tested.add(h256.upper())
    h_md5 = hashlib.md5(b).hexdigest()
    final_tested.add(h_md5)

print(f"Total candidatos generados en Exp 167 (Ruta B): {len(final_tested)}")

total_ops = 0
hits = []

for oname, (salt, ct) in oracles.items():
    print(f"\n--- Probando Oráculo: {oname} ---")
    for cand in final_tested:
        pw_bytes = cand.encode("utf-8")
        for md in ("sha256", "md5"):
            total_ops += 1
            try:
                k, iv = openssl_kdf(pw_bytes, salt, md=md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.70 or len(clean) in (32, 64):
                        print(f"\n[★★★ HIT CONFIRMADO EN {oname} (kdf={md}) ★★★]")
                        print(f"Password: {cand[:80]}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean}")
                        hits.append((oname, md, cand, clean))
            except Exception:
                pass

print(f"\n==========================================")
print(f"Total operaciones AES evaluadas en Exp 167: {total_ops}")
print(f"Total aciertos: {len(hits)}")
if not hits:
    print("Ninguna combinación topológica de Génesis/faed abrió los oráculos.")

