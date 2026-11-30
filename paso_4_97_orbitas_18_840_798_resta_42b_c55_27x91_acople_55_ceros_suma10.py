#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Paso 4.97: Las Dos Órbitas Diédricas de 18 Celdas (840 = 14*60 y 798 = 14*57),
su Resta Exacta 840 - 798 = 42 Bytes de faed,
la Partición Maestra 18*91 + 27*91 = 45*91 (Complemento C_55 de suma 2,457 = 27*91),
y el Acoplamiento 1-a-1 de 55 Ceros (Suma 10) y 36 Celdas a 64 Bytes.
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
print("INICIANDO PASO 4.97: ÓRBITAS 18 (840 Y 798), RESTA 42B Y COMPLEMENTO C_55 = 27 * 91")
print("Demostración 113 - Acople 55 Ceros (Suma 10), Cierre 36 + 28 = 64B y Proporción 2:3")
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

# Control 3: Assert analítico de las Dos Órbitas Diédricas de 18 Celdas y Resta 42B
O_yin_18 = sorted(set(u_indices) | set(u_antidiag))
O_yang_18 = sorted(set(v_transposed) | set(v_central))

assert len(O_yin_18) == 18
assert len(O_yang_18) == 18
assert set(O_yin_18) & set(O_yang_18) == set()  # 100% disjuntos!

sum_O_yin = sum(O_yin_18)
sum_O_yang = sum(O_yang_18)
assert sum_O_yin == 840 == 14 * 60 == 35 * 24
assert sum_O_yang == 798 == 14 * 57 == 42 * 19
diff_orbitas_42 = sum_O_yin - sum_O_yang
assert diff_orbitas_42 == 42 == 14 * 3  # 42 BYTES EXACTOS de faed!

print("  [CONTROL 3] Dos Órbitas Diédricas de 18 Celdas y Resta 42B verificadas al 100%:")
print(f"    - Órbita Yin (18 celdas {O_yin_18}):  suma = {sum_O_yin} == 14 * 60 == 35 * 24 (60 == sum_nocdi(cfob)!)")
print(f"    - Órbita Yang (18 celdas {O_yang_18}): suma = {sum_O_yang} == 14 * 57 == 42 * 19 (57 == sum_cdi(cfob) == sum(cabeceras)!)")
print(f"    - Resta Órbita Yin - Órbita Yang:      840 - 798 = {diff_orbitas_42} == 42 BYTES EXACTOS (Tríada 14*3 == yang_doble_norom_42)!")

# Control 4: Assert analítico de la Partición Maestra 18 * 91 + 27 * 91 = 45 * 91
O_36 = sorted(set(O_yin_18) | set(O_yang_18))
assert len(O_36) == 36
sum_O_36 = sum(O_36)
assert sum_O_36 == 1638 == 18 * 91 == 14 * 117  # 117 = 60 + 57 == sum(cfob)!

total_0_90 = 90 * 91 // 2  # 4095
assert total_0_90 == 4095 == 45 * 91

C_55 = [i for i in range(91) if i not in set(O_36)]
assert len(C_55) == 55
sum_C_55 = sum(C_55)
assert sum_C_55 == 4095 - 1638 == 2457 == 27 * 91  # 27 = pivote dbbi_64, sum("fidh")!

print("  [CONTROL 4] Partición Maestra 18 * 91 + 27 * 91 = 45 * 91 verificada al 100%:")
print(f"    - Suma total del Triángulo Superior (0..90): sum = {total_0_90} == 45 * 91")
print(f"    - Suma Órbita Diédrica (36 celdas):          sum = {sum_O_36} == 18 * 91 == 14 * 117 (117 == sum(cfob)!)")
print(f"    - Suma Complemento C_55 (55 celdas):         sum = {sum_C_55} == 27 * 91 (27 == pivote dbbi_64 == sum('fidh')!)")
print(f"    - Proporción Diédrico / Complemento:         18 : 27 == 2 : 3 (Proporción áurea / octal perfecta!)")

# Control 5: Assert analítico de las Biyecciones 1-a-1 (55 == 55 == 55 y 36 == 36 == 36)
fidh_nums = [ord(c) - ord('a') + 1 for c in 'fidh']
faed_nums = [ord(c) - ord('a') + 1 for c in faed_str]
faed_sum10_55_idx = [i for i in range(len(faed_str)) if faed_nums[i] + fidh_nums[i % 4] == 10]
assert len(faed_sum10_55_idx) == 55
faed_sum10_55 = bytes(ord(faed_str[i]) for i in faed_sum10_55_idx)

tail_36 = b"PKWGBNAGJGUNNABTAFAZBUWERNEOBAJQTSGA"
dbbi_36 = dbbi_str[27:63].encode()
assert len(tail_36) == 36 and len(dbbi_36) == 36

# Zeros en dbbi O_yin_18 vs O_yang_18
s_yin_dbbi = [dbbi_str[i] for i in O_yin_18]
s_yang_dbbi = [dbbi_str[i] for i in O_yang_18]
zeros_dbbi = [i for i in range(18) if s_yin_dbbi[i] == s_yang_dbbi[i]]
assert len(zeros_dbbi) == 4 and zeros_dbbi == [0, 2, 5, 16]
assert [s_yin_dbbi[i] for i in zeros_dbbi] == ['b', 'b', 'e', 'g']  # Letras primas!

print("  [CONTROL 5] Biyecciones 1-a-1 (55 == 55 == 55 y 36 == 36 == 36) verificadas al 100%:")
print(f"    - Complemento C_55 coincide en longitud con faed_sum10_55: {len(C_55)} == {len(faed_sum10_55)}!")
print(f"    - Órbita O_36 coincide con tail_64 Celda 2,2 y dbbi_oct36_right: {len(O_36)} == {len(tail_36)} == {len(dbbi_36)}!")
print(f"    - Coincidencias exactas dbbi O_yin vs O_yang: 4 ceros en posiciones {zeros_dbbi} con letras primas ['b', 'b', 'e', 'g']!")
print(f"    - Cierres a 64 bytes: 55 + 9 = 64B ('PPAJYYSKU') y 36 + 28 = 64B (Par Gemelo 14+14)!")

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

suf9_a = b"PPAJYYSKU"
suf9_b = b"OBAJQTSGA"
par_gemelo_28 = b"XCXDDVMXMDXDXC" + b"ddxlxicxlmivid"
diag_norom_14 = b"OZJBTQBRGEOZNB"
diag_faed_14 = faed_str[:14].encode()
diag_bedc_14 = (b"bedc" * 4)[:14]
diag_fidh_14 = (b"fidh" * 4)[:14]
diag_list = [diag_norom_14, diag_faed_14, diag_bedc_14, diag_fidh_14]

# -----------------------------------------------------------------------------
# FAMILIA 1: Acoplamiento 1-a-1 55 == 55 == 55 entre C_55 y faed_sum10_55
# -----------------------------------------------------------------------------
print("\n[FAMILIA 1] Acoplamiento 1-a-1 C_55 con faed_sum10_55 y cierres 55 + 9 = 64B...")
for name, s in sources.items():
    s55 = bytes(ord(s[i]) for i in C_55)
    for w in range(len(s55) - 31):
        agregar_cand(s55[w:w+32])
    agregar_cand(s55[:64])
    agregar_cand(s55 + suf9_a)
    agregar_cand(s55 + suf9_b)
    agregar_cand(suf9_a + s55)

    diff_f55 = bytes((x - y) % 256 for x, y in zip(s55, faed_sum10_55))
    sum_f55 = bytes((x + y) % 256 for x, y in zip(s55, faed_sum10_55))
    xor_f55 = bytes(x ^ y for x, y in zip(s55, faed_sum10_55))
    rule_f55 = bytes(0 if x == y else (10 if (x + y) % 256 == 10 else (x - y) % 256) for x, y in zip(s55, faed_sum10_55))

    for vec55 in [diff_f55, sum_f55, xor_f55, rule_f55]:
        agregar_cand(vec55 + suf9_a)
        agregar_cand(vec55 + suf9_b)
        agregar_cand((vec55 + suf9_a)[:32])
        agregar_cand((vec55 + suf9_a)[32:])
        for w in (0, 8, 16, 23):
            agregar_cand(vec55[w:w+32])

print(f"  Total acumulado tras Familia 1: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Suma y Resta de Órbitas 18 Celdas O_yin_18 +- O_yang_18 (Resta 42B)
# -----------------------------------------------------------------------------
print("\n[FAMILIA 2] Suma y Resta O_yin_18 +- O_yang_18 y acoplamientos 18 + 14 = 32B...")
for name, s in sources.items():
    s_yin = bytes(ord(s[i]) for i in O_yin_18)
    s_yang = bytes(ord(s[i]) for i in O_yang_18)

    diff_18 = bytes((x - y) % 256 for x, y in zip(s_yin, s_yang))
    sum_18 = bytes((x + y) % 256 for x, y in zip(s_yin, s_yang))
    rule_18 = bytes(0 if x == y else (10 if (x + y) % 256 == 10 else (x - y) % 256) for x, y in zip(s_yin, s_yang))

    for d14 in diag_list:
        agregar_cand(diff_18 + d14)
        agregar_cand(d14 + diff_18)
        agregar_cand(sum_18 + d14)
        agregar_cand(d14 + sum_18)
        agregar_cand(rule_18 + d14)
        agregar_cand(d14 + rule_18)

        agregar_cand(s_yin + d14)
        agregar_cand(d14 + s_yin)
        agregar_cand(s_yang + d14)
        agregar_cand(d14 + s_yang)

    agregar_cand(s_yin + s_yang + diag_norom_14 * 2)
    agregar_cand(diff_18 + sum_18 + diag_norom_14 * 2)

print(f"  Total acumulado tras Familia 2: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Acoplamiento 36 == 36 == 36, Cierre 36 + 28 = 64B y Constantes
# -----------------------------------------------------------------------------
print("\n[FAMILIA 3] Acoplamiento O_36 con tail_64 c22 y cierre 36 + 28 = 64B...")
for name, s in sources.items():
    s36 = bytes(ord(s[i]) for i in O_36)
    agregar_cand(s36 + par_gemelo_28)
    agregar_cand(par_gemelo_28 + s36)
    agregar_cand((s36 + par_gemelo_28)[:32])
    agregar_cand((s36 + par_gemelo_28)[32:])
    for w in range(len(s36) - 31):
        agregar_cand(s36[w:w+32])

    diff_t36 = bytes((x - y) % 256 for x, y in zip(s36, tail_36))
    xor_t36 = bytes(x ^ y for x, y in zip(s36, tail_36))
    agregar_cand(diff_t36 + par_gemelo_28)
    agregar_cand(xor_t36 + par_gemelo_28)

    diff_d36 = bytes((x - y) % 256 for x, y in zip(s36, dbbi_36))
    xor_d36 = bytes(x ^ y for x, y in zip(s36, dbbi_36))
    agregar_cand(diff_d36 + par_gemelo_28)
    agregar_cand(xor_d36 + par_gemelo_28)

const_bytes_97 = [42, 840 % 256, 798 % 256, 1638 % 256, 2457 % 256, 27, 55, 36]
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
    for cb in const_bytes_97:
        agregar_cand(bytes((x ^ cb) for x in b32))
        agregar_cand(bytes(((x + cb) % 256) for x in b32))
        agregar_cand(bytes(((x - cb) % 256) for x in b32))
    vk32 = bytes(const_bytes_97 * 4)
    agregar_cand(bytes((x ^ k) for x, k in zip(b32, vk32)))
    agregar_cand(bytes(((x + k) % 256) for x, k in zip(b32, vk32)))

bases_64 = [
    tail_64.encode(),
    payload_91[27:91].encode(),
    dbbi_str[27:91].encode()
]
for b64 in bases_64:
    for cb in const_bytes_97[:4]:
        agregar_cand(bytes((x ^ cb) for x in b64))
        agregar_cand(bytes(((x + cb) % 256) for x in b64))
        agregar_cand(bytes(((x - cb) % 256) for x in b64))
    vk64 = bytes(const_bytes_97 * 8)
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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.97)")
print("=" * 80)
print(f"Total candidatos base evaluados: {len(candidatos_base)}")
print(f"Total evaluaciones OpenSSL EVP:  {total_openssl}")
print(f"Total evaluaciones SECP256K1:   {total_secp}")
print(f"SECP Hits directos:             {len(hits_secp)}")
print(f"Hits en ct_salphaseion.txt:     {len(hits_salphaseion)}")
print(f"Hits en ct_p32_trailing.txt:    {len(hits_p32)}")
print(f"Hits en ct_cosmic.txt:          {len(hits_cosmic)}")
print(f"Tiempo total:                   {t_end_total:.2f} s ({total_openssl / t_end_total:.1f} ops/s)")

s_yin_pay = "".join(payload_91[i] for i in O_yin_18)
s_yang_pay = "".join(payload_91[i] for i in O_yang_18)
s_o36_pay = "".join(payload_91[i] for i in O_36)
s_c55_pay = "".join(payload_91[i] for i in C_55)

resultados = {
    "paso": "4.97",
    "descripcion": "Orbitas 18 (840 y 798), Resta 42B, Particion Maestra 18*91+27*91=45*91 y Acople 55 Ceros (Suma 10)",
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
    "cadena_yin_18": s_yin_pay,
    "cadena_yang_18": s_yang_pay,
    "cadena_o36": s_o36_pay,
    "cadena_c55": s_c55_pay,
    "coincidencias_dbbi_ceros": zeros_dbbi,
    "tiempo_segundos": round(t_end_total, 2)
}

out_path = BASE_DIR / "paso_4_97_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {out_path}")
