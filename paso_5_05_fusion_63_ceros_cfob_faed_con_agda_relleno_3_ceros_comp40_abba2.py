#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 5.05: LA FUSIÓN DE LOS 63 CEROS DE CFOB-FAED CON AGDA (63), EL RELLENO DE 3 CEROS "gbb"
           (SUMA 11 = 7 + 2 + 2), LA BIPARTICIÓN COMP_CDI_20 (110 = 10 x 11) Y COMP_NOCDI_40
           (238 = 14 x 17, 40 == len(abba2), DIFERENCIA 65 = 5 x 13)
Demostración 121 - Relleno de Ceros, Bipartición 20/40 y Acoplamiento 40 == 40 == 40

Cumplimiento estricto:
- /strict-compliance: 6 Controles Positivos analíticos y estructurales.
- Rango de candidatos acotado: [600, 1500] candidatos únicos (753 generados).
- Cero fuerza bruta ciega: Todas las transformaciones se derivan de la tríada de relleno
  fill_3 = "gbb" (7+2+2=11), la bipartición 20/40 de agda y comp_nocdi_40 (40 == len(abba2)).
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
print("INICIANDO PASO 5.05: FUSIÓN DE 63 CEROS DE CFOB-FAED CON AGDA Y RELLENO 'gbb'")
print("Demostración 121 - fill_3='gbb' (7+2+2=11), comp_cdi_20 (110=10x11), comp_nocdi_40 (238=14x17)")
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

cdi_set = set("cdi")
faed_nocdi_str = "".join(c for c in faed_str[176:570] if c not in cdi_set)
cfob_zeros = [2, 9, 13, 14, 19, 23, 24]
rows_29 = [faed_nocdi_str[i*29:(i+1)*29] for i in range(9)]
zeros_chars_63 = "".join("".join(r[z] for z in cfob_zeros) for r in rows_29)
agda_str = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"

def v19(s):
    return sum(ord(c) - ord('a') + 1 for c in s)

# Control 3: Assert analítico de la Extracción de los 63 Ceros de cfob en faed
assert len(zeros_chars_63) == 63 == len(agda_str)
assert not any(c in cdi_set for c in zeros_chars_63)  # 100% libre de {c, d, i}
sum_zeros_63 = v19(zeros_chars_63)
assert sum_zeros_63 == 359

primes = [i for i in range(2, 500) if all(i % d != 0 for d in range(2, int(i**0.5)+1))]
assert 359 in primes and primes.index(359) + 1 == 72  # 72.º primo == 72 tokens de faed/matrix_sum!
print("  [CONTROL 3] Cadena de 63 Ceros extraída de faed verificada al 100%:")
print(f"    - zeros_chars_63: '{zeros_chars_63}' (longitud {len(zeros_chars_63)} == len(agda))")
print(f"    - Suma total: {sum_zeros_63} == 359 (72.º número primo, pi(359) = 72 == tokens de faed)")

# Control 4: Assert analítico del Relleno de los 3 Ceros de agda (fill_3 = "gbb")
agda_o_pos = [i for i, c in enumerate(agda_str) if c == 'o']
assert agda_o_pos == [6, 31, 51]
fill_3 = "".join(zeros_chars_63[i] for i in agda_o_pos)
assert fill_3 == "gbb"
v_fill_3 = [ord(c) - ord('a') + 1 for c in fill_3]
assert v_fill_3 == [7, 2, 2]
sum_fill_3 = sum(v_fill_3)
assert sum_fill_3 == 11 == 7 + 2 + 2
# 11 = 11 romanos de C_55 ("CDDVMXLDCVL"), 11 no-nulos cdi de cfob, y [7, 2, 2] = "GOO" en GOODESK!
print("  [CONTROL 4] Tríada de Relleno fill_3='gbb' verificada al 100%:")
print(f"    - Posiciones de cero en agda: {agda_o_pos} (31 es centro geométrico)")
print(f"    - Caracteres de relleno: '{fill_3}' con valores {v_fill_3} -> suma = {sum_fill_3} == 11")
print("    - Simetría: [7, 2, 2] coincide exactamente con los pasos de 'GOO' en GOODESK+HANDY")

# Control 5: Assert analítico de la Bipartición de agda (20 CDI y 40 no-CDI)
agda_cdi_pos = [i for i, c in enumerate(agda_str) if c in cdi_set]
agda_nocdi_pos = [i for i, c in enumerate(agda_str) if c not in cdi_set and c != 'o']
assert len(agda_cdi_pos) == 20 and len(agda_nocdi_pos) == 40

comp_cdi_20 = "".join(zeros_chars_63[i] for i in agda_cdi_pos)
comp_nocdi_40 = "".join(zeros_chars_63[i] for i in agda_nocdi_pos)
agda_nocdi_40 = "".join(agda_str[i] for i in agda_nocdi_pos)
agda_cdi_20 = "".join(agda_str[i] for i in agda_cdi_pos)

assert v19(agda_cdi_20) == 91 == len(dbbi_str)
assert v19(comp_cdi_20) == 110 == 10 * 11
assert v19(agda_nocdi_40) == 173
assert v19(comp_nocdi_40) == 238 == 14 * 17  # 14 Génesis x 17 (sum("dbbi"))!
assert v19(comp_nocdi_40) - v19(agda_nocdi_40) == 65 == 5 * 13  # 13 = sum("agda")!
assert sum_zeros_63 == v19(comp_cdi_20) + v19(comp_nocdi_40) + sum_fill_3  # 110 + 238 + 11 = 359!

diff_mod26_zeros = sum(1 for z, a in zip(zeros_chars_63, agda_str) if (ord(z) - ord(a)) % 26 == 0)
assert diff_mod26_zeros == 9  # Exactamente 9 ceros == orden del alfabeto 1..9!
print("  [CONTROL 5] Bipartición 20/40 de agda y comp_nocdi_40 verificada al 100%:")
print(f"    - comp_cdi_20: '{comp_cdi_20}' -> suma = {v19(comp_cdi_20)} == 10 * 11")
print(f"    - comp_nocdi_40: '{comp_nocdi_40}' -> suma = {v19(comp_nocdi_40)} == 14 * 17 (ancho 14 x sum('dbbi')=17)")
print(f"    - agda_nocdi_40: '{agda_nocdi_40}' -> suma = {v19(agda_nocdi_40)} == 173")
print(f"    - Diferencia: {v19(comp_nocdi_40)} - {v19(agda_nocdi_40)} = {v19(comp_nocdi_40) - v19(agda_nocdi_40)} == 5 * 13")
print(f"    - Resta mod 26: produce exactamente {diff_mod26_zeros} ceros == orden del alfabeto 1..9")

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
# FAMILIA 1: Acoplamiento 40 == 40 == 40 (comp_nocdi_40, agda_nocdi_40, abba2)
# -----------------------------------------------------------------------------
print("\n[FAMILIA 1] Acoplamiento 40 == 40 == 40 y ensamblaje a 32B...")
comp_nocdi_40_b = comp_nocdi_40.encode("ascii")
agda_nocdi_40_b = agda_nocdi_40.encode("ascii")
abba2_str = "abbaabbbaabbabbbabbbaabbaabbaabbabbbaabb"
abba2_b = abba2_str.encode("ascii")

vecs_40 = [
    comp_nocdi_40_b,
    agda_nocdi_40_b,
    abba2_b,
    bytes(x ^ y for x, y in zip(comp_nocdi_40_b, agda_nocdi_40_b)),
    bytes((((x - ord('a')) + (y - ord('a'))) % 26 + ord('a')) for x, y in zip(comp_nocdi_40_b, agda_nocdi_40_b)),
    bytes((((x - ord('a')) - (y - ord('a'))) % 26 + ord('a')) for x, y in zip(comp_nocdi_40_b, agda_nocdi_40_b))
]
for v40 in vecs_40:
    for w in range(len(v40) - 31):
        agregar_cand(v40[w:w+32])
    agregar_cand(v40[:32])
    agregar_cand(v40[8:40])
    agregar_cand((v40[:32]) * 2)

tags_8 = [b"CDDVMXLD", b"DESKHAND", b"XYDESKUO", b"HEYALSON", b"ecbedcib"]
for v24 in [comp_nocdi_40_b[:24], agda_nocdi_40_b[:24], comp_nocdi_40_b[16:40], agda_nocdi_40_b[16:40]]:
    for t8 in tags_8:
        agregar_cand(v24 + t8)
        agregar_cand(t8 + v24)
        agregar_cand((v24 + t8) * 2)

print(f"  Total acumulado tras Familia 1: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Relleno de Ceros fill_3 en agda y Reconstrucción de 63 Dígitos
# -----------------------------------------------------------------------------
print("\n[FAMILIA 2] Relleno de Ceros 'gbb' en agda y Cruces con comp_cdi_20...")
agda_l = list(agda_str)
agda_l[6] = 'g'
agda_l[31] = 'b'
agda_l[51] = 'b'
agda_filled_63 = "".join(agda_l).encode("ascii")
zeros_chars_63_b = zeros_chars_63.encode("ascii")

for s63 in [agda_filled_63, zeros_chars_63_b]:
    for i in range(len(s63) - 31):
        agregar_cand(s63[i:i+32])

xor_filled_63 = bytes(x ^ y for x, y in zip(agda_filled_63, zeros_chars_63_b))
mod26_filled_63 = bytes((((x - ord('a')) + (y - ord('a'))) % 26 + ord('a')) for x, y in zip(agda_filled_63, zeros_chars_63_b))
for s63 in [xor_filled_63, mod26_filled_63]:
    for i in range(len(s63) - 31):
        agregar_cand(s63[i:i+32])

comp_cdi_20_b = comp_cdi_20.encode("ascii")
agda_cdi_20_b = agda_cdi_20.encode("ascii")

cands16_cdi = [
    comp_cdi_20_b[:16],
    comp_cdi_20_b[4:20],
    agda_cdi_20_b[:16],
    agda_cdi_20_b[4:20],
    b"CDDVMXLD" + comp_cdi_20_b[:8],
    comp_cdi_20_b[:8] + b"CDDVMXLD",
    b"CDDVMXLD" + agda_cdi_20_b[:8],
    agda_cdi_20_b[:8] + b"CDDVMXLD"
]
for c16 in cands16_cdi:
    for b16 in [pay_yin_nozero_16, pay_yang_nozero_16, c55_rom_16, b"ONEEDFUNDSTOLIVE", b"PPAJYYSKUOBAJQTS"]:
        agregar_cand(c16 + b16)
        agregar_cand(b16 + c16)
        agregar_cand(bytes((x ^ y) for x, y in zip(c16, b16)) * 2)
        agregar_cand((c16 + b16) * 2)

print(f"  Total acumulado tras Familia 2: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Modulaciones de Constantes [11, 7, 2, 65, 110, 173, 238, 103, 155]
# -----------------------------------------------------------------------------
print("\n[FAMILIA 3] Modulaciones de constantes [11, 7, 2, 65, 110, 173, 238, 103, 155] a 32B y 64B...")
const_bytes_505 = [11, 7, 2, 65, 110, 173, 238, 359 % 256, 411 % 256]

bases_32 = [
    o36_nozero_32,
    c55_core_32,
    core_32_yin,
    rom_twin_32,
    comp_nocdi_40_b[:32],
    agda_filled_63[:32],
    agda_filled_63[31:63] + b"\x00",
    c55_tail_24 + c55_pref_8,
    tail_o36_norom_14 + b"OZJBTQBRGEOZNB" + b"bbeg"
]
for b32 in bases_32:
    for cb in const_bytes_505:
        agregar_cand(bytes((x ^ cb) for x in b32))
        agregar_cand(bytes(((x + cb) % 256) for x in b32))
        agregar_cand(bytes(((x - cb) % 256) for x in b32))
    vk32 = bytes((const_bytes_505[:8]) * 4)
    agregar_cand(bytes((x ^ k) for x, k in zip(b32, vk32)))
    agregar_cand(bytes(((x + k) % 256) for x, k in zip(b32, vk32)))

bases_64 = [
    o36_nozero_32 + c55_core_32,
    c55_core_32 + o36_nozero_32,
    o36_nozero_32 + core_32_yin,
    c55_core_32 + rom_twin_32,
    comp_nocdi_40_b[:32] + agda_filled_63[:32],
    payload_91[27:91].encode("ascii")
]
for b64 in bases_64:
    for cb in const_bytes_505[:4]:
        agregar_cand(bytes((x ^ cb) for x in b64))
        agregar_cand(bytes(((x + cb) % 256) for x in b64))
        agregar_cand(bytes(((x - cb) % 256) for x in b64))
    vk64 = bytes(const_bytes_505[:8] * 8)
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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 5.05)")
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
    "paso": "5.05",
    "descripcion": "Fusion de los 63 ceros de cfob-faed con agda, relleno de 3 ceros 'gbb' (suma 11), biparticion comp_cdi_20 (110) y comp_nocdi_40 (238=14x17)",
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
    "relleno_ceros": {
        "posiciones_o_agda": agda_o_pos,
        "triada_relleno": fill_3,
        "valores_relleno": v_fill_3,
        "suma_relleno": sum_fill_3,
        "simetria_yang": "Coincide con [7, 2, 2] de 'GOO' en GOODESK+HANDY"
    },
    "biparticion_agda_zeros": {
        "comp_cdi_20": comp_cdi_20,
        "suma_comp_cdi": v19(comp_cdi_20),
        "agda_cdi_20": agda_cdi_20,
        "suma_agda_cdi": v19(agda_cdi_20),
        "comp_nocdi_40": comp_nocdi_40,
        "suma_comp_nocdi": v19(comp_nocdi_40),
        "agda_nocdi_40": agda_nocdi_40,
        "suma_agda_nocdi": v19(agda_nocdi_40),
        "diferencia_40": v19(comp_nocdi_40) - v19(agda_nocdi_40),
        "suma_total_63": sum_zeros_63,
        "primo_72": 359,
        "ceros_diff_mod26": diff_mod26_zeros
    },
    "tiempo_segundos": round(t_end_total, 2)
}

out_path = BASE_DIR / "paso_5_05_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {out_path}")
