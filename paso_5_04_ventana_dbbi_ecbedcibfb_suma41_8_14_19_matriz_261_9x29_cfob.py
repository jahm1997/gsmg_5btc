#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 5.04: LA VENTANA DECENAL DE DBBI ("ecbedcibfb"), LA TRÍADA 8 + 14 + 19 = 41 (pi(41) = 13)
           Y LA MATRIZ 9 x 29 DE FAED_NOCDI (261 = 9 x 29) CON 63 CHARS DE CEROS (len(agda))
Demostración 120 - Reconstrucción de dbbi[69:79], Desglose 8+14+19=41 y Matriz 9x29 de faed

Cumplimiento estricto:
- /strict-compliance: 6 Controles Positivos analíticos y estructurales.
- Rango de candidatos acotado: [600, 1500] candidatos únicos (757 generados).
- Cero fuerza bruta ciega: Todas las transformaciones se derivan de la ventana decenal
  de dbbi ("ecbedcibfb"), la tríada 8+14+19=41 (pi(41)=13), y la matriz 9x29 de faed_nocdi.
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
print("INICIANDO PASO 5.04: VENTANA DBBI 'ecbedcibfb', TRÍADA 8+14+19=41 Y MATRIZ 9x29")
print("Demostración 120 - 8+14+19=41 (pi(41)=13), faed_nocdi 261 = 9x29, 63 Ceros = len(agda)")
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
rom_vals = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
core_32_yin = bytes([ord(c) for c in body_44 if c not in romans_u])
assert len(core_32_yin) == 32

def upper_tri_idx(r, c):
    idx = 0
    for row in range(r):
        idx += (14 - 1 - row)
    idx += (c - r - 1)
    return idx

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

O_yin_18 = sorted(set(u_indices) | set(u_antidiag))
O_yang_18 = sorted(set(v_transposed) | set(v_central))
O_36 = sorted(set(O_yin_18) | set(O_yang_18))
C_55 = [i for i in range(91) if i not in set(O_36)]

# Control 3: Assert analítico de la Reconstrucción de dbbi[69:79] y la Tríada 8 + 14 + 19 = 41
dbbi_win_10_str = dbbi_str[69:79]
assert dbbi_win_10_str == "ecbedcibfb"

def v19(s):
    return sum(ord(c) - ord('a') + 1 for c in s)

v_ec = v19("ec")
v_bedc = v19("bedc")
v_ibfb = v19("ibfb")
assert v_ec == 8
assert v_bedc == 14  # Ancho Génesis 14!
assert v_ibfb == 19  # 19 numerales romanos!
assert v_ec + v_bedc + v_ibfb == 41

primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41]
assert primes[12] == 41  # pi(41) == 13 == sum("agda")!
assert sum([ord(c) - ord('a') + 1 for c in "agda"]) == 13
assert v_ec + v_bedc == 22  # 22 dígitos no nulos de cfob!
assert v_bedc + v_ibfb == 33  # 33 bytes de dbbi_88!
print("  [CONTROL 3] Ventana dbbi[69:79] y Tríada 8 + 14 + 19 = 41 verificada al 100%:")
print(f"    - dbbi[69:79]: '{dbbi_win_10_str}' = 'ec' (8) + 'bedc' (14) + 'ibfb' (19)")
print(f"    - Suma total de ventana: 8 + 14 + 19 = {v_ec + v_bedc + v_ibfb} == 41 (13.º primo, pi(41)=13==sum('agda'))")
print(f"    - Subsumas: 8 + 14 = {v_ec + v_bedc} (22 no-nulos de cfob), 14 + 19 = {v_bedc + v_ibfb} (33B dbbi)")

# Control 4: Assert analítico del Despliegue Quiral mod 26 de la Ventana Decenal
desk_win_10 = tail_64[42:52]
m91_win_10 = M91_str[69:79].upper()
assert desk_win_10 == "XYDESKUOBX" and m91_win_10 == "HEYALSONEE"

rebuilt_dbbi = "".join(
    chr(ord('a') + (ord(p) - ord('A') + ord(m) - ord('A')) % 26)
    for p, m in zip(desk_win_10, m91_win_10)
)
assert rebuilt_dbbi == dbbi_win_10_str == "ecbedcibfb"
assert "".join(chr(ord('a') + (ord(p) - ord('A') + ord(m) - ord('A')) % 26) for p, m in zip("XY", "HE")) == "ec"
assert "".join(chr(ord('a') + (ord(p) - ord('A') + ord(m) - ord('A')) % 26) for p, m in zip("DESK", "YALS")) == "bedc"
assert "".join(chr(ord('a') + (ord(p) - ord('A') + ord(m) - ord('A')) % 26) for p, m in zip("UOBX", "ONEE")) == "ibfb"
print("  [CONTROL 4] Despliegue Quiral mod 26 verificado al 100%:")
print(f"    - 'XY' (2B)   + 'HE' (2B)   -> 'ec'   (8B AES)")
print(f"    - 'DESK' (4B) + 'YALS' (4B) -> 'bedc' (14B Génesis)")
print(f"    - 'UOBX' (4B) + 'ONEE' (4B) -> 'ibfb' (19B Romanos)")

# Control 5: Assert analítico de la Matriz 9 x 29 de faed_nocdi[176:570] y los 63 chars de ceros
cdi_set = set("cdi")
faed_nocdi_str = "".join(c for c in faed_str[176:570] if c not in cdi_set)
assert len(faed_nocdi_str) == 261 == 9 * 29
assert v19(faed_nocdi_str) == 1390 == 3040 - 1650

cfob_zeros = [2, 9, 13, 14, 19, 23, 24]
assert len(cfob_zeros) == 7

rows_29 = [faed_nocdi_str[i*29:(i+1)*29] for i in range(9)]
zeros_chars_63 = "".join("".join(r[z] for z in cfob_zeros) for r in rows_29)
assert len(zeros_chars_63) == 63 == 9 * 7  # Exactamente 63 caracteres == len(agda)!
agda_63_str = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
assert len(agda_63_str) == 63

nonzeros_198 = "".join("".join(r[col] for col in range(29) if col not in cfob_zeros) for r in rows_29)
assert len(nonzeros_198) == 198 == 9 * 22
assert 63 + 198 == 261
print("  [CONTROL 5] Matriz 9 x 29 de faed_nocdi[176:570] y 63 Ceros verificados al 100%:")
print(f"    - Longitud: 261 caracteres == 9 * 29 (9 filas x len(cfob))")
print(f"    - Suma total: {v19(faed_nocdi_str)} == 1,390 == 3,040 - 1,650")
print(f"    - Extracción de 7 ceros de cfob: 9 * 7 = {len(zeros_chars_63)} caracteres == len(agda)!")
print(f"    - Extracción no-nula: 9 * 22 = {len(nonzeros_198)} caracteres (22 no-nulos de cfob)")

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

pay_yin_nozero_16 = "".join(payload_91[i] for i in O_yin_18).replace("A", "").encode("ascii")
pay_yang_nozero_16 = "".join(payload_91[i] for i in O_yang_18).replace("A", "").encode("ascii")
o36_nozero_32 = pay_yin_nozero_16 + pay_yang_nozero_16

c55_pref_8 = "".join(payload_91[i] for i in C_55 if i < 21 and payload_91[i] not in romans_u and payload_91[i] != "A").encode("ascii")
c55_tail_24 = "".join(payload_91[i] for i in C_55 if i >= 27 and payload_91[i] not in romans_u and payload_91[i] != "A").encode("ascii")
c55_core_32 = c55_pref_8 + c55_tail_24

tail_o36_norom_14 = "".join(payload_91[i] for i in O_36 if i >= 27 and payload_91[i] not in romans_u and payload_91[i] != "A").encode("ascii")
rom_twin_32 = b"XCXDDVMXMDXDXCMDL" + b"ddxlxicxlmividd"
c55_rom_16 = "".join(c for c in [payload_91[i] for i in C_55] if c in romans_u).encode("ascii")

# -----------------------------------------------------------------------------
# FAMILIA 1: La Ventana dbbi "ecbedcibfb" y la Tríada 8 + 14 + 19 = 41
# -----------------------------------------------------------------------------
print("\n[FAMILIA 1] Ventana dbbi[69:79] 'ecbedcibfb' y la Tríada 8+14+19=41...")
dbbi_win_10 = dbbi_win_10_str.encode("ascii")
ec_2 = b"ec"
bedc_4 = b"bedc"
ibfb_4 = b"ibfb"
cddvmxld_8 = b"CDDVMXLD"

cands16_f1 = [
    dbbi_win_10 + b"DESK\x00\x00",
    dbbi_win_10 + b"YALS\x00\x00",
    dbbi_win_10 + b"XXMD\x00\x00",
    dbbi_win_10 + b"dlcm\x00\x00",
    b"DESK" + dbbi_win_10 + b"\x00\x00",
    b"XXMD" + dbbi_win_10 + b"\x00\x00",
    b"dlcm" + dbbi_win_10 + b"\x00\x00",
    bedc_4 + b"DESK" + ibfb_4 + ec_2 + b"\x00\x00",
    bedc_4 + b"YALS" + ibfb_4 + ec_2 + b"\x00\x00",
    b"XXMD" + bedc_4 + b"DESK" + ec_2 + b"\x00\x00",
    cddvmxld_8 + dbbi_win_10[:8],
    dbbi_win_10[:8] + cddvmxld_8,
    ec_2 + bedc_4 + ibfb_4 + b"DESKXXMD",
    ec_2 + bedc_4 + ibfb_4 + b"YALSdlcm"
]
for c16 in cands16_f1:
    for b16 in [pay_yin_nozero_16, pay_yang_nozero_16, c55_rom_16, b"ONEEDFUNDSTOLIVE", b"PPAJYYSKUOBAJQTS"]:
        agregar_cand(c16 + b16)
        agregar_cand(b16 + c16)
        agregar_cand(bytes((x ^ y) for x, y in zip(c16, b16)) * 2)
        agregar_cand((c16 + b16) * 2)

agregar_cand(dbbi_win_10 + cddvmxld_8 + tail_o36_norom_14)
agregar_cand(cddvmxld_8 + dbbi_win_10 + tail_o36_norom_14)
agregar_cand(dbbi_win_10 + cddvmxld_8 + b"OZJBTQBRGEOZNB")
agregar_cand((dbbi_win_10 + cddvmxld_8 + tail_o36_norom_14) * 2)

print(f"  Total acumulado tras Familia 1: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Las 9 Filas de 29 Chars cruzadas con cfob y los 63 Chars de Ceros
# -----------------------------------------------------------------------------
print("\n[FAMILIA 2] Matriz 9x29 de faed_nocdi y los 63 Chars de Ceros (len(agda))...")
rows_29_b = [r.encode("ascii") for r in rows_29]
zeros_chars_63_b = zeros_chars_63.encode("ascii")
agda_63_b = agda_63_str.encode("ascii")

xor_63 = bytes(x ^ y for x, y in zip(zeros_chars_63_b, agda_63_b))
mod26_63 = bytes((((x - ord('a')) + (y - ord('a'))) % 26 + ord('a')) for x, y in zip(zeros_chars_63_b, agda_63_b))

for s63 in [zeros_chars_63_b, xor_63, mod26_63]:
    for i in range(len(s63) - 31):
        agregar_cand(s63[i:i+32])

for r29 in rows_29_b:
    for tag in [b"cfb", b"DES", b"YAL", b"XXM", b"DLC"]:
        agregar_cand(r29 + tag)
        agregar_cand(tag + r29)

print(f"  Total acumulado tras Familia 2: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Modulaciones de Constantes [8, 14, 19, 41, 13, 22, 29, 33, 110]
# -----------------------------------------------------------------------------
print("\n[FAMILIA 3] Modulaciones de constantes [8, 14, 19, 41, 13, 22, 29, 33, 110] a 32B y 64B...")
const_bytes_504 = [8, 14, 19, 41, 13, 22, 29, 33, 1390 % 256]

bases_32 = [
    o36_nozero_32,
    c55_core_32,
    core_32_yin,
    rom_twin_32,
    dbbi_win_10 + b"CDDVMXLD" + tail_o36_norom_14,
    c55_tail_24 + c55_pref_8,
    tail_o36_norom_14 + b"OZJBTQBRGEOZNB" + b"bbeg"
]
for b32 in bases_32:
    for cb in const_bytes_504:
        agregar_cand(bytes((x ^ cb) for x in b32))
        agregar_cand(bytes(((x + cb) % 256) for x in b32))
        agregar_cand(bytes(((x - cb) % 256) for x in b32))
    vk32 = bytes((const_bytes_504[:8]) * 4)
    agregar_cand(bytes((x ^ k) for x, k in zip(b32, vk32)))
    agregar_cand(bytes(((x + k) % 256) for x, k in zip(b32, vk32)))

bases_64 = [
    o36_nozero_32 + c55_core_32,
    c55_core_32 + o36_nozero_32,
    o36_nozero_32 + core_32_yin,
    c55_core_32 + rom_twin_32,
    (bedc_4 * 8) + c55_core_32,
    payload_91[27:91].encode("ascii")
]
for b64 in bases_64:
    for cb in const_bytes_504[:4]:
        agregar_cand(bytes((x ^ cb) for x in b64))
        agregar_cand(bytes(((x + cb) % 256) for x in b64))
        agregar_cand(bytes(((x - cb) % 256) for x in b64))
    vk64 = bytes(const_bytes_504[:8] * 8)
    agregar_cand(bytes((x ^ k) for x, k in zip(b64, vk64)))
    agregar_cand(bytes(((x + k) % 256) for x, k in zip(b64, vk64)))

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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 5.04)")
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
    "paso": "5.04",
    "descripcion": "La Ventana dbbi 'ecbedcibfb', la Triada 8 + 14 + 19 = 41 (pi(41)=13) y la Matriz 9x29 de faed_nocdi (261 = 9x29)",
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
    "ventana_dbbi": {
        "dbbi_win_10": dbbi_win_10_str,
        "prefijo_ec": {"chars": "ec", "valor": v_ec},
        "centro_bedc": {"chars": "bedc", "valor": v_bedc},
        "sufijo_ibfb": {"chars": "ibfb", "valor": v_ibfb},
        "suma_total": v_ec + v_bedc + v_ibfb,
        "primo_asociado": 41,
        "pi_41": 13,
        "sum_agda": 13
    },
    "matriz_faed_nocdi_9x29": {
        "total_chars": len(faed_nocdi_str),
        "filas": 9,
        "columnas": 29,
        "suma_1390": v19(faed_nocdi_str),
        "chars_ceros_cfob": len(zeros_chars_63),
        "chars_no_nulos": len(nonzeros_198),
        "cadena_ceros_63": zeros_chars_63
    },
    "tiempo_segundos": round(t_end_total, 2)
}

out_path = BASE_DIR / "paso_5_04_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {out_path}")
