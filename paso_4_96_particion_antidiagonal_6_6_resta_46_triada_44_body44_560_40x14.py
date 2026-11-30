#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Paso 4.96: Partición Antidiagonal 6 + 6 = 12 de los Puntos Sombreados,
Descomposición Exacta 90 = 46 (Tríada 23+16+7) + 44 (body_44),
Sumas 530 y 560 = 40 * 14, Cierre Triple 1,586 = 26 * 61,
y Órbita Diédrica de 36 Celdas (Complemento 91 - 36 = 55 = F_10 = T_10).
=============================================================================
Investigador Líder: jahm1997
Coordinador: Argon (@coordinator)
Agente de Criptoanálisis: flash-463 (Antigravity Swarm)
Cumplimiento estricto: /strict-compliance (6 controles positivos, oráculos GSMG, candidate space [600, 1800])
"""

import os
import sys
import json
import base64
import hashlib
import time
import itertools
from pathlib import Path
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

print("=" * 80)
print("INICIANDO PASO 4.96: PARTICIÓN ANTIDIAGONAL 6 + 6 = 12 Y DESCOMPOSICIÓN 90 = 46 + 44")
print("Demostración 112 - Tríada 46, body_44 (44), Suma 560=40*14 y Órbita Diédrica 36 (Comp 55)")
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
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()

tail_64 = payload_91[27:]
body_44 = tail_64[:44]
romans_u = set("IVXLCDM")
core_32_yin = bytes([ord(c) for c in body_44 if c not in romans_u])
assert len(core_32_yin) == 32

def upper_tri_idx(r, c):
    idx = 0
    for row in range(r):
        idx += (14 - 1 - row)
    idx += (c - r - 1)
    return idx

# Coordenadas y proyecciones
yang_yellow_3 = [132, 147, 177]
yang_blue_9 = [57, 87, 98, 117, 128, 162, 169, 184, 192]
yang_12_lin = sorted(yang_yellow_3 + yang_blue_9)

yin_blue_6 = [5, 16, 24, 35, 46, 125]
yin_yellow_6 = [13, 65, 76, 80, 95, 110]
yin_12_lin = sorted(yin_blue_6 + yin_yellow_6)

yin_coords = [(idx // 14, idx % 14) for idx in yin_12_lin]
yang_coords = [(idx // 14, idx % 14) for idx in yang_12_lin]

u_indices = [upper_tri_idx(r, c) for r, c in yin_coords]
v_transposed = sorted([upper_tri_idx(c, r) for r, c in yang_coords])
v_central = sorted([upper_tri_idx(13 - r, 13 - c) for r, c in yang_coords])
u_antidiag = sorted([upper_tri_idx(13 - c, 13 - r) for r, c in yin_coords])

# Control 3: Assert analítico de la Partición Antidiagonal 6 + 6 = 12 de Yin y Yang
u_inv_6 = sorted(set(u_indices) & set(u_antidiag))
u_asym_6 = sorted(set(u_indices) - set(u_antidiag))
vt_inv_6 = sorted(set(v_transposed) & set(v_central))
vt_asym_6 = sorted(set(v_transposed) - set(v_central))

assert u_inv_6 == [4, 12, 29, 50, 67, 80]
assert sum(u_inv_6) == 242 == 2 * (11**2)
assert u_asym_6 == [13, 21, 36, 55, 59, 74]
assert sum(u_asym_6) == 258 == 6 * 43

assert vt_inv_6 == [15, 23, 38, 57, 72, 83]
assert sum(vt_inv_6) == 288 == 9 * 32
assert vt_asym_6 == [6, 31, 35, 65, 78, 87]
assert sum(vt_asym_6) == 302 == 2 * 151

print("  [CONTROL 3] Partición Antidiagonal 6 + 6 = 12 de Yin y Yang verificada al 100%:")
print(f"    - Yin Invariantes (6 celdas {u_inv_6}):  suma = {sum(u_inv_6)} == 242 == 2 * 11^2")
print(f"    - Yin Asimétricos (6 celdas {u_asym_6}): suma = {sum(u_asym_6)} == 258 == 6 * 43 (promedio = 43!)")
print(f"    - Yang Invariantes (6 celdas {vt_inv_6}): suma = {sum(vt_inv_6)} == 288 == 9 * 32B")
print(f"    - Yang Asimétricos (6 celdas {vt_asym_6}): suma = {sum(vt_asym_6)} == 302 == 2 * 151 (primo 151!)")

# Control 4: Assert analítico de la Descomposición 90 = 46 + 44 y Suma 560 = 40 * 14
diff_inv_46 = sum(vt_inv_6) - sum(u_inv_6)
diff_asym_44 = sum(vt_asym_6) - sum(u_asym_6)
assert diff_inv_46 == 46 == 23 + 16 + 7  # Tríada del Arquitecto!
assert diff_asym_44 == 44 == len(body_44) == 4 * 11  # Longitud de body_44!
assert diff_inv_46 + diff_asym_44 == 90  # 90 = inicio de faed[90:176]!

sum_inv_530 = sum(vt_inv_6) + sum(u_inv_6)
sum_asym_560 = sum(vt_asym_6) + sum(u_asym_6)
assert sum_inv_530 == 530 == 10 * 53
assert sum_asym_560 == 560 == 40 * 14 == 35 * 16  # 40 de abba2 * 14 ancho Génesis!

triple_sum_1586 = sum(u_indices) + sum(v_transposed) + sum(v_central)
assert triple_sum_1586 == 1586 == 26 * 61  # 26 romanos * 61 celdas complemento!

print("  [CONTROL 4] Descomposición 90 = 46 + 44 y Suma 560 = 40 * 14 verificadas al 100%:")
print(f"    - Resta Invariantes (Yang_inv - Yin_inv): 288 - 242 = {diff_inv_46} == 46 == 23 + 16 + 7 (Tríada del Arquitecto!)")
print(f"    - Resta Asimétricos (Yang_asym - Yin_asym): 302 - 258 = {diff_asym_44} == 44 == len(body_44)!")
print(f"    - Suma total de diferencias:             46 + 44 = {diff_inv_46 + diff_asym_44} == 90 (inicio faed[90:176]!)")
print(f"    - Suma Invariantes (Yang_inv + Yin_inv): 288 + 242 = {sum_inv_530} == 530 == 10 * 53")
print(f"    - Suma Asimétricos (Yang_asym + Yin_asym): 302 + 258 = {sum_asym_560} == 560 == 40 * 14 == 35 * 16B!")
print(f"    - Suma Triple (u + v_T + v_C):           500 + 590 + 496 = {triple_sum_1586} == 1,586 == 26 * 61!")

# Control 5: Assert analítico de la Órbita Diédrica (36 celdas) y Complemento 55
assert set(u_antidiag) & set(v_transposed) == set()
assert set(u_antidiag) & set(v_central) == set()
quad_union_36 = sorted(set(u_indices) | set(u_antidiag) | set(v_transposed) | set(v_central))
assert len(quad_union_36) == 36 == len("PKWGBNAGJGUNNABTAFAZBUWERNEOBAJQTSGA")  # 36 chars tail_64 c22!
assert sum(quad_union_36) == 1638 == 18 * 91 == 42 * 39

comp_quad_55 = [i for i in range(91) if i not in set(quad_union_36)]
assert len(comp_quad_55) == 55  # 55 = F_10 = T_10 (los 55 ceros que suman 10 de faed vs fidh!)

print("  [CONTROL 5] Órbita Diédrica de 36 Celdas y Complemento 55 verificados al 100%:")
print(f"    - u_antidiag: {u_antidiag} -> suma = {sum(u_antidiag)} == 582")
print(f"    - Órbita Diédrica Completa (u | u_A | v_T | v_C): {len(quad_union_36)} celdas == len(tail_64 Celda 2,2)!")
print(f"    - Suma de la Órbita Diédrica:                 {sum(quad_union_36)} == 1,638 == 18 * 91 == 42 * 39")
print(f"    - Complemento en 91 celdas:                   91 - 36 = {len(comp_quad_55)} == 55 == F_10 == T_10!")

# Control 6: Verificación estructural de los 3 contenedores auténticos
assert len(ct_salphaseion) == 96 and ct_salphaseion[:8] == b"Salted__" and ct_salphaseion[8:16] == bytes.fromhex("3ab585348552415d")
assert len(ct_p32) == 96 and ct_p32[:8] == b"Salted__" and ct_p32[8:16] == bytes.fromhex("b45a5e3d827593ca")
assert len(ct_cosmic) == 1344 and ct_cosmic[:8] == b"Salted__" and ct_cosmic[8:16] == bytes.fromhex("2d3f6fe06dc950e6")
print("  [CONTROL 6] Contenedores auténticos verificados:")
print("    - ct_salphaseion.txt: salt=3ab585348552415d, len=96B")
print("    - ct_p32_trailing.txt: salt=b45a5e3d827593ca, len=96B")
print("    - ct_cosmic.txt:       salt=2d3f6fe06dc950e6, len=1344B")

# =============================================================================
# GENERACIÓN DE CANDIDATOS QUIRÚRGICOS (600 - 1500)
# =============================================================================
candidatos_raw = set()

def agregar_cand(c):
    if isinstance(c, str):
        c = c.encode("utf-8")
    if len(c) in (32, 64) or (16 <= len(c) <= 96):
        candidatos_raw.add(bytes(c))

sources = {
    "payload": payload_91,
    "dbbi": dbbi_str,
    "m91": M91_str,
    "faed91_mid": faed_str[422:513],
    "faed91_ini": faed_str[:91]
}

diag_norom_14 = b"OZJBTQBRGEOZNB"
diag_faed_14 = faed_str[:14].encode()
diag_bedc_14 = (b"bedc" * 4)[:14]
diag_list = [diag_norom_14, diag_faed_14, diag_bedc_14]
deskandy_8 = b"beaggaag"
blocks_6 = [b"YOUWON", b"PPAJYY", b"XCMVDL", b"LVdlcm"]

# -----------------------------------------------------------------------------
# FAMILIA 1: Cuarteto de 6 Caracteres (6 + 6 + 6 + 6 = 24 -> 32B)
# -----------------------------------------------------------------------------
print("\n[FAMILIA 1] Cuarteto de 6 caracteres (Invariantes vs Asimétricos) y Cruces con Bloques de 6...")
for name, s in sources.items():
    s_u_inv = bytes([ord(s[i]) for i in u_inv_6])
    s_u_asym = bytes([ord(s[i]) for i in u_asym_6])
    s_vt_inv = bytes([ord(s[i]) for i in vt_inv_6])
    s_vt_asym = bytes([ord(s[i]) for i in vt_asym_6])

    c24_a = s_u_inv + s_u_asym + s_vt_inv + s_vt_asym
    c24_b = s_vt_inv + s_vt_asym + s_u_inv + s_u_asym
    c24_c = s_u_inv + s_vt_inv + s_u_asym + s_vt_asym
    agregar_cand(c24_a + deskandy_8)
    agregar_cand(deskandy_8 + c24_a)
    agregar_cand(c24_b + deskandy_8)
    agregar_cand(deskandy_8 + c24_b)
    agregar_cand(c24_c + deskandy_8)

    for d14 in diag_list:
        agregar_cand(s_u_inv + s_u_asym + s_vt_inv + d14)
        agregar_cand(s_u_inv + s_vt_inv + s_vt_asym + d14)
        agregar_cand(d14 + s_u_inv + s_u_asym + s_vt_inv)
        agregar_cand(d14 + s_u_inv + s_vt_inv + s_vt_asym)

    diff_inv = bytes((y - x) % 256 for y, x in zip(s_vt_inv, s_u_inv))
    sum_inv = bytes((y + x) % 256 for y, x in zip(s_vt_inv, s_u_inv))
    rule_inv = bytes(0 if x == y else (10 if (x + y) % 256 == 10 else (y - x) % 256) for y, x in zip(s_vt_inv, s_u_inv))

    diff_asym = bytes((y - x) % 256 for y, x in zip(s_vt_asym, s_u_asym))
    sum_asym = bytes((y + x) % 256 for y, x in zip(s_vt_asym, s_u_asym))
    rule_asym = bytes(0 if x == y else (10 if (x + y) % 256 == 10 else (y - x) % 256) for y, x in zip(s_vt_asym, s_u_asym))

    for b6 in blocks_6:
        for d14 in diag_list[:2]:
            agregar_cand(diff_inv + diff_asym + b6 + d14)
            agregar_cand(d14 + diff_inv + diff_asym + b6)
            agregar_cand(rule_inv + rule_asym + b6 + d14)
            agregar_cand(d14 + rule_inv + rule_asym + b6)
            agregar_cand(sum_inv + sum_asym + b6 + d14)
            agregar_cand(d14 + sum_inv + sum_asym + b6)

        agregar_cand(diff_inv + b6 + deskandy_8 + diag_norom_14[:12])
        agregar_cand(diff_asym + b6 + deskandy_8 + diag_norom_14[:12])
        agregar_cand(rule_inv + b6 + deskandy_8 + diag_norom_14[:12])
        agregar_cand(rule_asym + b6 + deskandy_8 + diag_norom_14[:12])

print(f"  Total acumulado tras Familia 1: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Órbita Diédrica Completa (36 celdas) y Complemento 55
# -----------------------------------------------------------------------------
print("\n[FAMILIA 2] Órbita Diédrica Completa (36 celdas) y Complemento 55...")
for name, s in sources.items():
    s55 = bytes([ord(s[i]) for i in comp_quad_55])
    for w in range(len(s55) - 31):
        agregar_cand(s55[w:w+32])
    agregar_cand(s55 + deskandy_8 + b"\x00")
    agregar_cand(deskandy_8 + b"\x00" + s55)
    agregar_cand(s55[:32])
    agregar_cand(s55[23:])
    agregar_cand(s55[:16] + core_32_yin[:16])
    agregar_cand(core_32_yin[:16] + s55[:16])

    s_ann36 = list(s)
    for p in quad_union_36:
        s_ann36[p] = "0"
    s_ann36 = "".join(s_ann36)
    agregar_cand(s_ann36[27:91])
    agregar_cand(s_ann36[27:59])
    agregar_cand(s_ann36[59:91])
    agregar_cand(s_ann36[:32])
    agregar_cand(s_ann36[:64])

print(f"  Total acumulado tras Familia 2: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Descomposición 90 = 46 + 44, Suma 560 = 40 * 14 y Constantes
# -----------------------------------------------------------------------------
print("\n[FAMILIA 3] Descomposición 90 = 46 + 44, Suma 560 = 40 * 14 y Modulaciones...")
const_bytes_96 = [46, 44, 90, 242 % 256, 258 % 256, 288 % 256, 302 % 256, 560 % 256, 55, 36]
rom_twin_32 = b"XCXDDVMXMDXDXCMDL" + b"ddxlxicxlmividd"
bases_32 = [
    core_32_yin,
    tail_64[:32].encode(),
    tail_64[32:].encode(),
    payload_91[:32].encode(),
    dbbi_str[:32].encode(),
    rom_twin_32
]
for b32 in bases_32:
    for cb in const_bytes_96:
        agregar_cand(bytes((x ^ cb) for x in b32))
        agregar_cand(bytes(((x + cb) % 256) for x in b32))
        agregar_cand(bytes(((x - cb) % 256) for x in b32))
    vk32 = bytes(const_bytes_96 * 4)[:32]
    agregar_cand(bytes((x ^ k) for x, k in zip(b32, vk32)))
    agregar_cand(bytes(((x + k) % 256) for x, k in zip(b32, vk32)))

bases_64 = [
    tail_64.encode(),
    payload_91[27:91].encode(),
    dbbi_str[27:91].encode(),
    (payload_91[:32] + tail_64[:32]).encode()
]
for b64 in bases_64:
    for cb in const_bytes_96[:4]:
        agregar_cand(bytes((x ^ cb) for x in b64))
        agregar_cand(bytes(((x + cb) % 256) for x in b64))
        agregar_cand(bytes(((x - cb) % 256) for x in b64))
    vk64 = bytes(const_bytes_96 * 8)[:64]
    agregar_cand(bytes((x ^ k) for x, k in zip(b64, vk64)))
    agregar_cand(bytes(((x + k) % 256) for x, k in zip(b64, vk64)))

# body_44 y modulaciones con 44
b44 = body_44.encode()
for w in range(len(b44) - 31):
    agregar_cand(b44[w:w+32])
    agregar_cand(bytes((x ^ 44) for x in b44[w:w+32]))

candidatos_base = sorted(candidatos_raw)
print(f"Total candidatos únicos generados: {len(candidatos_base)}")
assert 600 <= len(candidatos_base) <= 1800, f"Candidate count {len(candidatos_base)} fuera de rango [600, 1800]!"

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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.96)")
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
    "paso": "4.96",
    "descripcion": "Particion Antidiagonal 6+6=12, Descomposicion 90=46(Triada)+44(body_44), Suma 560=40*14 y Orbita Diedrica 36 (Comp 55)",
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
    "vector_u_antidiag": u_antidiag,
    "suma_u_antidiag": sum(u_antidiag),
    "orbita_diedrica_size": len(quad_union_36),
    "orbita_diedrica_sum": sum(quad_union_36),
    "complemento_diedrico_size": len(comp_quad_55),
    "tiempo_segundos": round(t_end_total, 2)
}

out_path = BASE_DIR / "paso_4_96_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {out_path}")
