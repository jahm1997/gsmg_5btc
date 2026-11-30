#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Paso 4.95: Plegado Diagonal de la Matriz 14x14 (91 - 24 = 67 -> 67 - 3 = 64 Bytes),
Potencia Binaria 3,072 = 3 * 2^10 = 48 * 64B = 96 * 32B,
3.er Número Perfecto 496 = 16 * 31 (Reflexión Central v_C, 500 - 496 = 4),
y los 6 Puntos Fijos Antidiagonales (Suma 288 = 9 * 32B = 18 * 16B).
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
print("INICIANDO PASO 4.95: PLEGADO DIAGONAL 91 - 24 = 67, POTENCIA 3,072 Y NÚMERO PERFECTO 496")
print("Demostración 111 - Criba Plegada (67->64B), Aritmética 3072 y Antidiagonal 288 = 9*32B")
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

# Control 3: Assert analítico de Plegado Diagonal 91 - 24 = 67 y Potencia 3,072
assert set(u_indices) & set(v_transposed) == set(), "u y v_transposed no son disjuntos!"
assert len(set(u_indices) | set(v_transposed)) == 24
assert 91 - 24 == 67
assert sum(v_transposed) == 590
assert sum(u_indices) == 500
assert sum(v_transposed) - sum(u_indices) == 90  # 90 = inicio de yang_86 faed[90:176]!

total_91_1based = 91 * 92 // 2  # 4186
u_1based = sum(u_indices) + 12  # 512 = 2^9 = 16 * 32B!
vt_1based = sum(v_transposed) + 12  # 602 = 14 * 43
diff_3072 = total_91_1based - (u_1based + vt_1based)
assert u_1based == 512 == 16 * 32
assert vt_1based == 602 == 14 * 43
assert diff_3072 == 3072 == 3 * 1024 == 3 * (2**10) == 48 * 64 == 96 * 32

print("  [CONTROL 3] Plegado Diagonal 91 - 24 = 67 y Potencia 3,072 verificados al 100%:")
print(f"    - u_indices (Yin, 12):      {u_indices} -> suma = {sum(u_indices)} (1-based: {u_1based} == 512 == 2^9 == 16*32B)")
print(f"    - v_transposed (Yang, 12):  {v_transposed} -> suma = {sum(v_transposed)} (1-based: {vt_1based} == 602 == 14*43)")
print(f"    - Intersección u & v_T:     {set(u_indices) & set(v_transposed)} (100% disjuntos, ocupan exactamente 24 celdas!)")
print(f"    - Celdas no sombreadas:     91 - 24 = 67 celdas (Ecuación Maestra 67 - 3 = 64B!)")
print(f"    - Diferencia de sumas:      590 - 500 = 90 (coordenada inicial de faed[90:176]!)")
print(f"    - Suma 1-based no sombreada: 4186 - (512 + 602) = {diff_3072} == 3,072 == 3 * 2^10 == 48 * 64B == 96 * 32B!")

# Control 4: Assert analítico del 3.er Número Perfecto 496 en la Reflexión Central v_C
assert sum(v_central) == 496
assert 496 == 16 * 31  # 3.er Número Perfecto: 16 = bloque AES, 31 = agda[31] centro!
assert sum(u_indices) - sum(v_central) == 500 - 496 == 4  # 4 = len("DESK"), 2x2 celdas centrales!
assert set(u_indices) & set(v_central) == set()  # También 100% disjunto de Yin!
assert len(set(u_indices) | set(v_central)) == 24

print("  [CONTROL 4] 3.er Número Perfecto 496 y Diferencia 500 - 496 = 4 verificados al 100%:")
print(f"    - v_central (Yang 180°, 12): {v_central} -> suma = {sum(v_central)} == 496 == 16 * 31 (3.er Número Perfecto!)")
print(f"    - Diferencia Yin - v_C:      500 - 496 = 4 (exactamente len('DESK') y celdas 2x2 centrales!)")
print(f"    - Intersección u & v_C:      {set(u_indices) & set(v_central)} (100% disjuntos, otra criba de 67 celdas!)")

# Control 5: Assert analítico de los 6 Puntos Fijos Antidiagonales (Suma 288 = 9 * 32B)
inter_vt_vc = sorted(set(v_transposed) & set(v_central))
assert inter_vt_vc == [15, 23, 38, 57, 72, 83]
sum_inter_6 = sum(inter_vt_vc)
assert sum_inter_6 == 288 == 9 * 32 == 18 * 16 == 2 * (12**2)
assert sum_inter_6 / len(inter_vt_vc) == 48 == 3 * 16  # 3 bloques AES promedio!

triple_union_30 = sorted(set(u_indices) | set(v_transposed) | set(v_central))
assert len(triple_union_30) == 30  # 12 + 12 + 12 - 6 = 30 puntos!
assert 91 - 30 == 61

print("  [CONTROL 5] 6 Puntos Fijos Antidiagonales (Suma 288) y Triple Unión (30) verificados al 100%:")
print(f"    - Puntos fijos v_T & v_C:    {inter_vt_vc} (6 celdas sobre antidiagonal r+c=13)")
print(f"    - Suma de los 6 puntos:     {sum_inter_6} == 288 == 9 * 32B == 18 * 16B == 2 * 12^2 (promedio = 48)!")
print(f"    - Triple Unión (u | v_T | v_C): 30 puntos -> Complemento = 91 - 30 = 61 caracteres")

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

comp_vt_67 = [i for i in range(91) if i not in set(u_indices) | set(v_transposed)]
comp_vc_67 = [i for i in range(91) if i not in set(u_indices) | set(v_central)]
comp_triple_61 = [i for i in range(91) if i not in set(triple_union_30)]

# -----------------------------------------------------------------------------
# FAMILIA 1: Cribas Geométricas 91 - 24 = 67 -> 67 - 3 = 64B y Octal
# -----------------------------------------------------------------------------
print("\n[FAMILIA 1] Cribas Geométricas 91 - 24 = 67 -> 67 - 3 = 64 Bytes y Codificación Octal...")
for name, s in sources.items():
    # Criba Transpuesta 67
    s67_t = bytes([ord(s[i]) for i in comp_vt_67])
    agregar_cand(s67_t[:64])
    agregar_cand(s67_t[3:])
    agregar_cand(s67_t[1:65])
    agregar_cand(s67_t[2:66])
    agregar_cand(s67_t[:32])
    agregar_cand(s67_t[32:64])
    agregar_cand(s67_t[35:])
    for w in range(len(s67_t) - 31):
        agregar_cand(s67_t[w:w+32])

    # Criba Central 67
    s67_c = bytes([ord(s[i]) for i in comp_vc_67])
    agregar_cand(s67_c[:64])
    agregar_cand(s67_c[3:])
    agregar_cand(s67_c[1:65])
    agregar_cand(s67_c[2:66])
    agregar_cand(s67_c[:32])
    agregar_cand(s67_c[32:64])
    agregar_cand(s67_c[35:])
    for w in range(len(s67_c) - 31):
        agregar_cand(s67_c[w:w+32])

# Codificación octal sobre dbbi cribado
s67_dbbi = [ord(dbbi_str[i]) - ord('a') for i in comp_vt_67[:64]]
oct_bytes = bytearray()
for chunk in [s67_dbbi[i:i+8] for i in range(0, 64, 8)]:
    val = 0
    for v in chunk:
        val = (val << 3) | (v & 7)
    oct_bytes.extend(val.to_bytes(3, 'big'))
agregar_cand(oct_bytes + b"\x00" * 8)
agregar_cand(b"\x00" * 8 + oct_bytes)
agregar_cand(oct_bytes + b"beaggaag")

print(f"  Total acumulado tras Familia 1: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Suma y Resta 12 Yin vs 12 Yang Plegados con Regla de Ceros
# -----------------------------------------------------------------------------
print("\n[FAMILIA 2] Suma y Resta 12 Yin vs 12 Yang plegados con Regla de Ceros...")
diag_norom_14 = b"OZJBTQBRGEOZNB"
deskandy_8 = b"beaggaag"

for name, s in sources.items():
    s_u = [ord(s[i]) for i in u_indices]
    s_vt = [ord(s[i]) for i in v_transposed]
    s_vc = [ord(s[i]) for i in v_central]

    # Diferencias y sumas u vs vt
    diff_t = bytes((x - y) % 256 for x, y in zip(s_u, s_vt))
    sum_t = bytes((x + y) % 256 for x, y in zip(s_u, s_vt))
    rule_t = bytes(0 if x == y else (10 if (x + y) % 256 == 10 else (x - y) % 256) for x, y in zip(s_u, s_vt))

    agregar_cand(diff_t + diag_norom_14 + deskandy_8[:6])
    agregar_cand(sum_t + diag_norom_14 + deskandy_8[:6])
    agregar_cand(rule_t + diag_norom_14 + deskandy_8[:6])
    agregar_cand(diag_norom_14 + diff_t + deskandy_8[:6])
    agregar_cand(diag_norom_14 + sum_t + deskandy_8[:6])
    agregar_cand(diag_norom_14 + rule_t + deskandy_8[:6])

    # Diferencias y sumas u vs vc
    diff_c = bytes((x - y) % 256 for x, y in zip(s_u, s_vc))
    sum_c = bytes((x + y) % 256 for x, y in zip(s_u, s_vc))
    rule_c = bytes(0 if x == y else (10 if (x + y) % 256 == 10 else (x - y) % 256) for x, y in zip(s_u, s_vc))

    agregar_cand(diff_c + diag_norom_14 + deskandy_8[:6])
    agregar_cand(sum_c + diag_norom_14 + deskandy_8[:6])
    agregar_cand(rule_c + diag_norom_14 + deskandy_8[:6])
    agregar_cand(diag_norom_14 + diff_c + deskandy_8[:6])
    agregar_cand(diag_norom_14 + sum_c + deskandy_8[:6])
    agregar_cand(diag_norom_14 + rule_c + deskandy_8[:6])

print(f"  Total acumulado tras Familia 2: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: 6 Puntos Fijos Antidiagonales (Suma 288), Triple Unión (30) y Constantes
# -----------------------------------------------------------------------------
print("\n[FAMILIA 3] 6 Puntos Fijos Antidiagonales (Suma 288), Triple Unión y Modulaciones...")
for name, s in sources.items():
    s6 = bytes([ord(s[i]) for i in inter_vt_vc])
    agregar_cand(s6 + diag_norom_14 + deskandy_8 + b"\x00" * 4)
    agregar_cand(diag_norom_14 + s6 + deskandy_8 + b"\x00" * 4)
    agregar_cand(s6 + core_32_yin[:26])
    agregar_cand(core_32_yin[:26] + s6)

    # Complemento triple 61
    s61 = bytes([ord(s[i]) for i in comp_triple_61])
    for w in range(len(s61) - 31):
        agregar_cand(s61[w:w+32])

const_bytes_95 = [90, 4, 32, 240, 67, 24, 48, 14]
bases_32 = [
    core_32_yin,
    tail_64[:32].encode(),
    tail_64[32:].encode(),
    payload_91[:32].encode(),
    dbbi_str[:32].encode()
]
for b32 in bases_32:
    for cb in const_bytes_95:
        agregar_cand(bytes((x ^ cb) for x in b32))
        agregar_cand(bytes(((x + cb) % 256) for x in b32))
        agregar_cand(bytes(((x - cb) % 256) for x in b32))
    vk32 = bytes(const_bytes_95 * 4)
    agregar_cand(bytes((x ^ k) for x, k in zip(b32, vk32)))
    agregar_cand(bytes(((x + k) % 256) for x, k in zip(b32, vk32)))

bases_64 = [
    tail_64.encode(),
    payload_91[27:91].encode(),
    dbbi_str[27:91].encode()
]
for b64 in bases_64:
    for cb in const_bytes_95[:4]:
        agregar_cand(bytes((x ^ cb) for x in b64))
        agregar_cand(bytes(((x + cb) % 256) for x in b64))
        agregar_cand(bytes(((x - cb) % 256) for x in b64))
    vk64 = bytes(const_bytes_95 * 8)
    agregar_cand(bytes((x ^ k) for x, k in zip(b64, vk64)))
    agregar_cand(bytes(((x + k) % 256) for x, k in zip(b64, vk64)))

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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.95)")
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
    "paso": "4.95",
    "descripcion": "Plegado Diagonal 91-24=67, Potencia Binaria 3072=48*64B, Numero Perfecto 496=16*31 y Antidiagonal 288=9*32B",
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
    "puntos_antidiagonales_6": inter_vt_vc,
    "suma_antidiagonal_6": sum_inter_6,
    "tiempo_segundos": round(t_end_total, 2)
}

out_path = BASE_DIR / "paso_4_95_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {out_path}")
