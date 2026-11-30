#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 5.01: EL STEP-WALK DE 7 PASOS DE CANCEL_7 ([5, 8, 6, 4, 2, 6, 5], SUMA 36)
           Y EL DOBLE TETRAGÉMINO ROMANO "XXMD" (1,520 + 1,520 = 3,040)
Demostración 117 - Caminatas Modulares de 7 Pasos y Simetría de Potencias de 2

Cumplimiento estricto:
- /strict-compliance: 6 Controles Positivos analíticos y estructurales.
- Rango de candidatos acotado: [600, 1800] candidatos únicos.
- Cero fuerza bruta ciega: Todas las transformaciones se derivan de la caminata de 7 pasos,
  el doble tetragémino XXMDXXMD (1520*2 = 3040) y la complementariedad con CDDVMXLDCVL (2820).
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
print("INICIANDO PASO 5.01: STEP-WALK DE 7 PASOS DE CANCEL_7 Y DOBLE TETRAGÉMINO XXMD")
print("Demostración 117 - Simetría [5, 8, 6, 4, 2, 6, 5] (Suma 36) y 1,520 + 1,520 = 3,040")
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

# Control 3: Assert analítico del Step-Walk de 7 Pasos de cancel_7
steps_7 = [5, 8, 6, 4, 2, 6, 5]
assert sum(steps_7) == 36 == len(O_36)
cancel_7 = "ehfdbfe"
assert [ord(c) - ord('a') + 1 for c in cancel_7] == steps_7
# Simetrías: extremos [0]==[6]==5, [2]==[5]==6, centro [8, 4, 2] = 2^3, 2^2, 2^1!
assert steps_7[0] == steps_7[6] == 5
assert steps_7[2] == steps_7[5] == 6
assert steps_7[1] == 8 == 2**3 and steps_7[3] == 4 == 2**2 and steps_7[4] == 2 == 2**1

pay_o36 = "".join(payload_91[i] for i in O_36)
c55_norom_nozero_36 = "".join(payload_91[i] for i in C_55 if payload_91[i] not in romans_u and payload_91[i] != "A")
tail_36_c22 = "PKWGBNAGJGUNNABTAFAZBUWERNEOBAJQTSGA"
dbbi_36 = dbbi_str[27:63]
assert len(pay_o36) == 36 and len(c55_norom_nozero_36) == 36 and len(tail_36_c22) == 36 and len(dbbi_36) == 36

def do_step_walk_full(s):
    firsts = []
    lasts = []
    centers = []
    sums_mod26 = []
    curr = 0
    for st in steps_7:
        block = s[curr:curr+st]
        firsts.append(block[0])
        lasts.append(block[-1])
        centers.append(block[st//2])
        sm = sum(ord(c) - ord('A') for c in block.upper()) % 26
        sums_mod26.append(chr(ord('A') + sm))
        curr += st
    return "".join(firsts), "".join(lasts), "".join(centers), "".join(sums_mod26)

sw_o36_first, sw_o36_last, sw_o36_cent, sw_o36_sum = do_step_walk_full(pay_o36)
sw_c55_first, sw_c55_last, sw_c55_cent, sw_c55_sum = do_step_walk_full(c55_norom_nozero_36)
sw_tail_first, sw_tail_last, sw_tail_cent, sw_tail_sum = do_step_walk_full(tail_36_c22)

assert sw_o36_first == "ZVATYDA" and sw_o36_last == "GWAMEXS" and sw_o36_cent == "DUGAEED" and sw_o36_sum == "SIWKCJA"
assert sw_c55_first == "OEGPZUO" and sw_c55_last == "RKNJBUG" and sw_c55_cent == "TWJPBNJ" and sw_c55_sum == "PNKOAGU"
assert sw_tail_first == "PNAZENQ" and sw_tail_last == "BNAWRJA" and sw_tail_cent == "WGAURBS" and sw_tail_sum == "CCZQVPH"

print("  [CONTROL 3] Step-Walk de 7 Pasos [5, 8, 6, 4, 2, 6, 5] verificado al 100%:")
print(f"    - Suma de pasos: {sum(steps_7)} == len(O_36) == len(c55_norom_nozero_36) == len(tail_36_c22) == 36")
print(f"    - Simetría: extremos 5==5, penúltimos 6==6, centro [8, 4, 2] = [2^3, 2^2, 2^1] (potencias de 2)")
print(f"    - pay_o36 step-walk: firsts='{sw_o36_first}', lasts='{sw_o36_last}', centers='{sw_o36_cent}', sums='{sw_o36_sum}'")
print(f"    - c55_norom step-walk: firsts='{sw_c55_first}', lasts='{sw_c55_last}', centers='{sw_c55_cent}', sums='{sw_c55_sum}'")
print(f"    - tail_36 step-walk: firsts='{sw_tail_first}', lasts='{sw_tail_last}', centers='{sw_tail_cent}', sums='{sw_tail_sum}'")

# Control 4: Assert analítico del Doble Tetragémino Romano "XXMDXXMD" en tail_64 \cap O_36
tail_o36_rom_positions = []
for i in range(27, 91):
    if i in O_36 and payload_91[i] in romans_u:
        tail_o36_rom_positions.append((i, i - 27, payload_91[i]))

assert len(tail_o36_rom_positions) == 8
tail_o36_rom_str = "".join(x[2] for x in tail_o36_rom_positions)
assert tail_o36_rom_str == "XXMDXXMD" == "XXMD" * 2

# 1.er XXMD
pos_1st = [x[0] for x in tail_o36_rom_positions[:4]]
loc_1st = [x[1] for x in tail_o36_rom_positions[:4]]
assert pos_1st == [27, 36, 57, 67] and loc_1st == [0, 9, 30, 40]

# 2.º XXMD
pos_2nd = [x[0] for x in tail_o36_rom_positions[4:]]
loc_2nd = [x[1] for x in tail_o36_rom_positions[4:]]
assert pos_2nd == [69, 78, 81, 83] and loc_2nd == [42, 51, 54, 56]

val_xxmd = sum(rom_vals[c] for c in "XXMD")
assert val_xxmd == 1520 == 10 + 10 + 1000 + 500
sum_xxmd_8 = sum(rom_vals[c] for c in tail_o36_rom_str)
assert sum_xxmd_8 == 3040 == 1520 * 2 == 160 * 19  # 19 = número de romanos de tail_64!

print("  [CONTROL 4] Doble Tetragémino 'XXMDXXMD' en tail_64 \\cap O_36 verificado al 100%:")
print(f"    - 1.er XXMD: posiciones globales={pos_1st}, locales={loc_1st} -> valor romano={val_xxmd}")
print(f"    - 2.º XXMD: posiciones globales={pos_2nd}, locales={loc_2nd} -> valor romano={val_xxmd}")
print(f"    - Suma Doble Tetragémino: {val_xxmd} * 2 = {sum_xxmd_8} == 160 * 19 (19 romanos de tail_64!)")

# Control 5: Assert analítico de la complementariedad con C_55 ("CDDVMXLDCVL")
tail_c55_rom_str = "".join(payload_91[i] for i in C_55 if i >= 27 and payload_91[i] in romans_u)
assert len(tail_c55_rom_str) == 11 and tail_c55_rom_str == "CDDVMXLDCVL"
sum_c55_rom_tail = sum(rom_vals[c] for c in tail_c55_rom_str)
assert sum_c55_rom_tail == 2820

total_tail_rom_val = sum_xxmd_8 + sum_c55_rom_tail
assert total_tail_rom_val == 5860 == 3040 + 2820
diff_tail_rom_val = sum_xxmd_8 - sum_c55_rom_tail
assert diff_tail_rom_val == 220 == 22 * 10  # 220 = 22 * 10!
assert len(tail_o36_rom_str) + len(tail_c55_rom_str) == 19

print("  [CONTROL 5] Complementariedad Romana en tail_64 verificada al 100%:")
print(f"    - O_36: {len(tail_o36_rom_str)} romanos '{tail_o36_rom_str}' -> suma = {sum_xxmd_8}")
print(f"    - C_55: {len(tail_c55_rom_str)} romanos '{tail_c55_rom_str}' -> suma = {sum_c55_rom_tail}")
print(f"    - Suma total romana: {sum_xxmd_8} + {sum_c55_rom_tail} = {total_tail_rom_val} (19 romanos)")
print(f"    - Diferencia O_36 - C_55: {diff_tail_rom_val} == 22 * 10")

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
# FAMILIA 1: Vectores del Step-Walk de 7 Pasos
# -----------------------------------------------------------------------------
print("\n[FAMILIA 1] Vectores del Step-Walk de 7 pasos [5, 8, 6, 4, 2, 6, 5]...")
sw_vecs_7 = []
for s36 in [pay_o36, c55_norom_nozero_36, tail_36_c22, dbbi_36]:
    f, l, c, sm = do_step_walk_full(s36)
    sw_vecs_7.extend([f.encode("ascii"), l.encode("ascii"), c.encode("ascii"), sm.encode("ascii")])

v7_partners = [b"VIDIVMC", b"GOODESK", b"ehfdbfe", b"CANCEL7"]
for sv in sw_vecs_7:
    for vp in v7_partners:
        v14 = sv + vp
        agregar_cand(v14 + pay_yin_nozero_16)
        agregar_cand(pay_yin_nozero_16 + v14)
        agregar_cand(v14 + pay_yang_nozero_16)
        agregar_cand(pay_yang_nozero_16 + v14)
        agregar_cand(v14 * 2 + b"bbeg")
        agregar_cand(v14 * 4 + b"SKU\x00")

for s36 in [pay_o36, c55_norom_nozero_36, tail_36_c22]:
    s36_b = s36.encode("ascii")
    for w in range(len(s36_b) - 31):
        agregar_cand(s36_b[w:w+32])

print(f"  Total acumulado tras Familia 1: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Doble Tetragémino XXMDXXMD (1,520 + 1,520 = 3,040)
# -----------------------------------------------------------------------------
print("\n[FAMILIA 2] Doble tetragémino XXMDXXMD acoplado con CDDVMXLDCVL y 16B...")
xxmd_8 = b"XXMDXXMD"
cddv_11 = b"CDDVMXLDCVL"
rom_pairs_16 = [
    xxmd_8 + b"DESKHAND",
    xxmd_8 + b"OWONbbeg",
    xxmd_8 + b"YALS\x00\x00\x00\x00",
    cddv_11 + b"bbeg\x00",
    cddv_11 + b"DESK\x00",
    xxmd_8 + tail_o36_norom_14[:8]
]
for rp in rom_pairs_16:
    for b16 in [pay_yin_nozero_16, pay_yang_nozero_16, c55_rom_16, b"ONEEDFUNDSTOLIVE", b"PPAJYYSKUOBAJQTS"]:
        agregar_cand(rp + b16)
        agregar_cand(b16 + rp)
        agregar_cand(bytes((x ^ y) for x, y in zip(rp, b16)) * 2)
        agregar_cand((rp + b16) * 2)

print(f"  Total acumulado tras Familia 2: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Cierre a 32B y 64B con Constantes del Hito 5.01
# -----------------------------------------------------------------------------
print("\n[FAMILIA 3] Modulaciones de constantes [5, 8, 6, 4, 2, 7, 36, 1520] a 32B y 64B...")
const_bytes_501 = [5, 8, 6, 4, 2, 7, 36, 1520 % 256]
bases_32 = [
    o36_nozero_32,
    c55_core_32,
    core_32_yin,
    rom_twin_32,
    xxmd_8 * 4,
    c55_tail_24 + c55_pref_8,
    tail_o36_norom_14 + b"OZJBTQBRGEOZNB" + b"bbeg"
]
for b32 in bases_32:
    for cb in const_bytes_501:
        agregar_cand(bytes((x ^ cb) for x in b32))
        agregar_cand(bytes(((x + cb) % 256) for x in b32))
        agregar_cand(bytes(((x - cb) % 256) for x in b32))
    vk32 = bytes(const_bytes_501 * 4)
    agregar_cand(bytes((x ^ k) for x, k in zip(b32, vk32)))
    agregar_cand(bytes(((x + k) % 256) for x, k in zip(b32, vk32)))

bases_64 = [
    o36_nozero_32 + c55_core_32,
    c55_core_32 + o36_nozero_32,
    o36_nozero_32 + core_32_yin,
    c55_core_32 + rom_twin_32,
    (xxmd_8 * 4) + c55_core_32,
    payload_91[27:91].encode("ascii")
]
for b64 in bases_64:
    for cb in const_bytes_501[:4]:
        agregar_cand(bytes((x ^ cb) for x in b64))
        agregar_cand(bytes(((x + cb) % 256) for x in b64))
        agregar_cand(bytes(((x - cb) % 256) for x in b64))
    vk64 = bytes(const_bytes_501 * 8)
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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 5.01)")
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
    "paso": "5.01",
    "descripcion": "Step-Walk de 7 Pasos de cancel_7 ([5, 8, 6, 4, 2, 6, 5], Suma 36) y Doble Tetragemino XXMD (1,520 + 1,520 = 3,040)",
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
    "step_walk_cancel7": {
        "pasos": steps_7,
        "suma_pasos": sum(steps_7),
        "pay_o36_sw": {
            "firsts": sw_o36_first,
            "lasts": sw_o36_last,
            "centers": sw_o36_cent,
            "sums_mod26": sw_o36_sum
        },
        "c55_norom_sw": {
            "firsts": sw_c55_first,
            "lasts": sw_c55_last,
            "centers": sw_c55_cent,
            "sums_mod26": sw_c55_sum
        },
        "tail_36_sw": {
            "firsts": sw_tail_first,
            "lasts": sw_tail_last,
            "centers": sw_tail_cent,
            "sums_mod26": sw_tail_sum
        }
    },
    "doble_xxmd_analisis": {
        "cadena_o36": tail_o36_rom_str,
        "primer_xxmd": {"global": pos_1st, "local": loc_1st, "valor": val_xxmd},
        "segundo_xxmd": {"global": pos_2nd, "local": loc_2nd, "valor": val_xxmd},
        "suma_total_o36": sum_xxmd_8,
        "c55_rom_tail": tail_c55_rom_str,
        "c55_rom_suma": sum_c55_rom_tail,
        "suma_conjunta": total_tail_rom_val,
        "diferencia": diff_tail_rom_val
    },
    "tiempo_segundos": round(t_end_total, 2)
}

out_path = BASE_DIR / "paso_5_01_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {out_path}")
