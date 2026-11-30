#!/usr/bin/env python3
"""
Experimento 705 — Interacción Geométrica Dual Génesis (14x14) y Primos A007522:
1. Reconstrucción exacta del tablero Génesis 14x14:
   - 196 celdas: diagonal FUBCDORA.LETHI (14), triángulo superior M91 (91), triángulo inferior dbbi (91).
   - 24 celdas coloreadas: 15 azules, 9 amarillas, 1 blanca (#FEFEFE) en (7, 5) / index 103.
   - Espiral de esquina canónica (0,0 -> 0,13 -> 13,13 -> 13,0 -> ...) que produce exactamente los 11 primos A007522.
2. Extracción de los 11 primos A007522:
   - Índices: [7, 23, 31, 47, 71, 79, 103, 127, 151, 167, 191]
   - Partición Blue/Yellow:
     * Blue (6): 7, 23, 31, 47, 103, 127
     * Yellow (5): 71, 79, 151, 167, 191
   - Extracción de caracteres de la rejilla, valores numéricos, sumas y bits complementarios.
3. Ensamble de la Receta Cósmica (Master Hint 2023):
   Key = yellowblueprimes . matrixsumlist . lastwordsbeforearchichoice . yinyang
4. Evaluación en oráculos AES (ct_cosmic, ct_salphaseion, ct_p32_trailing) y SECP256K1 (1GSMG1..., 17ucy1...).
5. Controles positivos: Fase 2 (causality) y Fase 3.2 (jacquefresco).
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

# Espiral canónica de esquina (top-left -> derecha -> abajo -> izquierda -> arriba -> ...)
spiral_cells = []
top, bottom, left, right = 0, 13, 0, 13
while top <= bottom and left <= right:
    for c in range(left, right + 1):
        spiral_cells.append((top, c))
    top += 1
    for r in range(top, bottom + 1):
        spiral_cells.append((r, right))
    right -= 1
    if top <= bottom:
        for c in range(right, left - 1, -1):
            spiral_cells.append((bottom, c))
        bottom -= 1
    if left <= right:
        for r in range(bottom, top - 1, -1):
            spiral_cells.append((r, left))
        left += 1

assert len(spiral_cells) == 196

# Texto en orden espiral
spiral_text = "".join(grid[r][c] for r, c in spiral_cells)
print(f"[+] Espiral 196 reconstruida: {spiral_text[:30]}...")

# 11 Primos A007522 (0-indexed vs 1-indexed)
# Primos: 7, 23, 31, 47, 71, 79, 103, 127, 151, 167, 191
PRIMES_A007522 = [7, 23, 31, 47, 71, 79, 103, 127, 151, 167, 191]

# 0-indexed: p - 1
prime_chars_0idx = "".join(spiral_text[p - 1] for p in PRIMES_A007522)
# 1-indexed directo: p
prime_chars_1idx = "".join(spiral_text[p] for p in PRIMES_A007522 if p < 196)

print(f"[+] Caracteres A007522 (0-idx): {prime_chars_0idx}")
print(f"[+] Caracteres A007522 (1-idx): {prime_chars_1idx}")

# Partición Azul (6) vs Amarillo (5)
# Azul: 7, 23, 31, 47, 103, 127
# Amarillo: 71, 79, 151, 167, 191
blue_primes = [7, 23, 31, 47, 103, 127]
yellow_primes = [71, 79, 151, 167, 191]

blue_chars = "".join(spiral_text[p - 1] for p in blue_primes)
yellow_chars = "".join(spiral_text[p - 1] for p in yellow_primes)
print(f"[+] Blue prime chars: {blue_chars} | Yellow prime chars: {yellow_chars}")

# Sumas
blue_sum = sum(blue_primes) # 338
yellow_sum = sum(yellow_primes) # 659
print(f"[+] Suma Blue: {blue_sum} | Suma Yellow: {yellow_sum}")

aes_ops = 0
secp_ops = 0

def test_cand(cand_str: str, label: str):
    global aes_ops, secp_ops
    if not cand_str:
        return
    c_bytes = cand_str.encode('utf-8')
    h_hex = hashlib.sha256(c_bytes).hexdigest().encode('ascii')
    h_raw = hashlib.sha256(c_bytes).digest()
    
    # 1. SECP256K1
    if len(h_raw) == 32:
        secp_ops += 1
        is_m, w_id = check_secp256k1_privkey(h_raw)
        if is_m:
            print(f"\n[!!!] HIT SECP256K1 BILLETERA ENCONTRADA: {w_id} con {label}!")
            
    # 2. AES sobre los 3 candados
    for form in [c_bytes, h_hex]:
        for ct_target, name in [(ct_cosmic, "cosmic"), (ct_salph, "salphaseion"), (ct_trail, "p32_trailing")]:
            for md_mode in ["sha256", "md5"]:
                aes_ops += 1
                res = evaluar_candidato_aes(ct_target, form, md=md_mode)
                if res and (res.get("es_valido_pkcs7") or res.get("racha", 0) >= 16):
                    print(f"\n[!] HIT AES en {name} ({md_mode}) con {label}: racha={res['racha']}, val={res['es_valido_pkcs7']}")

MSL = "matrixsumlist"
LASTWORDS = "lastwordsbeforearchichoice"

# Formas de yellowblueprimes
YBP_LIST = [
    # Caracteres de la rejilla
    f"{blue_chars}{yellow_chars}",
    f"{yellow_chars}{blue_chars}",
    # Sumas
    f"{blue_sum}{yellow_sum}",
    f"{yellow_sum}{blue_sum}",
    f"{blue_sum}_{yellow_sum}",
    f"{yellow_sum}_{blue_sum}",
    # Índices concatenados
    "".join(str(p) for p in blue_primes) + "".join(str(p) for p in yellow_primes),
    "".join(str(p) for p in yellow_primes) + "".join(str(p) for p in blue_primes),
    # Fusión binaria
    "338_659",
    "659_338",
    "yellowblueprimes",
    "yellowblue",
]

YINYANG_LIST = [
    "yinyang",
    "yin_yang",
    "cosmicduality",
    "duality",
    "theone",
    "halfandbetterhalf",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "bellaciao",
    "lucy",
]

SEPARATORS = ["", ".", " ", "_", "+"]

print("\n" + "="*70)
print("EVALUACIÓN DE CANDIDATOS GÉNESIS A007522 Y RECETA CÓSMICA")
print("="*70)

for ybp in YBP_LIST:
    test_cand(ybp, f"ybp_{ybp[:10]}")
    for yy in YINYANG_LIST:
        for sep in SEPARATORS:
            # 4-ingredientes
            rec = f"{ybp}{sep}{MSL}{sep}{LASTWORDS}{sep}{yy}"
            test_cand(rec, f"rec_4_{sep}_{ybp[:6]}_{yy[:6]}")
            
            # SHA hash de cada ingrediente
            h_ybp = hashlib.sha256(ybp.encode()).hexdigest()
            h_msl = hashlib.sha256(MSL.encode()).hexdigest()
            h_lw = hashlib.sha256(LASTWORDS.encode()).hexdigest()
            h_yy = hashlib.sha256(yy.encode()).hexdigest()
            test_cand(f"{h_ybp}{sep}{h_msl}{sep}{h_lw}{sep}{h_yy}", f"rec_sha_{sep}")

print(f"\n[+] Total operaciones AES evaluadas: {aes_ops}")
print(f"[+] Total operaciones SECP256K1 evaluadas: {secp_ops}")
print("[+] Ejecución de Exp 705 finalizada exitosamente.")
