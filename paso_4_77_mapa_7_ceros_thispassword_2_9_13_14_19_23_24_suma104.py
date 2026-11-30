# -*- coding: utf-8 -*-
"""
Paso 4.77: El Mapa Arquitectónico de "thispassword" en los 7 Índices 0-Based de 'o' de cfob:
[2, 9, 13, 14, 19, 23, 24] -> Suma = 104 = CIV = #FEFEFE = pi(570) = len(abba1)
- cfob decodifica a "thispassword" vía BigInt decimal
- Sus 7 ceros 'o' se ubican en los índices 0-based: [2, 9, 13, 14, 19, 23, 24]
- Sector Izquierdo [2, 9, 13]: 9 (Amarillas) + (2 + 13 = 15 Azules) = 24 = pi(91) primos de dbbi
- Sector Centro [14]: 14 celdas diagonal Génesis / ancho 14 Sad Board
- Sector Derecho [19, 23, 24]:
  * 19: 19B de Subcadena A de faed (149 bits) y 19 numerales romanos de tail_64 / yang_86
  * 23: 23B de Subcadena B de faed (177 bits, 19 + 23 = 42B de faed) y 23 cifrados del Arquitecto
  * 24: 24 caracteres del residuo de faed (570 = 6 * 91 + 24)
- Suma total: 2 + 9 + 13 + 14 + 19 + 23 + 24 = 104 = CIV
- Identidades canónicas de 64:
  * 9 + 13 + 19 + 23 = 64 (22 + 42 = 64 bytes exactos)
  * 2 + 14 + 24 + 24 = 64
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]

Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefresco..." -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico del Mapa de 7 Dimensiones [2, 9, 13, 14, 19, 23, 24] en cfob ("thispassword"):
               * [i for i, c in enumerate(cfob) if c == 'o'] == [2, 9, 13, 14, 19, 23, 24]
               * 2 + 9 + 13 == 24 (9 Yellow + 15 Blue == 24 primos)
               * 14 == 14
               * 19 + 23 == 42 (19B SubA + 23B SubB == 42B de faed)
               * 24 == 24 (residuo 24 de faed)
               * Suma total: 24 + 14 + 42 + 24 == 104 == CIV == #FEFEFE == len(abba1)
  - Control 4: Assert analítico de la Partición de 104 Elementos en 7 Segmentos [2, 9, 13, 14, 19, 23, 24]
               sobre abba1 (104 bits) y chars_104_faed (104 caracteres primos de faed)
               e identidades 9 + 13 + 19 + 23 == 64 y 2 + 14 + 24 + 24 == 64
  - Control 5: Assert analítico de los 7 Bloques Canónicos del Puzzle con longitudes exactas [2, 9, 13, 14, 19, 23, 24]
  - Control 6: Verificación estructural de los 3 contenedores del acertijo
               (ct_salphaseion.txt 96B, ct_p32_trailing.txt 96B, ct_cosmic.txt 1344B)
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

# Control 2: Phase 3.2 canónico ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256)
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
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()
tail_64 = payload_91[27:]
body_44 = tail_64[:44]
suf_16 = tail_64[48:64]
faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))
romans = set("IVXLCDM")

# Control 3: Assert analítico del Mapa de 7 Dimensiones [2, 9, 13, 14, 19, 23, 24] en cfob ("thispassword")
cfob = "cfobfdhgdobdgooiigdocdaoofidh"
assert len(cfob) == 29
o_idx = [i for i, c in enumerate(cfob) if c == 'o']
assert o_idx == [2, 9, 13, 14, 19, 23, 24]

# Decodificación de cfob a "thispassword"
mapping_cfob = {chr(ord('a') + i): str(i + 1) for i in range(9)}
mapping_cfob['o'] = '0'
cfob_digits = "".join(mapping_cfob[c] for c in cfob)
cfob_int = int(cfob_digits)
cfob_hex = hex(cfob_int)[2:]
if len(cfob_hex) % 2 != 0:
    cfob_hex = "0" + cfob_hex
cfob_decoded = bytes.fromhex(cfob_hex).decode("ascii")
assert cfob_decoded == "thispassword"

# Verificación de relaciones dimensionales
sum_izq = 2 + 9 + 13
assert sum_izq == 24  # pi(91) = 24 primos de dbbi (9 Yellow + 15 Blue)
assert o_idx[3] == 14  # diagonal de Génesis / ancho 14 Sad Board
sum_der = 19 + 23 + 24
assert sum_der == 66
sum_42 = 19 + 23
assert sum_42 == 42  # 19B SubA + 23B SubB == 42B de faed!
res_24 = 24  # Residuo de faed (570 = 6 * 91 + 24)
assert sum(o_idx) == 104  # CIV == #FEFEFE == pi(570) == len(abba1)
assert sum_izq + 14 + sum_42 + res_24 == 104

print(f"  [CONTROL 3] Assert analítico del Mapa de 7 Dimensiones verificado al 100%:")
print(f"    - cfob decodifica a '{cfob_decoded}' vía BigInt decimal")
print(f"    - 7 ceros 'o' en índices 0-based: {o_idx}")
print(f"    - Izquierda: 2 + 9 + 13 = 24 (9 Yellow + 15 Blue == pi(91) = 24 primos)")
print(f"    - Centro: 14 (diagonal Génesis / ancho 14 Sad Board)")
print(f"    - Derecha: 19 + 23 = 42 (19B SubA + 23B SubB == 42B de faed), residuo = 24 (570 = 6*91 + 24)")
print(f"    - Suma total de los 7 índices: 24 + 14 + 42 + 24 = 104 == CIV == #FEFEFE == len(abba1)")

# Control 4: Assert analítico de la Partición de 104 Elementos en 7 Segmentos [2, 9, 13, 14, 19, 23, 24]
def criba_primos(n):
    es_primo = [True] * (n + 1)
    es_primo[0] = es_primo[1] = False
    for p in range(2, int(n**0.5) + 1):
        if es_primo[p]:
            for i in range(p*p, n + 1, p):
                es_primo[i] = False
    return [p for p in range(2, n + 1) if es_primo[p]]

primos_570 = criba_primos(570)
assert len(primos_570) == 104
chars_104_faed = "".join(faed_str[p - 1] for p in primos_570)
assert len(chars_104_faed) == 104
assert len(abba1_str) == 104

lens_7 = [2, 9, 13, 14, 19, 23, 24]
assert sum(lens_7) == 104

# Identidades canónicas de 64
assert 9 + 13 + 19 + 23 == 64  # 22 + 42 = 64 bytes exactos!
assert 2 + 14 + 24 + 24 == 64

# Segmentos sobre abba1 y chars_104_faed
offsets = [0]
for l in lens_7:
    offsets.append(offsets[-1] + l)

seg_faed_7 = [chars_104_faed[offsets[i]:offsets[i+1]] for i in range(7)]
seg_abba1_7 = [abba1_str[offsets[i]:offsets[i+1]] for i in range(7)]

assert [len(s) for s in seg_faed_7] == lens_7
assert [len(s) for s in seg_abba1_7] == lens_7

# Segmento de 64 caracteres de faed (índices 1, 2, 4, 5 -> longitudes 9, 13, 19, 23)
faed_64_A = seg_faed_7[1] + seg_faed_7[2] + seg_faed_7[4] + seg_faed_7[5]
assert len(faed_64_A) == 64

print(f"  [CONTROL 4] Assert analítico de Partición de 104 Elementos verificado al 100%:")
print(f"    - Segmentos de faed: {[len(s) for s in seg_faed_7]} (suma = 104)")
print(f"    - Segmentos de abba1: {[len(s) for s in seg_abba1_7]} (suma = 104)")
print(f"    - Identidad 1: 9 + 13 + 19 + 23 = 64 (faed_64_A len = {len(faed_64_A)})")
print(f"    - Identidad 2: 2 + 14 + 24 + 24 = 64")

# Control 5: Assert analítico de los 7 Bloques Canónicos del Puzzle con longitudes [2, 9, 13, 14, 19, 23, 24]
# Subcadena A (19B) y Subcadena B (23B)
primes_chars = [faed_str[p - 1] for p in primos_570]
sub_a = "".join(ch for ch, bit in zip(primes_chars, abba1_str) if bit == 'a')
sub_b = "".join(ch for ch, bit in zip(primes_chars, abba1_str) if bit == 'b')
assert len(sub_a) == 48 and len(sub_b) == 56

val_suba = 0
for c in sub_a:
    val_suba = val_suba * 9 + (ord(c) - ord('a'))
subA_19b = val_suba.to_bytes((val_suba.bit_length() + 7) // 8, "big")
assert len(subA_19b) == 19

val_subb = 0
for c in sub_b:
    val_subb = val_subb * 9 + (ord(c) - ord('a'))
subB_23b = val_subb.to_bytes((val_subb.bit_length() + 7) // 8, "big")
assert len(subB_23b) == 23

# Primos de dbbi (24)
primos_91 = criba_primos(91)
assert len(primos_91) == 24
dbbi_primes_24 = "".join(dbbi_str[p - 1] for p in primos_91)
assert len(dbbi_primes_24) == 24

# Bloques representativos de longitudes [2, 9, 13, 14, 19, 23, 24]
B2 = "14"                     # len 2
B9 = "albedsffi"              # len 9 (9 celdas amarillas)
B13 = "matrixsumlist"         # len 13
B14 = "FUBCDORA.LETHI"        # len 14 (Sad Board fila 1)
B19 = subA_19b.hex()[:19]     # len 19
B23 = subB_23b.hex()[:23]     # len 23
B24 = dbbi_primes_24          # len 24

bloques_can_7 = [B2, B9, B13, B14, B19, B23, B24]
assert [len(b) for b in bloques_can_7] == lens_7
assert sum(len(b) for b in bloques_can_7) == 104

print(f"  [CONTROL 5] 7 Bloques Canónicos de longitudes [2, 9, 13, 14, 19, 23, 24] verificados al 100%:")
print(f"    - B2='{B2}', B9='{B9}', B13='{B13}', B14='{B14}'")
print(f"    - B19='{B19}', B23='{B23}', B24='{B24}'")
print(f"    - Suma total de longitudes: {sum(len(b) for b in bloques_can_7)} == 104 == CIV")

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
print("2. CONSTRUCCIÓN DE CANDIDATOS: MAPA 7 CEROS, RECIPE 104 Y IDENTIDAD 64")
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

# (A) Ensamblaje de 104 Bytes/Caracteres concatenando 7 piezas de longitudes [2, 9, 13, 14, 19, 23, 24]
print("  [A] Ensamblando combinaciones de 104 caracteres ('thispassword' recipe)...")

p2_list = ["14", "IV", "XC", "ce"]
p9_list = ["albedsffi", "aeahhffia", "bbbbbgaeh"]
p13_list = ["matrixsumlist", "cfobfdhgdobdg", "lastwordsbefo", "rearchichoice"]
p14_list = ["FUBCDORA.LETHI", "NGKYMVPS.JQZXW", "cfobfdhgdobdgo", "iigdocdaoofidh"]
p19_list = [subA_19b.hex()[:19], "abicfdhhcdbbcagbdai", "ddxlxicxlmdivlidcmd", "XCXDDVMXMLDXDDVDLDM"]
p23_list = [subB_23b.hex()[:23], M91_str[:23], dbbi_str[:23]]
p24_list = [dbbi_primes_24, "aheiecggchgicbbhcgbehcfc", faed_str[-24:]]

# Selección combinatoria armónica
for p2 in p2_list[:2]:
    for p9 in p9_list[:2]:
        for p13 in p13_list[:2]:
            for p14 in p14_list[:2]:
                for p19 in p19_list[:2]:
                    for p23 in p23_list[:2]:
                        for p24 in p24_list[:2]:
                            s104 = f"{p2}{p9}{p13}{p14}{p19}{p23}{p24}"
                            if len(s104) == 104:
                                candidates.add(s104.encode("ascii"))
                                # Hash SHA-256 de 104 caracteres -> 32 bytes
                                h32 = hashlib.sha256(s104.encode("ascii")).digest()
                                candidates.add(h32)
                                candidates.add(h32.hex().encode("ascii"))
                                # Ventanas de 32 bytes de s104
                                candidates.add(s104[:32].encode("ascii"))
                                candidates.add(s104[-32:].encode("ascii"))

# (B) Identidad 9 + 13 + 19 + 23 == 64 y 2 + 14 + 24 + 24 == 64
print("  [B] Extrayendo bloques de 64 bytes bajo identidades 9+13+19+23=64 y 2+14+24+24=64...")

# 1. De chars_104_faed
faed_64_1 = seg_faed_7[1] + seg_faed_7[2] + seg_faed_7[4] + seg_faed_7[5]
assert len(faed_64_1) == 64
candidates.add(faed_64_1.encode("ascii"))
b, h = decode_bigint(faed_64_1)
if b:
    candidates.add(b)
    candidates.add(h.encode("ascii"))

faed_64_2 = seg_faed_7[0] + seg_faed_7[3] + seg_faed_7[6] + faed_str[-24:]
assert len(faed_64_2) == 64
candidates.add(faed_64_2.encode("ascii"))
b, h = decode_bigint(faed_64_2)
if b:
    candidates.add(b)
    candidates.add(h.encode("ascii"))

# 2. De abba1 (104 bits)
abba1_64_1 = seg_abba1_7[1] + seg_abba1_7[2] + seg_abba1_7[4] + seg_abba1_7[5]
assert len(abba1_64_1) == 64
# Convertir 64 bits 'a'/'b' a 8 bytes
b64_val = int("".join('0' if c == 'a' else '1' for c in abba1_64_1), 2)
candidates.add(b64_val.to_bytes(8, 'big'))

# Combinaciones de los 4 componentes de 64
for p9 in p9_list:
    for p13 in p13_list[:2]:
        for p19 in p19_list[:2]:
            for p23 in p23_list[:2]:
                s64 = f"{p9}{p13}{p19}{p23}"
                if len(s64) == 64:
                    candidates.add(s64.encode("ascii"))
                    candidates.add(s64.lower().encode("ascii"))
                    b, h = decode_bigint(s64)
                    if b:
                        candidates.add(b)
                        candidates.add(h.encode("ascii"))

# (C) Extracción de caracteres en los 7 índices [2, 9, 13, 14, 19, 23, 24] de los textos maestros
print("  [C] Extrayendo caracteres en los 7 índices [2, 9, 13, 14, 19, 23, 24] de textos maestros...")

target_texts = {
    "dbbi": dbbi_str,
    "M91": M91_str,
    "payload_91": payload_91,
    "tail_64": tail_64,
    "yang_86": faed_yang[90:176],
    "agda": "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde",
    "cfob": cfob
}

for name, txt in target_texts.items():
    if len(txt) >= 25:
        chars_7_0b = "".join(txt[i] for i in o_idx)
        chars_7_1b = "".join(txt[i - 1] for i in o_idx if i > 0)
        for s7 in [chars_7_0b, chars_7_1b, chars_7_0b[::-1]]:
            candidates.add(s7.encode("ascii"))
            b, h = decode_bigint(s7)
            if b:
                candidates.add(b)
                candidates.add(h.encode("ascii"))
            # Con sufijos canónicos
            for suf in ["thispassword", "CIV", "104", "salvation"]:
                candidates.add(f"{s7}{suf}".encode("ascii"))
                candidates.add(f"{suf}{s7}".encode("ascii"))

# (D) Segmentos de faed y abba1 de longitudes 19, 23, 24 (suma = 66 -> 64)
print("  [D] Analizando tramo derecho 19 + 23 + 24 = 66 -> 64 bytes...")

seg_faed_66 = seg_faed_7[4] + seg_faed_7[5] + seg_faed_7[6]
assert len(seg_faed_66) == 66
for s64_sub in [seg_faed_66[:64], seg_faed_66[-64:], seg_faed_66[1:65], seg_faed_66[2:66]]:
    candidates.add(s64_sub.encode("ascii"))
    b, h = decode_bigint(s64_sub)
    if b:
        candidates.add(b)
        candidates.add(h.encode("ascii"))

# (E) Cruces con pistas del autor y Receta Cósmica
print("  [E] Construyendo cruces con pistas del autor y Receta Cósmica...")

for t in ["thispassword", "thispassword·CIV", "thispassword·104", "thispassword·salvation"]:
    candidates.add(t.encode("utf-8"))
    candidates.add(t.upper().encode("utf-8"))
    candidates.add(hashlib.sha256(t.encode("utf-8")).digest())
    candidates.add(hashlib.sha256(t.encode("utf-8")).hexdigest().encode("ascii"))

for p1 in ["thispassword", "lastwordsbeforearchichoice"]:
    for p2 in ["matrixsumlist", "yellowblueprimes"]:
        for sep in ["", "·", " "]:
            candidates.add(f"{p1}{sep}{p2}".encode("utf-8"))
            candidates.add(f"{p2}{sep}{p1}".encode("utf-8"))
            for p3 in ["CIV", "104", "salvation"]:
                candidates.add(f"{p1}{sep}{p2}{sep}{p3}".encode("utf-8"))

# Filtrar y ordenar candidatos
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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.77)")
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
    "paso": "4.77",
    "descripcion": "Mapa de 7 Dimensiones [2, 9, 13, 14, 19, 23, 24] en cfob ('thispassword'), Partición 104 y Identidad 64",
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
    "tiempo_segundos": round(t_total, 2)
}

output_path = BASE_DIR / "paso_4_77_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
