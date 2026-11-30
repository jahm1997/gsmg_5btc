#!/usr/bin/env python3
"""
Experimento 709 — El Paseo del Caballo de Ajedrez desde #FEFEFE (7, 5) a los 7 Puntos Fijos:
Pistas en juego:
1. 'as wide as the first one seen' (el tablero de ajedrez 14x14).
2. La semilla plantada #FEFEFE está en (7, 5) (índice 103 = 'g', 7ma letra).
3. Salto de caballo (Knight move: dr = -2, dc = +1) cae exactamente en (5, 6) = 'B' (el punto fijo aislado).
4. Los 7 Puntos Fijos:
   - Isla: (5, 6) = 'B'
   - Fila 4: (4, 11)='H', (4, 12)='F', (4, 13)='D' (HFD)
   - Columna 13: (10, 13)='F', (11, 13)='E', (12, 13)='E', (13, 13)='D' (FEED)
   - Vértice común: (4, 13) = 'D'

Método:
- Algoritmo BFS para encontrar los caminos mínimos de saltos de caballo entre #FEFEFE (7, 5) y todos los puntos fijos.
- Extracción de la secuencia de caracteres en el tablero 14x14 (diagonal, M91, dbbi).
- Generación de candidatos léxicos y numéricos.
- Evaluación contra oráculos AES (ct_salphaseion, ct_p32_trailing, ct_cosmic) y SECP256K1 (1GSMG1..., 17ucy1...).
- Controles positivos: Fase 2 (causality) y Fase 3.2 (jacquefresco).
"""

import os
import sys
import json
import math
import hashlib
import base64
from collections import deque
from pathlib import Path
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey

# 1. Controles positivos obligatorios
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_p2["racha"] >= 600, f"Control Fase 2 FAILED: {res_p2}"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
assert res_p32["racha"] >= 400, f"Control Fase 3.2 FAILED: {res_p32}"

print("[+] Controles positivos Fase 2 (racha 600) y Fase 3.2 (racha 400): 100% PASS.")

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()
ct_cosmic = (BASE_DIR / "ct_cosmic.txt").read_bytes()

# Reconstruir Tablero 14x14
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
DIAG = "FUBCDORA.LETHI"

grid = [['' for _ in range(14)] for _ in range(14)]
for i in range(14):
    grid[i][i] = DIAG[i]

k_u = 0
for r in range(14):
    for c in range(r + 1, 14):
        grid[r][c] = M91[k_u]
        k_u += 1

k_l = 0
for r in range(14):
    for c in range(r):
        grid[r][c] = DBBI[k_l]
        k_l += 1

# Movimientos del Caballo
KNIGHT_MOVES = [
    (-2, -1), (-2, 1), (-1, -2), (-1, 2),
    (1, -2), (1, 2), (2, -1), (2, 1)
]

START_SEED = (7, 5) # fefefe
FIXED_POINTS = [
    (5, 6),  # Isla 'B'
    (4, 11), # 'H'
    (4, 12), # 'F'
    (4, 13), # 'D'
    (10, 13),# 'F'
    (11, 13),# 'E'
    (12, 13),# 'E'
    (13, 13),# 'D'
]

print("\n" + "="*70)
print("FRENTE 1: CAMINOS DE CABALLO DESDE (7,5) HACIA PUNTOS FIJOS")
print("="*70)

def find_knight_paths(start, target, max_depth=5):
    paths = []
    q = deque([(start, [start])])
    while q:
        curr, path = q.popleft()
        if curr == target:
            paths.append(path)
            continue
        if len(path) > max_depth:
            continue
        r, c = curr
        for dr, dc in KNIGHT_MOVES:
            nr, nc = r + dr, c + dc
            if 0 <= nr < 14 and 0 <= nc < 14 and (nr, nc) not in path:
                q.append(((nr, nc), path + [(nr, nc)]))
    return paths

# Encontrar caminos más cortos
knight_path_strings = []
for pt in FIXED_POINTS:
    paths = find_knight_paths(START_SEED, pt, max_depth=4)
    if paths:
        shortest_len = min(len(p) for p in paths)
        shortest_paths = [p for p in paths if len(p) == shortest_len]
        print(f"Objetivo {pt} ({grid[pt[0]][pt[1]]}): {len(shortest_paths)} caminos mínimos de longitud {shortest_len}")
        for p in shortest_paths[:2]:
            chars = "".join(grid[r][c] for r, c in p)
            knight_path_strings.append(chars)
            print(f"  Camino {p}: '{chars}'")

# El gran tour encadenado: (7,5) -> (5,6) -> (4,11..13) -> (10..13,13)
# Salto 1: (7,5) -> (5,6) chars: grid[7][5] + grid[5][6]
hop1 = grid[7][5] + grid[5][6] # 'g' + 'B' (o 'e' si lower)
print(f"\nSalto directo Caballo 1: (7,5) -> (5,6): '{grid[7][5]}{grid[5][6]}'")

# Desde (5,6) a (4,11)
paths_island_to_row4 = find_knight_paths((5, 6), (4, 11), max_depth=4)
min_l = min(len(p) for p in paths_island_to_row4)
print(f"Caminos mínimos desde (5,6) a (4,11) (len {min_l}):")
for p in paths_island_to_row4[:3]:
    if len(p) == min_l:
        c_str = "".join(grid[r][c] for r, c in p)
        knight_path_strings.append(c_str)
        print(f"  Camino {p}: '{c_str}'")

aes_ops = 0
secp_ops = 0

def test_cand(cand_str: str, label: str):
    global aes_ops, secp_ops
    if not cand_str:
        return
    c_bytes = cand_str.encode('utf-8')
    h_hex = hashlib.sha256(c_bytes).hexdigest().encode('ascii')
    h_raw = hashlib.sha256(c_bytes).digest()
    
    if len(h_raw) == 32:
        secp_ops += 1
        is_m, w_id = check_secp256k1_privkey(h_raw)
        if is_m:
            print(f"\n[!!!] HIT SECP256K1 BILLETERA ENCONTRADA: {w_id} con {label}!")
            
    for form in [c_bytes, h_hex]:
        for ct_target, name in [(ct_salph, "salphaseion"), (ct_trail, "p32_trailing"), (ct_cosmic, "cosmic")]:
            for md_mode in ["sha256", "md5"]:
                aes_ops += 1
                res = evaluar_candidato_aes(ct_target, form, md=md_mode)
                if res and (res.get("es_valido_pkcs7") or res.get("racha", 0) >= 16):
                    print(f"\n[!] HIT AES en {name} ({md_mode}) con {label}: racha={res['racha']}, val={res['es_valido_pkcs7']}")

print("\n" + "="*70)
print("EVALUACIÓN CRIPTOGRÁFICA DE LAS SECUENCIAS DEL PASEO DEL CABALLO")
print("="*70)

for s in knight_path_strings:
    test_cand(s, f"knight_{s}")
    test_cand(s.lower(), f"knight_lower_{s}")
    test_cand(s.upper(), f"knight_upper_{s}")
    test_cand(hashlib.sha256(s.encode()).hexdigest(), f"sha_knight_{s}")

# Candidatos compuestos caballo + puntos fijos
composite_cands = [
    "eBhfdfeed",
    "gBhfdfeed",
    "gBFEEDHFD",
    "FEFEFE_B_HFD_FEED",
    "FEFEFEBHFDDEEF",
    "KNIGHT_7_5_5_6",
    "7_5_5_6_4_13",
]

for s in composite_cands:
    test_cand(s, f"comp_{s}")
    test_cand(s.lower(), f"comp_low_{s}")
    test_cand(hashlib.sha256(s.encode()).hexdigest(), f"sha_comp_{s}")

print(f"\n[+] Total operaciones AES evaluadas: {aes_ops}")
print(f"[+] Total operaciones SECP256K1 evaluadas: {secp_ops}")
print("[+] Ejecución de Exp 709 finalizada exitosamente.")
