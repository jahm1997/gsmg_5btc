#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Paso 4.94: Intersección {21, 67, 80} donde los Puntos Sombreados se Anulan,
Aritmética Residual (332 = 4*83, 416 = 13*32B, 748 = 44*17),
Unión de 21 Puntos (Dejando 91 - 21 = 70 = 5*14 -> 70 - 6 = 64 Bytes Exactos),
y Reflexión Transpuesta (r,c) <-> (c,r) sobre la Diagonal Principal de la Matriz 14x14.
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
print("INICIANDO PASO 4.94: INTERSECCIÓN {21, 67, 80} DONDE LOS PUNTOS SOMBREADOS SE ANULAN")
print("Demostración 110 - Aritmética Residual (332, 416=13*32B, 748=44*17) y Reflexión Transpuesta")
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

# Funciones de indexación triangular en Matriz 14x14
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

# Control 3: Assert analítico de la Intersección {21, 67, 80} donde se Anulan
yang_yellow_3 = [132, 147, 177]
yang_blue_9 = [57, 87, 98, 117, 128, 162, 169, 184, 192]
yang_12_lin = sorted(yang_yellow_3 + yang_blue_9)

yin_blue_6 = [5, 16, 24, 35, 46, 125]
yin_yellow_6 = [13, 65, 76, 80, 95, 110]
yin_12_lin = sorted(yin_blue_6 + yin_yellow_6)

yin_coords = [(idx // 14, idx % 14) for idx in yin_12_lin]
yang_coords = [(idx // 14, idx % 14) for idx in yang_12_lin]

u_indices = [upper_tri_idx(r, c) for r, c in yin_coords]
v_indices = [lower_tri_idx(r, c) for r, c in yang_coords]

assert sum(u_indices) == 500  # 500 == 'D'
assert sum(u_indices) + 12 == 512 == 16 * 32  # 1-based suma 512 = 16 * 32B!
assert sum(v_indices) == 584 == 8 * 73
assert 584 - 500 == 84 == 6 * 14  # Diferencia de sumas

inter_set = set(u_indices) & set(v_indices)
assert inter_set == {21, 67, 80}, f"Interseccion incorrecta: {inter_set}"
sum_inter = sum(inter_set)
assert sum_inter == 168 == 12 * 14 == 7 * 24

# Verificaciones específicas de {21, 67, 80} en la estructura de 91 caracteres
assert 21 == len("beaggaagagdaeebgffgfd")  # len(prefix_21)
assert payload_91[21] == "Y"  # 'Y' de YOUWON
assert payload_91[67] == "D"  # 'D' de DESK (Dual 67 - 3 = 64)
assert payload_91[80] == "A"  # Cero de anulación en posición 80 (len de ct_p32_trailing / ct_salphaseion ct)

print("  [CONTROL 3] Intersección {21, 67, 80} donde los Puntos Sombreados se Anulan verificada al 100%:")
print(f"    - u_indices (Yin, 12 puntos):  {u_indices} -> suma = {sum(u_indices)} == 500 == 'D' (1-based: {sum(u_indices)+12} == 512 == 16*32B)")
print(f"    - v_indices (Yang, 12 puntos): {v_indices} -> suma = {sum(v_indices)} == 584 == 8 * 73 (Diferencia = {584-500} == 84 == 6*14)")
print(f"    - Intersección u & v:          {sorted(inter_set)} -> suma = {sum_inter} == 168 == 12 * 14 == 7 * 24!")
print(f"    - Semántica: 21 = len(prefix_21), 67 = 64 + 3 (Ecuación Dual), 80 = len(ciphertext auténtico)")

# Control 4: Assert analítico de Puntos No Anulados y Unión de 21 Puntos
u_ex = sorted(set(u_indices) - inter_set)
v_ex = sorted(set(v_indices) - inter_set)
assert len(u_ex) == 9 and len(v_ex) == 9

sum_u_ex = sum(u_ex)
sum_v_ex = sum(v_ex)
assert sum_u_ex == 500 - 168 == 332 == 4 * 83  # Cosmic / len(DESK..HANDY)
assert sum_v_ex == 584 - 168 == 416 == 13 * 32 == 26 * 16  # Múltiplo exacto de 32B!
assert sum_u_ex + sum_v_ex == 748 == 44 * 17  # 44 = len(body_44), 17 = sum("dbbi")!

union_21 = sorted(set(u_indices) | set(v_indices))
assert len(union_21) == 21 == len("beaggaagagdaeebgffgfd")  # Exactamente 21 == len(prefix_21)!

comp_70 = [i for i in range(91) if i not in set(union_21)]
assert len(comp_70) == 70 == 5 * 14
assert 70 - 6 == 64  # Retirando 6 letras de YOUWON o ceros -> 64 BYTES EXACTOS!

print("  [CONTROL 4] Aritmética Residual (332, 416, 748) y Unión de 21 Puntos verificada al 100%:")
print(f"    - Yin exclusivo (9 puntos {u_ex}):  suma = {sum_u_ex} == 332 == 4 * 83")
print(f"    - Yang exclusivo (9 puntos {v_ex}): suma = {sum_v_ex} == 416 == 13 * 32B == 26 * 16B!")
print(f"    - Diferencia Simétrica (18 puntos):  suma = {sum_u_ex + sum_v_ex} == 748 == 44 * 17 (body_44 * sum('dbbi')!)")
print(f"    - Unión u | v (21 puntos {union_21}): longitud = {len(union_21)} == len(prefix_21)!")
print(f"    - Complemento en 91 chars:           longitud = {len(comp_70)} == 70 == 5 * 14 -> 70 - 6 = 64 BYTES EXACTOS!")

# Control 5: Assert analítico de Reflexión Transpuesta (r,c) <-> (c,r)
v_transposed = [upper_tri_idx(c, r) for r, c in yang_coords]
assert len(v_transposed) == 12
assert sum(v_transposed) == 590
inter_u_vt = set(u_indices) & set(v_transposed)
assert inter_u_vt == set()  # Cero colisión con u_indices!

v_central = [upper_tri_idx(13 - r, 13 - c) for r, c in yang_coords]
assert len(v_central) == 12
assert sum(v_central) == 496

print("  [CONTROL 5] Reflexión Transpuesta (r,c) <-> (c,r) verificada al 100%:")
print(f"    - Yang transpuesto al Triángulo Superior (v_transposed): {v_transposed} -> suma = {sum(v_transposed)}")
print(f"    - Intersección u & v_transposed:                          {inter_u_vt} (totalmente disjuntos, ortogonales!)")
print(f"    - Yang reflejado centralmente (v_central):               {v_central} -> suma = {sum(v_central)}")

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

# -----------------------------------------------------------------------------
# FAMILIA 1: Criba de los 21 Puntos Sombreados Unidos u | v sobre dbbi, M91, payload_91, faed
# -----------------------------------------------------------------------------
print("\n[FAMILIA 1] Criba de los 21 puntos sombreados unidos u | v y reducción de 70 a 64 bytes...")
for name, s in sources.items():
    # 21 puntos sombreados unidos
    s21 = bytes([ord(s[i]) for i in union_21])
    agregar_cand(s21 + b"\x00" * 11)
    agregar_cand(b"\x00" * 11 + s21)
    agregar_cand(s21 + bytes(range(11)))
    agregar_cand(s21 + s21[:11])
    agregar_cand(s21 + b"\x00" * 43)

    # 70 caracteres complemento (91 - 21 = 70 = 5 * 14)
    s70 = bytes([ord(s[i]) for i in comp_70])
    for w in range(len(s70) - 31):
        agregar_cand(s70[w:w+32])
    for w in range(len(s70) - 63):
        agregar_cand(s70[w:w+64])

    # Reducción 70 a 64 quitando 6 caracteres (YOUWON o ceros)
    agregar_cand(s70[6:])
    agregar_cand(s70[:64])
    agregar_cand(s70[3:67])

    # Anulación de {21, 67, 80} en string de 91
    s_ann3 = list(s)
    for p in inter_set:
        s_ann3[p] = "0"
    s_ann3 = "".join(s_ann3)
    agregar_cand(s_ann3[27:91])
    agregar_cand(s_ann3[27:59])
    agregar_cand(s_ann3[59:91])
    agregar_cand(s_ann3[:32])
    agregar_cand(s_ann3[:64])

    # Anulación de los 21 puntos unidos en string de 91
    s_ann21 = list(s)
    for p in union_21:
        s_ann21[p] = "0"
    s_ann21 = "".join(s_ann21)
    agregar_cand(s_ann21[27:91])
    agregar_cand(s_ann21[27:59])
    agregar_cand(s_ann21[59:91])
    agregar_cand(s_ann21[:32])
    agregar_cand(s_ann21[:64])

print(f"  Total acumulado tras Familia 1: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Diferencia Simétrica (18 puntos, suma 748) y Reflexión Transpuesta (r,c) <-> (c,r)
# -----------------------------------------------------------------------------
print("\n[FAMILIA 2] Diferencia Simétrica (18 puntos, suma 748) y Reflexión Transpuesta...")
diag_norom_14 = b"OZJBTQBRGEOZNB"
diag_faed_14 = faed_str[:14].encode()
diag_bedc_14 = (b"bedc" * 4)[:14]
diag_fidh_14 = (b"fidh" * 4)[:14]
diag_list = [diag_norom_14, diag_faed_14, diag_bedc_14, diag_fidh_14]
deskandy_8 = b"beaggaag"

sym_18 = sorted(set(u_ex) | set(v_ex))

for name, s in sources.items():
    s18 = bytes([ord(s[i]) for i in sym_18])
    for d14 in diag_list:
        agregar_cand(s18 + d14)
        agregar_cand(d14 + s18)
        agregar_cand(s18 + d14 + core_32_yin)
        agregar_cand(core_32_yin + s18 + d14)

    s9_u = bytes([ord(s[i]) for i in u_ex])
    s9_v = bytes([ord(s[i]) for i in v_ex])
    for d14 in diag_list:
        agregar_cand(s9_u + s9_v + d14)
        agregar_cand(d14 + s9_u + s9_v)
        agregar_cand(s9_v + s9_u + d14)

    # 12 caracteres transpuestos
    s12_vt = bytes([ord(s[i]) for i in v_transposed])
    s12_u = bytes([ord(s[i]) for i in u_indices])
    agregar_cand(s12_u + s12_vt + deskandy_8)
    agregar_cand(s12_vt + s12_u + deskandy_8)
    agregar_cand(deskandy_8 + s12_u + s12_vt)
    agregar_cand(s12_u + deskandy_8 + s12_vt)

    # Diferencias y sumas u - v_transposed
    diff_uvt = bytes((x - y) % 256 for x, y in zip(s12_u, s12_vt))
    sum_uvt = bytes((x + y) % 256 for x, y in zip(s12_u, s12_vt))
    agregar_cand(diff_uvt + diag_norom_14 + deskandy_8[:6])
    agregar_cand(sum_uvt + diag_norom_14 + deskandy_8[:6])

print(f"  Total acumulado tras Familia 2: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Pares de 32B y 64B Modulados por {21, 67, 80}, 168, 332, 416, 748, 500, 512, 584
# -----------------------------------------------------------------------------
print("\n[FAMILIA 3] Pares de 32B y 64B modulados por constantes analíticas...")
const_bytes = [168 % 256, 332 % 256, 416 % 256, 748 % 256, 500 % 256, 512 % 256, 584 % 256, 84]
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
    for cb in const_bytes:
        agregar_cand(bytes((x ^ cb) for x in b32))
        agregar_cand(bytes(((x + cb) % 256) for x in b32))
        agregar_cand(bytes(((x - cb) % 256) for x in b32))
    # Vector key
    vk32 = bytes(const_bytes * 4)
    agregar_cand(bytes((x ^ k) for x, k in zip(b32, vk32)))
    agregar_cand(bytes(((x + k) % 256) for x, k in zip(b32, vk32)))
    agregar_cand(bytes(((x - k) % 256) for x, k in zip(b32, vk32)))
    # Inter key [21, 67, 80]
    ik32 = bytes([21, 67, 80] * 10 + [21, 67])
    agregar_cand(bytes((x ^ k) for x, k in zip(b32, ik32)))
    agregar_cand(bytes(((x + k) % 256) for x, k in zip(b32, ik32)))

bases_64 = [
    tail_64.encode(),
    payload_91[27:91].encode(),
    dbbi_str[27:91].encode(),
    (payload_91[:32] + tail_64[:32]).encode()
]
for b64 in bases_64:
    for cb in const_bytes[:4]:
        agregar_cand(bytes((x ^ cb) for x in b64))
        agregar_cand(bytes(((x + cb) % 256) for x in b64))
        agregar_cand(bytes(((x - cb) % 256) for x in b64))
    vk64 = bytes(const_bytes * 8)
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
    # Formas de contraseña
    pws = [cand]
    if any(32 <= b <= 126 for b in cand):
        # Hex ascii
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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.94)")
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
    "paso": "4.94",
    "descripcion": "Interseccion {21, 67, 80} donde los Puntos Sombreados se Anulan, Aritmetica Residual (332, 416, 748), Union 21 y Reflexion Transpuesta",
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
    "indices_transpuestos_vt": v_transposed,
    "suma_vt": sum(v_transposed),
    "tiempo_segundos": round(t_end_total, 2)
}

out_path = BASE_DIR / "paso_4_94_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {out_path}")
