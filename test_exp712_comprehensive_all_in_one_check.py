#!/usr/bin/env python3
"""
Experimento 712 — Gran Campaña Exhaustiva 'All-in-One':
Revisión integral sin pausas de todos los rincones geométricos, ajedrecísticos y algebraicos restantes:

1. FRENTE A: Simetría Transpuesta Completa de las 24 Celdas Coloreadas:
   - Para cada celda (r, c) de las 15 azules y 9 amarillas:
     * Si está en el triángulo superior (M91): evaluar su par transpuesto (c, r) en dbbi.
     * Si está en el triángulo inferior (dbbi): evaluar su par transpuesto (c, r) en M91.
     * Calcular resta Beaufort (M91 - dbbi) mod 26, suma Vigenère (M91 + dbbi) mod 26, y deltas numéricos.
   - Vector ordenado por orden de fila, por orden de columna, y por espiral.

2. FRENTE B: Dinámica de Ajedrez Completa desde la Semilla #FEFEFE (7, 5):
   - Movimientos ortogonales de Torre (Rook) desde (7, 5): Fila 7 y Columna 5.
   - Movimientos diagonales de Alfil (Bishop) desde (7, 5): diagonales principal y secundaria.
   - Movimientos de Dama (Queen) combinados.
   - Cruces con las celdas coloreadas interceptadas por la Torre y el Alfil.

3. FRENTE C: Fusión con la Receta Cósmica y Cadena KDF:
   - Cruce de los vectores emergentes con matrixsumlist (VERDE) y lastwordsbeforearchichoice (VERDE).
   - Evaluación en los baúles AES (ct_salphaseion, ct_p32_trailing, ct_cosmic) y SECP256K1 (1GSMG1..., 17ucy1...).

4. Controles positivos: Fase 2 (causality) y Fase 3.2 (jacquefresco) al 100%.
"""

import os
import sys
import json
import math
import hashlib
import base64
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

# Reconstruir Matriz 14x14
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
DIAG = "FUBCDORA.LETHI"

grid = [['' for _ in range(14)] for _ in range(14)]
for i in range(14): grid[i][i] = DIAG[i]
ku = 0
for r in range(14):
    for c in range(r + 1, 14):
        grid[r][c] = M91[ku]; ku += 1
kl = 0
for r in range(14):
    for c in range(r):
        grid[r][c] = DBBI[kl]; kl += 1

blue_cells = [(0, 5), (1, 2), (1, 10), (2, 7), (3, 4), (4, 1), (6, 3), (7, 0), (8, 5), (8, 13), (9, 2), (11, 8), (12, 1), (13, 2), (13, 10)]
yellow_cells = [(0, 13), (4, 9), (5, 6), (5, 10), (6, 11), (7, 12), (9, 6), (10, 7), (12, 9)]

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

# ==============================================================================
# FRENTE A: SIMETRÍA TRANSPUESTA COMPLETA DE LAS 24 CELDAS COLOREADAS
# ==============================================================================
print("\n" + "="*70)
print("FRENTE A: SIMETRÍA TRANSPUESTA COMPLETA (24 CELDAS)")
print("="*70)

all_colored = sorted(blue_cells + yellow_cells)
beaufort_colored = []
vigenere_colored = []
pair_strings = []

for r, c in all_colored:
    if r == c:
        continue
    # Obtener celda (r, c) y transpuesta (c, r)
    ch_orig = grid[r][c]
    ch_trans = grid[c][r]
    pair_strings.append(f"{ch_orig}{ch_trans}")
    
    # Determinar cuál está en M91 (mayúscula) y cuál en dbbi (minúscula)
    if r < c: # orig en M91, trans en dbbi
        v_m91 = ord(ch_orig) - ord('A')
        v_dbbi = ord(ch_trans) - ord('a')
    else:     # orig en dbbi, trans en M91
        v_m91 = ord(ch_trans) - ord('A')
        v_dbbi = ord(ch_orig) - ord('a')
        
    diff = chr(ord('A') + ((v_m91 - v_dbbi) % 26))
    sum_ch = chr(ord('A') + ((v_m91 + v_dbbi) % 26))
    beaufort_colored.append(diff)
    vigenere_colored.append(sum_ch)

str_b_col = "".join(beaufort_colored)
str_v_col = "".join(vigenere_colored)
str_pairs = "".join(pair_strings)

print(f"Resta Beaufort Celdas Coloreadas ({len(str_b_col)} chars): {str_b_col}")
print(f"Suma Vigenere Celdas Coloreadas  ({len(str_v_col)} chars): {str_v_col}")
print(f"Pares Transpuestos Concatenados ({len(str_pairs)} chars): {str_pairs[:40]}...")

test_cand(str_b_col, "beaufort_24_colored")
test_cand(str_v_col, "vigenere_24_colored")
test_cand(str_pairs, "pairs_24_colored")
test_cand(hashlib.sha256(str_b_col.encode()).hexdigest(), "sha_beaufort_24")
test_cand(hashlib.sha256(str_pairs.encode()).hexdigest(), "sha_pairs_24")

# ==============================================================================
# FRENTE B: AJEDREZ DESDE #FEFEFE (7, 5) — TORRE, ALFIL, DAMA
# ==============================================================================
print("\n" + "="*70)
print("FRENTE B: MOVIMIENTOS COMPLETOS DE AJEDREZ DESDE LA SEMILLA (7, 5)")
print("="*70)

# 1. Movimiento de Torre (Rook)
# Horizontal: Fila 7 completa
rook_row7 = "".join(grid[7][c] for c in range(14))
# Vertical: Columna 5 completa
rook_col5 = "".join(grid[r][5] for r in range(14))
print(f"Torre Horizontal (Fila 7): '{rook_row7}'")
print(f"Torre Vertical   (Col 5):  '{rook_col5}'")

test_cand(rook_row7, "rook_row7")
test_cand(rook_col5, "rook_col5")
test_cand(f"{rook_row7}{rook_col5}", "rook_cross")

# 2. Movimiento de Alfil (Bishop)
# Diagonal descendente (+1, +1): pasando por (7, 5) -> offset r - c = 2
bishop_desc = []
for r in range(14):
    c = r - 2
    if 0 <= c < 14:
        bishop_desc.append(grid[r][c])
str_b_desc = "".join(bishop_desc)

# Diagonal ascendente (-1, +1): pasando por (7, 5) -> r + c = 12
bishop_asc = []
for r in range(14):
    c = 12 - r
    if 0 <= c < 14:
        bishop_asc.append(grid[r][c])
str_b_asc = "".join(bishop_asc)

print(f"Alfil Diagonal Descendente: '{str_b_desc}'")
print(f"Alfil Diagonal Ascendente:  '{str_b_asc}'")

test_cand(str_b_desc, "bishop_desc")
test_cand(str_b_asc, "bishop_asc")
test_cand(f"{str_b_desc}{str_b_asc}", "bishop_cross")

# 3. Rayos de Dama completos (Queen Stars)
queen_all = f"{rook_row7}{rook_col5}{str_b_desc}{str_b_asc}"
test_cand(queen_all, "queen_star_all")
test_cand(hashlib.sha256(queen_all.encode()).hexdigest(), "sha_queen_star")

# ==============================================================================
# FRENTE C: FUSIÓN TOTAL CON RECETA CÓSMICA
# ==============================================================================
print("\n" + "="*70)
print("FRENTE C: FUSIÓN CON LOS DOS INGREDIENTES EN VERDE")
print("="*70)

MSL = "matrixsumlist"
LW = "lastwordsbeforearchichoice"
YY_SET = ["yinyang", "cosmicduality", "theone", "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"]

all_vector_cands = [
    str_b_col, str_v_col, str_pairs,
    rook_row7, rook_col5, str_b_desc, str_b_asc,
    "BPbA", "LEDSF", "hKPKA", "Bgf"
]

for v in all_vector_cands:
    for yy in YY_SET:
        for sep in ["", ".", "_"]:
            cand_recipe = f"{v}{sep}{MSL}{sep}{LW}{sep}{yy}"
            test_cand(cand_recipe, f"full_rec_{sep}_{v[:6]}_{yy[:6]}")
            
            # SHA de los ingredientes
            h_v = hashlib.sha256(v.encode()).hexdigest()
            h_m = hashlib.sha256(MSL.encode()).hexdigest()
            h_l = hashlib.sha256(LW.encode()).hexdigest()
            h_y = hashlib.sha256(yy.encode()).hexdigest()
            test_cand(f"{h_v}{sep}{h_m}{sep}{h_l}{sep}{h_y}", f"full_sha_{sep}_{v[:6]}")

print(f"\n[+] Total operaciones AES evaluadas: {aes_ops}")
print(f"[+] Total operaciones SECP256K1 evaluadas: {secp_ops}")
print("[+] Ejecución de Campaña Exhaustiva Exp 712 finalizada exitosamente.")
