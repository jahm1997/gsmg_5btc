"""
Paso 4.87: Matriz de Contingencia 2x2 de Doble Criba Romana en Yang [4, 16; 15, 48],
Identidad de Frontera en faed Crudo (GOODESK=27, HANDY=19, desk=15, andy=16 palíndromo),
Partición 16+48=64 de yang_norom_64, dlcm=MDCL=1650, y Matriz 2x2 en Yin (body_44 -> 6+26=32B core_32_yin)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path
from collections import Counter
import itertools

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

def openssl_kdf(password: bytes, salt: bytes, md="sha256", key_len=32, iv_len=16):
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md="sha256"):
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
abba1_str = bloques_json["abba1"]
abba2_str = "abbaabababbabbbaabbbabaaabbaabababbbaaba"  # 40 bits = 'enter'
assert len(abba2_str) == 40
assert len(faed_str) == 570

agda_str = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
assert len(agda_str) == 63

M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()
prefix_21 = payload_91[:21]
tail_64 = payload_91[27:]
body_44 = tail_64[:44]
suf_16 = tail_64[48:64]

faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))
yang_86 = faed_yang[90:176]
yang_int_74 = faed_yang[97:171]
faed_93_176 = faed_str[93:176]
yang_93_176 = faed_yang[93:176]
assert len(yang_86) == 86 and len(yang_int_74) == 74 and len(yang_93_176) == 83

romans_u = set("IVXLCDM")
romans_l = set("ivxlcdm")
cdi_set = set("cdi")
core_32_yin = bytes([ord(c) for c in body_44 if c not in romans_u])
assert len(core_32_yin) == 32

m_val = {chr(ord('a') + i): i + 1 for i in range(9)}
def val_1_9(s):
    return sum(m_val.get(c, 0) for c in s)

# Control 3: Identidad de Frontera en faed crudo
goo_desk_crudo = faed_str[90:97]
handy_crudo = faed_str[171:176]
desk_crudo = faed_str[93:97]
andy_crudo = faed_str[172:176]

assert goo_desk_crudo == "cgbbeag" and val_1_9(goo_desk_crudo) == 27
assert handy_crudo == "cgaag" and val_1_9(handy_crudo) == 19
assert desk_crudo == "beag" and val_1_9(desk_crudo) == 15
assert andy_crudo == "gaag" and val_1_9(andy_crudo) == 16
assert andy_crudo == andy_crudo[::-1], "andy crudo debe ser palíndromo [7, 1, 1, 7]"
assert val_1_9(goo_desk_crudo) + val_1_9(handy_crudo) == 46 and 46 == 23 + 16 + 7
assert val_1_9(goo_desk_crudo) - val_1_9(handy_crudo) == 8 == len(desk_crudo + andy_crudo)
assert val_1_9(desk_crudo + andy_crudo) == 31, "La suma de desk+andy crudos debe ser 31 (centro de agda!)"
assert faed_str[90] == 'c' and faed_str[171] == 'c', "Las 2 únicas romanas de la frontera caen en la 1.ª letra de GOODESK y HANDY"

print("  [CONTROL 3] Identidades de frontera en faed crudo verificadas al 100%:")
print(f"    - GOODESK crudo ('cgbbeag'): suma = {val_1_9(goo_desk_crudo)} (== pivote 27 de dbbi_64)")
print(f"    - HANDY crudo ('cgaag'):     suma = {val_1_9(handy_crudo)} (número maestro 19)")
print(f"    - desk crudo ('beag'):       suma = {val_1_9(desk_crudo)}")
print(f"    - andy crudo ('gaag'):       suma = {val_1_9(andy_crudo)} (palíndromo [7, 1, 1, 7]!)")
print(f"    - desk+andy crudo:           len = {len(desk_crudo + andy_crudo)}, suma = {val_1_9(desk_crudo + andy_crudo)} (centro agda[31] == 'o')")

# Control 4: Matriz de Contingencia 2x2 en Yang
# En yang_int_74: [4, 15; 13, 42]
f_int = faed_str[97:171]
y_int = yang_int_74
c11_int = sum(1 for r, t in zip(f_int, y_int) if r in cdi_set and t in romans_l)
c12_int = sum(1 for r, t in zip(f_int, y_int) if r in cdi_set and t not in romans_l)
c21_int = sum(1 for r, t in zip(f_int, y_int) if r not in cdi_set and t in romans_l)
c22_int = sum(1 for r, t in zip(f_int, y_int) if r not in cdi_set and t not in romans_l)
assert (c11_int, c12_int, c21_int, c22_int) == (4, 15, 13, 42)

t_c11_int = "".join(t for r, t in zip(f_int, y_int) if r in cdi_set and t in romans_l)
assert t_c11_int == "dlcm"
# D=500, L=50, C=100, M=1000 -> MDCL = 1650
rom_val = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100, 'd': 500, 'm': 1000}
sum_rom_dlcm = sum(rom_val[c] for c in t_c11_int)
assert sum_rom_dlcm == 1650

t_c12_int = "".join(t for r, t in zip(f_int, y_int) if r in cdi_set and t not in romans_l)
assert t_c12_int == "eenqtqynqgoqtug" and len(t_c12_int) == 15

t_c21_int = "".join(t for r, t in zip(f_int, y_int) if r not in cdi_set and t in romans_l)
sum_rom_c21 = sum(rom_val[c] for c in t_c21_int)
assert sum_rom_c21 == 3888 - 1650 == 2238 and 2238 == 6 * 373

t_c22_int = "".join(t for r, t in zip(f_int, y_int) if r not in cdi_set and t not in romans_l)
assert len(t_c22_int) == 42

# En DESK..HANDY [93:176] (83 chars): [4, 16; 15, 48]
f_83 = faed_93_176
y_83 = yang_93_176
c11_83 = sum(1 for r, t in zip(f_83, y_83) if r in cdi_set and t in romans_l)
c12_83 = sum(1 for r, t in zip(f_83, y_83) if r in cdi_set and t not in romans_l)
c21_83 = sum(1 for r, t in zip(f_83, y_83) if r not in cdi_set and t in romans_l)
c22_83 = sum(1 for r, t in zip(f_83, y_83) if r not in cdi_set and t not in romans_l)
assert (c11_83, c12_83, c21_83, c22_83) == (4, 16, 15, 48)
assert c11_83 + c12_83 == 20 == 20  # count_cdi(agda)
assert c21_83 + c22_83 == 63 == len(agda_str)
assert c12_83 + c22_83 == 64, "yang_norom_64 se divide en 16 (1 bloque AES) + 48 (3 bloques AES) = 64!"

# En yang_86 [90:176] (86 chars): [4, 17; 15, 50]
f_86 = faed_str[90:176]
y_86 = yang_86
c11_86 = sum(1 for r, t in zip(f_86, y_86) if r in cdi_set and t in romans_l)
c12_86 = sum(1 for r, t in zip(f_86, y_86) if r in cdi_set and t not in romans_l)
c21_86 = sum(1 for r, t in zip(f_86, y_86) if r not in cdi_set and t in romans_l)
c22_86 = sum(1 for r, t in zip(f_86, y_86) if r not in cdi_set and t not in romans_l)
assert (c11_86, c12_86, c21_86, c22_86) == (4, 17, 15, 50)

print("  [CONTROL 4] Matriz de Contingencia 2x2 en Yang verificada al 100%:")
print(f"    - yang_int_74 (74 chars): [4, 15; 13, 42] -> c11='dlcm' (MDCL={sum_rom_dlcm}), c21 suma={sum_rom_c21} (2238), c22=42B!")
print(f"    - DESK..HANDY (83 chars): [4, 16; 15, 48] -> yang_norom_64 se parte en 16B (AES) + 48B (3 bloques AES) = 64B!")
print(f"    - yang_86     (86 chars): [4, 17; 15, 50] -> 21 cdi vs 65 nocdi, 19 romanos vs 67 no-romanos.")

# Control 5: Matriz de Contingencia 2x2 en Yin (dbbi vs payload_91)
def calc_yin_m(d_txt, p_txt):
    c11 = sum(1 for r, t in zip(d_txt, p_txt) if r in cdi_set and t.upper() in romans_u)
    c12 = sum(1 for r, t in zip(d_txt, p_txt) if r in cdi_set and t.upper() not in romans_u)
    c21 = sum(1 for r, t in zip(d_txt, p_txt) if r not in cdi_set and t.upper() in romans_u)
    c22 = sum(1 for r, t in zip(d_txt, p_txt) if r not in cdi_set and t.upper() not in romans_u)
    return (c11, c12, c21, c22)

m_p91 = calc_yin_m(dbbi_str, payload_91)
m_p21 = calc_yin_m(dbbi_str[:21], prefix_21)
m_t64 = calc_yin_m(dbbi_str[27:], tail_64)
m_b44 = calc_yin_m(dbbi_str[27:71], body_44)
m_s16 = calc_yin_m(dbbi_str[75:91], suf_16)

assert m_p91 == (5, 12, 21, 53)
assert m_p21 == (3, 2, 4, 12)
assert m_t64 == (2, 9, 17, 36)
assert m_b44 == (1, 6, 11, 26)
assert m_s16 == (1, 1, 5, 9)

# En body_44: c12 (6 chars) + c22 (26 chars) = 32B (core_32_yin!)
c12_b44_txt = "".join(t for r, t in zip(dbbi_str[27:71], body_44) if r in cdi_set and t.upper() not in romans_u)
c22_b44_txt = "".join(t for r, t in zip(dbbi_str[27:71], body_44) if r not in cdi_set and t.upper() not in romans_u)
assert len(c12_b44_txt) == 6 and c12_b44_txt == "PPAJYY"
assert len(c22_b44_txt) == 26 and c22_b44_txt == "PKWGBNAGJGUNNABTAFAZBUWERN"
assert len(c12_b44_txt + c22_b44_txt) == 32
assert set(c12_b44_txt + c22_b44_txt) == set(core_32_yin.decode('ascii'))

# En suf_16: c11=1 ('V'), c12=1 ('U'), c21=5 ('XCMDL'), c22=9 ('OBAJQTSGA')
c11_s16_txt = "".join(t for r, t in zip(dbbi_str[75:91], suf_16) if r in cdi_set and t.upper() in romans_u)
c12_s16_txt = "".join(t for r, t in zip(dbbi_str[75:91], suf_16) if r in cdi_set and t.upper() not in romans_u)
c21_s16_txt = "".join(t for r, t in zip(dbbi_str[75:91], suf_16) if r not in cdi_set and t.upper() in romans_u)
c22_s16_txt = "".join(t for r, t in zip(dbbi_str[75:91], suf_16) if r not in cdi_set and t.upper() not in romans_u)
assert c11_s16_txt == "V" and c12_s16_txt == "U" and c21_s16_txt == "XCMDL" and c22_s16_txt == "OBAJQTSGA"

print("  [CONTROL 5] Matriz de Contingencia 2x2 en Yin verificada al 100%:")
print(f"    - payload_91 (91 chars): {m_p91} -> 17 cdi vs 74 nocdi | 26 rom vs 65 norom")
print(f"    - prefix_21  (21 chars): {m_p21} -> 7 rom vs 14 norom")
print(f"    - tail_64    (64 chars): {m_t64} -> 19 rom vs 45 norom")
print(f"    - body_44    (44 chars): {m_b44} -> parte core_32_yin en 6 ('PPAJYY') + 26 ('PKWGB...') = 32B!")
print(f"    - suf_16     (16 chars): {m_s16} -> 6 rom ('V'+'XCMDL') + 10 norom ('U'+'OBAJQTSGA' == ONEFSOLIVE)!")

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
# 2. CONSTRUCCIÓN DE CANDIDATOS QUIRÚRGICOS (Paso 4.87)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: MATRICES 2x2 DUALES Y PARTICIÓN 16+48=64")
print("=" * 80)

# Cadenas fundamentales extraídas
yang_norom_64_str = "".join(t for r, t in zip(f_83, y_83) if t not in romans_l)
assert len(yang_norom_64_str) == 64
yang_norom_cdi_16 = "".join(t for r, t in zip(f_83, y_83) if r in cdi_set and t not in romans_l)
yang_doble_norom_48 = "".join(t for r, t in zip(f_83, y_83) if r not in cdi_set and t not in romans_l)
assert len(yang_norom_cdi_16) == 16 and len(yang_doble_norom_48) == 48

yang_doble_norom_42 = "".join(t for r, t in zip(f_int, y_int) if r not in cdi_set and t not in romans_l)
assert len(yang_doble_norom_42) == 42

# Empaquetado 42 bytes de faed
faed_bytes_42 = bytes(int(faed_str[i:i+2]) if faed_str[i:i+2].isdigit() else (ord(faed_str[i]) % 16 * 16 + ord(faed_str[i+1]) % 16) for i in range(0, 84, 2))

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

# FAMILIA 1: Partición 16 + 48 = 64 de yang_norom_64 y núcleo doblemente no-romano 42
print("  [Fam 1] Evaluando partición 16+48=64 de yang_norom_64 y núcleo 42...")
b_norom16 = yang_norom_cdi_16.encode("ascii")
b_norom48 = yang_doble_norom_48.encode("ascii")
b_norom64 = yang_norom_64_str.encode("ascii")
b_norom42 = yang_doble_norom_42.encode("ascii")
b_suf16 = suf_16.encode("ascii")
b_body44 = body_44.encode("ascii")
b_tail64 = tail_64.encode("ascii")
b_p91 = payload_91.encode("ascii")

# Claves de 32 bytes (16 + 16)
agregar_cand(b_norom16 + b_suf16)
agregar_cand(b_suf16 + b_norom16)
agregar_cand(b_norom16[::-1] + b_suf16)
agregar_cand(b_norom16 + b_suf16[::-1])
agregar_cand(bytes(a ^ b for a, b in zip(b_norom16, b_suf16)))

# Claves de 32 bytes desde yang_doble_norom_48 (ventanas de 32B)
for i in range(0, len(b_norom48) - 31):
    sub32 = b_norom48[i:i+32]
    agregar_cand(sub32)
    agregar_cand(sub32[::-1])
    agregar_cand(bytes(a ^ b for a, b in zip(sub32, core_32_yin)))
    agregar_cand(bytes((b + 1) % 256 for b in sub32))

# Claves de 32 bytes desde yang_doble_norom_42 (ventanas de 32B)
for i in range(0, len(b_norom42) - 31):
    sub32 = b_norom42[i:i+32]
    agregar_cand(sub32)
    agregar_cand(sub32[::-1])
    agregar_cand(bytes(a ^ b for a, b in zip(sub32, core_32_yin)))

# Combinaciones de 64 bytes y mitades de 32 bytes
agregar_cand(b_norom64)
agregar_cand(b_norom64[:32])
agregar_cand(b_norom64[32:])
agregar_cand(b_tail64)
agregar_cand(b_tail64[:32])
agregar_cand(b_tail64[32:])
agregar_cand(bytes(a ^ b for a, b in zip(b_norom64, b_tail64)))
agregar_cand(bytes(a ^ b for a, b in zip(b_norom64[:32], b_tail64[:32])))
agregar_cand(bytes(a ^ b for a, b in zip(b_norom64[32:], b_tail64[32:])))
agregar_cand(b_norom16 + b_norom48)
agregar_cand(b_norom48 + b_norom16)

# Desplazamientos y ventanas sobre b_norom64
for i in range(0, 33):
    w32 = b_norom64[i:i+32]
    agregar_cand(w32)
    agregar_cand(w32[::-1])
    agregar_cand(bytes(a ^ b for a, b in zip(w32, core_32_yin)))

# FAMILIA 2: Cruce de Celdas 2x2 Yang y Yin
print("  [Fam 2] Evaluando cruce de celdas 2x2 entre Yang y Yin...")
b_c11_yang = b"dlcm"
b_c11_yin = b"LV"
b_c12_yin = c12_b44_txt.encode("ascii")  # "PPAJYY" (6B)
b_c22_yin = c22_b44_txt.encode("ascii")  # "PKWGBNAGJGUNNABTAFAZBUWERN" (26B)
b_c21_yang = t_c21_int.encode("ascii")   # 13B (suma 2238)
b_c12_yang = t_c12_int.encode("ascii")   # 15B

# Reensambles del core_32_yin con variantes de celdas 2x2
for sep in [b"", b":", b"_", b"-"]:
    agregar_cand(b_c12_yin + sep + b_c22_yin)
    agregar_cand(b_c22_yin + sep + b_c12_yin)
    agregar_cand(b_c11_yang + sep + core_32_yin[:28])
    agregar_cand(core_32_yin[:28] + sep + b_c11_yang)
    agregar_cand(b"MDCL" + sep + core_32_yin[:28])
    agregar_cand(core_32_yin[:28] + sep + b"MDCL")
    agregar_cand(b_c11_yang + sep + b_c12_yang + sep + b_c21_yang)
    agregar_cand(b_c21_yang + sep + b_c12_yang + sep + b_c11_yang)

# Cruces de 32 bytes con celdas de Yin
# b_c12_yin (6B) + b_c22_yin (26B) = 32B
for i in range(0, 11):
    w26 = b_c22_yin[i:i+26]
    agregar_cand(b_c12_yin + w26)
    agregar_cand(w26 + b_c12_yin)

# Cruce con suf_16 (c11='V', c12='U', c21='XCMDL', c22='OBAJQTSGA')
b_suf_rom6 = b"VXCMDL"
b_suf_norom10 = b"UOBAJQTSGA"
for sep in [b"", b":", b"_"]:
    agregar_cand(b_suf_rom6 + sep + core_32_yin[:26])
    agregar_cand(core_32_yin[:26] + sep + b_suf_rom6)
    agregar_cand(b_suf_norom10 + sep + core_32_yin[:22])
    agregar_cand(core_32_yin[:22] + sep + b_suf_norom10)

# Ventanas de 32B cruzadas entre Yin y Yang
for i in range(33):
    w_tail = b_tail64[i:i+32]
    w_norom = b_norom64[i:i+32]
    agregar_cand(w_tail)
    agregar_cand(w_norom)
    agregar_cand(bytes(a ^ b for a, b in zip(w_tail, w_norom)))
    agregar_cand(bytes((a + b) % 256 for a, b in zip(w_tail, w_norom)))

# FAMILIA 3: Constantes, Palabras de Frontera y Acoplamientos
print("  [Fam 3] Evaluando palabras de frontera ('cgbbeag', 'cgaag', 'beag', 'gaag') y constantes...")
front_words = [
    b"cgbbeag", b"cgaag", b"beag", b"gaag",
    b"GOODESK", b"HANDY", b"DESK", b"ANDY",
    b"MDCL", b"dlcm", b"1650", b"3888", b"2238", b"27", b"19", b"15", b"16", b"31", b"46",
    b"cgbbeagcgaag", b"deskduaqetgg", b"utjandy", b"gaagbeag", b"beaggaag"
]

for w in front_words:
    agregar_cand(w)
    agregar_cand(w + b":" + core_32_yin)
    agregar_cand(core_32_yin + b":" + w)
    agregar_cand(w + b"_" + core_32_yin)
    agregar_cand(w + b" " + core_32_yin)
    agregar_cand(w + b"_" + b_suf16)
    agregar_cand(b_suf16 + b"_" + w)
    agregar_cand(w + b"_" + b_norom16)
    agregar_cand(b_norom16 + b"_" + w)
    agregar_cand(w + b"_" + b_c12_yin)
    agregar_cand(w + b"_" + b_c22_yin)
    agregar_cand(w + b":" + b_c11_yang)
    agregar_cand(b_c11_yang + b":" + w)

# Modulaciones de core_32_yin con suma de constantes y pasos
for const_val in [27, 19, 15, 16, 31, 46, 1650 % 256, 2238 % 256, 3888 % 256, 14, 23]:
    mod_add = bytes((b + const_val) % 256 for b in core_32_yin)
    mod_sub = bytes((b - const_val) % 256 for b in core_32_yin)
    mod_xor = bytes(b ^ const_val for b in core_32_yin)
    agregar_cand(mod_add)
    agregar_cand(mod_sub)
    agregar_cand(mod_xor)
    # Modulaciones sobre b_norom16 + b_suf16 (32B)
    k32 = b_norom16 + b_suf16
    agregar_cand(bytes((b + const_val) % 256 for b in k32))
    agregar_cand(bytes((b - const_val) % 256 for b in k32))
    agregar_cand(bytes(b ^ const_val for b in k32))

# Modulaciones sobre yang_norom_64 primeras y segundas 32B
k32_a = b_norom64[:32]
k32_b = b_norom64[32:]
for const_val in [27, 19, 15, 16, 31, 46]:
    agregar_cand(bytes((b + const_val) % 256 for b in k32_a))
    agregar_cand(bytes((b ^ const_val) for b in k32_a))
    agregar_cand(bytes((b + const_val) % 256 for b in k32_b))
    agregar_cand(bytes((b ^ const_val) for b in k32_b))

# Variantes con shabef hashes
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

total_eval_openssl = 0
total_eval_secp = 0
hits_secp = []
hits_salphaseion = []
hits_p32 = []
hits_cosmic = []

def probar_candado(ct_raw, cand_bytes, label):
    global total_eval_openssl
    # Modos shabef canónicos: sha256 hex minúscula, mayúscula, y bytes crudos
    h_sha = hashlib.sha256(cand_bytes).hexdigest()
    passwords = [
        h_sha.encode("ascii"),
        h_sha.upper().encode("ascii"),
        hashlib.sha256(cand_bytes).digest(),
        cand_bytes
    ]
    for pw in passwords:
        total_eval_openssl += 1
        res = evaluar_candidato_aes(ct_raw, pw, md="sha256")
        if res and res["valid_pad"] and res["racha"] >= 16:
            return {"label": label, "pw": pw, "res": res}
    return None

def probar_secp(cand_bytes, label):
    global total_eval_secp
    if len(cand_bytes) == 32:
        total_eval_secp += 1
        h160_c, h160_u = check_secp256k1_privkey(cand_bytes)
        if h160_c in (HASH160_HALF, HASH160_LUCY) or h160_u in (HASH160_HALF, HASH160_LUCY):
            return {"label": label, "cand": cand_bytes.hex(), "hit": True}
    return None

step_progress = 250
for idx, cand in enumerate(candidatos_base, 1):
    # SECP256k1 check
    s_hit = probar_secp(cand, f"cand_{idx}")
    if s_hit:
        hits_secp.append(s_hit)
    
    # OpenSSL checks sobre los 3 candados
    h_sal = probar_candado(ct_salphaseion, cand, f"sal_{idx}")
    if h_sal:
        hits_salphaseion.append(h_sal)
    
    h_p32 = probar_candado(ct_p32_trail, cand, f"p32_{idx}")
    if h_p32:
        hits_p32.append(h_p32)
        
    h_cos = probar_candado(ct_cosmic, cand, f"cos_{idx}")
    if h_cos:
        hits_cosmic.append(h_cos)
        
    if idx % step_progress == 0 or idx == len(candidatos_base):
        t_el = time.time() - t0
        ops_sec = total_eval_openssl / t_el if t_el > 0 else 0
        print(f"  Progreso: {idx}/{len(candidatos_base)} candidatos | Ops OpenSSL: {total_eval_openssl} | Ops/s: {ops_sec:.1f}")

t_total = time.time() - t0

print("\n" + "=" * 80)
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.87)")
print("=" * 80)
print(f"Total candidatos base evaluados: {len(candidatos_base)}")
print(f"Total evaluaciones OpenSSL EVP:  {total_eval_openssl}")
print(f"Total evaluaciones SECP256K1:   {total_eval_secp}")
print(f"SECP Hits directos:             {len(hits_secp)}")
print(f"Hits en ct_salphaseion.txt:     {len(hits_salphaseion)}")
print(f"Hits en ct_p32_trailing.txt:    {len(hits_p32)}")
print(f"Hits en ct_cosmic.txt:          {len(hits_cosmic)}")
print(f"Tiempo total:                   {t_total:.2f} s ({total_eval_openssl / t_total:.1f} ops/s)")

resultados = {
    "paso": "4.87",
    "descripcion": "Matriz 2x2 Doble Criba Romana Yang [4, 16; 15, 48], Yin [5, 12; 21, 53], Identidad Frontera faed crudo (27, 19, 15, 16) y Partición 16+48=64",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": total_eval_openssl,
    "total_evaluaciones_secp": total_eval_secp,
    "secp_hits_directos": len(hits_secp),
    "hits_salphaseion": len(hits_salphaseion),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": hits_secp,
    "detalle_hits_salphaseion": hits_salphaseion,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic,
    "tiempo_segundos": round(t_total, 2)
}

res_path = BASE_DIR / "paso_4_87_results.json"
with open(res_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {res_path}")
