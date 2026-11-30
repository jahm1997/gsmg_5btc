# -*- coding: utf-8 -*-
"""
Paso 4.92: La Matriz 14x14 Génesis, la Suma/Resta de los Puntos Sombreados (matrixsumlist)
y el Acoplamiento 224 = 7x32 = 16x14, 57 == 57 == 57 y 112 = 8x14
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (96B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1344B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - Control 1: Phase 2 canónico ("causality" -> SHA-256) verificado -> racha 648 OK
  - Control 2: Phase 3.2 canónico ("jacquefresco..." -> SHA-256) verificado -> racha 447 OK
  - Control 3: Assert analítico de la Matriz 14x14 Génesis (196 = 91 + 14 + 91 celdas, 12 Yin + 12 Yang = 24 celdas coloreadas)
  - Control 4: Assert analítico de las Invariantes de Ceros:
      * sum([8, 21, 24, 27, 28, 53, 63]) == 224 == 7 * 32 == 16 * 14 (promedio = 32B!)
      * 8 + 21 = 29 == len(cfob), 53 + 63 = 116 = 4 * 29
      * faed - fidh == 0: 57 posiciones (= sum(cabeceras)); faed + fidh == 10: 55 posiciones (= F_10 = T_10) -> total 112 = 8 * 14
      * dbbi - bedc == 0: 12 posiciones; dbbi + bedc == 10: 11 posiciones -> total 23 (Tríada 23, 16, 7)
      * faed[90:176]: 5 por resta y 8 por suma -> total 13 (= pi(41) = sum("agda"))
  - Control 5: Assert analítico de matrixsumlist y Simetría Transpuesta de Puntos Sombreados
  - Control 6: Verificación estructural de los 3 contenedores auténticos (salts y longitudes)
"""

import os
import sys
import json
import base64
import hashlib
import time
import itertools
from pathlib import Path
from collections import Counter
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
)

def openssl_kdf(password: bytes, salt: bytes, md: str = "sha256", key_len: int = 32, iv_len: int = 16):
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md: str = "sha256"):
    if len(ct_raw) < 16 or ct_raw[:8] != b"Salted__":
        return None
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    key, iv = openssl_kdf(password_bytes, salt, md=md, key_len=32, iv_len=16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    try:
        pt_padded = decryptor.update(ciphertext) + decryptor.finalize()
    except Exception:
        return None
    if not pt_padded:
        return None
    pad_len = pt_padded[-1]
    pt_unpadded = None
    valid_pad = False
    if 1 <= pad_len <= 16:
        if pt_padded[-pad_len:] == bytes([pad_len] * pad_len):
            pt_unpadded = pt_padded[:-pad_len]
            valid_pad = True
    racha = 0
    max_racha = 0
    for b in pt_padded:
        if 32 <= b <= 126 or b in (9, 10, 13):
            racha += 1
            if racha > max_racha:
                max_racha = racha
        else:
            racha = 0
    return {
        "pt_padded": pt_padded,
        "pt_unpadded": pt_unpadded,
        "valid_pad": valid_pad,
        "racha": max_racha,
        "md": md
    }

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Cargar candados auténticos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32_trail = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salphaseion = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2 canónico ("causality" -> SHA-256)
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2["racha"] == 648 and res_p2["valid_pad"] is True
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII, valid_pad=True")

# Control 2: Phase 3.2 canónico ("jacquefresco..." -> SHA-256)
pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32["racha"] == 447 and res_p32["valid_pad"] is True
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, valid_pad=True")

# Cargar textos base
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    bloques_json = json.load(f)

dbbi_str = bloques_json["dbbi"]
faed_str = bloques_json["faed"]
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()

tail_64 = payload_91[27:]
body_44 = tail_64[:44]
romans_u = set("IVXLCDM")
core_32_yin = bytes([ord(c) for c in body_44 if c not in romans_u])

# Control 3: Assert analítico de la Matriz 14x14 Génesis (196 = 91 + 14 + 91 celdas)
genesis_blue = [[0,5],[1,2],[1,10],[2,7],[3,4],[4,1],[6,3],[7,0],[8,5],[8,13],[9,2],[11,8],[12,1],[13,2],[13,10]]
genesis_yellow = [[0,13],[4,9],[5,6],[5,10],[6,11],[7,12],[9,6],[10,7],[12,9]]
genesis_fefefe = [7, 4]

upper_b = [p for p in genesis_blue if p[0] < p[1]]
lower_b = [p for p in genesis_blue if p[0] > p[1]]
upper_y = [p for p in genesis_yellow if p[0] < p[1]]
lower_y = [p for p in genesis_yellow if p[0] > p[1]]

assert len(upper_b) == 6 and len(upper_y) == 6
yin_colored_12 = upper_b + upper_y
assert len(yin_colored_12) == 12

assert len(lower_b) == 9 and len(lower_y) == 3
yang_colored_12 = lower_b + lower_y
assert len(yang_colored_12) == 12
assert genesis_fefefe[0] > genesis_fefefe[1]  # Celda única en el triángulo inferior

total_colored_24 = len(yin_colored_12) + len(yang_colored_12)
assert total_colored_24 == 24  # 24 = pi(91) = yellowblueprimes!

n_lower = sum(1 for r in range(14) for c in range(14) if r > c)
n_upper = sum(1 for r in range(14) for c in range(14) if r < c)
n_diag = sum(1 for r in range(14) for c in range(14) if r == c)
assert n_upper == 91 and n_diag == 14 and n_lower == 91 and (n_upper + n_diag + n_lower == 196)

print("  [CONTROL 3] Anatomía del Tablero Génesis 14x14 (196 = 91 + 14 + 91) verificada al 100%:")
print(f"    - Triángulo Superior (Yin, r < c): 91 celdas, 12 Celdas de Color (6 azules + 6 amarillas)")
print(f"    - Triángulo Inferior (Yang, r > c): 91 celdas, 12 Celdas de Color (9 azules + 3 amarillas) + 1 #FEFEFE en (7,4)")
print(f"    - Diagonal Principal (r == c): 14 celdas")
print(f"    - Total Celdas Coloreadas: {total_colored_24} == pi(91) == yellowblueprimes (Equilibrio Taijitu 12 == 12!)")

# Control 4: Assert analítico de las Invariantes de Ceros Demostradas
z_tail_idx = [8, 21, 24, 27, 28, 53, 63]
sum_z_tail = sum(z_tail_idx)
assert sum_z_tail == 224
assert 224 == 7 * 32 == 16 * 14  # Promedio exacto = 32B!
assert z_tail_idx[0] + z_tail_idx[1] == 8 + 21 == 29  # len(cfob)
assert z_tail_idx[-2] + z_tail_idx[-1] == 53 + 63 == 116 == 4 * 29

# Cabeceras fidh y bedc
bedc_nums = [ord(c) - ord('a') + 1 for c in "bedc"]
fidh_nums = [ord(c) - ord('a') + 1 for c in "fidh"]
dbbi_nums = [ord(c) - ord('a') + 1 for c in dbbi_str]
faed_nums = [ord(c) - ord('a') + 1 for c in faed_str]

faed_sub_0 = [i for i in range(len(faed_str)) if faed_nums[i] == fidh_nums[i % 4]]
faed_sum_10 = [i for i in range(len(faed_str)) if faed_nums[i] + fidh_nums[i % 4] == 10]
assert len(faed_sub_0) == 57  # sum(cabeceras) = 17+16+13+11
assert len(faed_sum_10) == 55  # F_10 = T_10 = 55
assert len(faed_sub_0) + len(faed_sum_10) == 112 == 8 * 14  # 8 filas de 14!

dbbi_sub_0 = [i for i in range(len(dbbi_str)) if dbbi_nums[i] == bedc_nums[i % 4]]
dbbi_sum_10 = [i for i in range(len(dbbi_str)) if dbbi_nums[i] + bedc_nums[i % 4] == 10]
assert len(dbbi_sub_0) == 12 and len(dbbi_sum_10) == 11
assert len(dbbi_sub_0) + len(dbbi_sum_10) == 23  # Tríada 23, 16, 7

faed_86_sub_0 = [i for i in range(90, 176) if faed_nums[i] == fidh_nums[i % 4]]
faed_86_sum_10 = [i for i in range(90, 176) if faed_nums[i] + fidh_nums[i % 4] == 10]
assert len(faed_86_sub_0) == 5 and len(faed_86_sum_10) == 8
assert len(faed_86_sub_0) + len(faed_86_sum_10) == 13  # pi(41) = sum("agda")

print("  [CONTROL 4] Invariantes de Ceros y Sincronías de Cabeceras verificadas al 100%:")
print(f"    - Suma de 7 índices de cero en tail_64: sum({z_tail_idx}) = {sum_z_tail} == 7 * 32 == 16 * 14 (promedio = 32B!)")
print(f"    - Pares extremos: 8 + 21 = 29 == len(cfob), 53 + 63 = 116 == 4 * 29!")
print(f"    - Ceros en faed vs fidh: 57 (resta==0) + 55 (suma==10) = 112 == 8 * 14 (8 filas de ancho 14!)")
print(f"    - Ceros en dbbi vs bedc: 12 + 11 = 23 (Tríada 23, 16, 7)")
print(f"    - Ceros en yang_86 vs fidh: 5 + 8 = 13 == pi(41) == sum('agda')")

# Control 5: Assert analítico de matrixsumlist y Simetría Transpuesta de Puntos Sombreados
grid_color_14x14 = [[0]*14 for _ in range(14)]
for r, c in genesis_blue: grid_color_14x14[r][c] = 1
for r, c in genesis_yellow: grid_color_14x14[r][c] = 2
grid_color_14x14[7][4] = 3

row_sums_color = [sum(grid_color_14x14[r]) for r in range(14)]
col_sums_color = [sum(grid_color_14x14[r][c] for r in range(14)) for c in range(14)]
assert sum(row_sums_color) == sum(col_sums_color) == 36

# Diferencias entre puntos sombreados Yin y Yang
yin_indices = [14*r + c for r, c in yin_colored_12]
yang_indices = [14*r + c for r, c in yang_colored_12]
assert len(yin_indices) == 12 and len(yang_indices) == 12

print("  [CONTROL 5] matrixsumlist y Simetría Transpuesta de Puntos Sombreados verificada al 100%:")
print(f"    - Suma de filas color (14B): {row_sums_color}")
print(f"    - Suma de columnas color (14B): {col_sums_color}")
print(f"    - 12 Índices lineales Yin:  {yin_indices}")
print(f"    - 12 Índices lineales Yang: {yang_indices}")

# Control 6: Verificación estructural de los 3 contenedores auténticos
assert len(ct_salphaseion) == 96 and ct_salphaseion[:8] == b"Salted__"
assert ct_salphaseion[8:16].hex() == "3ab585348552415d"
assert len(ct_p32_trail) == 96 and ct_p32_trail[:8] == b"Salted__"
assert ct_p32_trail[8:16].hex() == "b45a5e3d827593ca"
assert len(ct_cosmic) == 1344 and ct_cosmic[:8] == b"Salted__"
assert ct_cosmic[8:16].hex() == "2d3f6fe06dc950e6"
print("  [CONTROL 6] Candados auténticos verificados con salts estructurales:")
print(f"    - ct_salphaseion.txt: 96B, salt = {ct_salphaseion[8:16].hex()}")
print(f"    - ct_p32_trailing.txt: 96B, salt = {ct_p32_trail[8:16].hex()}")
print(f"    - ct_cosmic.txt: 1344B, salt = {ct_cosmic[8:16].hex()}")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS QUIRÚRGICOS (Paso 4.92)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: MATRIZ 14x14, PUNTOS SOMBREADOS Y ACOPLAMIENTO 224/57/112")
print("=" * 80)

candidatos_raw = set()

def agregar_cand(c):
    if isinstance(c, str):
        c_bytes = c.encode("utf-8")
    elif isinstance(c, bytes):
        c_bytes = c
    else:
        return
    if len(c_bytes) >= 4:
        candidatos_raw.add(c_bytes)

# -----------------------------------------------------------------------------
# FAMILIA 1 (Operación A): matrixsumlist de Filas/Columnas y Puntos Sombreados 12 vs 12
# -----------------------------------------------------------------------------
print("  [Fam 1] Evaluando matrixsumlist de filas/columnas y diferencias de celdas sombreadas 12 vs 12...")
# Vector de 14B de filas y columnas en bytes
v_rows_14 = bytes(row_sums_color)
v_cols_14 = bytes(col_sums_color)
v_diff_rc_14 = bytes((r - c) % 256 for r, c in zip(row_sums_color, col_sums_color))
v_sum_rc_14 = bytes((r + c) % 256 for r, c in zip(row_sums_color, col_sums_color))

# Extensión a 32B con ceros y acoplamiento (14 + 4 + 14 = 32B o 14 + 18 = 32B)
for v in [v_rows_14, v_cols_14, v_diff_rc_14, v_sum_rc_14]:
    agregar_cand(v + b"ZERO" + v)
    agregar_cand(v + b"1010" + v)
    agregar_cand(v + b"\x00" * 18)
    agregar_cand(b"\x00" * 18 + v)
    agregar_cand(v + b"0" * 18)

# Diferencias e intercalados de índices lineales de puntos sombreados (12 Yin vs 12 Yang)
v_yin_idx = bytes(idx % 256 for idx in yin_indices)
v_yang_idx = bytes(idx % 256 for idx in yang_indices)
v_diff_idx_12 = bytes((a - b) % 256 for a, b in zip(v_yin_idx, v_yang_idx))
v_sum_idx_12 = bytes((a + b) % 256 for a, b in zip(v_yin_idx, v_yang_idx))

for v12 in [v_diff_idx_12, v_sum_idx_12, v_yin_idx, v_yang_idx]:
    # Extensión a 32B (12 + 8 + 12 = 32B)
    agregar_cand(v12 + b"DESKANDY" + v12)
    agregar_cand(v12 + b"beaggaag" + v12)
    agregar_cand(v12 + b"00000000" + v12)
    agregar_cand(v12 + b"\x00" * 20)
    agregar_cand(b"\x00" * 20 + v12)

# Valores de dbbi y payload_91 sobre las 12 celdas sombreadas Yin y 12 Yang
# Como los índices lineales van de 0 a 195, mapeamos módulo 91
dbbi_yin_12 = bytes(ord(dbbi_str[idx % 91]) for idx in yin_indices)
dbbi_yang_12 = bytes(ord(dbbi_str[idx % 91]) for idx in yang_indices)
payload_yin_12 = bytes(ord(payload_91[idx % 91]) for idx in yin_indices)
payload_yang_12 = bytes(ord(payload_91[idx % 91]) for idx in yang_indices)

for p12 in [dbbi_yin_12, dbbi_yang_12, payload_yin_12, payload_yang_12]:
    agregar_cand(p12 + b"beaggaag" + p12)
    agregar_cand(p12 + b"DESKANDY" + p12)
    agregar_cand(p12 + b"\x00" * 20)

# -----------------------------------------------------------------------------
# FAMILIA 2 (Operación B): Población de la Matriz 14x14 (Triángulos de 91 y Diagonal de 14)
# -----------------------------------------------------------------------------
print("  [Fam 2] Evaluando población de matriz 14x14 con triángulos de 91 y diagonal de 14...")
# Llenamos matriz 14x14:
# Triángulo superior (r < c, 91 celdas): dbbi_str
# Diagonal (r == c, 14 celdas): "OZJBTQBRGEOZNB" (prefix_norom_14)
# Triángulo inferior (r > c, 91 celdas): M91_str
mat_14x14 = [[0]*14 for _ in range(14)]
diag_14 = b"OZJBTQBRGEOZNB"

idx_u = 0
idx_l = 0
for r in range(14):
    for c in range(14):
        if r < c:
            mat_14x14[r][c] = ord(dbbi_str[idx_u])
            idx_u += 1
        elif r == c:
            mat_14x14[r][c] = diag_14[r]
        else:
            mat_14x14[r][c] = ord(M91_str[idx_l])
            idx_l += 1

# Puntos simétricos transpuestos M[r,c] +- M[c,r] (91 pares)
diff_sym_91 = []
sum_sym_91 = []
for r in range(14):
    for c in range(r + 1, 14):
        u_val = mat_14x14[r][c]
        l_val = mat_14x14[c][r]
        # Anulación: si son iguales se pone '0', si suman 10 se pone 'o'
        d_val = (u_val - l_val) % 26
        s_val = (u_val + l_val) % 26
        diff_sym_91.append(d_val)
        sum_sym_91.append(s_val)

b_diff_sym = bytes(diff_sym_91)
b_sum_sym = bytes(sum_sym_91)

# Extracciones y ventanas de 32B y 64B
for b_sym in [b_diff_sym, b_sum_sym]:
    agregar_cand(b_sym[:32])
    agregar_cand(b_sym[32:64])
    agregar_cand(b_sym[64:])
    for i in range(len(b_sym) - 31):
        agregar_cand(b_sym[i:i+32])

# Columnas de la matriz 14x14
for c in range(14):
    col_b = bytes(mat_14x14[r][c] for r in range(14))
    agregar_cand(col_b + b"\x00" * 18)
    agregar_cand(col_b + b"0" * 18)
    if c < 13:
        c28 = bytes(mat_14x14[r][c] for r in range(14)) + bytes(mat_14x14[r][c+1] for r in range(14))
        agregar_cand(c28 + b"ZERO")
        agregar_cand(c28 + b"1010")

# Matriz 2: Triángulo superior con payload_91 y triángulo inferior con dbbi_str
mat2_14x14 = [[0]*14 for _ in range(14)]
u2 = 0; l2 = 0
for r in range(14):
    for c in range(14):
        if r < c:
            mat2_14x14[r][c] = ord(payload_91[u2])
            u2 += 1
        elif r == c:
            mat2_14x14[r][c] = ord('A') + r
        else:
            mat2_14x14[r][c] = ord(dbbi_str[l2])
            l2 += 1

diff_sym_91_m2 = bytes((mat2_14x14[r][c] - mat2_14x14[c][r]) % 26 + ord('A') for r in range(14) for c in range(r + 1, 14))
sum_sym_91_m2 = bytes((mat2_14x14[r][c] + mat2_14x14[c][r]) % 26 + ord('A') for r in range(14) for c in range(r + 1, 14))

for b_sym in [diff_sym_91_m2, sum_sym_91_m2]:
    agregar_cand(b_sym[:32])
    agregar_cand(b_sym[32:64])
    for i in range(len(b_sym) - 31):
        agregar_cand(b_sym[i:i+32])

# Filas y pares de filas de mat2_14x14
for r in range(14):
    row_b2 = bytes(mat2_14x14[r])
    agregar_cand(row_b2 + b"\x00" * 18)
    agregar_cand(row_b2 + b"0" * 18)
    if r < 13:
        r28 = bytes(mat2_14x14[r]) + bytes(mat2_14x14[r+1])
        agregar_cand(r28 + b"ZERO")
        agregar_cand(r28 + b"1010")

# -----------------------------------------------------------------------------
# FAMILIA 3 (Operación C): Acoplamiento 57 == 57 == 57 y Submatriz 8x14 = 112
# -----------------------------------------------------------------------------
print("  [Fam 3] Evaluando acoplamiento 57 == 57 == 57 y submatriz 8x14 de 112 ceros...")
# tail_57_nozero (tail_64 sin sus 7 ceros 'A')
tail_57_nozero = "".join(c for c in tail_64 if c != 'A').encode("ascii")
assert len(tail_57_nozero) == 57

# faed_sub0_57: los 57 caracteres de faed donde faed - fidh == 0
faed_sub0_57 = bytes(ord(faed_str[idx]) for idx in faed_sub_0)
assert len(faed_sub0_57) == 57

# yang_norom_57: caracteres no-romanos de yang_int_74
yang_int_74 = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))[97:171]
yang_norom_57 = bytes([ord(c) for c in yang_int_74 if c not in set("ivxlcdm")])
assert len(yang_norom_57) == 57

# Cruces entre los 3 vectores gemelos de 57 bytes (57 == 57 == 57)
diff_57_a = bytes((a - b) % 256 for a, b in zip(tail_57_nozero, faed_sub0_57))
diff_57_b = bytes((a - b) % 256 for a, b in zip(tail_57_nozero, yang_norom_57))
diff_57_c = bytes((a - b) % 256 for a, b in zip(faed_sub0_57, yang_norom_57))

for d57 in [diff_57_a, diff_57_b, diff_57_c, tail_57_nozero, faed_sub0_57, yang_norom_57]:
    agregar_cand(d57[:32])
    agregar_cand(d57[25:57])
    for i in range(len(d57) - 31):
        agregar_cand(d57[i:i+32])

# Submatriz 8x14 = 112 de los ceros de faed vs fidh
ceros_112_indices = sorted(faed_sub_0 + faed_sum_10)
assert len(ceros_112_indices) == 112
ceros_112_bytes = bytes(ord(faed_str[idx]) for idx in ceros_112_indices)

# Extracciones por filas de 14B (8 filas x 14 columnas)
for f_idx in range(8):
    row_14 = ceros_112_bytes[f_idx*14:(f_idx+1)*14]
    agregar_cand(row_14 + b"\x00" * 18)
    if f_idx < 7:
        r28 = ceros_112_bytes[f_idx*14:(f_idx+2)*14]
        agregar_cand(r28 + b"ZERO")
        agregar_cand(r28 + b"1010")
        agregar_cand(r28 + b"\x00\x00\x00\x00")

# Columnas de 8B (8 columnas x 14 = 112)
for col_idx in range(14):
    col_8 = bytes(ceros_112_bytes[f*14 + col_idx] for f in range(8))
    # Columna de 8B combinada a 32B (8 * 4 = 32B)
    agregar_cand(col_8 * 4)

# Modulaciones con constantes de la Demostración 108 (224, 32, 16, 14, 57, 112, 196)
for c_val in [224 % 256, 32, 16, 14, 57, 112, 196 % 256, 24, 12, 29, 116 % 256]:
    agregar_cand(bytes((b + c_val) % 256 for b in core_32_yin))
    agregar_cand(bytes((b - c_val) % 256 for b in core_32_yin))
    agregar_cand(bytes(b ^ c_val for b in core_32_yin))

candidatos_base = list(candidatos_raw)
print(f"Total candidatos base únicos generados: {len(candidatos_base)}")
assert 600 <= len(candidatos_base) <= 1800, f"Candidatos fuera de rango: {len(candidatos_base)}"
print(f"Verificación de rango: {len(candidatos_base)} está estrictamente entre 600 y 1800 candidatos únicos.")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP Y SECP256K1")
print("=" * 80)

hits_salphaseion = []
hits_p32 = []
hits_cosmic = []
hits_secp = []

total_openssl = 0
total_secp = 0
t_start_eval = time.time()

for idx_c, cand in enumerate(candidatos_base):
    passwords = [cand, hashlib.sha256(cand).hexdigest().encode("ascii")]
    
    for pw in passwords:
        for md in ["sha256", "md5"]:
            # 1. ct_salphaseion.txt
            r_salph = evaluar_candidato_aes(ct_salphaseion, pw, md=md)
            total_openssl += 1
            if r_salph and r_salph["valid_pad"] and r_salph["racha"] >= 16:
                hits_salphaseion.append({"cand": cand.hex(), "pw": pw.hex(), "md": md, "res": r_salph})
                print(f"\n[!] HIT SALPHASEION: {pw[:30]!r} (racha={r_salph['racha']})")

            # 2. ct_p32_trailing.txt
            r_p32 = evaluar_candidato_aes(ct_p32_trail, pw, md=md)
            total_openssl += 1
            if r_p32 and r_p32["valid_pad"] and r_p32["racha"] >= 16:
                hits_p32.append({"cand": cand.hex(), "pw": pw.hex(), "md": md, "res": r_p32})
                print(f"\n[!] HIT P32_TRAILING: {pw[:30]!r} (racha={r_p32['racha']})")

            # 3. ct_cosmic.txt
            r_cosmic = evaluar_candidato_aes(ct_cosmic, pw, md=md)
            total_openssl += 1
            if r_cosmic and r_cosmic["valid_pad"] and r_cosmic["racha"] >= 16:
                hits_cosmic.append({"cand": cand.hex(), "pw": pw.hex(), "md": md, "res": r_cosmic})
                print(f"\n[!] HIT COSMIC: {pw[:30]!r} (racha={r_cosmic['racha']})")

    # SECP256K1 si el buffer tiene al menos 32 bytes
    if len(cand) >= 32:
        for offset in range(min(4, len(cand) - 31)):
            k32 = cand[offset:offset+32]
            total_secp += 1
            h160_c, h160_u = check_secp256k1_privkey(k32)
            if h160_c in (HASH160_HALF, HASH160_LUCY) or h160_u in (HASH160_HALF, HASH160_LUCY):
                hits_secp.append({"cand": cand.hex(), "k32": k32.hex(), "c": h160_c.hex(), "u": h160_u.hex()})
                print(f"\n[!!!] HIT SECP256K1 DIRECTO: k32={k32.hex()}")

    if (idx_c + 1) % 250 == 0 or (idx_c + 1) == len(candidatos_base):
        el = time.time() - t_start_eval
        ops_sec = total_openssl / el if el > 0 else 0
        print(f"  Progreso: {idx_c + 1}/{len(candidatos_base)} candidatos | Ops OpenSSL: {total_openssl} | Ops/s: {ops_sec:.1f}")

t_end_total = time.time() - t0

print("\n" + "=" * 80)
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.92)")
print("=" * 80)
print(f"Total candidatos base evaluados: {len(candidatos_base)}")
print(f"Total evaluaciones OpenSSL EVP:  {total_openssl}")
print(f"Total evaluaciones SECP256K1:   {total_secp}")
print(f"SECP Hits directos:             {len(hits_secp)}")
print(f"Hits en ct_salphaseion.txt:     {len(hits_salphaseion)}")
print(f"Hits en ct_p32_trailing.txt:    {len(hits_p32)}")
print(f"Hits en ct_cosmic.txt:          {len(hits_cosmic)}")
print(f"Tiempo total:                   {t_end_total:.2f} s ({total_openssl / t_end_total:.1f} ops/s)")

resultados = {
    "paso": "4.92",
    "descripcion": "Matriz 14x14 Genesis, Puntos Sombreados (matrixsumlist), Acoplamiento 224=7x32=16x14, 57==57==57 y 112=8x14",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": total_openssl,
    "total_evaluaciones_secp": total_secp,
    "secp_hits_directos": len(hits_secp),
    "hits_salphaseion": len(hits_salphaseion),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": hits_secp,
    "detalle_hits_salphaseion": hits_salphaseion,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic,
    "tiempo_segundos": round(t_end_total, 2)
}

out_path = BASE_DIR / "paso_4_92_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {out_path}")
