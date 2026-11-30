#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 5.07: EL MOSAICO EXACTO [8x8] || [8x5] = [8x13] (tail_64 + abba2 == abba1: 64 + 40 = 104)
           Y LA ESCALERA DIAGONAL DE tail_64 (IDEA VISUAL Y GEOMÉTRICA DE JAHM1997)
Demostración 123 - Rebote Neuronal Visual: Mosaico Celda a Celda, Biyección de Permutación en S_8,
                   Escalera Diagonal (0,0..1)="XC" a (5,4..7)="DESK" y Salto de Línea en (6, 13)

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado: [600, 1500] candidatos únicos directos de programador.
- Cero fuerza bruta ciega: Operaciones basadas exclusivamente en las geometrías de pantalla de jahm1997.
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
print("INICIANDO PASO 5.07: EL MOSAICO EXACTO [8x8] || [8x5] = [8x13] Y ESCALERA DIAGONAL")
print("Demostración 123 - tail_64 (64) + abba2 (40) == abba1 (104) y Biyección S_8 (Idea de jahm1997)")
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

# Cargar textos base
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    bloques_json = json.load(f)

dbbi_str = bloques_json["dbbi"]
faed_str = bloques_json["faed"]
abba1_str = bloques_json["abba1"]
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()

tail_64 = payload_91[27:]
body_44 = tail_64[:44]
romans_u = set("IVXLCDM")
rom_vals = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
core_32_yin = bytes([ord(c) for c in body_44 if c not in romans_u])
assert len(core_32_yin) == 32

agda_str = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
cfob_str = "cfoboaeeebfgoheeaefgbefboccfb"
cfob_L14 = cfob_str[:14]
cfob_R14 = cfob_str[15:29]
grid1_str = dbbi_str + agda_str + cfob_L14 + cfob_R14
abba2_str = "abbaabababbabbbaabbbabaaabbaabababbbaaba"

# Control 3: Assert analítico del Mosaico Exacto [8x8] || [8x5] = [8x13] (64 + 40 == 104)
assert len(tail_64) == 64 == 8 * 8
assert len(abba2_str) == 40 == 8 * 5
assert len(abba1_str) == 104 == 8 * 13
assert len(tail_64) + len(abba2_str) == len(abba1_str) == 104
print("  [CONTROL 3] Mosaico [8x8] || [8x5] == [8x13] verificado al 100%:")
print(f"    - tail_64: {len(tail_64)} caracteres == 8 filas x 8 columnas")
print(f"    - abba2:   {len(abba2_str)} caracteres == 8 filas x 5 columnas (o 5 filas x 8 bits = 'enter')")
print(f"    - abba1:   {len(abba1_str)} caracteres == 8 filas x 13 columnas == 8 filas x (8 + 5) columnas")
print(f"    - Suma exacta: 64 + 40 == 104 == len(abba1)")

# Control 4: Assert analítico de la Escalera Diagonal de tail_64 (8x8)
assert tail_64[0:2] == "XC"    # Fila 0, cols 0..1
assert tail_64[9:11] == "XD"   # Fila 1, cols 1..2
assert tail_64[18:20] == "VM"  # Fila 2, cols 2..3
assert tail_64[44:48] == "DESK"# Fila 5, cols 4..7
print("  [CONTROL 4] Escalera Diagonal de tail_64 (8x8) y bloque 'DESK' verificados:")
print(f"    - Fila 0 cols 0..1: '{tail_64[0:2]}' (pares romanos)")
print(f"    - Fila 1 cols 1..2: '{tail_64[9:11]}' (pares romanos)")
print(f"    - Fila 2 cols 2..3: '{tail_64[18:20]}' (pares romanos)")
print(f"    - Fila 5 cols 4..7: '{tail_64[44:48]}' ('DESK' ocupa exactamente la mitad derecha)")

# Control 5: Assert analítico del Salto de Línea del 1.er Cero de agda en Rejilla 1 (13x14)
assert grid1_str[6 * 14 + 13] == 'o'
assert agda_str[6] == 'o'
assert grid1_str[6 * 14 : 7 * 14] == "beeeabeagdafao"
print("  [CONTROL 5] Salto de línea del 1.er cero de agda en Rejilla 1 (13x14) verificado:")
print(f"    - Fila 06 de Rejilla 1: '{grid1_str[6*14:7*14]}' (7 chars dbbi + 7 chars agda)")
print(f"    - El primer 'o' de agda (agda[6]) cae exactamente en (Fila 6, Col 13), el borde derecho!")

# Control 6: Verificación estructural de los 3 contenedores auténticos
assert len(ct_salphaseion) == 96 and ct_salphaseion[:8] == b"Salted__" and ct_salphaseion[8:16] == bytes.fromhex("3ab585348552415d")
assert len(ct_p32) == 96 and ct_p32[:8] == b"Salted__" and ct_p32[8:16] == bytes.fromhex("b45a5e3d827593ca")
assert len(ct_cosmic) == 1344 and ct_cosmic[:8] == b"Salted__" and ct_cosmic[8:16] == bytes.fromhex("2d3f6fe06dc950e6")
print("  [CONTROL 6] Contenedores auténticos verificados:")
print("    - ct_salphaseion.txt: salt=3ab585348552415d, len=96B")
print("    - ct_p32_trailing.txt: salt=b45a5e3d827593ca, len=96B")
print("    - ct_cosmic.txt:       salt=2d3f6fe06dc950e6, len=1344B")

# =============================================================================
# 2. RENDERIZADO VISUAL EN CONSOLA DEL MOSAICO [8x8] || [8x5] = [8x13]
# =============================================================================
print("\n" + "=" * 85)
print("2. RENDERIZADO VISUAL DEL MOSAICO [8x8] || [8x5] = [8x13] (IDEA DE JAHM1997)")
print("=" * 85)

ascii_mosaic_normal = []
print("\n--- MOSAICO EXACTO: [8x8] tail_64 || [8x5] abba2 == [8x13] abba1 (64 + 40 = 104) ---")
print(" Fila | tail_64 (8x8) | abba2 (8x5) | tail_64 || abba2 (13) | abba1 (8x13)  | Match R5")
print("------|---------------|-------------|-----------------------|---------------|---------")
for r in range(8):
    t_r = tail_64[r * 8 : (r + 1) * 8]
    a2_r = abba2_str[r * 5 : (r + 1) * 5]
    comb = t_r + a2_r
    a1_r = abba1_str[r * 13 : (r + 1) * 13]
    m_r5 = (a2_r == a1_r[8:13])
    row_render = f"  {r:02d}  |   {t_r}    |    {a2_r}    |     {comb}     | {a1_r} | {m_r5}"
    ascii_mosaic_normal.append(row_render)
    print(row_render)

# Mosaico Invertido: tail_64[::-1] (8x8) || abba2[::-1] (8x5)
ascii_mosaic_rev = []
tail_64_rev = tail_64[::-1]
abba2_rev = abba2_str[::-1]
print("\n--- MOSAICO INVERTIDO: tail_64[::-1] (8x8) || abba2[::-1] (8x5) ('De atrás hacia delante') ---")
for r in range(8):
    t_r = tail_64_rev[r * 8 : (r + 1) * 8]
    a2_r = abba2_rev[r * 5 : (r + 1) * 5]
    comb = t_r + a2_r
    row_render = f"  Fila {r:02d}: {t_r} || {a2_r} -> {comb}"
    ascii_mosaic_rev.append(row_render)
    print(row_render)

# Biyección canónica en S_8: Pesos binarios de 5 bits de abba2
val_a2 = [int(abba2_str[r * 5 : (r + 1) * 5].replace('a', '0').replace('b', '1'), 2) for r in range(8)]
perm_a2_asc = sorted(range(8), key=lambda r: val_a2[r])
perm_a2_desc = sorted(range(8), key=lambda r: val_a2[r], reverse=True)

ascii_mosaic_reordered = []
print("\n--- MOSAICO REORDENADO POR PESO BINARIO DE 5 BITS DE abba2 (BIYECCIÓN EN S_8) ---")
print(f"  Valores binarios por fila: {val_a2} (¡Los 8 valores son estrictamente distintos!)")
print(f"  Permutación canónica sigma: {perm_a2_asc}")
print(f"  Valores ordenados: {[val_a2[r] for r in perm_a2_asc]}")
print(" Fila_orig | Peso (0..31) | tail_64 (8) | abba2 (5) | Reordenado (13)")
print("-----------|--------------|-------------|-----------|-----------------")
for idx, r in enumerate(perm_a2_asc):
    t_r = tail_64[r * 8 : (r + 1) * 8]
    a2_r = abba2_str[r * 5 : (r + 1) * 5]
    comb = t_r + a2_r
    row_render = f"    {r:02d}     |   val={val_a2[r]:02d}     |  {t_r}   |   {a2_r}   | {comb}"
    ascii_mosaic_reordered.append(row_render)
    print(row_render)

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
print("3. GENERACIÓN DE CANDIDATOS DE PROGRAMADOR (FAMILIAS 1, 2, 3)")
print("=" * 85)

# -----------------------------------------------------------------------------
# FAMILIA 1: Enmascaramiento Directo 8x8 de tail_64 por las Celdas de abba1
# -----------------------------------------------------------------------------
mask_left_8x8 = "".join(abba1_str[r * 13 : r * 13 + 8] for r in range(8))
mask_right_8x8 = "".join(abba1_str[r * 13 + 5 : (r + 1) * 13] for r in range(8))
mask_first_64 = abba1_str[:64]
mask_last_64 = abba1_str[40:104]
masks_fam1 = [mask_left_8x8, mask_right_8x8, mask_first_64, mask_last_64]

rows_t64 = [tail_64[r * 8 : (r + 1) * 8] for r in range(8)]
t64_rows_rev = "".join(rows_t64[::-1])
t64_trans = "".join(rows_t64[r][c] for c in range(8) for r in range(8))
t64_vars = [tail_64, tail_64[::-1], t64_rows_rev, t64_trans]

count_f1_start = len(candidatos_raw)
for t in t64_vars:
    for m in masks_fam1:
        # (i) Seleccionando donde abba1 == 'b' y donde abba1 == 'a'
        sel_b = "".join(t[i] for i in range(64) if m[i] == 'b')
        sel_a = "".join(t[i] for i in range(64) if m[i] == 'a')
        for s in (sel_b, sel_a):
            agregar_par_sha(s)
            agregar_par_sha(s.lower())
        # (ii) Desplazamiento +1/-1 mod 26 según 'b' / 'a'
        sh_pos = "".join(chr((ord(t[i]) - 65 + 1) % 26 + 65) if m[i] == 'b' else t[i] for i in range(64))
        sh_neg = "".join(chr((ord(t[i]) - 65 - 1) % 26 + 65) if m[i] == 'b' else t[i] for i in range(64))
        sh_both = "".join(chr((ord(t[i]) - 65 + (1 if m[i] == 'b' else -1)) % 26 + 65) for i in range(64))
        for sh in (sh_pos, sh_neg, sh_both):
            agregar_par_sha(sh)
            agregar_par_sha(sh.lower())
        # (iii) Conversión de las 8 filas de 8 bits en 8 bytes y XOR sobre tail_64
        b8 = bytes(int(m[r * 8 : (r + 1) * 8].replace('a', '0').replace('b', '1'), 2) for r in range(8))
        xor64 = bytes(ord(t[i]) ^ b8[i % 8] for i in range(64))
        agregar_par_sha(xor64)
        agregar_par_sha(xor64.hex())

print(f"  [FAMILIA 1] Enmascaramiento 8x8 tail_64 con abba1 -> {len(candidatos_raw) - count_f1_start} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Reordenamiento de las 8 Filas de tail_64 y 13 Filas de Rejilla 1
# -----------------------------------------------------------------------------
count_f2_start = len(candidatos_raw)

# Orden 8 filas según abba1 cols 8..12 (5 bits)
val_a1_5 = [int(abba1_str[r * 13 + 8 : (r + 1) * 13].replace('a', '0').replace('b', '1'), 2) for r in range(8)]
perm_a1_5_asc = sorted(range(8), key=lambda r: val_a1_5[r])
perm_a1_5_desc = sorted(range(8), key=lambda r: val_a1_5[r], reverse=True)

# Orden 8 filas según conteo de romanos
rom_counts = [sum(1 for c in rows_t64[r] if c in romans_u) for r in range(8)]
perm_rom_asc = sorted(range(8), key=lambda r: rom_counts[r])
perm_rom_desc = sorted(range(8), key=lambda r: rom_counts[r], reverse=True)

perm_orders_8 = [perm_a2_asc, perm_a2_desc, perm_a1_5_asc, perm_a1_5_desc, perm_rom_asc, perm_rom_desc]

for p in perm_orders_8:
    reord = "".join(rows_t64[r] for r in p)
    reord_trans = "".join(rows_t64[r][c] for c in range(8) for r in p)
    for ro in (reord, reord_trans):
        agregar_par_sha(ro)
        agregar_par_sha(ro.lower())
        agregar_par_sha(ro[::-1])
        agregar_par_sha(ro[:32])
        agregar_par_sha(ro[32:64])
        agregar_par_sha(ro[:32].lower())
        agregar_par_sha(ro[32:64].lower())

# Reordenamiento de las 13 filas de Rejilla 1 (13 x 14) según abba1 (13 bytes de 8 bits)
val_a1_13 = [int(abba1_str[r * 8 : (r + 1) * 8].replace('a', '0').replace('b', '1'), 2) for r in range(13)]
perm_a1_13_asc = sorted(range(13), key=lambda r: val_a1_13[r])
perm_a1_13_desc = sorted(range(13), key=lambda r: val_a1_13[r], reverse=True)

rows_grid1 = [grid1_str[r * 14 : (r + 1) * 14] for r in range(13)]
for p13 in (perm_a1_13_asc, perm_a1_13_desc):
    reord13 = "".join(rows_grid1[r] for r in p13)
    agregar_par_sha(reord13[:32])
    agregar_par_sha(reord13[:64])
    agregar_par_sha(reord13[-32:])
    agregar_par_sha(reord13[-64:])
    reord13_trans = "".join(rows_grid1[r][c] for c in range(14) for r in p13)
    agregar_par_sha(reord13_trans[:32])
    agregar_par_sha(reord13_trans[:64])

print(f"  [FAMILIA 2] Reordenamiento de filas por pesos abba2 y abba1 -> {len(candidatos_raw) - count_f2_start} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Lectura de la Escalera Diagonal 8x8 y Diagonales Cíclicas de tail_64
# -----------------------------------------------------------------------------
count_f3_start = len(candidatos_raw)

# Diagonales cíclicas de tail_64 (8x8)
diag_all = ""
for k in range(8):
    diag_k = "".join(rows_t64[r][(r + k) % 8] for r in range(8))
    diag_all += diag_k
    agregar_par_sha(diag_k * 4)
    agregar_par_sha((diag_k * 4).lower())
    agregar_par_sha(diag_k * 8)
    agregar_par_sha((diag_k * 8).lower())

agregar_par_sha(diag_all)
agregar_par_sha(diag_all.lower())
agregar_par_sha(diag_all[::-1])

# Antidiagonales cíclicas de tail_64 (8x8)
antidiag_all = ""
for k in range(8):
    antidiag_k = "".join(rows_t64[r][(k - r) % 8] for r in range(8))
    antidiag_all += antidiag_k
    agregar_par_sha(antidiag_k * 4)
    agregar_par_sha((antidiag_k * 4).lower())
    agregar_par_sha(antidiag_k * 8)
    agregar_par_sha((antidiag_k * 8).lower())

agregar_par_sha(antidiag_all)
agregar_par_sha(antidiag_all.lower())
agregar_par_sha(antidiag_all[::-1])

# Escalera diagonal de pares: (0, 0..1)="XC", (1, 1..2)="XD", (2, 2..3)="VM", etc.
stair_pairs = ["XC", "XD", "VM", "AA", "BU", "ES", "MV", "AD"]
stair_str = "".join(stair_pairs)
agregar_par_sha(stair_str * 2)
agregar_par_sha((stair_str * 2).lower())
agregar_par_sha(stair_str * 4)
agregar_par_sha((stair_str * 4).lower())
agregar_par_sha(stair_str[::-1] * 2)

# Combinación escalera con bloque DESK
stair_desk = stair_str + "DESK" + "DESK" + stair_pairs[0] + stair_pairs[1]
agregar_par_sha(stair_desk)
agregar_par_sha(stair_desk.lower())

print(f"  [FAMILIA 3] Lectura de Escalera Diagonal y Diagonales Cíclicas -> {len(candidatos_raw) - count_f3_start} candidatos")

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

    # 4.2 Evaluación SECP256K1 Oracle (candidatos con fragmentos de 32 bytes)
    if len(c_bytes) >= 32:
        for offset in range(0, len(c_bytes) - 31, 32):
            k32 = c_bytes[offset:offset+32]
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
out_json_path = BASE_DIR / "paso_5_07_results.json"
results_data = {
    "paso": "5.07",
    "demostracion": 123,
    "titulo": "El Mosaico Exacto [8x8] || [8x5] = [8x13] (tail_64 + abba2 == abba1: 64 + 40 = 104) y Escalera Diagonal de tail_64",
    "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
    "duracion_segundos": round(t_eval, 3),
    "compliance": {
        "control_1_p2_causality": True,
        "control_2_p32_jacquefresco": True,
        "control_3_mosaico_8x8_8x5_8x13": True,
        "control_4_escalera_diagonal_tail64": True,
        "control_5_salto_linea_cero_agda": True,
        "control_6_candados_autenticos": True,
        "rango_candidatos_valido": True,
        "candidatos_generados": stats_eval["total_candidatos"]
    },
    "mosaico_8_filas": {
        "filas_normal": ascii_mosaic_normal,
        "filas_invertidas": ascii_mosaic_rev,
        "filas_reordenadas_s8": ascii_mosaic_reordered,
        "pesos_5bits_abba2": val_a2,
        "permutacion_s8_asc": perm_a2_asc
    },
    "escalera_diagonal": {
        "pares_staircase": stair_pairs,
        "cadena_escalera": stair_str,
        "bloque_desk": "DESK",
        "posicion_desk": "Fila 5, Cols 4..7 (mitad derecha)"
    },
    "estadisticas": stats_eval
}

with open(out_json_path, "w", encoding="utf-8") as f:
    json.dump(results_data, f, indent=2)

print(f"\nResultados guardados exitosamente en: {out_json_path}")
print("=" * 85)
