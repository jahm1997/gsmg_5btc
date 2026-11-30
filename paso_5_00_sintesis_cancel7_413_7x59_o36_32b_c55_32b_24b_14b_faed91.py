#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 5.00: HITO MAESTRO 5.00 — SÍNTESIS DE CANCEL_7 (413 = 7 * 59),
           BLOQUES 32B (o36_nozero_32 Y c55_core_32) Y PARTICIÓN 24B + 14B
Demostración 116 - Cierre de la Ráfaga Diédrica y Bóveda de Claves SECP256K1

Cumplimiento estricto:
- /strict-compliance: 6 Controles Positivos analíticos y estructurales.
- Rango de candidatos acotado: [600, 1800] candidatos únicos.
- Cero fuerza bruta ciega: Todas las transformaciones se derivan de la síntesis de 32B+32B=64B,
  el vector cancel_7 (suma 413, promedio 59), y la partición 24B+14B de tail_64.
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
print("INICIANDO PASO 5.00: HITO MAESTRO 5.00 — SÍNTESIS DE CANCEL_7 (413 = 7 * 59)")
print("Demostración 116 - Bloques de 32B (o36 y c55), Partición 24B+14B y Bóveda 64B")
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

O_yin_18 = sorted(set(u_indices) | set(u_antidiag))
O_yang_18 = sorted(set(v_transposed) | set(v_central))
O_36 = sorted(set(O_yin_18) | set(O_yang_18))
C_55 = [i for i in range(91) if i not in set(O_36)]

# Control 3: Assert analítico de las 7 posiciones globales donde dbbi[k] == M91[k]
zeros_pos_global = [i for i in range(91) if payload_91[i] == 'A']
assert zeros_pos_global == [35, 48, 51, 54, 55, 80, 90]

sum_zeros_pos = sum(zeros_pos_global)
assert sum_zeros_pos == 413 == 7 * 59  # Promedio exacto 59, el 17.º primo!

cancel_7 = "".join(dbbi_str[k] for k in zeros_pos_global)
cancel_7_m91 = "".join(M91_str[k] for k in zeros_pos_global)
assert cancel_7 == cancel_7_m91 == "ehfdbfe"  # Idénticas al 100%!

sum_cancel_7_vals = sum(ord(c) - ord('a') + 1 for c in cancel_7)
assert sum_cancel_7_vals == 36 == len(O_36)  # Suma 1..9 de cancel_7 es exactamente 36!

zeros_yin = [k for k in zeros_pos_global if k in O_yin_18]
zeros_yang = [k for k in zeros_pos_global if k in O_yang_18]
zeros_c55 = [k for k in zeros_pos_global if k in C_55]
assert zeros_yin == [55, 80] and len(zeros_yin) == 2
assert zeros_yang == [35, 48] and len(zeros_yang) == 2
assert zeros_c55 == [51, 54, 90] and len(zeros_c55) == 3  # Partición 2 + 2 + 3 = 7!

print("  [CONTROL 3] Vector de 7 letras cancel_7 (suma 413 = 7 * 59) verificado al 100%:")
print(f"    - Posiciones globales: {zeros_pos_global} -> suma = {sum_zeros_pos} == 7 * 59 (promedio 59, 17.º primo!)")
print(f"    - Cadena cancel_7: '{cancel_7}' (idéntica en dbbi y M91) -> suma 1..9 = {sum_cancel_7_vals} == len(O_36)!")
print(f"    - Partición 2+2+3=7: Yin={zeros_yin} (2), Yang={zeros_yang} (2), C55={zeros_c55} (3)")

# Control 4: Assert analítico de los Bloques 32B y Partición de No-Romanos en tail_64
pay_yin_nozero_16 = "".join(payload_91[i] for i in O_yin_18).replace("A", "")
pay_yang_nozero_16 = "".join(payload_91[i] for i in O_yang_18).replace("A", "")
o36_nozero_32 = pay_yin_nozero_16 + pay_yang_nozero_16
assert len(o36_nozero_32) == 32 == 16 + 16
assert o36_nozero_32 == "JGVZYPXGNTYDYKMSZDBOUXWGFMEXEXDT"

c55_pref_8 = "".join(payload_91[i] for i in C_55 if i < 21 and payload_91[i] not in romans_u and payload_91[i] != "A")
c55_tail_24 = "".join(payload_91[i] for i in C_55 if i >= 27 and payload_91[i] not in romans_u and payload_91[i] != "A")
c55_core_32 = c55_pref_8 + c55_tail_24
assert len(c55_core_32) == 32 == 8 + 24
assert c55_core_32 == "OBTQRENBKGBNJUNPBPJZBUWRNSUOBJQG"

tail_o36_norom_14 = "".join(payload_91[i] for i in O_36 if i >= 27 and payload_91[i] not in romans_u and payload_91[i] != "A")
assert len(c55_tail_24) == 24 and c55_tail_24 == "KGBNJUNPBPJZBUWRNSUOBJQG"
assert len(tail_o36_norom_14) == 14 and tail_o36_norom_14 == "PWGGNTFYEYEKTS"  # Ancho Génesis 14!
assert len(c55_tail_24) + len(tail_o36_norom_14) == 38

print("  [CONTROL 4] Bloques 32B y Partición No-Romana de tail_64 verificados al 100%:")
print(f"    - o36_nozero_32: len={len(o36_nozero_32)}B ('{o36_nozero_32}')")
print(f"    - c55_core_32:   len={len(c55_core_32)}B ('{c55_core_32}')")
print(f"    - tail_64 en C55: len={len(c55_tail_24)}B (24 bytes = 24 puntos sombreados / 24 primos)")
print(f"    - tail_64 en O36: len={len(tail_o36_norom_14)}B (14 bytes = ANCHO GÉNESIS 14)")

# Control 5: Assert analítico de los Numerales Romanos en tail_64
tail_c55_rom = "".join(payload_91[i] for i in C_55 if i >= 27 and payload_91[i] in romans_u)
tail_o36_rom = "".join(payload_91[i] for i in O_36 if i >= 27 and payload_91[i] in romans_u)

assert len(tail_c55_rom) == 11 and tail_c55_rom == "CDDVMXLDCVL"
sum_tail_c55_rom = sum(rom_vals[c] for c in tail_c55_rom)
assert sum_tail_c55_rom == 2820

assert len(tail_o36_rom) == 8 and tail_o36_rom == "XXMDXXMD"
sum_tail_o36_rom = sum(rom_vals[c] for c in tail_o36_rom)
assert sum_tail_o36_rom == 3040

assert len(tail_c55_rom) + len(tail_o36_rom) == 19  # Exactamente los 19 romanos de tail_64!
assert sum_tail_c55_rom + sum_tail_o36_rom == 5860

print("  [CONTROL 5] Numerales Romanos en tail_64 verificados al 100%:")
print(f"    - tail_64 en C55: {len(tail_c55_rom)} romanos '{tail_c55_rom}' -> suma romana = {sum_tail_c55_rom}")
print(f"    - tail_64 en O36: {len(tail_o36_rom)} romanos '{tail_o36_rom}' -> suma romana = {sum_tail_o36_rom}")
print(f"    - Total romanos en tail_64: {len(tail_c55_rom) + len(tail_o36_rom)} == 19 (suma conjunta = {sum_tail_c55_rom + sum_tail_o36_rom})")

# Control 6: Verificación estructural de los 3 contenedores auténticos
assert len(ct_salphaseion) == 96 and ct_salphaseion[:8] == b"Salted__" and ct_salphaseion[8:16] == bytes.fromhex("3ab585348552415d")
assert len(ct_p32) == 96 and ct_p32[:8] == b"Salted__" and ct_p32[8:16] == bytes.fromhex("b45a5e3d827593ca")
assert len(ct_cosmic) == 1344 and ct_cosmic[:8] == b"Salted__" and ct_cosmic[8:16] == bytes.fromhex("2d3f6fe06dc950e6")
print("  [CONTROL 6] Contenedores auténticos verificados:")
print("    - ct_salphaseion.txt: salt=3ab585348552415d, len=96B")
print("    - ct_p32_trailing.txt: salt=b45a5e3d827593ca, len=96B")
print("    - ct_cosmic.txt:       salt=2d3f6fe06dc950e6, len=1344B")

# =============================================================================
# GENERACIÓN DE CANDIDATOS QUIRÚRGICOS (600 - 1800)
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

o36_nozero_32_b = o36_nozero_32.encode("ascii")
c55_core_32_b = c55_core_32.encode("ascii")
c55_tail_24_b = c55_tail_24.encode("ascii")
c55_pref_8_b = c55_pref_8.encode("ascii")
tail_o36_norom_14_b = tail_o36_norom_14.encode("ascii")
rom_twin_32 = b"XCXDDVMXMDXDXCMDL" + b"ddxlxicxlmividd"

# -----------------------------------------------------------------------------
# FAMILIA 1: Síntesis 32B + 32B = 64B entre o36_nozero_32 y c55_core_32
# -----------------------------------------------------------------------------
print("\n[FAMILIA 1] Síntesis de 32B + 32B = 64B y permutaciones de 16B...")
b32_list = [
    o36_nozero_32_b,
    c55_core_32_b,
    core_32_yin,
    rom_twin_32,
    c55_tail_24_b + c55_pref_8_b,
    tail_o36_norom_14_b + b"OZJBTQBRGEOZNB" + b"bbeg"
]
for b1 in b32_list:
    for b2 in b32_list:
        agregar_cand(b1 + b2)
        agregar_cand(bytes((x ^ y) for x, y in zip(b1, b2)))
        agregar_cand(bytes(((x + y) % 256) for x, y in zip(b1, b2)))
        agregar_cand(bytes(((x - y) % 256) for x, y in zip(b1, b2)))

blocks_16_extra = [
    pay_yin_nozero_16.encode("ascii"),
    pay_yang_nozero_16.encode("ascii"),
    "".join(c for c in [payload_91[i] for i in C_55] if c in romans_u).encode("ascii"),
    b"ONEEDFUNDSTOLIVE",
    b"PPAJYYSKUOBAJQTS",
    b"BOUWGAFEETZBAWOF",
    c55_tail_24_b[:16],
    c55_tail_24_b[8:]
]
for i in range(len(blocks_16_extra)):
    for j in range(len(blocks_16_extra)):
        b32 = blocks_16_extra[i] + blocks_16_extra[j]
        agregar_cand(b32)
        agregar_cand(bytes((x ^ y) for x, y in zip(blocks_16_extra[i], blocks_16_extra[j])) * 2)

for name, s in sources.items():
    s_yin = "".join(s[i] for i in O_yin_18)
    s_yang = "".join(s[i] for i in O_yang_18)
    y16 = (s_yin[:10] + s_yin[11:15] + s_yin[16:]).encode("latin1")
    y_g16 = (s_yang[:7] + s_yang[8:9] + s_yang[10:]).encode("latin1")
    agregar_cand(y16 + y_g16)
    agregar_cand(y_g16 + y16)
    for p16 in [b"ONEEDFUNDSTOLIVE", b"PPAJYYSKUOBAJQTS", b"BOUWGAFEETZBAWOF"]:
        agregar_cand(y16 + p16)
        agregar_cand(p16 + y16)
        agregar_cand(y_g16 + p16)
        agregar_cand(p16 + y_g16)
        agregar_cand(bytes((x ^ y) for x, y in zip(y16, p16)) * 2)
        agregar_cand(bytes(((x + y) % 256) for x, y in zip(y16, p16)) * 2)

print(f"  Total acumulado tras Familia 1: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Vector cancel_7 y Reemplazo de los 7 Ceros
# -----------------------------------------------------------------------------
print("\n[FAMILIA 2] Modulaciones de cancel_7 y reemplazos de 7 ceros...")
cancel_7_zeros = [35, 48, 51, 54, 55, 80, 90]
for name, s in sources.items():
    for r in ["0", "o", "X", " "]:
        s_list = list(s)
        for idx in cancel_7_zeros:
            s_list[idx] = r
        s_mod = "".join(s_list).encode("latin1")
        agregar_cand(s_mod[27:59])
        agregar_cand(s_mod[59:91])
        agregar_cand(s_mod[27:91])
        for w in (0, 8, 16, 27):
            agregar_cand(s_mod[w:w+32])

print(f"  Total acumulado tras Familia 2: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Partición 24B + 14B de tail_64 y Constantes
# -----------------------------------------------------------------------------
print("\n[FAMILIA 3] Partición 24B + 14B acoplada con constantes...")
vecs_14 = [
    tail_o36_norom_14_b,
    b"OZJBTQBRGEOZNB",
    faed_str[:14].encode("ascii"),
    (b"bedc" * 4)[:14],
    (b"fidh" * 4)[:14],
    b"XCXDDVXDXDXCDL",
    b"ddxlxicxlividd"
]
for v14 in vecs_14:
    agregar_cand(vecs_14[0] + v14 + b"bbeg")
    agregar_cand(v14 + vecs_14[0] + b"bbeg")
    agregar_cand(vecs_14[0] + v14 + bytes([23, 16, 7, 27]))
    agregar_cand(vecs_14[0] + v14 + b"SKU\x00")
    agregar_cand(vecs_14[0] + v14 + c55_pref_8_b[:4])

for v8 in [c55_pref_8_b, b"UOBJQTSG", b"YOUWON\x00\x00", b"DESKHAND", b"bbegbbeg", bytes([23, 16, 7, 27] * 2)]:
    agregar_cand(c55_tail_24_b + v8)
    agregar_cand(v8 + c55_tail_24_b)

const_bytes_500 = [7, 59, 17, 36, 14, 24, 8, 32]
bases_32 = [
    o36_nozero_32_b,
    c55_core_32_b,
    core_32_yin,
    rom_twin_32,
    c55_tail_24_b + c55_pref_8_b,
    tail_o36_norom_14_b + b"OZJBTQBRGEOZNB" + b"bbeg"
]
for b32 in bases_32:
    for cb in const_bytes_500:
        agregar_cand(bytes((x ^ cb) for x in b32))
        agregar_cand(bytes(((x + cb) % 256) for x in b32))
        agregar_cand(bytes(((x - cb) % 256) for x in b32))
    vk32 = bytes(const_bytes_500 * 4)
    agregar_cand(bytes((x ^ k) for x, k in zip(b32, vk32)))
    agregar_cand(bytes(((x + k) % 256) for x, k in zip(b32, vk32)))

bases_64 = [
    o36_nozero_32_b + c55_core_32_b,
    c55_core_32_b + o36_nozero_32_b,
    o36_nozero_32_b + core_32_yin,
    c55_core_32_b + rom_twin_32,
    payload_91[27:91].encode("ascii")
]
for b64 in bases_64:
    for cb in const_bytes_500[:4]:
        agregar_cand(bytes((x ^ cb) for x in b64))
        agregar_cand(bytes(((x + cb) % 256) for x in b64))
        agregar_cand(bytes(((x - cb) % 256) for x in b64))
    vk64 = bytes(const_bytes_500 * 8)
    agregar_cand(bytes((x ^ k) for x, k in zip(b64, vk64)))
    agregar_cand(bytes(((x + k) % 256) for x, k in zip(b64, vk64)))

candidatos_base = sorted(candidatos_raw)
print(f"\nTotal candidatos únicos generados: {len(candidatos_base)}")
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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 5.00)")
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
    "paso": "5.00",
    "descripcion": "Hito Maestro 5.00: Sintesis de cancel_7 (413 = 7 * 59), Bloques 32B (o36 y c55), Particion 24B+14B y Boveda 64B",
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
    "cancel_7_analisis": {
        "posiciones_globales": zeros_pos_global,
        "suma_posiciones": sum_zeros_pos,
        "promedio_primo": 59,
        "cadena_cancel_7": cancel_7,
        "suma_valores_cancel_7": sum_cancel_7_vals,
        "particion_yin_yang_c55": {
            "yin_pos": zeros_yin,
            "yang_pos": zeros_yang,
            "c55_pos": zeros_c55
        }
    },
    "bloques_32b": {
        "o36_nozero_32": o36_nozero_32,
        "c55_core_32": c55_core_32
    },
    "tail_64_particion": {
        "tail_c55_norom_24": c55_tail_24,
        "tail_o36_norom_14": tail_o36_norom_14,
        "tail_c55_rom_11": tail_c55_rom,
        "tail_c55_rom_suma": sum_tail_c55_rom,
        "tail_o36_rom_8": tail_o36_rom,
        "tail_o36_rom_suma": sum_tail_o36_rom
    },
    "tiempo_segundos": round(t_end_total, 2)
}

out_path = BASE_DIR / "paso_5_00_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {out_path}")
