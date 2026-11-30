#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 144: Decodificación Polybius / Bifid de dbbi mediante la Matriz 5x5 de faed
Matriz de faed (tramo 187..211 entre KNOW HINT y NOTE B):
H H D H I
L C T W V
E I T N C
I O H E H
O I O R C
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

# Matriz 5x5 de faed
grid_faed = [
    ['H', 'H', 'D', 'H', 'I'],
    ['L', 'C', 'T', 'W', 'V'],
    ['E', 'I', 'T', 'N', 'C'],
    ['I', 'O', 'H', 'E', 'H'],
    ['O', 'I', 'O', 'R', 'C']
]

# También la matriz transpuesta
grid_faed_T = [[grid_faed[r][c] for r in range(5)] for c in range(5)]

# Tablero estándar de Polybius (A-Z sin J)
grid_std = [
    ['A', 'B', 'C', 'D', 'E'],
    ['F', 'G', 'H', 'I', 'K'],
    ['L', 'M', 'N', 'O', 'P'],
    ['Q', 'R', 'S', 'T', 'U'],
    ['V', 'W', 'X', 'Y', 'Z']
]

candidates = set()

# Modalidades de mapeo de dbbi a coordenadas 0..4 (1..5):
# Mod 1: mod 5 puro (0..4)
digits_all = [std_map[c] for c in dbbi]
coords_mod5 = [(d - 1) % 5 for d in digits_all]

# Mod 2: solo letras a..e (1..5), ignorando f..i
coords_ae = [std_map[c] - 1 for c in dbbi if c in 'abcde']

# Mod 3: f..i doblan en 1..4 (f=1, g=2, h=3, i=4)
coords_fold = [(std_map[c] - 1) % 5 for c in dbbi]

coordinate_sets = [
    ("all_mod5", coords_mod5),
    ("only_ae", coords_ae),
    ("fold", coords_fold),
]

grids = [
    ("faed", grid_faed),
    ("faed_T", grid_faed_T),
    ("polybius_std", grid_std)
]

for cname, coords in coordinate_sets:
    for gname, grid in grids:
        # A. Pares consecutivos (r, c)
        dec_pairs = []
        for i in range(0, len(coords) - 1, 2):
            r = coords[i]
            c = coords[i+1]
            dec_pairs.append(grid[r][c])
        s_pairs = "".join(dec_pairs)
        candidates.add(s_pairs)
        candidates.add(s_pairs.lower())
        
        # B. Pares inversos (c, r)
        dec_inv = []
        for i in range(0, len(coords) - 1, 2):
            c = coords[i]
            r = coords[i+1]
            dec_inv.append(grid[r][c])
        s_inv = "".join(dec_inv)
        candidates.add(s_inv)
        candidates.add(s_inv.lower())
        
        # C. Cifrado Bifid: primera mitad son filas, segunda mitad columnas
        half = len(coords) // 2
        dec_bifid = []
        for i in range(half):
            r = coords[i]
            c = coords[half + i]
            dec_bifid.append(grid[r][c])
        s_bifid = "".join(dec_bifid)
        candidates.add(s_bifid)
        candidates.add(s_bifid.lower())

# Añadir hashes sha256 de todos los candidatos (shabef)
cands_with_sha = set(candidates)
for c in candidates:
    cands_with_sha.add(hashlib.sha256(c.encode()).hexdigest())

# Cruces con thispassword y enter
for c in list(candidates)[:15]:
    for token in ["enter", "thispassword"]:
        cands_with_sha.add(f"{c}{token}")
        cands_with_sha.add(f"{token}{c}")
        cands_with_sha.add(hashlib.sha256(f"{c}{token}".encode()).hexdigest())

print(f"Total candidatos evaluados en Exp 144: {len(cands_with_sha)}")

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

print(f"Experimento 144 finalizado. Total hits: {hits}")

