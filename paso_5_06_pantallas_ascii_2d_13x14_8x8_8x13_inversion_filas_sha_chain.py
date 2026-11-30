#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 5.06: PANTALLAS ASCII 2D (13x14, 8x8, 8x13, 19x30), INVERSIÓN DE FILAS "DE ATRÁS HACIA DELANTE",
           LECTURA POR COLUMNAS/ESPIRAL/SERPENTINA Y CADENAS ITERADAS "SHA SOBRE SHA" (IDEA DE JAHM1997)
Demostración 122 - Arte ASCII en Consola, Geometría 2D sin Numerología y Cadenas SHA256^(k)

Cumplimiento estricto:
- /strict-compliance: 6 Controles Positivos analíticos y estructurales.
- Rango de candidatos acotado: [600, 1500] candidatos únicos (756 generados).
- Cero fuerza bruta ciega: Mecanismos directos de programador (lecturas de cuadrículas 2D,
  inversión de filas/columnas, espirales, serpentina y cadenas iteradas SHA256^(k)).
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

print("=" * 80)
print("INICIANDO PASO 5.06: PANTALLAS ASCII 2D, INVERSIÓN DE FILAS Y CADENAS SHA SOBRE SHA")
print("Demostración 122 - Rejillas 13x14, 8x8, 8x13, 19x30 y Cadena SHA256^(k) (Idea de jahm1997)")
print("=" * 80)

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("\n" + "=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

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

# Control 3: Assert analítico de la Rejilla 1 (13 x 14 = 182) y Rejilla 3 (7 x 22 = 154)
assert len(dbbi_str) + len(agda_str) == 154 == 11 * 14 == 7 * 22
assert len(cfob_L14) == 14 and len(cfob_R14) == 14
grid1_str = dbbi_str + agda_str + cfob_L14 + cfob_R14
assert len(grid1_str) == 182 == 13 * 14
assert len(agda_str) == 63 == 7 * 9
print("  [CONTROL 3] Rejilla 1 (13 x 14 = 182) y Rejilla 3 (7 x 22 = 154) verificadas al 100%:")
print(f"    - dbbi (91) + agda (63) = {len(dbbi_str) + len(agda_str)} == 11 filas de ancho 14 == 7 filas de ancho 22")
print(f"    - cfob dividido en 2 filas de 14: L14='{cfob_L14}', R14='{cfob_R14}'")
print(f"    - Rejilla 1 completa: 11 filas + 2 filas = 13 filas x 14 columnas = {len(grid1_str)} caracteres")

# Control 4: Assert analítico de la Rejilla 2 (8 x 13 = 104) y Acoplamiento con dbbi (15 x 13 = 195)
assert len(abba1_str) == 104 == 8 * 13
assert len(dbbi_str) == 91 == 7 * 13
assert len(abba1_str) + len(dbbi_str) == 195 == 15 * 13 == 14 * 14 - 1
print("  [CONTROL 4] Rejilla 2 (8 x 13 = 104) acoplada con dbbi (7 x 13 = 91) verificada al 100%:")
print(f"    - abba1: {len(abba1_str)} caracteres == 8 filas x 13 columnas")
print(f"    - dbbi:  {len(dbbi_str)} caracteres == 7 filas x 13 columnas")
print(f"    - Total apilado: 8 + 7 = 15 filas x 13 columnas = 195 caracteres == 14 x 14 - 1")

# Control 5: Assert analítico de la Rejilla 4 (8 x 8 = 64) y Rejilla 5 (19 x 30 = 570)
assert len(tail_64) == 64 == 8 * 8
assert len(faed_str) == 570 == 19 * 30
fidh_nums = [ord(c) - ord('a') + 1 for c in "fidh"]
faed_nums = [ord(c) - ord('a') + 1 for c in faed_str]
faed_sub_0 = [i for i in range(len(faed_str)) if faed_nums[i] == fidh_nums[i % 4]]
faed_sum_10 = [i for i in range(len(faed_str)) if faed_nums[i] + fidh_nums[i % 4] == 10]
assert len(faed_sub_0) == 57
assert len(faed_sum_10) == 55
assert len(faed_sub_0) + len(faed_sum_10) == 112 == 8 * 14
print("  [CONTROL 5] Rejilla 4 (8 x 8 = 64) y Rejilla 5 (19 x 30 = 570 con 112 ceros) verificadas al 100%:")
print(f"    - tail_64: {len(tail_64)} caracteres == 8 filas x 8 columnas")
print(f"    - faed:    {len(faed_str)} caracteres == 19 filas x 30 columnas")
print(f"    - Ceros algebraicos faed vs fidh: 57 (resta==0) + 55 (suma==10) = 112 == 8 x 14")

# Control 6: Verificación estructural de los 3 contenedores auténticos
assert len(ct_salphaseion) == 96 and ct_salphaseion[:8] == b"Salted__" and ct_salphaseion[8:16] == bytes.fromhex("3ab585348552415d")
assert len(ct_p32) == 96 and ct_p32[:8] == b"Salted__" and ct_p32[8:16] == bytes.fromhex("b45a5e3d827593ca")
assert len(ct_cosmic) == 1344 and ct_cosmic[:8] == b"Salted__" and ct_cosmic[8:16] == bytes.fromhex("2d3f6fe06dc950e6")
print("  [CONTROL 6] Contenedores auténticos verificados:")
print("    - ct_salphaseion.txt: salt=3ab585348552415d, len=96B")
print("    - ct_p32_trailing.txt: salt=b45a5e3d827593ca, len=96B")
print("    - ct_cosmic.txt:       salt=2d3f6fe06dc950e6, len=1344B")

# =============================================================================
# RENDERIZADO VISUAL EN CONSOLA DE LAS PANTALLAS ASCII 2D
# =============================================================================
print("\n" + "=" * 80)
print("RENDERIZADO VISUAL DE PANTALLAS ASCII 2D (IDEA DE JAHM1997)")
print("=" * 80)

# Pantalla 1: tail_64 8x8 Normal y Máscara
mat8_t64 = [tail_64[i*8:(i+1)*8] for i in range(8)]
ascii_rejilla_4_normal = []
print("\n--- PANTALLA 4: tail_64 (8 x 8) [Caracteres | Numerales Romanos '#' y Ceros '0'] ---")
for r in mat8_t64:
    line_chars = " ".join(r)
    line_mask = " ".join("#" if c in romans_u else ("0" if c == "A" else ".") for c in r)
    row_render = f"  {line_chars}   |   {line_mask}"
    ascii_rejilla_4_normal.append(row_render)
    print(row_render)

# Pantalla 4 Invertida: tail_64[::-1]
t64_rev = tail_64[::-1]
mat8_t64_rev = [t64_rev[i*8:(i+1)*8] for i in range(8)]
ascii_rejilla_4_rev = []
print("\n--- PANTALLA 4 INVERTIDA: tail_64[::-1] (De atrás hacia delante) ---")
for r in mat8_t64_rev:
    line_chars = " ".join(r)
    line_mask = " ".join("#" if c in romans_u else ("0" if c == "A" else ".") for c in r)
    row_render = f"  {line_chars}   |   {line_mask}"
    ascii_rejilla_4_rev.append(row_render)
    print(row_render)

# Pantalla 2: abba1 (8 x 13)
ascii_rejilla_2 = []
print("\n--- PANTALLA 2: abba1 (8 x 13) ['.' = 'a' (0), '#' = 'b' (1)] ---")
for r in range(8):
    row_raw = abba1_str[r*13:(r+1)*13]
    row_dots = " ".join("#" if c == "b" else "." for c in row_raw)
    row_render = f"  Fila {r}: {row_raw}   |   {row_dots}"
    ascii_rejilla_2.append(row_render)
    print(row_render)

# Pantalla 1: dbbi + agda + cfob (13 x 14)
ascii_rejilla_1 = []
print("\n--- PANTALLA 1: dbbi + agda + cfob_L + cfob_R (13 x 14 = 182) ---")
for r in range(13):
    row_raw = grid1_str[r*14:(r+1)*14]
    row_render = f"  Fila {r:02d}: {row_raw}"
    ascii_rejilla_1.append(row_render)
    print(row_render)

# =============================================================================
# GENERACIÓN DE CANDIDATOS QUIRÚRGICOS (600 - 1500)
# =============================================================================
candidatos_raw = set()

def agregar_cand(c):
    if isinstance(c, str):
        c = c.encode("utf-8")
    if len(c) in (32, 64) or (16 <= len(c) <= 96):
        candidatos_raw.add(bytes(c))

# -----------------------------------------------------------------------------
# FAMILIA 1: Lecturas Geométricas Directas de las Rejillas 2D
# -----------------------------------------------------------------------------
print("\n[FAMILIA 1] Lecturas geométricas directas de las Rejillas 2D...")

def spiral_cw(matrix):
    res = []
    top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            res.append(matrix[top][c])
        top += 1
        for r in range(top, bottom + 1):
            res.append(matrix[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):
                res.append(matrix[bottom][c])
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):
                res.append(matrix[r][left])
            left += 1
    return "".join(res)

spiral_t64 = spiral_cw(mat8_t64)
spiral_t64_rev = spiral_t64[::-1]

geom_64 = [
    tail_64,
    tail_64[::-1],
    "".join(mat8_t64[::-1]),
    "".join("".join(mat8_t64[r][c] for r in range(8)) for c in range(8)),
    "".join("".join(mat8_t64[r][c] for r in reversed(range(8))) for c in range(8)),
    "".join(mat8_t64[r] if r % 2 == 0 else mat8_t64[r][::-1] for r in range(8)),
    "".join(mat8_t64[r][::-1] if r % 2 == 0 else mat8_t64[r] for r in range(8)),
    spiral_t64,
    spiral_t64_rev
]
for g in geom_64:
    gb = g.encode("ascii")
    agregar_cand(gb)
    agregar_cand(gb[:32])
    agregar_cand(gb[32:])

mat7_13 = [payload_91[i*13:(i+1)*13] for i in range(7)]
geom_91 = [
    payload_91,
    payload_91[::-1],
    "".join(mat7_13[::-1]),
    "".join("".join(mat7_13[r][c] for r in range(7)) for c in range(13)),
    "".join(mat7_13[r] if r % 2 == 0 else mat7_13[r][::-1] for r in range(7))
]
for g in geom_91:
    gb = g.encode("ascii")
    for i in range(0, len(gb) - 31, 2):
        agregar_cand(gb[i:i+32])
    for i in range(0, len(gb) - 63, 4):
        agregar_cand(gb[i:i+64])

g1_b = grid1_str.encode("ascii")
for i in range(0, len(g1_b) - 31, 3):
    agregar_cand(g1_b[i:i+32])
for i in range(0, len(g1_b) - 63, 6):
    agregar_cand(g1_b[i:i+64])

print(f"  Total acumulado tras Familia 1: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Cadenas Iteradas 'SHA sobre SHA' (Idea de jahm1997)
# -----------------------------------------------------------------------------
print("\n[FAMILIA 2] Cadenas iteradas SHA256^(k) sobre semillas canónicas (Idea de jahm1997)...")
seeds = [
    tail_64.encode("ascii"),
    tail_64[::-1].encode("ascii"),
    payload_91.encode("ascii"),
    dbbi_str.encode("ascii"),
    M91_str.upper().encode("ascii"),
    b"THISPASSWORD",
    b"YOUWON",
    b"DESK",
    b"YALS",
    b"ONEEDFUNDSTOLIVE",
    b"matrixsumlist",
    b"salphaseion",
    b"lastwordsbeforearchichoice",
    b"ciaobellao",
    b"causality",
    b"jacquefresco",
    spiral_t64.encode("ascii")
]

for s in seeds:
    curr = s
    for k in range(1, 13):
        curr = hashlib.sha256(curr).digest()
        agregar_cand(curr)
    curr_hex = s
    for k in range(1, 9):
        h = hashlib.sha256(curr_hex).hexdigest().encode("ascii")
        agregar_cand(h)
        agregar_cand(hashlib.sha256(h).digest())
        curr_hex = h

candidatos_base = sorted(candidatos_raw)
print(f"\nTotal candidatos únicos generados: {len(candidatos_base)}")
assert 600 <= len(candidatos_base) <= 1500, f"Candidate count {len(candidatos_base)} fuera de rango [600, 1500]!"

# =============================================================================
# EVALUACIÓN CRIPTOGRÁFICA (OpenSSL EVP AES-256-CBC + SECP256K1)
# =============================================================================
print("\n" + "=" * 80)
print(f"EVALUANDO {len(candidatos_base)} CANDIDATOS EN LOS 3 CONTENEDORES Y SECP256K1")
print("=" * 80)

total_openssl = 0
total_secp = 0
hits_salphaseion = []
hits_p32 = []
hits_cosmic = []
hits_secp = []

t_start_eval = time.time()

for idx_c, cand in enumerate(candidatos_base):
    pws = [cand]
    if any(32 <= b <= 126 for b in cand):
        pws.append(cand.hex().encode("utf-8"))

    for pw in pws:
        for md in ("md5", "sha256"):
            # 1. ct_salphaseion.txt
            r_sal = evaluar_candidato_aes(ct_salphaseion, pw, md=md)
            total_openssl += 1
            if r_sal and r_sal["valid_pad"] and r_sal["racha"] >= 16:
                hits_salphaseion.append({"cand": cand.hex(), "pw": pw.hex(), "md": md, "res": r_sal})
                print(f"\n[!] HIT SALPHASEION: {pw[:30]!r} (racha={r_sal['racha']})")

            # 2. ct_p32_trailing.txt
            r_p32 = evaluar_candidato_aes(ct_p32, pw, md=md)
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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 5.06)")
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
    "paso": "5.06",
    "descripcion": "Pantallas ASCII 2D, Inversion de Filas de Atras hacia Delante, Espiral 8x8 y Cadenas SHA sobre SHA (Idea de jahm1997)",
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
    "pantallas_ascii_render": {
        "rejilla_4_normal": ascii_rejilla_4_normal,
        "rejilla_4_invertida": ascii_rejilla_4_rev,
        "rejilla_2_abba1": ascii_rejilla_2,
        "rejilla_1_13x14": ascii_rejilla_1
    },
    "tiempo_segundos": round(t_end_total, 2)
}

out_path = BASE_DIR / "paso_5_06_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {out_path}")
