# -*- coding: utf-8 -*-
"""
Paso 4.93: Colisión 1,650 == MDCL == sum_rom("dlcm") en Puntos Sombreados de Yang,
Suma de Yin 690 == 30 * 23, Equilibrio Centro-Simétrico 2,340 = 12 * 195,
Resta 960 = 30 * 32B, y Step-Walk de 14 Pasos (Suma 36) sobre tail_64 c22
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (96B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1344B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - Control 1: Phase 2 canónico ("causality" -> SHA-256) verificado -> racha 648 OK
  - Control 2: Phase 3.2 canónico ("jacquefresco..." -> SHA-256) verificado -> racha 447 OK
  - Control 3: Assert analítico de la Colisión 1,650 == "MDCL" == sum_rom("dlcm") en Yang_12 (456 + 1194 = 1650)
  - Control 4: Assert analítico de la Suma de Yin_12 (251 + 439 = 690 = 30 * 23, 1-based 702 = 27 * 26)
      * pi(439) == 85 == sum_cdi(dbbi) == 85 celdas blancas #FFFFFF
      * Suma Yang + Yin: 1650 + 690 = 2340 == 12 * 195 (promedio centro-simétrico de 195!)
      * Resta Yang - Yin: 1650 - 690 = 960 == 15 * 64 == 30 * 32B == 60 * 16B!
  - Control 5: Assert analítico de Índices Triangulares (u_indices suman 500 == 'D') y Step-Walk de 14 Pasos (Suma 36)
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

# Control 3: Assert analítico de la Colisión 1,650 == "MDCL" en Yang_12
yang_yellow_3 = [132, 147, 177]
yang_blue_9 = [57, 87, 98, 117, 128, 162, 169, 184, 192]
yang_12_lin = sorted(yang_yellow_3 + yang_blue_9)

sum_yang_yellow = sum(yang_yellow_3)
sum_yang_blue = sum(yang_blue_9)
sum_yang_12 = sum(yang_12_lin)

assert sum_yang_yellow == 456
assert 456 == 8 * 57 == 24 * 19  # 57 = sum(cabeceras), 24 = pi(91), 19 = romanos!
assert sum_yang_blue == 1194 == 6 * 199
assert sum_yang_12 == 1650  # 1650 == MDCL == sum_rom("dlcm")!

print("  [CONTROL 3] Colisión 1,650 == MDCL == sum_rom('dlcm') en Puntos Sombreados de Yang verificada al 100%:")
print(f"    - 3 Puntos Amarillos Yang ({yang_yellow_3}): suma = {sum_yang_yellow} == 8 * 57 == 24 * 19!")
print(f"    - 9 Puntos Azules Yang ({yang_blue_9}):    suma = {sum_yang_blue} == 6 * 199")
print(f"    - Total 12 Puntos Sombreados Yang:         suma = {sum_yang_12} == 1,650 == MDCL == sum_rom('dlcm')!")

# Control 4: Assert analítico de la Suma de Yin_12 (690 = 30 * 23, 1-based 702 = 27 * 26)
yin_blue_6 = [5, 16, 24, 35, 46, 125]
yin_yellow_6 = [13, 65, 76, 80, 95, 110]
yin_12_lin = sorted(yin_blue_6 + yin_yellow_6)

sum_yin_blue = sum(yin_blue_6)
sum_yin_yellow = sum(yin_yellow_6)
sum_yin_12 = sum(yin_12_lin)

assert sum_yin_blue == 251  # 54.º número primo
assert sum_yin_yellow == 439  # 85.º número primo (pi(439) = 85 == sum_cdi(dbbi) == 85 celdas blancas #FFFFFF!)

def is_prime(n):
    if n < 2: return False
    for p in range(2, int(n**0.5) + 1):
        if n % p == 0: return False
    return True

primes_up_to_439 = [p for p in range(2, 440) if is_prime(p)]
assert len(primes_up_to_439) == 85

assert sum_yin_12 == 690 == 30 * 23  # Tríada 23, 16, 7!
assert sum_yin_12 + 12 == 702 == 27 * 26  # 27 = pivote dbbi_64, 26 = letras payload_91!

# Suma y Resta Global Yang vs Yin
sum_global_yang_yin = sum_yang_12 + sum_yin_12
diff_global_yang_yin = sum_yang_12 - sum_yin_12

assert sum_global_yang_yin == 2340 == 12 * 195  # Promedio centro-simétrico de 195 por par!
assert diff_global_yang_yin == 960 == 15 * 64 == 30 * 32 == 60 * 16

print("  [CONTROL 4] Aritmética de Yin_12, Suma Centro-Simétrica (2,340) y Resta (960) verificada al 100%:")
print(f"    - 6 Puntos Azules Yin ({yin_blue_6}):     suma = {sum_yin_blue} (54.º primo)")
print(f"    - 6 Puntos Amarillos Yin ({yin_yellow_6}): suma = {sum_yin_yellow} (85.º primo, pi(439) = 85 == sum_cdi(dbbi)!)")
print(f"    - Total 12 Puntos Yin (0-based):          suma = {sum_yin_12} == 30 * 23 (Tríada 23!)")
print(f"    - Total 12 Puntos Yin (1-based):          suma = {sum_yin_12 + 12} == 702 == 27 * 26 (pivote 27 * 26 letras)!")
print(f"    - Suma Yang + Yin:                        {sum_yang_12} + {sum_yin_12} = {sum_global_yang_yin} == 12 * 195 (centro-simetría!)")
print(f"    - Resta Yang - Yin:                       {sum_yang_12} - {sum_yin_12} = {diff_global_yang_yin} == 15 * 64 == 30 * 32B!")

# Control 5: Assert analítico de Índices Triangulares (u_indices suman 500 == 'D') y Step-Walk de 14 Pasos
def upper_tri_idx(r, c):
    idx = 0
    for row in range(r):
        idx += (14 - 1 - row)
    idx += (c - r - 1)
    return idx

def lower_tri_idx(r, c):
    idx = 0
    for row in range(r):
        idx += row
    idx += c
    return idx

# Coordenadas (r, c)
yin_coords = [(idx // 14, idx % 14) for idx in yin_12_lin]
yang_coords = [(idx // 14, idx % 14) for idx in yang_12_lin]

u_indices = [upper_tri_idx(r, c) for r, c in yin_coords]
v_indices = [lower_tri_idx(r, c) for r, c in yang_coords]

assert sum(u_indices) == 500  # 500 == 'D' en numeración romana!
assert sum(v_indices) == 584 == 8 * 73

# Step-walk de 14 pasos de row_sums_14 y col_sums_14 sobre tail_64 Celda 2,2 (36 chars)
cdi_set = set("cdi")
c22_chars = "".join(t for r, t in zip(dbbi_str[27:], tail_64) if r not in cdi_set and t not in romans_u)
assert len(c22_chars) == 36

row_sums_14 = [3, 2, 1, 1, 3, 4, 3, 6, 2, 3, 2, 1, 3, 2]
col_sums_14 = [1, 2, 3, 1, 4, 2, 4, 3, 1, 4, 4, 2, 2, 3]
assert sum(row_sums_14) == sum(col_sums_14) == 36

idx_r = 0
ext_row = []
for step in row_sums_14:
    idx_r = (idx_r + step) % len(c22_chars)
    ext_row.append(c22_chars[idx_r])
ext_row_14 = "".join(ext_row)

idx_c = 0
ext_col = []
for step in col_sums_14:
    idx_c = (idx_c + step) % len(c22_chars)
    ext_col.append(c22_chars[idx_c])
ext_col_14 = "".join(ext_col)

assert len(ext_row_14) == 14 and ext_row_14 == "GNAGUBFENBJQGP"
assert len(ext_col_14) == 14 and ext_col_14 == "KGAGNAFBUNAQSP"

print("  [CONTROL 5] Índices Triangulares (u_indices = 500 = 'D') y Step-Walk (14B) verificados al 100%:")
print(f"    - Índices Triangulares Yin (u_indices): {u_indices} -> suma = {sum(u_indices)} == 500 == 'D'!")
print(f"    - Índices Triangulares Yang (v_indices): {v_indices} -> suma = {sum(v_indices)} == 584 == 8 * 73")
print(f"    - Step-walk row_sums (14B): {ext_row_14} (ancho Génesis 14!)")
print(f"    - Step-walk col_sums (14B): {ext_col_14} (ancho Génesis 14!)")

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
# 2. CONSTRUCCIÓN DE CANDIDATOS QUIRÚRGICOS (Paso 4.93)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: COLISIÓN 1650, MATRIZ TRIANGULAR Y STEP-WALK 14B")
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

# Cadenas extraídas en los 12 puntos triangulares
dbbi_u = bytes(ord(dbbi_str[i]) for i in u_indices)
dbbi_v = bytes(ord(dbbi_str[i]) for i in v_indices)
m91_u = bytes(ord(M91_str[i]) for i in u_indices)
m91_v = bytes(ord(M91_str[i]) for i in v_indices)
pay_u = bytes(ord(payload_91[i]) for i in u_indices)
pay_v = bytes(ord(payload_91[i]) for i in v_indices)

# FAMILIA 1: Suma y Resta Puntos Sombreados Yang_12 +- Yin_12
print("  [Fam 1] Evaluando suma y resta de puntos sombreados Yang_12 +- Yin_12...")
v_diff_lin = bytes((y - x) % 256 for y, x in zip(yang_12_lin, yin_12_lin))
v_sum_lin = bytes((y + x) % 256 for y, x in zip(yang_12_lin, yin_12_lin))
v_diff_u = bytes((v - u) % 256 for v, u in zip(v_indices, u_indices))
v_sum_u = bytes((v + u) % 256 for v, u in zip(v_indices, u_indices))

rom12_b44 = bytes([ord(c) for c in body_44 if c in romans_u])
assert len(rom12_b44) == 12

for v12 in [v_diff_lin, v_sum_lin, v_diff_u, v_sum_u]:
    agregar_cand(v12 + b"DESKANDY" + v12)
    agregar_cand(v12 + b"beaggaag" + v12)
    agregar_cand(v12 + b"00000000" + v12)
    agregar_cand(v12 + b"10101010" + v12)
    agregar_cand(bytes((r + d) % 26 + ord('A') for r, d in zip(rom12_b44, v12)) + b"beaggaag" + rom12_b44)

# FAMILIA 2: Extracción de 12 + 12 = 24 caracteres desde los Triángulos de 91 celdas
print("  [Fam 2] Evaluando combinaciones de cadenas extraídas (24B) y diferencias...")
pairs_12 = [(dbbi_u, dbbi_v), (m91_u, m91_v), (pay_u, pay_v), (dbbi_u, pay_v), (pay_u, dbbi_v)]
for p1, p2 in pairs_12:
    c24 = p1 + p2
    for pad in [b"DESKANDY", b"beaggaag", b"00000000", b"10101010", b"MDCL1650", b"dlcm1650"]:
        agregar_cand(c24 + pad)
        agregar_cand(pad + c24)
    # Diferencia / suma mod 26
    diff12 = bytes((a - b) % 26 + ord('A') for a, b in zip(p1, p2))
    sum12 = bytes((a + b) % 26 + ord('A') for a, b in zip(p1, p2))
    for d12 in [diff12, sum12]:
        for pad8 in [b"DESKANDY", b"beaggaag", b"00000000", b"10101010"]:
            agregar_cand(d12 + pad8 + d12)

# FAMILIA 3: Step-Walk de 14 Pasos y Modulaciones con Constantes (1650, 690, 702, 2340, 960)
print("  [Fam 3] Evaluando step-walk de 14B y modulaciones con constantes clave...")
v_row14 = ext_row_14.encode("ascii")
v_col14 = ext_col_14.encode("ascii")
v_yin14 = b"XCXDDVXDXDXCDL"
v_yang14 = b"ddxlxicxlividd"
v_pre14 = b"OZJBTQBRGEOZNB"

v14_all = [v_row14, v_col14, v_yin14, v_yang14, v_pre14]
for i in range(len(v14_all)):
    for j in range(len(v14_all)):
        if i != j:
            c28 = v14_all[i] + v14_all[j]
            for pad4 in [b"ZERO", b"1010", b"DESK", b"GOOD", b"\x00\x00\x00\x00", b"1650", b"0690", b"0702"]:
                agregar_cand(c28 + pad4)
                agregar_cand(pad4 + c28)

# Modulaciones con constantes de la Demostración 109
consts_109 = [1650 % 256, 690 % 256, 702 % 256, 2340 % 256, 960 % 256, 456 % 256, 439 % 256, 251, 500 % 256]
for c_val in consts_109:
    agregar_cand(bytes((b + c_val) % 256 for b in core_32_yin))
    agregar_cand(bytes((b - c_val) % 256 for b in core_32_yin))
    agregar_cand(bytes(b ^ c_val for b in core_32_yin))
    # Modulaciones sobre tail_64
    t64_mod = bytes((ord(c) + c_val) % 256 for c in tail_64)
    for k in range(len(t64_mod) - 31):
        agregar_cand(t64_mod[k:k+32])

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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.93)")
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
    "paso": "4.93",
    "descripcion": "Colision 1650==MDCL en Yang_12, Suma Yin_12 690==30*23, Simetria 2340=12*195, Resta 960=30*32, Step-Walk 14B",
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

out_path = BASE_DIR / "paso_4_93_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {out_path}")
