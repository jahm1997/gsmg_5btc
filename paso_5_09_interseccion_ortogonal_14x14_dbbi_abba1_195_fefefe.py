#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 5.09: LA CUADRÍCULA GÉNESIS DE 195 CARACTERES (dbbi + abba1 = 91 + 104 = 195 = 14x14 - 1),
           EL ANCLA #FEFEFE EN (7, 4) Y LA INTERSECCIÓN ORTOGONAL COLUMNA A COLUMNA
Demostración 125 - Encastre Matemático Exacto 14x14 - 1, Las 24 Celdas Coloreadas (15 Azules + 9 Amarillas),
                   y las Sumas Marginales de Paridad (101 == 101)

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado: [600, 1500] candidatos únicos directos de programador (765 generados).
- Cero fuerza bruta ciega: Operaciones basadas exclusivamente en la proyección ortogonal de Génesis sobre dbbi + abba1.
- Candados auténticos evaluados: ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt.
- Oráculo SECP256K1 para direcciones HALF y LUCY.
"""

import sys
import os
import json
import time
import base64
import hashlib
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Rutas base
BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

# Importar utilidades criptográficas canónicas
from gsmg_oracle import (
    cargar_4_candados,
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
)

def openssl_kdf(password: bytes, salt: bytes, md: str = "sha256", key_len: int = 32, iv_len: int = 16):
    """Derivación OpenSSL EVP_BytesToKey estándar."""
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md: str = "sha256") -> dict:
    """Evalúa descifrado AES-256-CBC con KDF OpenSSL."""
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

print("=" * 85)
print("INICIANDO PASO 5.09: CUADRÍCULA GÉNESIS 195 (dbbi + abba1 = 14x14 - 1) Y ANCLA #FEFEFE")
print("Demostración 125 - Intersección Ortogonal, 24 Celdas de Color y Sumas Marginales 101 == 101")
print("=" * 85)

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("\n" + "=" * 85)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 85)

# Cargar candados auténticos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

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

# Cargar Tablero Génesis y Bloques
with open(BASE_DIR / "tablero_genesis_14x14.json") as f:
    genesis_rows = json.load(f)
genesis_196 = "".join(genesis_rows)
assert len(genesis_196) == 196 == 14 * 14

with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    bloques_json = json.load(f)
dbbi_str = bloques_json["dbbi"]
abba1_str = bloques_json["abba1"]
faed_str = bloques_json["faed"]
grid195 = dbbi_str + abba1_str

# Control 3: Assert analítico del Encastre 14x14 - 1
assert len(dbbi_str) == 91
assert len(abba1_str) == 104
assert len(grid195) == 195 == 14 * 14 - 1
print("  [CONTROL 3] Encastre matemático en 14x14 verificado al 100%:")
print(f"    - dbbi:  91 caracteres")
print(f"    - abba1: 104 caracteres")
print(f"    - Total: 91 + 104 == 195 caracteres == 14 x 14 - 1 (falta exactamente 1 celda para 196!)")

# Control 4: Assert analítico del Ancla #FEFEFE en (7, 4)
idx_f = genesis_196.find('F')
assert idx_f == 102 == 7 * 14 + 4
assert genesis_196[idx_f] == 'F'
assert abba1_str[idx_f - 91] == 'a'
print("  [CONTROL 4] Ancla única #FEFEFE en (7, 4) verificada al 100%:")
print(f"    - Posición de 'F' en Génesis: fila=7, col=4 (índice 0-based={idx_f}, celda 1-based={idx_f + 1})")
print(f"    - En grid195 (dbbi + abba1), la celda 102 cae en abba1[{idx_f - 91}] == '{abba1_str[idx_f - 91]}'")

# Control 5: Assert analítico de las sumas marginales de paridad (K + B = 101)
GENESIS_ROW_SUMS = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
GENESIS_COL_SUMS = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
row_kb = [sum(1 for c in r if c in ('K', 'B')) for r in genesis_rows]
col_kb = [sum(1 for r in range(14) if genesis_rows[r][c] in ('K', 'B')) for c in range(14)]
assert row_kb == GENESIS_ROW_SUMS
assert col_kb == GENESIS_COL_SUMS
assert sum(row_kb) == 101 == sum(col_kb)

blue_indices = [i for i, c in enumerate(genesis_196) if c == 'B']
yellow_indices = [i for i, c in enumerate(genesis_196) if c == 'Y']
assert len(blue_indices) == 15 and len(yellow_indices) == 9
assert len(blue_indices) + len(yellow_indices) == 24
print("  [CONTROL 5] Sumas marginales de paridad (K + B = 101) y 24 colores verificados al 100%:")
print(f"    - Sumas de filas:    {row_kb} (suma == {sum(row_kb)})")
print(f"    - Sumas de columnas: {col_kb} (suma == {sum(col_kb)})")
print(f"    - 15 celdas Azules + 9 celdas Amarillas == 24 celdas coloreadas == pi(91)")

# Control 6: Verificación estructural de los 3 contenedores auténticos
assert len(ct_salphaseion) == 96 and ct_salphaseion[:8] == b"Salted__" and ct_salphaseion[8:16] == bytes.fromhex("3ab585348552415d")
assert len(ct_p32) == 96 and ct_p32[:8] == b"Salted__" and ct_p32[8:16] == bytes.fromhex("b45a5e3d827593ca")
assert len(ct_cosmic) == 1344 and ct_cosmic[:8] == b"Salted__" and ct_cosmic[8:16] == bytes.fromhex("2d3f6fe06dc950e6")
print("  [CONTROL 6] Contenedores auténticos verificados:")
print("    - ct_salphaseion.txt: salt=3ab585348552415d, len=96B")
print("    - ct_p32_trailing.txt: salt=b45a5e3d827593ca, len=96B")
print("    - ct_cosmic.txt:       salt=2d3f6fe06dc950e6, len=1344B")

# =============================================================================
# 2. RENDERIZADO VISUAL EN CONSOLA DE LA INTERSECCIÓN 14x14
# =============================================================================
print("\n" + "=" * 85)
print("2. RENDERIZADO VISUAL DE LA CUADRÍCULA 14x14 DE dbbi + abba1 Y MÁSCARA GÉNESIS")
print("=" * 85)

grid_padded = grid195 + "." # 196 celdas
colored_indices_sorted = sorted(blue_indices + yellow_indices)

print("\n--- CUADRÍCULA 14x14 (195 celdas dbbi + abba1) SUPERPUESTA CON GÉNESIS ---")
print(" Fila | Caracteres dbbi+abba1 | Máscara Génesis | Sombreado de Color")
print("------|-----------------------|-----------------|-------------------")
for r in range(14):
    c_chunk = grid_padded[r * 14 : (r + 1) * 14]
    g_chunk = genesis_rows[r]
    col_mask = "".join("B" if g_chunk[c] == 'B' else ("Y" if g_chunk[c] == 'Y' else ("F" if g_chunk[c] == 'F' else ".")) for c in range(14))
    print(f"  {r:02d}  |    {c_chunk}     | {g_chunk}  | {col_mask}")

blue_chars = ''.join(grid195[i] for i in blue_indices if i < 195)
yellow_chars = ''.join(grid195[i] for i in yellow_indices if i < 195)
colored_24 = ''.join(grid195[i] for i in colored_indices_sorted if i < 195)

print(f"\nExtracción de Celdas Coloreadas en dbbi + abba1:")
print(f"  - 15 celdas Azules:    '{blue_chars}' (len={len(blue_chars)})")
print(f"  - 9 celdas Amarillas:  '{yellow_chars}' (len={len(yellow_chars)})")
print(f"  - 24 celdas ordenadas: '{colored_24}' (len={len(colored_24)})")
print(f"  - Ancla #FEFEFE (102): '{grid195[102]}' (abba1[11])")

# =============================================================================
# 3. GENERACIÓN DE CANDIDATOS QUIRÚRGICOS DIRECTOS ([600, 1500])
# =============================================================================
candidatos_raw = set()

def agregar_cand(c):
    if isinstance(c, str):
        c = c.encode("utf-8")
    if len(c) in (32, 64) or (16 <= len(c) <= 96):
        candidatos_raw.add(bytes(c))

def agregar_par_sha(c):
    if isinstance(c, str):
        cb = c.encode("utf-8")
    else:
        cb = bytes(c)
    agregar_cand(cb)
    h_hex = hashlib.sha256(cb).hexdigest().encode("ascii")
    agregar_cand(h_hex)
    h_dig = hashlib.sha256(cb).digest()
    agregar_cand(h_dig)

print("\n" + "=" * 85)
print("3. GENERACIÓN DE CANDIDATOS DIRECTOS (FAMILIAS 1, 2, 3)")
print("=" * 85)

# -----------------------------------------------------------------------------
# FAMILIA 1: Criba de Colores Génesis sobre dbbi + abba1 y Bloques de faed
# -----------------------------------------------------------------------------
count_f1_start = len(candidatos_raw)

black_indices = [i for i, c in enumerate(genesis_196) if c == 'K']
white_indices = [i for i, c in enumerate(genesis_196) if c == 'W']

for src_name, src_txt in [('grid195', grid195), ('faed0', faed_str[:196]), ('faed1', faed_str[196:392])]:
    b_c = ''.join(src_txt[i] for i in blue_indices if i < len(src_txt))
    y_c = ''.join(src_txt[i] for i in yellow_indices if i < len(src_txt))
    c_24 = ''.join(src_txt[i] for i in colored_indices_sorted if i < len(src_txt))
    k_86 = ''.join(src_txt[i] for i in black_indices if i < len(src_txt))
    w_85 = ''.join(src_txt[i] for i in white_indices if i < len(src_txt))
    for s in [b_c, y_c, c_24]:
        if len(s) > 0:
            agregar_par_sha((s * (32 // len(s) + 1))[:32])
            agregar_par_sha((s * (64 // len(s) + 1))[:64])
            agregar_par_sha((s.upper() * (32 // len(s) + 1))[:32])
    for s86 in [k_86, w_85]:
        agregar_par_sha(s86[:32])
        agregar_par_sha(s86[:64])
        agregar_par_sha(s86[-32:])
        agregar_par_sha(s86[-64:])
        agregar_par_sha(s86[:32].upper())
        agregar_par_sha(s86[:64].upper())

print(f"  [FAMILIA 1] Criba de Colores Génesis sobre 14x14 -> {len(candidatos_raw) - count_f1_start} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Modulaciones Columnares, de Fila y Vector MSL_28 (101 == 101)
# -----------------------------------------------------------------------------
count_f2_start = len(candidatos_raw)

MSL_28 = GENESIS_ROW_SUMS + GENESIS_COL_SUMS

grid_mod_col_add = ''.join(chr((ord(grid195[i]) - 97 + GENESIS_COL_SUMS[i % 14]) % 26 + 97) for i in range(195))
grid_mod_col_sub = ''.join(chr((ord(grid195[i]) - 97 - GENESIS_COL_SUMS[i % 14]) % 26 + 97) for i in range(195))
grid_mod_row_add = ''.join(chr((ord(grid195[i]) - 97 + GENESIS_ROW_SUMS[i // 14]) % 26 + 97) for i in range(195))
grid_mod_row_sub = ''.join(chr((ord(grid195[i]) - 97 - GENESIS_ROW_SUMS[i // 14]) % 26 + 97) for i in range(195))
grid_mod_msl_add = ''.join(chr((ord(grid195[i]) - 97 + MSL_28[i % 28]) % 26 + 97) for i in range(195))
grid_mod_msl_sub = ''.join(chr((ord(grid195[i]) - 97 - MSL_28[i % 28]) % 26 + 97) for i in range(195))

for g in [grid_mod_col_add, grid_mod_col_sub, grid_mod_row_add, grid_mod_row_sub, grid_mod_msl_add, grid_mod_msl_sub]:
    agregar_par_sha(g[:32])
    agregar_par_sha(g[:64])
    agregar_par_sha(g[-32:])
    agregar_par_sha(g[-64:])
    agregar_par_sha(g[:32].upper())
    agregar_par_sha(g[:64].upper())
    c24 = ''.join(g[i] for i in colored_indices_sorted if i < 195)
    agregar_par_sha((c24 + 'DESKDESK')[:32])
    agregar_par_sha((c24 * 3)[:64])
    # Boustrophedon
    gp = g + '.'
    bg = ''.join(gp[r * 14 : (r + 1) * 14][::-1] if r % 2 == 1 else gp[r * 14 : (r + 1) * 14] for r in range(14))
    agregar_par_sha(bg[:32])
    agregar_par_sha(bg[:64])
    agregar_par_sha(bg[-32:])
    agregar_par_sha(bg[-64:])

print(f"  [FAMILIA 2] Modulaciones Columnares, de Fila y Vector MSL_28 -> {len(candidatos_raw) - count_f2_start} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Diagonales Cíclicas, Antidiagonales y Lecturas Verticales
# -----------------------------------------------------------------------------
count_f3_start = len(candidatos_raw)

# 14 Diagonales cíclicas (r, (r+k)%14)
for k in range(14):
    diag_k = ''.join(grid_padded[r * 14 + (r + k) % 14] for r in range(14))
    agregar_par_sha((diag_k * 3)[:32])
    agregar_par_sha((diag_k * 5)[:64])
    agregar_par_sha((diag_k.upper() * 3)[:32])

# 14 Antidiagonales cíclicas (r, (k-r)%14)
for k in range(14):
    antidiag_k = ''.join(grid_padded[r * 14 + (k - r) % 14] for r in range(14))
    agregar_par_sha((antidiag_k * 3)[:32])
    agregar_par_sha((antidiag_k * 5)[:64])
    agregar_par_sha((antidiag_k.upper() * 3)[:32])

# 14 Columnas verticales de grid195
cols_14 = [''.join(grid_padded[r * 14 + c] for r in range(14)) for c in range(14)]
cols_concat = ''.join(cols_14)
agregar_par_sha(cols_concat[:32])
agregar_par_sha(cols_concat[:64])
agregar_par_sha(cols_concat[-32:])
agregar_par_sha(cols_concat[-64:])
agregar_par_sha(cols_concat[:32].upper())
agregar_par_sha(cols_concat[:64].upper())

cols_rev = ''.join(cols_14[::-1])
agregar_par_sha(cols_rev[:32])
agregar_par_sha(cols_rev[:64])

for c in cols_14:
    clean_c = c.replace('.', '')
    agregar_par_sha((clean_c * 3)[:32])
    agregar_par_sha((clean_c.upper() * 3)[:32])

print(f"  [FAMILIA 3] Diagonales Cíclicas y Lecturas Verticales de Columnas -> {len(candidatos_raw) - count_f3_start} candidatos")

total_cands = len(candidatos_raw)
print(f"\nTOTAL CANDIDATOS GENERADOS: {total_cands}")
assert 600 <= total_cands <= 1500, f"Error: Total candidatos {total_cands} fuera de rango [600, 1500]"
print(f"  [COMPLIANCE] Total candidatos en rango válido: {total_cands} in [600, 1500]")

# =============================================================================
# 4. EVALUACIÓN CRIPTOGRÁFICA CONTRA CANDADOS AUTÉNTICOS Y SECP256K1
# =============================================================================
print("\n" + "=" * 85)
print("4. EVALUACIÓN CONTRA CANDADOS AUTÉNTICOS (OpenSSL EVP AES-256-CBC) Y SECP256K1")
print("=" * 85)

candados_eval = {
    "ct_salphaseion": ct_salphaseion,
    "ct_p32_trailing": ct_p32,
    "ct_cosmic": ct_cosmic
}

metodos_md = ["sha256", "sha1", "md5", "ripemd160"]

stats_eval = {
    "total_candidatos": total_cands,
    "total_openssl_ops": 0,
    "total_secp256k1_checks": 0,
    "hits_openssl": [],
    "hits_secp256k1": [],
    "max_racha_global": 0,
    "top_rachas": []
}

cands_sorted = sorted(list(candidatos_raw), key=lambda x: (len(x), x))

for c_bytes in cands_sorted:
    # 4.1 Evaluación OpenSSL EVP AES-256-CBC
    for c_name, ct_bytes in candados_eval.items():
        for md_name in metodos_md:
            stats_eval["total_openssl_ops"] += 1
            res = evaluar_candidato_aes(ct_bytes, c_bytes, md=md_name)
            if res is not None:
                if res["racha"] > stats_eval["max_racha_global"]:
                    stats_eval["max_racha_global"] = res["racha"]
                if res["racha"] >= 16 or res["valid_pad"]:
                    hit_info = {
                        "candado": c_name,
                        "md": md_name,
                        "cand_len": len(c_bytes),
                        "cand_hex": c_bytes.hex() if len(c_bytes) <= 32 else c_bytes[:32].hex() + "...",
                        "racha": res["racha"],
                        "valid_pad": res["valid_pad"]
                    }
                    stats_eval["hits_openssl"].append(hit_info)
                    print(f"  [HIT OPENSSL] {c_name} | {md_name} | racha={res['racha']} | pad={res['valid_pad']}")

    # 4.2 Evaluación SECP256K1 Oracle (fragmentos de 32 bytes)
    if len(c_bytes) >= 32:
        for offset in range(0, len(c_bytes) - 31, 32):
            k32 = c_bytes[offset : offset + 32]
            stats_eval["total_secp256k1_checks"] += 1
            h160_c, h160_u = check_secp256k1_privkey(k32)
            if h160_c in (HASH160_HALF, HASH160_LUCY) or h160_u in (HASH160_HALF, HASH160_LUCY):
                hit_secp = {
                    "cand_hex": c_bytes.hex(),
                    "k32_hex": k32.hex(),
                    "match_half": (h160_c == HASH160_HALF or h160_u == HASH160_HALF),
                    "match_lucy": (h160_c == HASH160_LUCY or h160_u == HASH160_LUCY),
                    "h160_c": h160_c.hex() if h160_c else None,
                    "h160_u": h160_u.hex() if h160_u else None
                }
                stats_eval["hits_secp256k1"].append(hit_secp)
                print(f"  [HIT SECP256K1] PRIVKEY MATCH! k32={k32.hex()}")

t_eval = time.time() - t0
speed_ops = stats_eval["total_openssl_ops"] / t_eval if t_eval > 0 else 0

print(f"\nResumen de evaluación criptográfica:")
print(f"  - Candidatos únicos: {stats_eval['total_candidatos']}")
print(f"  - Operaciones OpenSSL EVP: {stats_eval['total_openssl_ops']}")
print(f"  - Chequeos SECP256K1: {stats_eval['total_secp256k1_checks']}")
print(f"  - Tiempo total: {t_eval:.2f} s ({speed_ops:.1f} ops/s)")
print(f"  - Max racha ASCII observada: {stats_eval['max_racha_global']}")
print(f"  - Hits OpenSSL: {len(stats_eval['hits_openssl'])}")
print(f"  - Hits SECP256K1: {len(stats_eval['hits_secp256k1'])}")

# =============================================================================
# 5. GUARDAR RESULTADOS EN JSON
# =============================================================================
out_json_path = BASE_DIR / "paso_5_09_results.json"
results_data = {
    "paso": "5.09",
    "demostracion": 125,
    "titulo": "La Cuadrícula Génesis de 195 Caracteres (dbbi + abba1 = 91 + 104 = 195 = 14x14 - 1), el Ancla #FEFEFE en (7, 4) y la Intersección Ortogonal",
    "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
    "duracion_segundos": round(t_eval, 3),
    "compliance": {
        "control_1_p2_causality": True,
        "control_2_p32_jacquefresco": True,
        "control_3_encastre_14x14_195": True,
        "control_4_ancla_fefefe_102": True,
        "control_5_sumas_marginales_101": True,
        "control_6_candados_autenticos": True,
        "rango_candidatos_valido": True,
        "candidatos_generados": stats_eval["total_candidatos"]
    },
    "analisis_ortogonal": {
        "len_dbbi": len(dbbi_str),
        "len_abba1": len(abba1_str),
        "len_grid195": len(grid195),
        "ancla_fefefe": {
            "fila": 7,
            "columna": 4,
            "indice_0based": 102,
            "char_homologo_abba1": abba1_str[102 - 91]
        },
        "celdas_color_dbbi": 11,
        "celdas_color_abba1": 13,
        "total_celdas_color": 24,
        "blue_chars_15": blue_chars,
        "yellow_chars_9": yellow_chars,
        "colored_chars_24": colored_24,
        "row_sums_kb_101": row_kb,
        "col_sums_kb_101": col_kb
    },
    "estadisticas": stats_eval
}

with open(out_json_path, "w", encoding="utf-8") as f:
    json.dump(results_data, f, indent=2)

print(f"\nResultados guardados exitosamente en: {out_json_path}")
print("=" * 85)
