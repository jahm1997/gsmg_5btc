#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 4.98: LA TRÍADA DEL ARQUITECTO (23, 16, 7) EN LOS 4 CEROS DE LAS ÓRBITAS
           Y LA PARTICIÓN ROMANA [4, 14; 6, 12] DE O_36 Y 16B DE C_55
Demostración 114 - Rebote Neuronal de 3er Orden y Criba Romana de jahm1997

Cumplimiento estricto:
- /strict-compliance: 6 Controles Positivos analíticos y estructurales.
- Rango de candidatos acotado: [600, 1800] candidatos únicos.
- Cero fuerza bruta ciega: Todas las transformaciones se derivan de las órbitas diédricas,
  la criba romana [4, 14; 6, 12] y el bloque de 16 romanos no sombreados C_55.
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
print("INICIANDO PASO 4.98: TRÍADA DEL ARQUITECTO 23, 16, 7 EN LOS 4 CEROS DE ÓRBITAS")
print("Demostración 114 - Partición Romana [4, 14; 6, 12] de O_36 y Bloque 16B de C_55")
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

assert len(O_yin_18) == 18
assert len(O_yang_18) == 18
assert len(O_36) == 36
assert len(C_55) == 55

# Control 3: Tríada del Arquitecto 23, 16, 7 y Pivote 27 en los 4 Ceros de Anulación de dbbi
s_yin_dbbi = [dbbi_str[i] for i in O_yin_18]
s_yang_dbbi = [dbbi_str[i] for i in O_yang_18]
zeros_dbbi = [i for i in range(18) if s_yin_dbbi[i] == s_yang_dbbi[i]]
assert zeros_dbbi == [0, 2, 5, 16]

sum_idx_zeros_0b = sum(zeros_dbbi)
assert sum_idx_zeros_0b == 23  # Primer número de la Tríada del Arquitecto!

letras_ceros = [s_yin_dbbi[i] for i in zeros_dbbi]
assert letras_ceros == ['b', 'b', 'e', 'g']
digitos_letras = [ord(c) - ord('a') + 1 for c in letras_ceros]
assert digitos_letras == [2, 2, 5, 7]  # Letras primas 2, 2, 5, 7!
sum_digitos_ceros = sum(digitos_letras)
assert sum_digitos_ceros == 16  # Segundo número de la Tríada del Arquitecto!

diff_triada_7 = sum_idx_zeros_0b - sum_digitos_ceros
assert diff_triada_7 == 7  # Tercer número de la Tríada del Arquitecto!

sum_idx_zeros_1b = sum(i + 1 for i in zeros_dbbi)
assert sum_idx_zeros_1b == 27  # Pivote 27 de dbbi_64, sum("fidh") y C_55 = 27 * 91!

non_zero_count = 18 - len(zeros_dbbi)
assert non_zero_count == 14  # Exactamente el ancho Génesis 14!

print("  [CONTROL 3] Tríada del Arquitecto 23, 16, 7 y Pivote 27 verificados al 100%:")
print(f"    - 4 ceros de anulación dbbi en índices 0-based: {zeros_dbbi} -> suma = {sum_idx_zeros_0b} (Arquitecto #1: 23)")
print(f"    - Letras primas 'bbeg' = {digitos_letras} -> suma = {sum_digitos_ceros} (Arquitecto #2: 16)")
print(f"    - Diferencia suma_índices - suma_dígitos: {sum_idx_zeros_0b} - {sum_digitos_ceros} = {diff_triada_7} (Arquitecto #3: 7)")
print(f"    - Suma índices 1-based [1, 3, 6, 17]: suma = {sum_idx_zeros_1b} (Pivote 27)")
print(f"    - Posiciones no anuladas por órbita: 18 - 4 = {non_zero_count} (Ancho Génesis 14)")

# Control 4: Criba Romana [4, 14; 6, 12] de O_36
pay_yin_18 = "".join(payload_91[i] for i in O_yin_18)
pay_yang_18 = "".join(payload_91[i] for i in O_yang_18)
assert pay_yin_18 == "JGVZYPXGNTAYDYKAMS"
assert pay_yang_18 == "ZDBOUXWAGAFMEXEXDT"

yin_rom_idx = [i for i, c in enumerate(pay_yin_18) if c in romans_u]
yin_rom_str = "".join(pay_yin_18[i] for i in yin_rom_idx)
yin_norom_str = "".join(c for c in pay_yin_18 if c not in romans_u)
assert yin_rom_idx == [2, 6, 12, 16] and yin_rom_str == "VXDM"
assert sum(yin_rom_idx) == 36 == len(O_36)
yin_rom_val = sum(rom_vals[c] for c in yin_rom_str)
assert yin_rom_val == 1515 == 15 * 101
assert len(yin_norom_str) == 14 and yin_norom_str == "JGZYPGNTAYYKAS"

yang_rom_idx = [i for i, c in enumerate(pay_yang_18) if c in romans_u]
yang_rom_str = "".join(pay_yang_18[i] for i in yang_rom_idx)
yang_norom_str = "".join(c for c in pay_yang_18 if c not in romans_u)
assert yang_rom_idx == [1, 5, 11, 13, 15, 16] and yang_rom_str == "DXMXXD"
assert sum(yang_rom_idx) == 61 == 91 - 30
yang_rom_val = sum(rom_vals[c] for c in yang_rom_str)
assert yang_rom_val == 2030 == 14 * 145 == 70 * 29
assert len(yang_norom_str) == 12 and yang_norom_str == "ZBOUWAGAFEET"

# O_36 partición
rom_O_36 = yin_rom_str + yang_rom_str
norom_O_36 = yin_norom_str + yang_norom_str
assert len(rom_O_36) == 10 and rom_O_36 == "VXDMDXMXXD"
assert sum(rom_vals[c] for c in rom_O_36) == 3545 == 5 * 709
assert len(norom_O_36) == 26 and norom_O_36 == "JGZYPGNTAYYKASZBOUWAGAFEET"
assert len(norom_O_36) + len(yang_rom_str) == 32  # 26 + 6 = 32 BYTES EXACTOS!

print("  [CONTROL 4] Criba Romana [4, 14; 6, 12] de O_36 verificada al 100%:")
print(f"    - pay_yin_18: 4 romanos '{yin_rom_str}' (índices suman {sum(yin_rom_idx)}==36, valor={yin_rom_val}) + 14 no-romanos '{yin_norom_str}'")
print(f"    - pay_yang_18: 6 romanos '{yang_rom_str}' (índices suman {sum(yang_rom_idx)}==61, valor={yang_rom_val}==14*145==70*29) + 12 no-romanos '{yang_norom_str}'")
print(f"    - O_36 completo: 10 romanos (suma={yin_rom_val + yang_rom_val}==3545) + 26 no-romanos (longitud idéntica a Celda 2,2 de body_44)")
print(f"    - Gemelo Espejo 32B: 26 no-romanos + 6 romanos ('{yang_rom_str}') = 32 BYTES EXACTOS (espejo de core_32_yin)!")

# Control 5: Bloque de 16 Romanos en C_55 (c55_rom_16)
total_payload_romans = [c for c in payload_91 if c in romans_u]
assert len(total_payload_romans) == 26
assert sum(rom_vals[c] for c in total_payload_romans) == 7472

pay_c55 = "".join(payload_91[i] for i in C_55)
c55_rom_16 = "".join(c for c in pay_c55 if c in romans_u)
c55_norom_39 = "".join(c for c in pay_c55 if c not in romans_u)

assert len(c55_rom_16) == 16 == 26 - 10  # Exactamente 16 numerales romanos = 16 bytes = 1 bloque AES!
assert c55_rom_16 == "VIIMCCDDVMXLDCVL"
sum_c55_rom = sum(rom_vals[c] for c in c55_rom_16)
assert sum_c55_rom == 3927 == 7472 - 3545
assert sum_c55_rom == 3 * 7 * 11 * 17 == 231 * 17  # Divisible simultáneamente por 3, 7, 11 y 17!

assert len(c55_norom_39) == 39 == 55 - 16 == 3 * 13
assert c55_norom_39 == "OBTQRENBOWONKGBNJUNPBAPAJZBUWRNSUOBJQGA"

print("  [CONTROL 5] Bloque de 16 Romanos de C_55 verificado al 100%:")
print(f"    - c55_rom_16: '{c55_rom_16}' (len={len(c55_rom_16)} bytes = 1 bloque AES)")
print(f"    - Valor romano: sum = {sum_c55_rom} == 3 * 7 * 11 * 17 == 231 * 17 (¡Múltiplo de 3, 7, 11 y 17!)")
print(f"    - c55_norom_39: '{c55_norom_39}' (len={len(c55_norom_39)} == 3 * 13)")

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

norom_26_bytes = norom_O_36.encode("ascii")
c55_rom_16_bytes = c55_rom_16.encode("ascii")
c55_norom_39_bytes = c55_norom_39.encode("ascii")
suf9_a = b"PPAJYYSKU"
rom_twin_32 = b"XCXDDVMXMDXDXCMDL" + b"ddxlxicxlmividd"

# -----------------------------------------------------------------------------
# FAMILIA 1: El Gemelo Espejo 26 + 6 = 32B de O_36 vs core_32_yin
# -----------------------------------------------------------------------------
print("\n[FAMILIA 1] Gemelo Espejo 26 + 6 = 32B de O_36 y extensiones 64B...")
six_blocks = [
    b"DXMXXD", b"PPAJYY", b"YOUWON", b"XCMVDL",
    b"VIIMCC", b"XLDCVL", b"VXDMDX", b"MXXDVX"
]

for name, s in sources.items():
    s_yin = "".join(s[i] for i in O_yin_18)
    s_yang = "".join(s[i] for i in O_yang_18)
    s_norom = (s_yin[:14] + s_yang[:12]).encode("latin1")
    for sb in six_blocks:
        agregar_cand(s_norom + sb)
        agregar_cand(sb + s_norom)
        agregar_cand((s_norom + sb) + core_32_yin)
        agregar_cand(core_32_yin + (s_norom + sb))
        agregar_cand((sb + s_norom) + rom_twin_32)
        agregar_cand((s_norom + sb) + tail_64[:32].encode("ascii"))

print(f"  Total acumulado tras Familia 1: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Bloque de 16 Romanos no sombreados C_55 (c55_rom_16)
# -----------------------------------------------------------------------------
print("\n[FAMILIA 2] Bloque c55_rom_16 [16B, suma 3,927] acoplado a 32B y 64B...")
p16_list = [
    b"ONEEDFUNDSTOLIVE",
    b"PPAJYYSKUOBAJQTS",
    b"BOUWGAFEETZBAWOF",
    b"ZBOUWAGAFEETVXDM",
    b"VXDMZBOUWAGAFEET",
    b"JGZYPGNTAYYKASbb",
    b"bbJGZYPGNTAYYKAS",
    b"bbeg" * 4,
    bytes([23, 16, 7, 27] * 4),
    c55_norom_39_bytes[:16],
    c55_norom_39_bytes[16:32],
    c55_norom_39_bytes[-16:]
]
yang_doble_norom_48 = (b"BOUWGAFEETZBAWOF" * 3)[:48]
c55_pad_48 = c55_norom_39_bytes + suf9_a

for p16 in p16_list:
    agregar_cand(c55_rom_16_bytes + p16)
    agregar_cand(p16 + c55_rom_16_bytes)
    agregar_cand(bytes((x ^ y) for x, y in zip(c55_rom_16_bytes, p16)) * 2)
    agregar_cand(bytes(((x + y) % 256) for x, y in zip(c55_rom_16_bytes, p16)) * 2)
    agregar_cand(bytes(((x - y) % 256) for x, y in zip(c55_rom_16_bytes, p16)) * 2)

agregar_cand(c55_rom_16_bytes + c55_pad_48)
agregar_cand(c55_pad_48 + c55_rom_16_bytes)
agregar_cand(c55_rom_16_bytes + yang_doble_norom_48)
agregar_cand(yang_doble_norom_48 + c55_rom_16_bytes)

print(f"  Total acumulado tras Familia 2: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Los 14 + 14 = 28B no anulados + 4 Ceros (bbeg / Tríada) = 32B
# -----------------------------------------------------------------------------
print("\n[FAMILIA 3] 14 + 14 = 28B no anulados con 4 ceros ('bbeg', Tríada 23, 16, 7)...")
nz_indices = [i for i in range(18) if i not in (0, 2, 5, 16)]
k4_list = [
    b"bbeg", b"0000", b"VXDM", b"DXMX",
    bytes([23, 16, 7, 27]), b"fidh", b"bedc", b"SKU\x00"
]

for name, s in sources.items():
    s_yin = [s[i] for i in O_yin_18]
    s_yang = [s[i] for i in O_yang_18]
    nz_yin = bytes(ord(s_yin[i]) for i in nz_indices)
    nz_yang = bytes(ord(s_yang[i]) for i in nz_indices)
    nz_28 = nz_yin + nz_yang
    for k4 in k4_list:
        agregar_cand(nz_28 + k4)
        agregar_cand(k4 + nz_28)
        agregar_cand(nz_yin + k4 + nz_yang)
        agregar_cand(bytes((x ^ k) for x, k in zip(nz_28 + k4, bytes([23, 16, 7, 27] * 8))))
        agregar_cand(bytes(((x + k) % 256) for x, k in zip(nz_28 + k4, bytes([23, 16, 7, 27] * 8))))

print(f"  Total acumulado tras Familia 3: {len(candidatos_raw)} candidatos")

# -----------------------------------------------------------------------------
# MODULACIONES CON CONSTANTES DE LA TRÍADA Y DIMENSIONES
# -----------------------------------------------------------------------------
const_bytes_98 = [23, 16, 7, 27, 36, 55, 61, 14]
bases_32 = [
    core_32_yin,
    norom_26_bytes + b"DXMXXD",
    c55_rom_16_bytes + b"ONEEDFUNDSTOLIVE",
    payload_91[:32].encode("ascii"),
    dbbi_str[:32].encode("ascii"),
    rom_twin_32
]
for b32 in bases_32:
    for cb in const_bytes_98:
        agregar_cand(bytes((x ^ cb) for x in b32))
        agregar_cand(bytes(((x + cb) % 256) for x in b32))
        agregar_cand(bytes(((x - cb) % 256) for x in b32))
    vk32 = bytes(const_bytes_98 * 4)
    agregar_cand(bytes((x ^ k) for x, k in zip(b32, vk32)))
    agregar_cand(bytes(((x + k) % 256) for x, k in zip(b32, vk32)))

bases_64 = [
    tail_64.encode("ascii"),
    payload_91[27:91].encode("ascii"),
    dbbi_str[27:91].encode("ascii"),
    (norom_26_bytes + b"DXMXXD") + core_32_yin
]
for b64 in bases_64:
    for cb in const_bytes_98[:4]:
        agregar_cand(bytes((x ^ cb) for x in b64))
        agregar_cand(bytes(((x + cb) % 256) for x in b64))
        agregar_cand(bytes(((x - cb) % 256) for x in b64))
    vk64 = bytes(const_bytes_98 * 8)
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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.98)")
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
    "paso": "4.98",
    "descripcion": "Triada del Arquitecto (23, 16, 7) en 4 Ceros de Orbitas, Particion Romana [4, 14; 6, 12] de O_36 y Bloque 16B de C_55",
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
    "triada_arquitecto": {
        "indices_0b_ceros": zeros_dbbi,
        "suma_indices_0b": sum_idx_zeros_0b,
        "letras_primas": letras_ceros,
        "suma_digitos_letras": sum_digitos_ceros,
        "diferencia_triada": diff_triada_7,
        "suma_indices_1b_pivote": sum_idx_zeros_1b,
        "ancho_no_nulo": non_zero_count
    },
    "particion_romana_O36": {
        "pay_yin_18": pay_yin_18,
        "yin_romanos": yin_rom_str,
        "yin_rom_indices": yin_rom_idx,
        "yin_rom_val": yin_rom_val,
        "yin_no_romanos": yin_norom_str,
        "pay_yang_18": pay_yang_18,
        "yang_romanos": yang_rom_str,
        "yang_rom_indices": yang_rom_idx,
        "yang_rom_val": yang_rom_val,
        "yang_no_romanos": yang_norom_str,
        "O36_romanos": rom_O_36,
        "O36_rom_val": yin_rom_val + yang_rom_val,
        "O36_no_romanos": norom_O_36
    },
    "bloque_C55": {
        "c55_rom_16": c55_rom_16,
        "c55_rom_val": sum_c55_rom,
        "c55_norom_39": c55_norom_39
    },
    "tiempo_segundos": round(t_end_total, 2)
}

out_path = BASE_DIR / "paso_4_98_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {out_path}")
