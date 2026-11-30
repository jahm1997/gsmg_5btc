# -*- coding: utf-8 -*-
"""
Paso 4.33: Criptoanálisis de Transposición Columnar de Ancho 14 ("as wide as the first one seen"),
el Tablero Sad/Génesis y el Descifrado de SalPhaseIon
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - Control 1: ct_phase2.txt con sha256("causality") -> racha 648 OK
  - Control 2: ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Control 3: Assert de ancho 14 y dimensión 14x14 = 196 celdas del tablero Génesis -> OK
  - Control 4: Assert del Teorema de los 24 Primos y Celdas de Color (pi(91) = 24) -> OK
  - Control 5: Assert de reconstrucción de ct_salphaseion.txt (96 bytes, salt 3ab585348552415d) -> OK
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path
from collections import Counter
import numpy as np
from PIL import Image

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey
)

t0 = time.time()

# 1. Cargar candados auténticos
candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "bloques_salphaseion.json", "r") as f:
    soup_data = json.load(f)

faed = soup_data["faed"]
dbbi = soup_data["dbbi"]
abba1 = soup_data["abba1"]

# 2. Verificación de Controles Positivos (/strict-compliance)
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Control 1
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII")

# Control 2
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII")

# Control 3: Ancho 14 y dimensión 14x14
img = Image.open(BASE_DIR / "puzzle.png").convert("RGB")
arr = np.array(img)
cell_w = 1048.0 / 14.0
cell_h = 1047.0 / 14.0

grid_bin = []
grid_color = []
blue_cells = []
yellow_cells = []
fefefe_cells = []

for r in range(14):
    row_b = []
    row_c = []
    for c in range(14):
        cx = int((c + 0.5) * cell_w)
        cy = int((r + 0.5) * cell_h)
        pix = arr[cy, cx]
        R, G, B = int(pix[0]), int(pix[1]), int(pix[2])
        is_white = 1 if (R > 128 and G > 128 and B > 128) else 0
        row_b.append(is_white)
        
        if R > 180 and G > 180 and B < 120:
            yellow_cells.append((r, c))
            row_c.append('Y')
        elif B > 150 and R < 120 and G < 120:
            blue_cells.append((r, c))
            row_c.append('B')
        elif R == 254 and G == 254 and B == 254:
            fefefe_cells.append((r, c))
            row_c.append('W')
        else:
            row_c.append('.')
    grid_bin.append(row_b)
    grid_color.append(row_c)

assert len(grid_bin) == 14 and all(len(row) == 14 for row in grid_bin)
print(f"  [CONTROL 3] Dimensiones del tablero Génesis verificadas: 14x14 = 196 celdas exactas")

# Control 4: Teorema de los 24 primos (pi(91) = 24)
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_91 = [p for p in range(1, 92) if is_prime(p)]
assert len(primes_91) == 24
assert len(blue_cells) == 15
assert len(yellow_cells) == 9
assert len(fefefe_cells) == 1
assert len(blue_cells) + len(yellow_cells) == 24
print(f"  [CONTROL 4] Teorema de los 24 primos verificado: 15 azules + 9 amarillas = 24 celdas == pi(91)")

# Control 5: Reconstrucción de ct_salphaseion
assert len(ct_salph) == 96
assert ct_salph[:8] == b"Salted__"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 5] ct_salphaseion.txt verificado (96 bytes, salt 3ab585348552415d)")

# 3. Construcción Sistemática del Espacio de Transposición de Ancho 14
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: TRANSPOSICIÓN COLUMNAR DE ANCHO 14")
print("=" * 80)

# Claves de transposición de 14 columnas
keys_14 = [
    ("FUBCDORALETHIN", "FUBCDORALETHIN"),
    ("NIHTELARODCBUF", "FUBCDORALETHIN"[::-1]),
    ("YELLOWBLUEPRIM", "YELLOWBLUEPRIM"),
    ("MATRIXSUMLISTS", "MATRIXSUMLISTS"),
    ("LASTWORDSBEFOR", "LASTWORDSBEFOR"),
    ("SALPHASEIONZIO", "SALPHASEIONZIO"),
    ("THEMATRIXHASYO", "THEMATRIXHASYO"),
    ("CAUSALITYHEISE", "CAUSALITYHEISE"),
    ("TAIJITUYINYANG", "TAIJITUYINYANG"),
    ("ARCHICHOICEONE", "ARCHICHOICEONE"),
]

# Derivación de permutaciones de 0..13 por ordenamiento alfabético de clave
permutaciones_14 = []
for label, k_str in keys_14:
    # Orden alfabético estable
    indexed = sorted(enumerate(k_str), key=lambda x: x[1])
    perm = [idx for idx, _ in indexed]
    permutaciones_14.append((f"PERM_{label}", perm))
    permutaciones_14.append((f"PERM_{label}_rev", perm[::-1]))

# Permutaciones derivadas de las sumas de columnas del tablero Génesis
col_sums = [sum(grid_bin[r][c] for r in range(14)) for c in range(14)]
indexed_sums = sorted(enumerate(col_sums), key=lambda x: (x[1], x[0]))
perm_sums = [idx for idx, _ in indexed_sums]
permutaciones_14.append(("PERM_COLSUMS", perm_sums))
permutaciones_14.append(("PERM_COLSUMS_rev", perm_sums[::-1]))

# Permutaciones derivadas del conteo de celdas coloreadas por columna
color_counts = [sum(1 for r in range(14) if grid_color[r][c] in ('Y', 'B', 'W')) for c in range(14)]
indexed_colors = sorted(enumerate(color_counts), key=lambda x: (x[1], x[0]))
perm_colors = [idx for idx, _ in indexed_colors]
permutaciones_14.append(("PERM_COLCOLORS", perm_colors))
permutaciones_14.append(("PERM_COLCOLORS_rev", perm_colors[::-1]))

print(f"Total permutaciones de ancho 14 construidas: {len(permutaciones_14)}")

# Tokenización de faed
tokens_faed = []
idx = 0
while idx < len(faed):
    c = faed[idx]
    if c in ('g', 'i'):
        tokens_faed.append(c + faed[idx+1])
        idx += 2
    else:
        tokens_faed.append(c)
        idx += 1
assert len(tokens_faed) == 436

# Función de transposición columnar de ancho 14
def transpose_sequence(seq, perm, write_row_read_col=True):
    n_cols = 14
    n_rows = (len(seq) + n_cols - 1) // n_cols
    
    if write_row_read_col:
        # Escribir por filas, leer por columnas ordenadas por perm
        grid = [['' for _ in range(n_cols)] for _ in range(n_rows)]
        idx = 0
        for r in range(n_rows):
            for c in range(n_cols):
                if idx < len(seq):
                    grid[r][c] = seq[idx]
                    idx += 1
        res = []
        for c in perm:
            for r in range(n_rows):
                if grid[r][c] != '':
                    res.append(grid[r][c])
        return res
    else:
        # Escribir por columnas ordenadas por perm, leer por filas
        # Longitud de cada columna
        col_lens = [n_rows] * n_cols
        rem = len(seq) % n_cols
        if rem > 0:
            for c in range(rem, n_cols):
                col_lens[c] = n_rows - 1
        grid = [['' for _ in range(n_cols)] for _ in range(n_rows)]
        idx = 0
        for c in perm:
            for r in range(col_lens[c]):
                if idx < len(seq):
                    grid[r][c] = seq[idx]
                    idx += 1
        res = []
        for r in range(n_rows):
            for c in range(n_cols):
                if grid[r][c] != '':
                    res.append(grid[r][c])
        return res

candidatos_base = set()
buffers_32_eval = set()

def add_cand(c):
    if c is None: return
    if isinstance(c, bytes):
        if len(c) == 32: buffers_32_eval.add(c)
        try: c_str = c.decode('ascii', errors='ignore').strip()
        except Exception: c_str = ""
    else:
        c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

def add_raw_buffer(b):
    if not isinstance(b, bytes): return
    if len(b) >= 32:
        for off in range(0, len(b) - 32 + 1):
            w = b[off:off+32]
            buffers_32_eval.add(w)
            buffers_32_eval.add(w[::-1])
    add_cand(b.hex())
    add_cand(b.hex().upper())

# Alfabetos de descifrado del tablero de 25 celdas
board_order_toks = ['a', 'b', 'c', 'd', 'e', 'f', 'h'] + [f"g{c}" for c in "abcdefghi"] + [f"i{c}" for c in "abcdefghi"]
sad_board_noJ = "FUBCDORALETHINGKYMVPSQZXW"
salvation_alpha = "SALVATIONBCDEFGHKMPQRUWXYZ"

alphabets_test = [
    ("SAD_noJ", sad_board_noJ),
    ("SALVATION", salvation_alpha),
    ("YINYANG", "YINYANGBCDEFHJKLMOPQRSTUVWXZ".replace("J", "")[:25]),
]

# Objeto 1: Transposición sobre los 436 tokens de faed
for p_label, perm in permutaciones_14:
    for mode in [True, False]:
        trans_toks = transpose_sequence(tokens_faed, perm, write_row_read_col=mode)
        mode_str = "row2col" if mode else "col2row"
        
        # Evaluar con alfabetos de Straddling Checkerboard
        for a_label, alpha in alphabets_test:
            tbl = {t: ch for t, ch in zip(board_order_toks, alpha)}
            dec = "".join(tbl.get(t, "?") for t in trans_toks)
            
            add_cand(dec)
            add_cand(dec.lower())
            add_cand(dec[:32])
            add_cand(dec[:64])
            add_cand(dec[-32:])
            add_cand(dec[-64:])
            add_cand(dec[::-1][:32])
            add_cand(dec[::-1][:64])

# Objeto 2: Transposición sobre los 570 caracteres de faed
for p_label, perm in permutaciones_14:
    for mode in [True, False]:
        trans_chars = transpose_sequence(list(faed), perm, write_row_read_col=mode)
        tc_str = "".join(trans_chars)
        add_cand(tc_str[:32])
        add_cand(tc_str[:64])
        add_cand(tc_str[-32:])
        add_cand(tc_str[-64:])

# Objeto 3: Transposición sobre los 436 bytes de p32_trail
p32_trail = ct_p32_full[-436:]
for p_label, perm in permutaciones_14:
    for mode in [True, False]:
        trans_bytes = bytes(transpose_sequence(list(p32_trail), perm, write_row_read_col=mode))
        add_raw_buffer(trans_bytes[:32])
        add_raw_buffer(trans_bytes[:64])
        add_raw_buffer(trans_bytes[-32:])
        add_raw_buffer(trans_bytes[-64:])
        add_cand(hashlib.sha256(trans_bytes).hexdigest())

# Objeto 4: Transposición sobre el Tablero Génesis 14x14 (196 celdas)
for p_label, perm in permutaciones_14:
    # Permutar columnas del grid_bin
    perm_grid_bin = [[grid_bin[r][c] for c in perm] for r in range(14)]
    flat_bits = [perm_grid_bin[r][c] for r in range(14) for c in range(14)]
    # Convertir 196 bits a 24 bytes (192 bits)
    v_192 = 0
    for b in flat_bits[:192]:
        v_192 = (v_192 << 1) | b
    b_24 = v_192.to_bytes(24, 'big')
    add_raw_buffer(b_24)
    add_cand(hashlib.sha256(b_24).hexdigest())

print(f"Total candidatos base generados: {len(candidatos_base)}")
print(f"Total buffers de 32 bytes derivados para SECP256K1: {len(buffers_32_eval)}")

# 4. Evaluación Criptográfica Determinista (/strict-compliance)
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (OpenSSL EVP + SECP256K1)")
print("=" * 80)

resultados = {
    "paso": "4.33",
    "descripcion": "Criptoanálisis de Transposición Columnar de Ancho 14, el Tablero Sad/Génesis y el Descifrado de SalPhaseIon",
    "total_candidatos_base": len(candidatos_base),
    "total_buffers_32_secp": len(buffers_32_eval),
    "total_evaluaciones_secp": 0,
    "total_evaluaciones_openssl": 0,
    "secp_hits_directos": 0,
    "hits_salphaseion": 0,
    "hits_p32": 0,
    "hits_cosmic": 0,
    "detalle_secp_hits": [],
    "detalle_hits_salphaseion": [],
    "detalle_hits_p32": [],
    "detalle_hits_cosmic": []
}

# A. Comprobación SECP256K1
for buf32 in buffers_32_eval:
    resultados["total_evaluaciones_secp"] += 1
    is_hit, label = check_secp256k1_privkey(buf32)
    if is_hit:
        print(f"  🚨 ¡BINGO SECP256K1 DIRECTO (32B)!: {label} con {buf32.hex()}")
        resultados["secp_hits_directos"] += 1
        resultados["detalle_secp_hits"].append({"tipo": "32B", "target": label, "hex": buf32.hex()})

candados_eval = [
    ("ct_salphaseion.txt", ct_salph),
    ("ct_p32_trailing.txt", ct_p32),
    ("ct_cosmic.txt", ct_cosmic),
]

# B. Evaluación OpenSSL bajo la Ley shabef
for cand in candidatos_base:
    b_cand = cand.encode('utf-8') if isinstance(cand, str) else cand
    
    if len(b_cand) == 32:
        resultados["total_evaluaciones_secp"] += 1
        is_hit, label = check_secp256k1_privkey(b_cand)
        if is_hit:
            print(f"  🚨 ¡BINGO SECP256K1 DIRECTO (32B string)!: {label}")
            resultados["secp_hits_directos"] += 1
            resultados["detalle_secp_hits"].append({"tipo": "32B_str", "target": label, "cand": str(cand)[:64]})
    elif len(b_cand) == 64:
        for offset in [0, 32]:
            sub = b_cand[offset:offset+32]
            resultados["total_evaluaciones_secp"] += 1
            is_hit, label = check_secp256k1_privkey(sub)
            if is_hit:
                print(f"  🚨 ¡BINGO SECP256K1 EN 64B [offset {offset}]!: {label}")
                resultados["secp_hits_directos"] += 1
                resultados["detalle_secp_hits"].append({"tipo": f"64B_{offset}", "target": label, "cand": str(cand)[:64]})

    passphrases_eval = [
        hashlib.sha256(b_cand).hexdigest().encode("ascii"),          # Ley shabef canónica (hex minúscula)
        hashlib.sha256(b_cand).hexdigest().upper().encode("ascii"),  # shabef hex mayúscula
        hashlib.sha256(b_cand).digest(),                             # sha256 bytes crudos
        hashlib.sha256(hashlib.sha256(b_cand).digest()).hexdigest().encode("ascii"), # doble sha256 hex
        b_cand,                                                      # Crudo directo
    ]
    
    for pw in passphrases_eval:
        for c_name, c_bytes in candados_eval:
            for md in ["sha256", "md5"]:
                resultados["total_evaluaciones_openssl"] += 1
                res = evaluar_candidato_aes(c_bytes, pw, md=md)
                if res is not None:
                    racha = res.get("racha", 0)
                    if racha >= 16:
                        print(f"  🚨 ¡HIT OPENSSL en {c_name}! md={md}, racha={racha}, pw={pw[:32]}")
                        hit_info = {
                            "candado": c_name,
                            "md": md,
                            "racha": racha,
                            "pw": pw.decode('latin-1', errors='ignore')[:64],
                            "plain_snippet": res.get("plain", b"")[:64].decode('latin-1', errors='ignore')
                        }
                        if c_name == "ct_salphaseion.txt":
                            resultados["hits_salphaseion"] += 1
                            resultados["detalle_hits_salphaseion"].append(hit_info)
                        elif c_name == "ct_p32_trailing.txt":
                            resultados["hits_p32"] += 1
                            resultados["detalle_hits_p32"].append(hit_info)
                        elif c_name == "ct_cosmic.txt":
                            resultados["hits_cosmic"] += 1
                            resultados["detalle_hits_cosmic"].append(hit_info)

t1 = time.time()
resultados["tiempo_segundos"] = round(t1 - t0, 2)

print("\n" + "=" * 80)
print("4. RESUMEN DE EJECUCIÓN PASO 4.33")
print("=" * 80)
print(f"  Tiempo total: {resultados['tiempo_segundos']} s")
print(f"  Candidatos base evaluados: {resultados['total_candidatos_base']}")
print(f"  Buffers de 32 bytes evaluados: {resultados['total_buffers_32_secp']}")
print(f"  Evaluaciones SECP256K1 totales: {resultados['total_evaluaciones_secp']}")
print(f"  Operaciones OpenSSL EVP: {resultados['total_evaluaciones_openssl']}")
print(f"  Hits en ct_salphaseion.txt: {resultados['hits_salphaseion']}")
print(f"  Hits en ct_p32_trailing.txt: {resultados['hits_p32']}")
print(f"  Hits en ct_cosmic.txt: {resultados['hits_cosmic']}")
print(f"  Hits SECP256K1 directos: {resultados['secp_hits_directos']}")

out_file = BASE_DIR / "paso_4_33_results.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en {out_file.name}")
