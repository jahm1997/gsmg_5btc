#!/usr/bin/env python3
"""
Experimento 710 — Decodificación de los Rayos Geométricos y Tenedor de Caballo en el Tablero 14x14:
Descubrimiento de la intuición de jahm1997:
Las 24 celdas sombreadas (15 azules, 9 amarillas) y la semilla #FEFEFE no fueron colocadas al azar;
forman vectores colineales y movimientos de ajedrez geométricos estrictos:

1. Rayo 1 (Vector Azul con pendiente -1/3 terminando en Amarillo):
   (4, 1) -> (3, 4) -> (2, 7) -> (1, 10) -> (0, 13)
   4 celdas azules exactas que culminan en la esquina amarilla (0, 13).
   Caracteres: 'hKPKA'

2. Rayo 2 (Diagonal de Alfil +1/+1 terminando en Azul):
   (4, 9) -> (5, 10) -> (6, 11) -> (7, 12) -> (8, 13)
   4 celdas amarillas exactas que culminan en la celda azul (8, 13).
   Caracteres: 'LEDSF' ('LEDS' + 'F' o 'FLED')

3. Doble Tenedor de Caballo (Double Knight Fork) desde la Semilla #FEFEFE (7, 5):
   (7, 5) -> (-2, +1) = (5, 6) [Celda Amarilla, 'B']
   (7, 5) -> (+2, +1) = (9, 6) [Celda Amarilla, 'f']
   Caracteres: 'Bgf' (o 'gBf')

4. Gran Diagonal Paralela Alternada (8 celdas en diagonal pura +1/+1):
   (4, 1)[Azul] -> (6, 3)[Azul] -> (8, 5)[Azul] -> (9, 6)[Amarillo] -> (10, 7)[Amarillo] -> (11, 8)[Azul] -> (12, 9)[Amarillo] -> (13, 10)[Azul]
   Caracteres: 'hebfffia' ('heb' + 'fff' + 'ia')

Evaluación:
- Búsqueda de anagramas y cruces con las frases canónicas.
- Pruebas en oráculos AES (salph_inner, p32_trailing, cosmic) y SECP256K1 (1GSMG1..., 17ucy1...).
- Controles positivos: Fase 2 (causality) y Fase 3.2 (jacquefresco).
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

ray1 = [(4, 1), (3, 4), (2, 7), (1, 10), (0, 13)]
ray2 = [(4, 9), (5, 10), (6, 11), (7, 12), (8, 13)]
fork = [(5, 6), (7, 5), (9, 6)]
diag_par = [(4, 1), (6, 3), (8, 5), (9, 6), (10, 7), (11, 8), (12, 9), (13, 10)]

str_ray1 = "".join(grid[r][c] for r, c in ray1)
str_ray2 = "".join(grid[r][c] for r, c in ray2)
str_fork = "".join(grid[r][c] for r, c in fork)
str_diag_par = "".join(grid[r][c] for r, c in diag_par)

print(f"Rayo 1: {str_ray1}")
print(f"Rayo 2: {str_ray2}")
print(f"Fork:   {str_fork}")
print(f"Diag:   {str_diag_par}")

candidates = [
    str_ray1, str_ray1.lower(),
    str_ray2, str_ray2.lower(),
    str_fork, str_fork.lower(),
    str_diag_par, str_diag_par.lower(),
    # Cruces de rayos
    f"{str_ray1}{str_ray2}",
    f"{str_ray2}{str_ray1}",
    f"{str_fork}{str_ray2}",
    f"{str_ray2}{str_fork}",
    f"{str_diag_par}{str_ray2}",
    # Palabras inferidas
    "LEDS", "LEDSF", "FLED", "LEADS",
    "gBf", "Bgf", "FEFEFEB", "FEFEFEBgf",
    "hebfffia", "heb_fff_ia",
]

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
print("EVALUANDO CANDIDATOS DE RAYOS GEOMÉTRICOS Y AJEDREZ")
print("="*70)

for c in candidates:
    test_cand(c, f"ray_{c}")
    test_cand(hashlib.sha256(c.encode()).hexdigest(), f"sha_ray_{c}")
    # Cruces con receta cósmica
    test_cand(f"{c}.matrixsumlist.lastwordsbeforearchichoice.yinyang", f"rec_{c}")

print(f"\n[+] Total operaciones AES evaluadas: {aes_ops}")
print(f"[+] Total operaciones SECP256K1 evaluadas: {secp_ops}")
print("[+] Ejecución de Exp 710 finalizada exitosamente.")
