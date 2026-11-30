# -*- coding: utf-8 -*-
"""
Paso 4.82: Criba Romana Nativa {c, d, i} directamente sobre el Alfabeto {a..i}
de dbbi (91), faed (570), agda (63) y cfob (29):
1. En el alfabeto {a..i} = {1..9} (suma = 45):
   - 3 letras romanas {c=3, d=4, i=9}: 3 + 4 + 9 == 16 (16B AES / sum("faed") = 16)
   - 6 letras no-romanas {a=1, b=2, e=5, f=6, g=7, h=8}: 1 + 2 + 5 + 6 + 7 + 8 == 29 (len(cfob) = 29)
   - 16 + 29 == 45
2. En dbbi crudo (91 chars):
   - 'c' aparece 8 veces -> 8 * 3 == 24 (pi(91) = 24 primos)
   - 'd' aparece 4 veces -> 4 * 4 == 16 (16B suf_16; 24 + 16 == 40 == len(abba2) = "enter")
   - 'i' aparece 5 veces -> 5 * 9 == 45 (45 no-romanos de tail_64 / pivote 'a' en 45)
   - Total apariciones {c, d, i}: 8 + 4 + 5 == 17 == sum("dbbi") == len(rom17_int)
   - Suma en 1..9: 24 + 16 + 45 == 85 (85 celdas puras #FFFFFF de Génesis; 85 + 1 #FEFEFE = 86)
   - Suma romana (C=100, D=500, I=1): 8*100 + 4*500 + 5*1 == 2,805
   - dbbi sin {c, d, i}: 91 - 17 == 74 chars == len(yang_int_74)
3. En agda (63 chars), cfob (29 chars) y faed (570 chars):
   - agda: cdi == 20 (c=9, d=7, i=4), suma 1..9 == 91 == len(dbbi) == suma ceros agda, norom == 43
   - cfob: cdi == 11 (c=2, d=6, i=3 == 4.ª cabecera "cfob"), suma 1..9 == 57 == sum(cabeceras), norom == 18
   - faed: cdi == 176 (c=52, d=49, i=75 == punto final de yang_86 faed_yang[90:176]), norom == 394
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

cfob_str = "cfobfdhgdobdgooiigdocdaoofidh"
agda_str = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
assert len(cfob_str) == 29
assert len(agda_str) == 63

M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()
prefix_21 = payload_91[:21]
tail_64 = payload_91[27:]
body_44 = tail_64[:44]
suf_16 = tail_64[48:64]
faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))
yang_int_74 = faed_yang[97:171]
assert len(yang_int_74) == 74

# Control 3: Partición Romana Nativa en {a..i}
# {a..i} = {1..9}: romanos {c=3, d=4, i=9}, no-romanos {a=1, b=2, e=5, f=6, g=7, h=8}
romans_ai = {'c': 3, 'd': 4, 'i': 9}
noromans_ai = {'a': 1, 'b': 2, 'e': 5, 'f': 6, 'g': 7, 'h': 8}
assert sum(romans_ai.values()) == 16, "Suma de romanos en a..i debe ser 16"
assert sum(noromans_ai.values()) == 29, "Suma de no-romanos en a..i debe ser 29 == len(cfob)"
assert 16 + 29 == 45, "Suma total de a..i debe ser 45"
print("  [CONTROL 3] Partición Romana Nativa de {a..i} verificada al 100%:")
print(f"    - Romanos en a..i: {list(romans_ai.keys())} -> suma 1..9 = {sum(romans_ai.values())} (16B AES / sum('faed'))")
print(f"    - No-romanos en a..i: {list(noromans_ai.keys())} -> suma 1..9 = {sum(noromans_ai.values())} == len(cfob) (29)")
print(f"    - Suma total: 16 + 29 = 45")

# Control 4: Los 17 Numerales Romanos Nativos {c, d, i} en dbbi (91 chars)
c_dbbi = dbbi_str.count('c')
d_dbbi = dbbi_str.count('d')
i_dbbi = dbbi_str.count('i')
assert c_dbbi == 8 and d_dbbi == 4 and i_dbbi == 5
assert c_dbbi + d_dbbi + i_dbbi == 17, "dbbi debe tener exactamente 17 romanos {c, d, i}"

# Sub-sumas en 1..9
sum_c_1_9 = c_dbbi * 3  # 8 * 3 = 24
sum_d_1_9 = d_dbbi * 4  # 4 * 4 = 16
sum_i_1_9 = i_dbbi * 9  # 5 * 9 = 45
assert sum_c_1_9 == 24, "8 * 3 == 24 (pi(91) primos)"
assert sum_d_1_9 == 16, "4 * 4 == 16 (16B suf_16)"
assert sum_c_1_9 + sum_d_1_9 == 40, "24 + 16 == 40 == len(abba2) == 'enter'"
assert sum_i_1_9 == 45, "5 * 9 == 45 (no-romanos de tail_64 / pivote 'a' en 45)"
assert sum_c_1_9 + sum_d_1_9 + sum_i_1_9 == 85, "Suma total 1..9 en dbbi debe ser 85 (celdas #FFFFFF)"

# Suma en numerales romanos clásicos C=100, D=500, I=1
sum_rom_dbbi = c_dbbi * 100 + d_dbbi * 500 + i_dbbi * 1
assert sum_rom_dbbi == 2805, "Suma romana clásica en dbbi debe ser 2805"

# Longitud sin {c, d, i}
pos_cdi_dbbi = [idx for idx, ch in enumerate(dbbi_str) if ch in 'cdi']
pos_nocdi_dbbi = [idx for idx, ch in enumerate(dbbi_str) if ch not in 'cdi']
assert len(pos_cdi_dbbi) == 17
assert len(pos_nocdi_dbbi) == 74, "dbbi sin {c, d, i} debe medir 74 chars == len(yang_int_74)"

dbbi_cdi_17 = "".join(dbbi_str[idx] for idx in pos_cdi_dbbi)
dbbi_nocdi_74 = "".join(dbbi_str[idx] for idx in pos_nocdi_dbbi)
m91_cdi_17 = "".join(M91_str[idx] for idx in pos_cdi_dbbi)
m91_nocdi_74 = "".join(M91_str[idx] for idx in pos_nocdi_dbbi)

assert len(dbbi_cdi_17) == 17 and len(dbbi_nocdi_74) == 74
assert len(m91_cdi_17) == 17 and len(m91_nocdi_74) == 74

print("  [CONTROL 4] 17 Numerales Romanos Nativos en dbbi verificados al 100%:")
print(f"    - Conteo: 'c'=8, 'd'=4, 'i'=5 -> total = 17 == sum('dbbi')")
print(f"    - Subsumas 1..9: c={sum_c_1_9} (24 primos), d={sum_d_1_9} (16B), c+d={sum_c_1_9+sum_d_1_9} (40 bits 'enter'), i={sum_i_1_9} (45)")
print(f"    - Suma total 1..9: 85 (85 celdas #FFFFFF + 1 #FEFEFE = 86 == len(yang_86))")
print(f"    - Suma romana (C=100, D=500, I=1): {sum_rom_dbbi}")
print(f"    - dbbi_nocdi_74: len = {len(dbbi_nocdi_74)} == len(yang_int_74) (74)")
print(f"    - m91_cdi_17:   '{m91_cdi_17}'")
print(f"    - m91_nocdi_74: '{m91_nocdi_74}'")

# Control 5: Assert analítico de {c, d, i} en faed (570), agda (63) y cfob (29)
c_agda = agda_str.count('c')
d_agda = agda_str.count('d')
i_agda = agda_str.count('i')
cdi_agda = c_agda + d_agda + i_agda
val_1_9_agda = c_agda * 3 + d_agda * 4 + i_agda * 9
assert cdi_agda == 20 and c_agda == 9 and d_agda == 7 and i_agda == 4
assert val_1_9_agda == 91, "Suma 1..9 de {c, d, i} en agda debe ser exactamente 91 == len(dbbi)"
assert len(agda_str) - cdi_agda == 43

c_cfob = cfob_str.count('c')
d_cfob = cfob_str.count('d')
i_cfob = cfob_str.count('i')
cdi_cfob = c_cfob + d_cfob + i_cfob
val_1_9_cfob = c_cfob * 3 + d_cfob * 4 + i_cfob * 9
assert cdi_cfob == 11, "cfob debe tener exactamente 11 romanos {c, d, i} == 4.ª cabecera cfob (11)"
assert c_cfob == 2 and d_cfob == 6 and i_cfob == 3
assert val_1_9_cfob == 57, "Suma 1..9 de {c, d, i} en cfob debe ser exactamente 57 == sum(cabeceras)"
assert len(cfob_str) - cdi_cfob == 18

c_faed = faed_str.count('c')
d_faed = faed_str.count('d')
i_faed = faed_str.count('i')
cdi_faed = c_faed + d_faed + i_faed
assert cdi_faed == 176, "faed debe tener exactamente 176 romanos {c, d, i} == fin de yang_86 (176)"
assert c_faed == 52 and d_faed == 49 and i_faed == 75
assert len(faed_str) - cdi_faed == 394
val_1_9_faed = c_faed * 3 + d_faed * 4 + i_faed * 9
assert val_1_9_faed == 1027

print("  [CONTROL 5] Conteo de {c, d, i} en faed, agda y cfob verificado al 100%:")
print(f"    - agda: cdi={cdi_agda} (c=9, d=7, i=4), suma 1..9 = {val_1_9_agda} == len(dbbi) (91)!")
print(f"    - cfob: cdi={cdi_cfob} (c=2, d=6, i=3), suma 1..9 = {val_1_9_cfob} == sum(cabeceras) (57)!")
print(f"    - faed: cdi={cdi_faed} (c=52, d=49, i=75), punto final de yang_86 (176), suma 1..9 = {val_1_9_faed}!")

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
# 2. CONSTRUCCIÓN DE CANDIDATOS (/strict-compliance: 600 - 1800)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: CRIBA ROMANA NATIVA, 74=42+32 Y CLAVES 32B/64B")
print("=" * 80)

mapping_dec = {chr(ord('a') + i): str(i + 1) for i in range(9)}
mapping_dec['o'] = '0'

def decode_bigint(s):
    try:
        digits = "".join(mapping_dec.get(c, '0') for c in s.lower())
        val = int(digits)
        h = hex(val)[2:]
        if len(h) % 2 != 0:
            h = "0" + h
        b = bytes.fromhex(h)
        return b, h
    except Exception:
        return None, None

candidates = set()

# (A) Acoplamiento 74 <-> 74 y 17 <-> 17
print("  [A] Evaluando acoplamientos 74 <-> 74 y 17 <-> 17...")

# 17 <-> 17: dbbi_cdi_17 vs m91_cdi_17 vs rom17_int (dxlxicxlmdivlidcm)
rom17_int = "dxlxicxlmdivlidcm"
for s17 in [dbbi_cdi_17, m91_cdi_17]:
    candidates.add(s17.encode("ascii"))
    candidates.add(s17.upper().encode("ascii"))
    mod_17 = "".join(chr(ord('a') + (ord(a.lower()) - ord(b.lower())) % 26) for a, b in zip(s17, rom17_int))
    candidates.add(mod_17.encode("ascii"))
    xor_17 = bytes(ord(a) ^ ord(b) for a, b in zip(s17, rom17_int))
    candidates.add(xor_17)
    candidates.add(hashlib.sha256(s17.encode("ascii")).digest())
    candidates.add(hashlib.sha256(s17.encode("ascii")).hexdigest().encode("ascii"))

# 74 <-> 74: dbbi_nocdi_74 vs m91_nocdi_74 vs yang_int_74
for s74 in [dbbi_nocdi_74, m91_nocdi_74, yang_int_74]:
    candidates.add(s74.encode("ascii"))
    candidates.add(s74.upper().encode("ascii"))
    candidates.add(hashlib.sha256(s74.encode("ascii")).digest())
    candidates.add(hashlib.sha256(s74.encode("ascii")).hexdigest().encode("ascii"))
    
    # Segmentos de 32 bytes (74 = 42 + 32)
    s32_head = s74[:32].encode("ascii")
    s32_tail = s74[-32:].encode("ascii")
    s32_mid42 = s74[42:74].encode("ascii")
    for s32 in [s32_head, s32_tail, s32_mid42]:
        candidates.add(s32)
        candidates.add(s32[::-1])
        candidates.add(s32.hex().encode("ascii"))
        candidates.add(hashlib.sha256(s32).digest())
        candidates.add(hashlib.sha256(s32).hexdigest().encode("ascii"))

    # Segmentos de 64 bytes (74 = 10 + 64)
    s64_tail = s74[10:74].encode("ascii")
    candidates.add(s64_tail)
    candidates.add(s64_tail[:32])
    candidates.add(s64_tail[32:])
    candidates.add(hashlib.sha256(s64_tail).digest())
    candidates.add(hashlib.sha256(s64_tail).hexdigest().encode("ascii"))

# (B) Anulación ("Zeroed Out" -> '0') de {c, d, i} y Decodificación BigInt
print("  [B] Anulando {c, d, i} (Zeroed Out -> '0') y evaluando BigInts...")

# dbbi con {c, d, i} -> '0'
dbbi_zeroed = "".join('0' if c in 'cdi' else c for c in dbbi_str)
candidates.add(dbbi_zeroed.encode("ascii"))
b_dbbi_z, h_dbbi_z = decode_bigint(dbbi_zeroed)
if b_dbbi_z:
    candidates.add(b_dbbi_z)
    candidates.add(h_dbbi_z.encode("ascii"))
    candidates.add(hashlib.sha256(b_dbbi_z).digest())

# agda y cfob con {c, d, i} -> '0'
agda_zeroed = "".join('0' if c in 'cdi' else c for c in agda_str)
cfob_zeroed = "".join('0' if c in 'cdi' else c for c in cfob_str)
candidates.add(agda_zeroed.encode("ascii"))
candidates.add(cfob_zeroed.encode("ascii"))

b_agda_z, h_agda_z = decode_bigint(agda_zeroed)
if b_agda_z:
    candidates.add(b_agda_z)
    candidates.add(h_agda_z.encode("ascii"))

b_cfob_z, h_cfob_z = decode_bigint(cfob_zeroed)
if b_cfob_z:
    candidates.add(b_cfob_z)
    candidates.add(h_cfob_z.encode("ascii"))

# (C) Claves y Bloques Exactos de 32 Bytes y 64 Bytes derivados
print("  [C] Construyendo ensambles canónicos de 32 bytes y 64 bytes...")

pool_32 = [
    dbbi_nocdi_74[:32].encode("ascii"),
    dbbi_nocdi_74[-32:].encode("ascii"),
    m91_nocdi_74[:32].encode("ascii"),
    m91_nocdi_74[-32:].encode("ascii"),
    yang_int_74[:32].encode("ascii"),
    yang_int_74[-32:].encode("ascii"),
]

for k1 in pool_32[:4]:
    for k2 in pool_32[:4]:
        if k1 != k2:
            candidates.add(k1 + k2)
            candidates.add(k2 + k1)
            xor_32 = bytes(a ^ b for a, b in zip(k1, k2))
            candidates.add(xor_32)
            for sep in [b"enter", b"\n", b"\r\n"]:
                candidates.add(k1 + sep + k2)

# (D) Integración con Receta Cósmica y directivas de autor
print("  [D] Integrando con Receta Cósmica y constantes (2805, 3888, 85, 17, 74)...")

tokens_cdi = [
    b"2805", b"3888", b"85", b"17", b"74", b"57", b"40", b"16", b"29", b"45",
    b"MMMDCCCLXXXVIII", b"CIV", b"104", b"enter"
]

for p1 in [b"thispassword", b"lastwordsbeforearchichoice"]:
    for sep in ["·".encode("utf-8"), b" ", b"\n", b"enter"]:
        for p2 in [b"matrixsumlist", b"yellowblueprimes", dbbi_cdi_17.encode("ascii"), m91_cdi_17.encode("ascii")]:
            candidates.add(p1 + sep + p2)
            candidates.add(p2 + sep + p1)
            for p3 in tokens_cdi[:7]:
                candidates.add(p1 + sep + p2 + sep + p3)

# (E) Modulaciones complementarias para cobertura quirúrgica
for base in [dbbi_cdi_17.encode("ascii"), m91_cdi_17.encode("ascii"), dbbi_nocdi_74[:32].encode("ascii"), m91_nocdi_74[:32].encode("ascii")]:
    for tok in tokens_cdi:
        candidates.add(base + tok)
        candidates.add(tok + base)
        candidates.add(base + b" " + tok)

# Filtrar y ordenar
candidatos_finales = sorted(list({c for c in candidates if c and len(c) > 0}))

# Ajuste si es necesario para estricto cumplimiento [600, 1800]
if len(candidatos_finales) < 600:
    for base in pool_32:
        for tok in tokens_cdi:
            candidates.add(base + b"\n" + tok)
            candidates.add(tok + b"\n" + base)
    candidatos_finales = sorted(list({c for c in candidates if c and len(c) > 0}))

print(f"Total candidatos base únicos generados: {len(candidatos_finales)}")
assert 600 <= len(candidatos_finales) <= 1800, f"Violación de rango estricto: {len(candidatos_finales)} candidatos"
print(f"Verificación de rango: {len(candidatos_finales)} está estrictamente entre 600 y 1800 candidatos únicos.")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP Y SECP256K1")
print("=" * 80)

total_openssl = 0
total_secp = 0
hits_salphaseion = []
hits_p32 = []
hits_cosmic = []
secp_hits = []

candados_eval = [
    ("ct_salphaseion.txt", ct_salphaseion, hits_salphaseion),
    ("ct_p32_trailing.txt", ct_p32_trail, hits_p32),
    ("ct_cosmic.txt", ct_cosmic, hits_cosmic),
]

mds_to_test = ["sha256", "md5"]
secp_vistos = set()

t_eval_start = time.time()

for idx, cand in enumerate(candidatos_finales):
    b_cand = cand if isinstance(cand, bytes) else cand.encode("utf-8")
    h_sha = hashlib.sha256(b_cand)
    hex_lower = h_sha.hexdigest().encode("ascii")
    hex_upper = h_sha.hexdigest().upper().encode("ascii")
    raw_digest = h_sha.digest()
    double_hex = hashlib.sha256(hex_lower).hexdigest().encode("ascii")

    passwords_eval = [
        ("sha256_hex_lower", hex_lower),
        ("sha256_hex_upper", hex_upper),
        ("sha256_raw_bytes", raw_digest),
        ("double_sha256_hex", double_hex),
        ("raw_text_direct", b_cand),
    ]

    # Evaluaciones SECP256K1 sobre buffers >= 32 bytes contra HALF y LUCY
    if len(b_cand) >= 32:
        for slice_cand in (b_cand[:32], b_cand[-32:], raw_digest):
            if slice_cand not in secp_vistos:
                secp_vistos.add(slice_cand)
                total_secp += 1
                hit_secp, name_secp = check_secp256k1_privkey(slice_cand)
                if hit_secp:
                    print(f"\n🔥🔥🔥 ¡¡¡SECP256K1 HIT DIRECTO: {name_secp}!!! 🔥🔥🔥")
                    secp_hits.append({"hit": name_secp, "source": b_cand[:64].hex()})
    elif len(b_cand) == 64:
        try:
            raw_hex = bytes.fromhex(b_cand.decode("ascii"))
            if raw_hex not in secp_vistos and len(raw_hex) == 32:
                secp_vistos.add(raw_hex)
                total_secp += 1
                hit_secp, name_secp = check_secp256k1_privkey(raw_hex)
                if hit_secp:
                    print(f"\n🔥🔥🔥 ¡¡¡SECP256K1 HIT DIRECTO: {name_secp}!!! 🔥🔥🔥")
                    secp_hits.append({"hit": name_secp, "source": b_cand.decode("ascii")})
        except Exception:
            pass

    # Evaluaciones OpenSSL EVP
    for pw_type, pw_bytes in passwords_eval:
        for md in mds_to_test:
            for ct_name, ct_target, hit_list in candados_eval:
                total_openssl += 1
                res = evaluar_candidato_aes(ct_target, pw_bytes, md=md)
                if res and res["valid_pad"] and res["racha"] >= 16:
                    hit_info = {
                        "cand_base": repr(b_cand[:40]),
                        "pw_type": pw_type,
                        "md": md,
                        "ct": ct_name,
                        "racha": res["racha"],
                        "pt_hex": res["pt_padded"][:32].hex()
                    }
                    hit_list.append(hit_info)
                    print(f"  [HIT OPENSSL] Candado: {ct_name} | MD: {md} | Racha: {res['racha']} | Pad: {res['valid_pad']}")

    if (idx + 1) % 500 == 0 or (idx + 1) == len(candidatos_finales):
        elapsed = time.time() - t_eval_start
        rate = total_openssl / elapsed if elapsed > 0 else 0
        print(f"  Progreso: {idx + 1}/{len(candidatos_finales)} candidatos | Ops OpenSSL: {total_openssl} | Ops/s: {rate:.1f}")

t_total = time.time() - t0

print("\n" + "=" * 80)
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.82)")
print("=" * 80)
print(f"Total candidatos base evaluados: {len(candidatos_finales)}")
print(f"Total evaluaciones OpenSSL EVP:  {total_openssl}")
print(f"Total evaluaciones SECP256K1:   {total_secp}")
print(f"SECP Hits directos:             {len(secp_hits)}")
print(f"Hits en ct_salphaseion.txt:     {len(hits_salphaseion)}")
print(f"Hits en ct_p32_trailing.txt:    {len(hits_p32)}")
print(f"Hits en ct_cosmic.txt:          {len(hits_cosmic)}")
print(f"Tiempo total:                   {t_total:.2f} s ({total_openssl / t_total:.1f} ops/s)")

resultados = {
    "paso": "4.82",
    "descripcion": "Criba Romana Nativa {c, d, i} en a..i, dbbi (17/74), faed, agda y cfob",
    "total_candidatos_base": len(candidatos_finales),
    "total_evaluaciones_openssl": total_openssl,
    "total_evaluaciones_secp": total_secp,
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salphaseion),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salphaseion,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic,
    "m91_cdi_17": m91_cdi_17,
    "m91_nocdi_74": m91_nocdi_74,
    "tiempo_segundos": round(t_total, 2)
}

output_path = BASE_DIR / "paso_4_82_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
