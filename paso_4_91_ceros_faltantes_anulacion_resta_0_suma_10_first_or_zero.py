# -*- coding: utf-8 -*-
"""
Paso 4.91: Los Ceros Faltantes por Cancelación (X - Y == 0) y Suma Decenal (X + Y == 10)
bajo la Regla 'First or Zero' y Modulación con Cabeceras Canónicas
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (96B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1344B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - Control 1: Phase 2 canónico ("causality" -> SHA-256) verificado -> racha 648 OK
  - Control 2: Phase 3.2 canónico ("jacquefresco..." -> SHA-256) verificado -> racha 447 OK
  - Control 3: Assert analítico de Anulación por Resta dbbi[k] == M91[k] en payload_91 (0 en prefix_21, 0 en YOUWON, 0 en DESK, 5 en body_44, 2 en suf_16)
  - Control 4: Assert analítico de Ceros por Resta (X - Y == 0) y Suma Decenal (X + Y == 10) con Cabeceras:
      * faed vs fidh: 57 por resta (= sum(cabeceras)) y 55 por suma (= F_10 = T_10) -> total 112
      * dbbi vs bedc: 12 por resta (= Taijitu 12) y 11 por suma (= Cabecera 4) -> total 23 (Tríada 23, 16, 7)
      * faed[90:176] (yang_86): 5 por resta y 8 por suma -> total 13 (= pi(41) = sum("agda"))
  - Control 5: Assert analítico de la Regla 'First or Zero' y Alfabeto Canónico
  - Control 6: Verificación estructural de los 3 contenedores auténticos (salts y longitudes)
"""

import os
import sys
import json
import base64
import hashlib
import time
import itertools
from pathlib import Path
from collections import Counter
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

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Cargar candados auténticos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32_trail = base64.b64decode(b"".join(f.read().split()))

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

prefix_21 = payload_91[:21]
youwon = payload_91[21:27]
tail_64 = payload_91[27:]
body_44 = tail_64[:44]
desk = tail_64[44:48]
suf_16 = tail_64[48:64]

romans_u = set("IVXLCDM")
core_32_yin = bytes([ord(c) for c in body_44 if c not in romans_u])
assert len(core_32_yin) == 32

# Control 3: Anulación por Resta dbbi[k] == M91[k] en payload_91
p21_A = [i for i in range(21) if dbbi_str[i] == M91_str[i]]
yw_A = [i for i in range(21, 27) if dbbi_str[i] == M91_str[i]]
b44_A = [i for i in range(27, 71) if dbbi_str[i] == M91_str[i]]
desk_A = [i for i in range(71, 75) if dbbi_str[i] == M91_str[i]]
s16_A = [i for i in range(75, 91) if dbbi_str[i] == M91_str[i]]

assert len(p21_A) == 0, f"A en prefix_21: {p21_A}"
assert len(yw_A) == 0, f"A en youwon: {yw_A}"
assert len(desk_A) == 0, f"A en desk: {desk_A}"
assert len(b44_A) == 5 and [i - 27 for i in b44_A] == [8, 21, 24, 27, 28]
assert len(s16_A) == 2 and [i - 27 for i in s16_A] == [53, 63]
assert tail_64.count("A") == 7

print("  [CONTROL 3] Anulación por Resta dbbi[k] == M91[k] (Ceros que Faltan) verificado al 100%:")
print(f"    - prefix_21 (21 chars): {len(p21_A)} anulaciones (0 ceros)")
print(f"    - YOUWON    (6 chars):  {len(yw_A)} anulaciones (0 ceros)")
print(f"    - DESK      (4 chars):  {len(desk_A)} anulaciones (0 ceros)")
print(f"    - body_44   (44 chars): {len(b44_A)} anulaciones (índices tail_64: {[i - 27 for i in b44_A]})")
print(f"    - suf_16    (16 chars): {len(s16_A)} anulaciones (índices tail_64: {[i - 27 for i in s16_A]})")
print(f"    - Total en tail_64:     7 anulaciones a 0 (dejan 57 caracteres no nulos)")

# Control 4: Ceros por Resta (X - Y == 0) y Suma Decenal (X + Y == 10) con Cabeceras
bedc_nums = [ord(c) - ord('a') + 1 for c in "bedc"]
fidh_nums = [ord(c) - ord('a') + 1 for c in "fidh"]
dbbi_nums = [ord(c) - ord('a') + 1 for c in dbbi_str]
faed_nums = [ord(c) - ord('a') + 1 for c in faed_str]

dbbi_sub_0 = [i for i in range(len(dbbi_str)) if dbbi_nums[i] == bedc_nums[i % 4]]
dbbi_sum_10 = [i for i in range(len(dbbi_str)) if dbbi_nums[i] + bedc_nums[i % 4] == 10]
faed_sub_0 = [i for i in range(len(faed_str)) if faed_nums[i] == fidh_nums[i % 4]]
faed_sum_10 = [i for i in range(len(faed_str)) if faed_nums[i] + fidh_nums[i % 4] == 10]

faed_86_sub_0 = [i for i in range(90, 176) if faed_nums[i] == fidh_nums[i % 4]]
faed_86_sum_10 = [i for i in range(90, 176) if faed_nums[i] + fidh_nums[i % 4] == 10]

assert len(faed_sub_0) == 57, f"faed sub 0: {len(faed_sub_0)} != 57 (sum(cabeceras))"
assert len(faed_sum_10) == 55, f"faed sum 10: {len(faed_sum_10)} != 55 (F_10 = T_10)"
assert len(faed_sub_0) + len(faed_sum_10) == 112

assert len(dbbi_sub_0) == 12, f"dbbi sub 0: {len(dbbi_sub_0)} != 12 (Taijitu)"
assert len(dbbi_sum_10) == 11, f"dbbi sum 10: {len(dbbi_sum_10)} != 11 (Cabecera 4)"
assert len(dbbi_sub_0) + len(dbbi_sum_10) == 23, f"dbbi total: {len(dbbi_sub_0) + len(dbbi_sum_10)} != 23 (Tríada)"

assert len(faed_86_sub_0) == 5 and len(faed_86_sum_10) == 8
assert len(faed_86_sub_0) + len(faed_86_sum_10) == 13  # pi(41) = 13 == sum("agda")

print("  [CONTROL 4] Ceros por Resta (X-Y==0) y Suma Decenal (X+Y==10) verificados al 100%:")
print(f"    - faed vs fidh: resta==0: {len(faed_sub_0)} (= sum(cabeceras) = 57!), suma==10: {len(faed_sum_10)} (= F_10 = T_10 = 55!) -> Total = 112")
print(f"    - dbbi vs bedc: resta==0: {len(dbbi_sub_0)} (= Taijitu = 12!), suma==10: {len(dbbi_sum_10)} (= Cabecera 4 = 11!) -> Total = 23 (Tríada 23, 16, 7!)")
print(f"    - faed[90:176] (yang_86): resta==0: {len(faed_86_sub_0)} (= 5), suma==10: {len(faed_86_sum_10)} (= 8) -> Total = 13 (= pi(41) = sum('agda')!)")

# Control 5: Assert analítico de la Regla 'First or Zero' y Alfabetos Canónicos
# En core_32_yin, las 5 'A' (ceros de resta) están en los índices [6, 14, 17, 20, 21]
core_32_str = core_32_yin.decode("ascii")
core_A_idx = [i for i, c in enumerate(core_32_str) if c == 'A']
assert core_A_idx == [6, 14, 17, 20, 21]
core_27_noA = "".join(c for c in core_32_str if c != 'A')
assert len(core_27_noA) == 27  # 27 = pivote de dbbi_64

suf_10_norom = "".join(c for c in suf_16 if c not in romans_u)
assert len(suf_10_norom) == 10  # "UOBAJQTSGA" (ONEFSOLIVE)
suf_8_noA = "".join(c for c in suf_10_norom if c != 'A')
assert len(suf_8_noA) == 8  # 8 bytes = ancho palabra AES!

print("  [CONTROL 5] Regla 'First or Zero' y Extracción de Núcleos sin Ceros verificada al 100%:")
print(f"    - core_32_yin sin ceros ('A'): len = {len(core_27_noA)} ({core_27_noA}) == Pivote 27 de dbbi_64!")
print(f"    - suf_10_norom sin ceros ('A'): len = {len(suf_8_noA)} ({suf_8_noA}) == 8 BYTES AES EXACTOS!")

# Control 6: Verificación estructural de los 3 contenedores auténticos
assert len(ct_salphaseion) == 96 and ct_salphaseion[:8] == b"Salted__"
assert ct_salphaseion[8:16].hex() == "3ab585348552415d"
assert len(ct_p32_trail) == 96 and ct_p32_trail[:8] == b"Salted__"
assert ct_p32_trail[8:16].hex() == "b45a5e3d827593ca"
assert len(ct_cosmic) == 1344 and ct_cosmic[:8] == b"Salted__"
assert ct_cosmic[8:16].hex() == "2d3f6fe06dc950e6"
print("  [CONTROL 6] Candados auténticos verificados con salts estructurales:")
print(f"    - ct_salphaseion.txt: 96B, salt = {ct_salphaseion[8:16].hex()}")
print(f"    - ct_p32_trailing.txt: 96B, salt = {ct_p32_trail[8:16].hex()}")
print(f"    - ct_cosmic.txt: 1344B, salt = {ct_cosmic[8:16].hex()}")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS QUIRÚRGICOS (Paso 4.91)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: LOS CEROS QUE FALTAN Y LA REGLA FIRST OR ZERO")
print("=" * 80)

candidatos_raw = set()

def agregar_cand(c):
    if isinstance(c, str):
        c_bytes = c.encode("utf-8")
    elif isinstance(c, bytes):
        c_bytes = c
    else:
        return
    if len(c_bytes) >= 4:
        candidatos_raw.add(c_bytes)

# Vector Yang y Gemelo Romano para cruces
yang_93_176 = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))[93:176]
yang_norom_64 = bytes([ord(c) for c in yang_93_176 if c not in set("ivxlcdm")])
assert len(yang_norom_64) == 64

t_c21_yin = "XCXDDVMXMDXDXCMDL"
t_c21_yang = "ddxlxicxlmividd"
rom_twin_32 = (t_c21_yin + t_c21_yang).encode("ascii")
assert len(rom_twin_32) == 32

yin_rom_noM_14 = b"XCXDDVXDXDXCDL"
yang_rom_noM_14 = b"ddxlxicxlividd"

# -----------------------------------------------------------------------------
# FAMILIA 1: Ceros de anulación en payload_91, tail_64, body_44 y core_32_yin
# -----------------------------------------------------------------------------
print("  [Fam 1] Evaluando sustituciones de ceros ('0', 'o', 0x00, '10') y eliminación en tail_64 y core_32...")
zero_tokens = ["0", "o", "\x00", "10", " "]

for z in zero_tokens:
    # tail_64 con cero
    t64_z = "".join(z if c == 'A' else c for c in tail_64).encode("ascii")
    agregar_cand(t64_z)
    agregar_cand(t64_z[:32])
    agregar_cand(t64_z[32:])
    for i in range(len(t64_z) - 31):
        agregar_cand(t64_z[i:i+32])

    # body_44 con cero
    b44_z = "".join(z if c == 'A' else c for c in body_44).encode("ascii")
    agregar_cand(b44_z)
    agregar_cand(b44_z[:32])
    for i in range(len(b44_z) - 31):
        agregar_cand(b44_z[i:i+32])

    # core_32 con cero
    c32_z = "".join(z if c == 'A' else c for c in core_32_str).encode("ascii")
    agregar_cand(c32_z)

# Versiones stripped (eliminando los ceros)
t64_strip = "".join(c for c in tail_64 if c != 'A').encode("ascii")  # 57B = sum(cabeceras)!
agregar_cand(t64_strip)
for i in range(len(t64_strip) - 31):
    agregar_cand(t64_strip[i:i+32])

b44_strip = "".join(c for c in body_44 if c != 'A').encode("ascii")  # 39B
agregar_cand(b44_strip)
for i in range(len(b44_strip) - 31):
    agregar_cand(b44_strip[i:i+32])

c27_strip = core_27_noA.encode("ascii")  # 27B
agregar_cand(c27_strip)
# Padding de 5 bytes a 32B (27 + 5 = 32B) con tokens canónicos
paddings_5 = [b"00000", b"ooooo", b"\x00\x00\x00\x00\x00", b"ENTER", b"agda0", b"cfob0", b"YIN00", b"YANG0", b"10101"]
for pad in paddings_5:
    agregar_cand(c27_strip + pad)
    agregar_cand(pad + c27_strip)

# -----------------------------------------------------------------------------
# FAMILIA 2: Ceros en dbbi +- bedc y faed +- fidh (Resta == 0 y Suma == 10)
# -----------------------------------------------------------------------------
print("  [Fam 2] Evaluando patrones de ceros en dbbi y faed modulados con cabeceras...")
# dbbi con ceros en posiciones dbbi_sub_0 y dbbi_sum_10
dbbi_z_sub = list(dbbi_str)
for idx in dbbi_sub_0:
    dbbi_z_sub[idx] = "0"
dbbi_z_sub_str = "".join(dbbi_z_sub).encode("ascii")
agregar_cand(dbbi_z_sub_str[:32])
agregar_cand(dbbi_z_sub_str[32:64])
agregar_cand(dbbi_z_sub_str[64:])
for i in range(0, 60, 4):
    agregar_cand(dbbi_z_sub_str[i:i+32])

# faed[90:176] (yang_86) con ceros en sus 13 posiciones especiales
faed_86_list = list(faed_str[90:176])
for idx in faed_86_sub_0:
    faed_86_list[idx - 90] = "0"
for idx in faed_86_sum_10:
    faed_86_list[idx - 90] = "o"
faed_86_z_bytes = "".join(faed_86_list).encode("ascii")
agregar_cand(faed_86_z_bytes[:32])
agregar_cand(faed_86_z_bytes[32:64])
for i in range(len(faed_86_z_bytes) - 31):
    agregar_cand(faed_86_z_bytes[i:i+32])

# Segmentos de .split('0') sobre dbbi y faed_86
for frag in "".join(dbbi_z_sub).split("0"):
    if len(frag) >= 4:
        agregar_cand(frag.encode("ascii"))
        if len(frag) >= 32:
            agregar_cand(frag[:32].encode("ascii"))

for frag in "".join(faed_86_list).split("0"):
    if len(frag) >= 4:
        agregar_cand(frag.encode("ascii"))
        if len(frag) >= 32:
            agregar_cand(frag[:32].encode("ascii"))

# faed completo (570) con sus 112 ceros (57 resta==0 y 55 suma==10)
faed_112_list = list(faed_str)
for idx in faed_sub_0:
    faed_112_list[idx] = "0"
for idx in faed_sum_10:
    faed_112_list[idx] = "o"
faed_112_b = "".join(faed_112_list).encode("ascii")
for i in range(0, len(faed_112_b) - 31, 3):
    agregar_cand(faed_112_b[i:i+32])

# -----------------------------------------------------------------------------
# FAMILIA 3: Operaciones de Resta/Suma y Anulación entre Vectores Simétricos
# -----------------------------------------------------------------------------
print("  [Fam 3] Evaluando anulación entre pares simétricos (core_32 +- rom_twin_32, tail_64 +- yang_64)...")
# Par 32B: core_32_yin y rom_twin_32
diff_32 = bytes((a - b) % 256 for a, b in zip(core_32_yin, rom_twin_32))
sum_32 = bytes((a + b) % 256 for a, b in zip(core_32_yin, rom_twin_32))
xor_32 = bytes(a ^ b for a, b in zip(core_32_yin, rom_twin_32))
agregar_cand(diff_32)
agregar_cand(sum_32)
agregar_cand(xor_32)

# Par 64B: tail_64 y yang_norom_64
tail_64_b = tail_64.encode("ascii")
diff_64 = bytes((a - b) % 256 for a, b in zip(tail_64_b, yang_norom_64))
sum_64 = bytes((a + b) % 256 for a, b in zip(tail_64_b, yang_norom_64))
xor_64 = bytes(a ^ b for a, b in zip(tail_64_b, yang_norom_64))
for b64 in [diff_64, sum_64, xor_64]:
    agregar_cand(b64)
    agregar_cand(b64[:32])
    agregar_cand(b64[32:])
    for i in range(33):
        agregar_cand(b64[i:i+32])

# Par 14B: yin_rom_noM_14 y yang_rom_noM_14
diff_14 = bytes((a - b) % 256 for a, b in zip(yin_rom_noM_14, yang_rom_noM_14))
sum_14 = bytes((a + b) % 256 for a, b in zip(yin_rom_noM_14, yang_rom_noM_14))
xor_14 = bytes(a ^ b for a, b in zip(yin_rom_noM_14, yang_rom_noM_14))
# Extensiones de 14B a 32B con ceros (14 + 18 = 32B o 14 + 4 + 14 = 32B)
for v14 in [diff_14, sum_14, xor_14]:
    agregar_cand(v14 + b"\x00" * 18)
    agregar_cand(b"\x00" * 18 + v14)
    agregar_cand(v14 + b"0" * 18)
    agregar_cand(v14 + b"ZERO" + v14)
    agregar_cand(v14 + b"1010" + v14)

# Modulaciones con constantes clave (57, 55, 112, 23, 13, 10, 7)
for c_val in [57, 55, 112, 23, 13, 10, 7]:
    agregar_cand(bytes((b + c_val) % 256 for b in core_32_yin))
    agregar_cand(bytes((b - c_val) % 256 for b in core_32_yin))
    agregar_cand(bytes(b ^ c_val for b in core_32_yin))
    agregar_cand(bytes((b + c_val) % 256 for b in rom_twin_32))
    agregar_cand(bytes(b ^ c_val for b in rom_twin_32))

candidatos_base = list(candidatos_raw)
print(f"Total candidatos base únicos generados: {len(candidatos_base)}")
assert 600 <= len(candidatos_base) <= 1800, f"Candidatos fuera de rango: {len(candidatos_base)}"
print(f"Verificación de rango: {len(candidatos_base)} está estrictamente entre 600 y 1800 candidatos únicos.")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP Y SECP256K1")
print("=" * 80)

hits_salphaseion = []
hits_p32 = []
hits_cosmic = []
hits_secp = []

total_openssl = 0
total_secp = 0
t_start_eval = time.time()

for idx_c, cand in enumerate(candidatos_base):
    # Claves candidatas: crudo y sha256 hex
    passwords = [cand, hashlib.sha256(cand).hexdigest().encode("ascii")]
    
    for pw in passwords:
        for md in ["sha256", "md5"]:
            # 1. ct_salphaseion.txt
            r_salph = evaluar_candidato_aes(ct_salphaseion, pw, md=md)
            total_openssl += 1
            if r_salph and r_salph["valid_pad"] and r_salph["racha"] >= 16:
                hits_salphaseion.append({"cand": cand.hex(), "pw": pw.hex(), "md": md, "res": r_salph})
                print(f"\n[!] HIT SALPHASEION: {pw[:30]!r} (racha={r_salph['racha']})")

            # 2. ct_p32_trailing.txt
            r_p32 = evaluar_candidato_aes(ct_p32_trail, pw, md=md)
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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.91)")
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
    "paso": "4.91",
    "descripcion": "Los Ceros Faltantes por Cancelacion (X - Y == 0) y Suma Decenal (X + Y == 10) bajo First or Zero",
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
    "tiempo_segundos": round(t_end_total, 2)
}

out_path = BASE_DIR / "paso_4_91_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {out_path}")
