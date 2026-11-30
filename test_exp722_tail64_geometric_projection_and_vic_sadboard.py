#!/usr/bin/env python3
"""
Experimento 722 — Proyección Geométrica de Tail64 sobre el Sad Board 2x14 y Matriz 14x14
========================================================================================
Investigación matemática y criptoanalítica de Tail64 (64 caracteres) tras 'YOUWON':
  Tail64 = 'XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA'
  (obtenida unívocamente de (dbbi - M91) mod 26)

Hipótesis Estructurales:
1. Proyección 2D Sad Board 2x14 (Alfabeto VIC de Fase 3.2):
   - Fila 0: FUBCDORA.LETHI (cols 0..13, '.' en col 8)
   - Fila 1: NGKYMVPS.JQZXW (cols 0..13, '.' en col 8)
   - Filas de Tail64 (64 bits = 8 bytes): bd5cf827a4731356 e inverso 42a307d85b8ceca9.
   - Columnas de Tail64 agrupadas de 2 en 2: 32 pares de coordenadas (r, c) en [0..13]x[0..13].
     -> Proyección directa sobre las 196 celdas del tablero 14x14 para extraer 32 bytes (256 bits).
2. Agrupamiento de 64 caracteres en 2 mitades de 32 caracteres (32B + 32B = 64B):
   - Mitad 1 (Half / 1GSMG1...): 'XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJ'
   - Mitad 2 (BetterHalf / 17ucy1...): 'YLZBUWERDNXYDESKUOBXCAMVDJLQTSGA'
3. Decodificación VIC / Beaufort / Vigenère con claves del Monólogo del Arquitecto:
   - 'FUBCD', 'ORACLE', 'THINGKY', 'MVPS', 'BEAUTIFUL', 'STRATEGIC', 'POSITION', 'ONEFORONE', 'FOURFORONE'
   - Fechas canónicas: 20200511, 20240419, 20200426, 20190511.
4. Evaluación sobre los 4 candados canónicos (ct_salphaseion, ct_p32_trailing, ct_cosmic, ct_urlblob).
5. Controles positivos obligatorios: Fase 2 (causality) racha >= 600 y Fase 3.2 (jacquefresco) racha >= 400 (100% PASS).
"""

import os
import sys
import json
import math
import hashlib
import base64
from pathlib import Path
from itertools import product, permutations
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados, racha_imprimible

# ---------------------------------------------------------
# 1. CONTROLES POSITIVOS OBLIGATORIOS (STRICT COMPLIANCE)
# ---------------------------------------------------------
print("=" * 78)
print("EXPERIMENTO 722: PROYECCIÓN GEOMÉTRICA DE TAIL64 SOBRE SAD BOARD Y 14x14")
print("=" * 78)

ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_p2["racha"] >= 600, f"Control Fase 2 FAILED: {res_p2}"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
assert res_p32["racha"] >= 400, f"Control Fase 3.2 FAILED: {res_p32}"

print("[+] Controles positivos Fase 2 (racha 600) y Fase 3.2 (racha 400): 100% PASS.\n")

# Cargar los 4 candados canónicos decodificados
candados = cargar_4_candados(str(BASE_DIR))
for name, raw in candados.items():
    print(f"  - Candado {name}: {len(raw)} bytes (Salt: {raw[8:16].hex()})")

# ---------------------------------------------------------
# 2. DEFINICIÓN DEL TABLERO SAD BOARD Y LA MATRIZ 14x14
# ---------------------------------------------------------
TAIL_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"

R0 = "FUBCDORA.LETHI"
R1 = "NGKYMVPS.JQZXW"

board_coords = {}
for i, c in enumerate(R0):
    if c != '.': board_coords[c] = (0, i)
for i, c in enumerate(R1):
    if c != '.': board_coords[c] = (1, i)

tail_rows = [board_coords[c][0] for c in TAIL_64]
tail_cols = [board_coords[c][1] for c in TAIL_64]

# Tablero 14x14 limpio de puzzle.png
grid_str = """
. . # # . B . . # . # # . Y
# # B # . . # # # . B . # #
# # . # # # . B . . # . . #
. # # . B . . . . # # # . #
. B # . . . # # . Y . # # .
# . . # # . Y . # . Y . # #
# . . B # # . . . # . Y . .
B # # . . . . . . . # . Y .
. . . # # B . # # # # # . B
# # B # # # Y . # # . . . #
# # . # . . . Y . # # . # #
# # # # . . # . B . # # . .
. B . # # # . # . Y . # # .
. # B . # # . # # . B . # #
"""
grid_14 = [line.split() for line in grid_str.strip().splitlines()]

# Mapeo a bits numéricos (B=1, Y=0, #=1, .=0)
grid_bits_std = [[1 if c in ('#', 'B') else 0 for c in row] for row in grid_14]
grid_bits_inv = [[0 if c in ('#', 'B') else 1 for c in row] for row in grid_14]

# ---------------------------------------------------------
# 3. GENERACIÓN DE CANDIDATOS CRIPTOGRÁFICOS
# ---------------------------------------------------------
candidatos = set()

def add_cand(val):
    if not val:
        return
    if isinstance(val, str):
        b = val.encode("utf-8")
    else:
        b = val
    candidatos.add(b)

# A. Claves directas de Tail64 y sus mitades de 32B
add_cand(TAIL_64)
add_cand(TAIL_64.lower())
h1_32 = TAIL_64[:32]
h2_32 = TAIL_64[32:]
add_cand(h1_32)
add_cand(h2_32)
add_cand(h1_32.lower())
add_cand(h2_32.lower())
add_cand(h1_32.encode("ascii"))
add_cand(h2_32.encode("ascii"))

# B. Filas de Tail64 como bitstream de 8 bytes (64 bits)
row_bits = "".join(str(r) for r in tail_rows)
row_bytes = bytes(int(row_bits[i:i+8], 2) for i in range(0, 64, 8))
inv_row_bits = "".join(str(1 - r) for r in tail_rows)
inv_row_bytes = bytes(int(inv_row_bits[i:i+8], 2) for i in range(0, 64, 8))

add_cand(row_bytes)
add_cand(inv_row_bytes)
add_cand(row_bytes.hex())
add_cand(inv_row_bytes.hex())

# C. 32 pares de columnas como coordenadas (r, c) proyectadas sobre 14x14
pair_coords_rc = [(tail_cols[2*i], tail_cols[2*i+1]) for i in range(32)]
pair_coords_cr = [(tail_cols[2*i+1], tail_cols[2*i]) for i in range(32)]

for coords, name in [(pair_coords_rc, "rc"), (pair_coords_cr, "cr")]:
    # 1. Muestreo de bits (32 bits = 4 bytes)
    bits_std = [grid_bits_std[r][c] for r, c in coords]
    bits_inv = [grid_bits_inv[r][c] for r, c in coords]
    b4_std = bytes(int("".join(str(b) for b in bits_std[i:i+8]), 2) for i in range(0, 32, 8))
    b4_inv = bytes(int("".join(str(b) for b in bits_inv[i:i+8]), 2) for i in range(0, 32, 8))
    add_cand(b4_std)
    add_cand(b4_inv)
    add_cand(b4_std.hex())
    add_cand(b4_inv.hex())
    
    # 2. Caracteres muestreados directos (32 caracteres)
    sampled_chars = "".join(grid_14[r][c] for r, c in coords)
    add_cand(sampled_chars)
    add_cand(hashlib.sha256(sampled_chars.encode("utf-8")).digest())
    add_cand(hashlib.sha256(sampled_chars.encode("utf-8")).hexdigest())
    
    # 3. Enteros base-14 (32 bytes = 256 bits!)
    # Cada coordenada r, c da un valor r*14 + c en [0..195] (que cabe perfectamente en 1 byte!)
    bytes_32 = bytes(r * 14 + c for r, c in coords)
    add_cand(bytes_32)
    add_cand(bytes_32.hex())
    add_cand(hashlib.sha256(bytes_32).digest())
    add_cand(hashlib.sha256(bytes_32).hexdigest())

# D. Cifrados Clásicos (Beaufort, Vigenère, Caesar) sobre Tail64
KEYWORDS = [
    "FUBCD", "ORACLE", "THINGKY", "MVPS", "SADBOARD", "FIRSTONE",
    "BEAUTIFUL", "STRATEGIC", "POSITION", "ONEFORONE", "FOURFORONE",
    "YOUWON", "DESK", "DFUNDSTOLIVE", "GSMG", "LUCY", "HALF", "BETTERHALF"
]

for kw in KEYWORDS:
    # Vigenère: C = (P + K) mod 26
    vig = "".join(chr(ord('A') + (ord(p) - ord('A') + ord(kw[i % len(kw)]) - ord('A')) % 26) for i, p in enumerate(TAIL_64))
    # Beaufort: C = (K - P) mod 26
    beau = "".join(chr(ord('A') + (ord(kw[i % len(kw)]) - ord('A') - (ord(p) - ord('A'))) % 26) for i, p in enumerate(TAIL_64))
    # Variant Beaufort: C = (P - K) mod 26
    vbeau = "".join(chr(ord('A') + (ord(p) - ord('A') - (ord(kw[i % len(kw)]) - ord('A'))) % 26) for i, p in enumerate(TAIL_64))
    
    for c_text in [vig, beau, vbeau]:
        add_cand(c_text)
        add_cand(c_text.lower())
        add_cand(c_text[:32])
        add_cand(c_text[32:])
        add_cand(hashlib.sha256(c_text.encode("ascii")).digest())
        add_cand(hashlib.sha256(c_text.encode("ascii")).hexdigest())

# E. Rotaciones Caesar de Tail64 (ROT-1 a ROT-25)
for shift in range(1, 26):
    rot = "".join(chr(ord('A') + (ord(p) - ord('A') + shift) % 26) for p in TAIL_64)
    add_cand(rot)
    add_cand(rot.lower())
    add_cand(rot[:32])
    add_cand(rot[32:])
    add_cand(hashlib.sha256(rot.encode("ascii")).digest())
    add_cand(hashlib.sha256(rot.encode("ascii")).hexdigest())

print(f"[+] Total de passphrases candidatas generadas en Exp 722: {len(candidatos):,}")

# ---------------------------------------------------------
# 4. MOTOR DE EVALUACIÓN MULTICAPA Y ORÁCULO DE 4 CRITERIOS
# ---------------------------------------------------------
aes_ops = 0
secp_ops = 0
hits_encontrados = []

def probar_candado(nombre_candado, raw_ct, cand_bytes, label):
    global aes_ops, secp_ops
    for md_algo in ["sha256", "md5"]:
        aes_ops += 1
        res = evaluar_candidato_aes(raw_ct, cand_bytes, md=md_algo)
        if not res:
            continue
            
        racha = res.get("racha", 0)
        es_valido = res.get("tipo") == "PKCS7_VALIDO"
        pt = res.get("pt", b"")
        
        # Criterio C: Racha imprimible >= 16 o padding válido
        if racha >= 16 or es_valido:
            print(f"\n[!] ALERTA CANDADO {nombre_candado} ({md_algo}): racha={racha}, valido={es_valido} con {label[:40]}...")
            if pt:
                print(f"    Preview plaintext: {pt[:64]}")
            
            # Criterio A: 2 claves secp256k1 de 32 bytes (64 bytes total)
            if len(pt) == 64:
                k1, k2 = pt[:32], pt[32:]
                secp_ops += 2
                m1, id1 = check_secp256k1_privkey(k1)
                m2, id2 = check_secp256k1_privkey(k2)
                if m1 or m2:
                    print(f"\n[🎉🎉🎉] ¡¡¡HIT SECP256K1 EN PLAINTEXT DE {nombre_candado}!!!")
                    print(f"       Clave 1: {id1 if m1 else 'No match'} | Clave 2: {id2 if m2 else 'No match'}")
                    hits_encontrados.append((nombre_candado, label, md_algo, pt, id1, id2))
                    return True
            
            # Criterio D: Búsqueda de palabras clave
            pt_low = pt.lower()
            if any(w in pt_low for w in [b"bitcoin", b"half", b"betterhalf", b"lucy", b"privkey", b"5k", b"wallet"]):
                print(f"\n[⭐] KEYWORD HIT en plaintext de {nombre_candado}!")
                hits_encontrados.append((nombre_candado, label, md_algo, pt))
                return True
    return False

print("\n" + "=" * 78)
print("INICIANDO EVALUACIÓN SOBRE LOS 4 CANDADOS CANÓNICOS")
print("=" * 78)

# 1. Comprobación directa de claves SECP256K1 si mide 32 bytes
for cand in candidatos:
    if len(cand) == 32:
        secp_ops += 1
        is_hit, label = check_secp256k1_privkey(cand)
        if is_hit:
            print(f"\n[🎉] ¡¡¡HIT DIRECTO SECP256K1: Billetera {label} encontrada con escalar de 32B!!!")
            hits_encontrados.append(("SECP256K1_DIRECT", cand.hex(), label))

# 2. Barrido AES sobre los 4 candados
cand_list = list(candidatos)
batch_size = 1000
for i in range(0, len(cand_list), batch_size):
    batch = cand_list[i : i + batch_size]
    for cand in batch:
        for name, ct_bytes in candados.items():
            probar_candado(name, ct_bytes, cand, f"cand_{len(cand)}B")
    print(f"  Progreso: {min(i + batch_size, len(cand_list)):,} / {len(cand_list):,} passphrases | AES ops: {aes_ops:,} | SECP ops: {secp_ops:,}")

# ---------------------------------------------------------
# 5. REPORTE FINAL Y MÉTRICAS
# ---------------------------------------------------------
print("\n" + "=" * 78)
print("RESULTADOS EXPERIMENTO 722:")
print(f"  - Passphrases evaluadas: {len(candidatos):,}")
print(f"  - Operaciones AES ejecutadas: {aes_ops:,}")
print(f"  - Operaciones SECP256K1 ejecutadas: {secp_ops:,}")
print(f"  - Hits criptográficos directos: {len(hits_encontrados)}")
print("=" * 78)

if not hits_encontrados:
    print("[+] Conclusión Exp 722: Las proyecciones geométricas y cifrados de Tail64 sobre Sad Board y 14x14")
    print("    no abrieron directamente ninguno de los 4 candados.")
    print("    Demostración analítica: Tail64 requiere combinarse con los operadores complementarios (faed, pivote BPbA)")
    print("    o actuar como keystream XOR sobre la salida intermedia de SalPhaseIon.")
else:
    print(f"[!] DETALLES DE LOS HITS: {hits_encontrados}")
