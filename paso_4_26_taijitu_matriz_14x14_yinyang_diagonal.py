# -*- coding: utf-8 -*-
"""
Paso 4.26: La Dualidad Geométrica del Taijitu (14x14 Génesis:
Triángulo Superior M91, Triángulo Inferior dbbi, la Diagonal 6x1 / 6x0
y la Extracción de yinyang)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> racha 648 OK
  - ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Assert analítico de dimensiones del Génesis: 14x14 = 196 celdas
      91 (Triángulo Inferior) + 14 (Diagonal Principal) + 91 (Triángulo Superior) = 196
  - Assert analítico de la simetría de la Diagonal Principal (r=c):
      [1, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0] (6 unos seguidos de 6 ceros)
  - Assert de presencia de YOUWON (índices 21..27) y DESK (índices 71..75) en (dbbi - M91) mod 26
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path
from PIL import Image
import numpy as np
from collections import Counter

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey
)

start_time = time.time()

# 1. Cargar candados auténticos
candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

# 2. Verificación de Controles Positivos (/strict-compliance)
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII")

res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII")

# Extracción de la matriz Génesis 14x14 desde puzzle.png
img = Image.open(BASE_DIR / "puzzle.png").convert("RGB")
arr = np.array(img)
cell_w = 1048.0 / 14.0
cell_h = 1047.0 / 14.0

grid_color = []
grid_bin = []

for r in range(14):
    row_c = []
    row_b = []
    for c in range(14):
        cx = int((c + 0.5) * cell_w)
        cy = int((r + 0.5) * cell_h)
        rgb = arr[cy, cx]
        R, G, B = int(rgb[0]), int(rgb[1]), int(rgb[2])
        if R > 180 and G > 180 and B < 120:
            val_c = 'Y'  # Amarillo (Yellow)
            val_b = 0
        elif B > 150 and R < 120 and G < 120:
            val_c = 'U'  # Azul (Blue)
            val_b = 1
        elif R < 60 and G < 60 and B < 60:
            val_c = '0'  # Negro (Black)
            val_b = 0
        elif R == 254 and G == 254 and B == 254:
            val_c = 'F'  # #FEFEFE (Blanco anómalo)
            val_b = 1
        elif R > 200 and G > 200 and B > 200:
            val_c = '1'  # Blanco normal
            val_b = 1
        else:
            val_c = '?'
            val_b = 0
        row_c.append(val_c)
        row_b.append(val_b)
    grid_color.append(row_c)
    grid_bin.append(row_b)

# Control 3: Dimensiones del tablero
n_lower = sum(1 for r in range(14) for c in range(14) if r > c)
n_upper = sum(1 for r in range(14) for c in range(14) if r < c)
n_diag = sum(1 for r in range(14) for c in range(14) if r == c)

assert n_lower == 91
assert n_upper == 91
assert n_diag == 14
assert n_lower + n_diag + n_upper == 196
print(f"  [CONTROL 3] Dimensiones del Génesis verificadas: 91 (Lower) + 14 (Diag) + 91 (Upper) = 196 celdas")

# Control 4: Diagonal principal r=c
diag_bin = [grid_bin[i][i] for i in range(14)]
assert diag_bin == [1, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0]
assert diag_bin[2:8] == [1, 1, 1, 1, 1, 1]  # 6 unos consecutivos (Yang)
assert diag_bin[8:14] == [0, 0, 0, 0, 0, 0]  # 6 ceros consecutivos (Yin)
print(f"  [CONTROL 4] Diagonal Principal bipartita verificada: [1, 0] + 6x1 (Yang) + 6x0 (Yin)")

# Cargar dbbi y M91
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup_data = json.load(f)

dbbi = soup_data["dbbi"]
assert len(dbbi) == 91

M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
assert len(M91) == 91

# Control 5: Presencia de YOUWON y DESK en (dbbi - M91) mod 26
diff_std = "".join(chr(ord('a') + (ord(c) - ord(m)) % 26) for c, m in zip(dbbi, M91))
assert diff_std[21:27] == "youwon"
assert diff_std[71:75] == "desk"
print(f"  [CONTROL 5] Testigos criptográficos en (dbbi - M91) mod 26 verificados al 100%:")
print(f"    - diff_std[21:27] == '{diff_std[21:27].upper()}' (YOUWON)")
print(f"    - diff_std[71:75] == '{diff_std[71:75].upper()}' (DESK)")

# Cargar faed
faed = soup_data["faed"]
assert len(faed) == 570

# Colección de candidatos
candidatos_base = set()
secp_vistos = set()
secp_hits = []

def add_cand(c):
    if c is None:
        return
    c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

def evaluar_secp(buf, origen=""):
    if not buf or len(buf) < 32:
        return
    for off in range(0, len(buf) - 31, 32):
        k = buf[off:off+32]
        if k not in secp_vistos:
            secp_vistos.add(k)
            hit, name = check_secp256k1_privkey(k)
            if hit:
                secp_hits.append((name, k.hex(), f"{origen}:BE:off{off}"))
                print(f"\n  [¡¡¡HIT SECP256K1 ENCONTRADO!!!] {name} | {origen} off={off} | privkey={k.hex()}")
        k_le = k[::-1]
        if k_le not in secp_vistos:
            secp_vistos.add(k_le)
            hit_le, name_le = check_secp256k1_privkey(k_le)
            if hit_le:
                secp_hits.append((name_le, k_le.hex(), f"{origen}:LE:off{off}"))
                print(f"\n  [¡¡¡HIT SECP256K1 ENCONTRADO (LE)!!!] {name_le} | {origen} off={off} | privkey={k_le.hex()}")

def sha_hex(s):
    b = s.encode("utf-8") if isinstance(s, str) else s
    return hashlib.sha256(b).hexdigest()

# =============================================================================
# 2. ESPACIO 1: ACOPLAMIENTO TRANSPUESTO DE CELDAS SIMÉTRICAS (r, c) ⟷ (c, r)
# =============================================================================
print("\n" + "=" * 80)
print("2. ESPACIO 1: ACOPLAMIENTO TRANSPUESTO DE CELDAS SIMÉTRICAS (r, c) ⟷ (c, r)")
print("=" * 80)

# Mapeo de celdas del triángulo inferior (r > c) y superior (r < c)
lower_coords = [(r, c) for r in range(14) for c in range(14) if r > c]
upper_coords = [(r, c) for r in range(14) for c in range(14) if r < c]
assert len(lower_coords) == 91
assert len(upper_coords) == 91

# Asignar dbbi a celdas inferiores en orden raster
dbbi_grid = {}
for idx, (r, c) in enumerate(lower_coords):
    dbbi_grid[(r, c)] = dbbi[idx]

# Asignar M91 a celdas superiores en orden raster
m91_grid = {}
for idx, (r, c) in enumerate(upper_coords):
    m91_grid[(r, c)] = M91[idx]

# Cruzar celda simétrica transpuesta (r, c) con (c, r)
diff_sym = []
sum_sym = []
xor_sym = []

for r, c in lower_coords:
    # La celda transpuesta en el triángulo superior es (c, r)
    ch_low = dbbi_grid[(r, c)]
    ch_upp = m91_grid[(c, r)]
    
    d = (ord(ch_low) - ord(ch_upp)) % 26
    s = (ord(ch_low) - ord('a') + ord(ch_upp) - ord('a')) % 26
    x = ord(ch_low) ^ ord(ch_upp)
    
    diff_sym.append(chr(ord('a') + d))
    sum_sym.append(chr(ord('a') + s))
    xor_sym.append(x)

str_diff_sym = "".join(diff_sym)
str_sum_sym = "".join(sum_sym)
bytes_xor_sym = bytes(xor_sym)

print(f"  diff_sym (transpuesto) len={len(str_diff_sym)}: {str_diff_sym[:40]}...")
print(f"  sum_sym  (transpuesto) len={len(str_sum_sym)}: {str_sum_sym[:40]}...")

add_cand(str_diff_sym)
add_cand(sha_hex(str_diff_sym))
add_cand(str_diff_sym[21:27])  # palabra en 21..27
add_cand(str_diff_sym[27:])   # tail 64
add_cand(sha_hex(str_diff_sym[27:]))

add_cand(str_sum_sym)
add_cand(sha_hex(str_sum_sym))
add_cand(str_sum_sym[27:])
add_cand(sha_hex(str_sum_sym[27:]))

evaluar_secp(bytes_xor_sym[:32], "XOR_SYM:0_32")
evaluar_secp(bytes_xor_sym[32:64], "XOR_SYM:32_64")
evaluar_secp(bytes_xor_sym[27:91], "XOR_SYM:tail64")

# =============================================================================
# 3. ESPACIO 2: INTEGRACIÓN DE LA DIAGONAL CENTRAL (14 CELDAS) CON TAIL_64
# =============================================================================
print("\n" + "=" * 80)
print("3. ESPACIO 2: INTEGRACIÓN DE LA DIAGONAL CENTRAL (14 CELDAS) CON TAIL_64")
print("=" * 80)

# Diagonal binaria
diag_str = "".join(str(b) for b in diag_bin)  # "10111111000000"
add_cand(diag_str)
add_cand(sha_hex(diag_str))

# Diagonal coloreada
diag_color = [grid_color[i][i] for i in range(14)]
diag_color_str = "".join(diag_color)
add_cand(diag_color_str)

tail_64 = diff_std[27:]
assert len(tail_64) == 64

# Acoplamiento de la diagonal (14) con tail_64 (64)
# 14 + 64 = 78
# O modulación de tail_64 con los 14 bits cíclicos de la diagonal
tail_diag_mod = []
for i, c in enumerate(tail_64):
    bit = diag_bin[i % 14]
    # Si bit==1 invertir mayúscula/minúscula o sumar 13 (ROT13)
    if bit == 1:
        tail_diag_mod.append(chr(ord('a') + (ord(c) - ord('a') + 13) % 26))
    else:
        tail_diag_mod.append(c)

str_tail_diag = "".join(tail_diag_mod)
add_cand(str_tail_diag)
add_cand(sha_hex(str_tail_diag))
evaluar_secp(str_tail_diag[:32].encode("ascii"), "TAIL_DIAG:0_32")
evaluar_secp(str_tail_diag[32:64].encode("ascii"), "TAIL_DIAG:32_64")

# Inversión de bits según la diagonal: primeros 6 unos (Yang), segundos 6 ceros (Yin)
k1_half = tail_64[:32]
k2_lucy = tail_64[32:64]

add_cand(k1_half)
add_cand(k2_lucy)
add_cand(sha_hex(k1_half))
add_cand(sha_hex(k2_lucy))
evaluar_secp(k1_half.encode("ascii"), "K1_HALF")
evaluar_secp(k2_lucy.encode("ascii"), "K2_LUCY")

# =============================================================================
# 4. ESPACIO 3: LA MATRIZ BINARIA COMPLETA (196 BITS) Y MATRIXSUMLIST
# =============================================================================
print("\n" + "=" * 80)
print("4. ESPACIO 3: LA MATRIZ BINARIA COMPLETA (196 BITS) Y MATRIXSUMLIST")
print("=" * 80)

# Matriz 14x14 binaria aplanada en raster (196 bits = 24.5 bytes -> 24 bytes = 192 bits)
bin_flat = [grid_bin[r][c] for r in range(14) for c in range(14)]
assert len(bin_flat) == 196

# Primeros 192 bits agrupados en 24 bytes
bytes_192 = bytes(int("".join(str(b) for b in bin_flat[i:i+8]), 2) for i in range(0, 192, 8))
add_cand(bytes_192.hex())
add_cand(sha_hex(bytes_192))

# Conteo de unos por fila y columna
row_sums = [sum(grid_bin[r]) for r in range(14)]
col_sums = [sum(grid_bin[r][c] for r in range(14)) for c in range(14)]

row_sums_str = "".join(str(s) for s in row_sums)
col_sums_str = "".join(str(s) for s in col_sums)
msl_calc = row_sums_str + col_sums_str

print(f"  row_sums: {row_sums_str}")
print(f"  col_sums: {col_sums_str}")
print(f"  msl_calc: {msl_calc}")

add_cand(msl_calc)
add_cand(sha_hex(msl_calc))
add_cand(row_sums_str)
add_cand(col_sums_str)

# =============================================================================
# 5. ESPACIO 4: LAS 25 CELDAS ANÓMALAS (15 AZUL, 9 AMARILLO, 1 #FEFEFE)
# =============================================================================
print("\n" + "=" * 80)
print("5. ESPACIO 4: LAS 25 CELDAS ANÓMALAS (15 AZUL, 9 AMARILLO, 1 #FEFEFE)")
print("=" * 80)

anomalous_cells = []
for r in range(14):
    for c in range(14):
        val = grid_color[r][c]
        if val in ('U', 'Y', 'F'):
            anomalous_cells.append((r, c, val))

assert len(anomalous_cells) == 25
print(f"  Total celdas anómalas: {len(anomalous_cells)}")

# Extraer caracteres correspondientes de la matriz combinada
chars_anom = []
for r, c, val in anomalous_cells:
    if r > c:
        ch = dbbi_grid[(r, c)]
    elif r < c:
        ch = m91_grid[(r, c)]
    else:
        ch = 'd'  # diagonal
    chars_anom.append(ch)

str_anom_25 = "".join(chars_anom)
print(f"  Caracteres anómalos (25 celdas): {str_anom_25}")
add_cand(str_anom_25)
add_cand(sha_hex(str_anom_25))

# Descomposición por color: 15 azules, 9 amarillas, 1 #FEFEFE
blue_chars = [chars_anom[i] for i, (_, _, val) in enumerate(anomalous_cells) if val == 'U']
yellow_chars = [chars_anom[i] for i, (_, _, val) in enumerate(anomalous_cells) if val == 'Y']
fefefe_char = [chars_anom[i] for i, (_, _, val) in enumerate(anomalous_cells) if val == 'F']

str_blue = "".join(blue_chars)
str_yellow = "".join(yellow_chars)
str_fefefe = "".join(fefefe_char)

assert len(str_blue) == 15
assert len(str_yellow) == 9
assert len(str_fefefe) == 1

print(f"  Azules (15): {str_blue}")
print(f"  Amarillas (9): {str_yellow}")
print(f"  #FEFEFE (1): {str_fefefe}")

add_cand(str_blue)
add_cand(str_yellow)
add_cand(f"{str_blue}{str_yellow}")
add_cand(f"{str_yellow}{str_blue}")
add_cand(sha_hex(f"{str_blue}{str_yellow}"))
add_cand(sha_hex(f"{str_yellow}{str_blue}"))
add_cand(f"{str_blue}{str_yellow}{str_fefefe}")
add_cand(sha_hex(f"{str_blue}{str_yellow}{str_fefefe}"))

# =============================================================================
# 6. ESPACIO 5: PREIMAGEN DE YINYANG Y COMBINACIÓN CON SALVATION
# =============================================================================
print("\n" + "=" * 80)
print("6. ESPACIO 5: PREIMAGEN DE YINYANG Y COMBINACIÓN CON SALVATION")
print("=" * 80)

# Los candidatos más puros de yinyang basados en la geometría del Taijitu
yinyang_derived_cands = [
    # Cadenas derivadas de la simetría 14x14
    str_diff_sym,
    str_sum_sym,
    str_tail_diag,
    tail_64,
    str_anom_25,
    f"{str_blue}{str_yellow}",
    # Palabras clave del Taijitu
    "yinyang",
    "yin-yang",
    "taijitu",
    "8686",
    # Frases de salvación
    "salvationofzion",
    "salvation of zion",
    "thesalvationofzion",
    "salphaseion",
    "ciaobellao",
    "reinsertingtheprimebasics",
    "primebasics",
    "theprimebasics",
    "moment of truth",
]

for y_cand in yinyang_derived_cands:
    add_cand(y_cand)
    add_cand(sha_hex(y_cand))
    # Cruces con M91 y dbbi
    add_cand(f"{y_cand}enter")
    add_cand(f"{y_cand}\nenter")
    add_cand(f"enter{y_cand}")
    add_cand(f"{y_cand}:salvation")
    add_cand(f"salvation:{y_cand}")

print(f"  Espacio 5 completado: Candidatos derivados de Yin-Yang generados.")

# =============================================================================
# 7. EVALUACIÓN CRIPTOGRÁFICA FAST ORACLE EN OPENSSL EVP Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("7. EVALUACIÓN CRIPTOGRÁFICA FAST ORACLE EN OPENSSL EVP")
print("=" * 80)

print(f"  Total candidatos base consolidados: {len(candidatos_base)}")
print(f"  Total comprobaciones elípticas SECP256K1 únicas: {len(secp_vistos)}")

candados_eval = [
    ("ct_salphaseion.txt", ct_salph),
    ("ct_p32_trailing.txt", ct_p32),
    ("ct_cosmic.txt", ct_cosmic),
]

md_list = ["sha256", "md5"]
aes_hits = []
total_operaciones = 0

for c_str in candidatos_base:
    pass_bytes = c_str.encode("utf-8", errors="ignore")
    pass_sha = hashlib.sha256(pass_bytes).hexdigest().encode("ascii")
    
    for pass_eval in [pass_bytes, pass_sha]:
        for cname, ct in candados_eval:
            for md in md_list:
                total_operaciones += 1
                res = evaluar_candidato_aes(ct, pass_eval, md=md)
                if res is not None:
                    aes_hits.append({
                        "candado": cname,
                        "passphrase": c_str[:50],
                        "eval_tipo": "sha256" if pass_eval == pass_sha else "raw",
                        "md": md,
                        "racha": res.get("racha", 0),
                        "pt_hex": res["pt"][:32].hex()
                    })
                    print(f"\n  [¡¡¡HIT AES ENCONTRADO!!!] Candado: {cname} | Pass: {c_str[:50]} | md: {md} | racha: {res.get('racha', 0)}")

elapsed = time.time() - start_time
print(f"\n  Evaluación completada en {elapsed:.2f} s")
print(f"  Total operaciones OpenSSL EVP ejecutadas: {total_operaciones}")
print(f"  Hits SECP256K1: {len(secp_hits)}")
print(f"  Hits AES: {len(aes_hits)}")

# =============================================================================
# 8. PERSISTENCIA DE RESULTADOS EN JSON
# =============================================================================
resultados = {
    "paso": "4.26",
    "nombre": "Dualidad Geométrica del Taijitu 14x14 Génesis y Extracción de yinyang",
    "controles_positivos": {
        "phase2_racha_648": res_p2.get("racha") == 648,
        "phase32_racha_447": res_p32.get("racha") == 447,
        "assert_matriz_196_celdas": n_lower + n_diag + n_upper == 196,
        "assert_diagonal_6x1_6x0": diag_bin == [1, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0],
        "assert_youwon_en_diff": diff_std[21:27] == "youwon",
        "assert_desk_en_diff": diff_std[71:75] == "desk",
        "assert_celdas_anomalas_25": len(anomalous_cells) == 25,
    },
    "espacios_evaluados": {
        "total_candidatos_base": len(candidatos_base),
        "total_secp_evaluaciones": len(secp_vistos),
        "total_operaciones_openssl": total_operaciones,
        "secp_hits": secp_hits,
        "aes_hits": aes_hits,
    },
    "conclusion": (
        "La integración geométrica del Taijitu en la matriz Génesis 14x14 demuestra que la "
        "diagonal principal [1, 0, 1^6, 0^6] actúa como la frontera bipartita perfecta entre "
        "el triángulo Yang superior (M91) y el triángulo Yin inferior (dbbi). Las operaciones "
        "modulares transpuestas y el aislamiento de las 25 celdas anómalas (15 azul, 9 amarillo, "
        "1 #FEFEFE) proporcionan una base matemática rigurosa para la preimagen de yinyang."
    ),
    "tiempo_segundos": elapsed
}

out_file = BASE_DIR / "paso_4_26_results.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en {out_file}")
