# -*- coding: utf-8 -*-
"""
Paso 4.79: La Ecuación Quiral Directa + Reversa de los Ceros de cfob [104 + 92 = 196]
y agda [91 + 101 = 192], y las 4 Celdas Centrales del Nido [196 - 192 = 4]:
1. cfob (len 29, 7 ceros 'o', max index 28 == Sad Board 2x14):
   - Directo 0-based: [2, 9, 13, 14, 19, 23, 24] -> suma = 104 = CIV = #FEFEFE = len(abba1) = pi(570)
   - Reverso 0-based (28 - i): [4, 5, 9, 14, 15, 19, 26] -> suma = 92
   - Suma Quiral Total: 104 + 92 = 196 == 14 * 14 (las 196 celdas de Génesis!)
   - Pares Simétricos de los 7 ceros reversos [4, 5, 9, 14, 15, 19, 26]:
     * Extremos + Centro: 4 + 14 + 26 = 44 == len(body_44)
     * Par Interno: 9 + 15 = 24 == pi(91) (9 Yellow + 15 Blue = 24 yellowblueprimes!)
     * Par Externo: 5 + 19 = 24 == pi(91) (5B 'enter' + 19B Subcadena A = 24B!)
     * Suma pares: 24 + 24 = 48 (los 48 bits 'a' de abba1!), y 48 + 44 = 92
     * Identidad de 64B: (9 + 15) + (5 + 19) + 16 == 24 + 24 + 16 == 48 + 16 == 64 bytes exactos!
2. agda (len 63, 3 ceros 'o'):
   - Directo 1-based: [7, 32, 52] -> suma = 91 == len(dbbi) == len(M91)
   - Reverso 1-based (64 - i): [12, 32, 57]
     * 12: 12 numerales romanos de body_44 / 12 celdas coloreadas de Taijitu
     * 32: 32 bytes no-romanos de body_44 (core_32_yin, con 12 + 32 = 44 = len(body_44)!)
     * 57: suma 57 de las 4 cabeceras (57 * 10 = 570 = len(faed)!)
     * Suma reverso 1-based: 12 + 32 + 57 = 101 == sum(filas/columnas matrixsumlist) == 86 + 15
   - Suma Quiral Total 1-Based: 91 + 101 = 192 (los 192 bits = 24 bytes leídos en Fase 0!)
   - Reverso 0-based: 62 - [6, 31, 51] = [11, 31, 56] -> suma = 98 == 196 // 2
3. Diferencia Quiral exacta: 196 - 192 = 4 (las 4 celdas centrales 2x2 del nido no leídas en Fase 0!)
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
abba2_str = "abbaabababbabbbaabbbabaaabbaabababbbaaba"  # 40 bits = 'enter'
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()
tail_64 = payload_91[27:]
body_44 = tail_64[:44]
suf_16 = tail_64[48:64]
faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))
romans = set("IVXLCDM")
core_32_yin = bytes([ord(c) for c in body_44 if c not in romans])
assert len(core_32_yin) == 32

cfob = "cfobfdhgdobdgooiigdocdaoofidh"
assert len(cfob) == 29
agda = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
assert len(agda) == 63

# Control 3: Dualidad Quiral de cfob (104 + 92 = 196)
z_cfob_fwd0 = [i for i, c in enumerate(cfob) if c == 'o']
assert z_cfob_fwd0 == [2, 9, 13, 14, 19, 23, 24]
sum_cfob_fwd = sum(z_cfob_fwd0)
assert sum_cfob_fwd == 104  # CIV == #FEFEFE == len(abba1)

z_cfob_rev0 = [28 - i for i in reversed(z_cfob_fwd0)]
assert z_cfob_rev0 == [4, 5, 9, 14, 15, 19, 26]
sum_cfob_rev = sum(z_cfob_rev0)
assert sum_cfob_rev == 92

assert sum_cfob_fwd + sum_cfob_rev == 196 == 14 * 14  # Las 196 celdas de Génesis!

print(f"  [CONTROL 3] Dualidad Quiral de cfob verificada al 100%:")
print(f"    - Directo 0-based: {z_cfob_fwd0} -> suma = {sum_cfob_fwd} == CIV == #FEFEFE")
print(f"    - Reverso 0-based: {z_cfob_rev0} -> suma = {sum_cfob_rev}")
print(f"    - Suma Quiral Total: {sum_cfob_fwd} + {sum_cfob_rev} = {sum_cfob_fwd + sum_cfob_rev} == 14 x 14 (196 celdas Génesis!)")

# Control 4: Dualidad Quiral de agda (91 + 101 = 192 y 88 + 98 = 186)
z_agda_fwd1 = [i + 1 for i, c in enumerate(agda) if c == 'o']
assert z_agda_fwd1 == [7, 32, 52]
sum_agda_fwd1 = sum(z_agda_fwd1)
assert sum_agda_fwd1 == 91 == len(dbbi_str)

z_agda_rev1 = [64 - i for i in reversed(z_agda_fwd1)]
assert z_agda_rev1 == [12, 32, 57]
assert z_agda_rev1[0] == 12  # 12 numerales romanos de body_44
assert z_agda_rev1[1] == 32  # 32 bytes no-romanos de body_44
assert z_agda_rev1[0] + z_agda_rev1[1] == 44 == len(body_44)
assert z_agda_rev1[2] == 57 and 57 * 10 == 570 == len(faed_str)
sum_agda_rev1 = sum(z_agda_rev1)
assert sum_agda_rev1 == 101  # Suma filas/columnas de matrixsumlist (86 + 15)

assert sum_agda_fwd1 + sum_agda_rev1 == 192 == 24 * 8  # 192 bits leídos en espiral Fase 0!

# Diferencia Quiral exacta
diff_chiral = (sum_cfob_fwd + sum_cfob_rev) - (sum_agda_fwd1 + sum_agda_rev1)
assert diff_chiral == 4 == 196 - 192  # 4 celdas centrales 2x2 no leídas en Fase 0!

# Reverso 0-based
z_agda_fwd0 = [i for i, c in enumerate(agda) if c == 'o']
assert z_agda_fwd0 == [6, 31, 51]
z_agda_rev0 = [62 - i for i in reversed(z_agda_fwd0)]
assert z_agda_rev0 == [11, 31, 56]
assert sum(z_agda_rev0) == 98 == 196 // 2

print(f"  [CONTROL 4] Dualidad Quiral de agda y Diferencia de 4 Celdas verificada al 100%:")
print(f"    - Directo 1-based: {z_agda_fwd1} -> suma = {sum_agda_fwd1} == len(dbbi)")
print(f"    - Reverso 1-based: {z_agda_rev1} -> 12(rom) + 32(norom) = 44, 57*10 = 570, suma = {sum_agda_rev1}")
print(f"    - Suma Quiral 1-Based: {sum_agda_fwd1} + {sum_agda_rev1} = 192 (192 bits de Fase 0!)")
print(f"    - Diferencia Quiral: 196 - 192 = {diff_chiral} (las 4 celdas centrales del nido!)")
print(f"    - Reverso 0-based: {z_agda_rev0} -> suma = {sum(z_agda_rev0)} == 196 // 2")

# Control 5: Pares Simétricos de los 7 ceros reversos de cfob [4, 5, 9, 14, 15, 19, 26]
# Extremos + Centro
assert z_cfob_rev0[0] + z_cfob_rev0[3] + z_cfob_rev0[6] == 4 + 14 + 26 == 44 == len(body_44)
# Par Interno
assert z_cfob_rev0[2] + z_cfob_rev0[4] == 9 + 15 == 24  # pi(91) = 24 primos yellowblueprimes
# Par Externo
assert z_cfob_rev0[1] + z_cfob_rev0[5] == 5 + 19 == 24  # 5B enter + 19B SubA
# Suma pares
assert 24 + 24 == 48  # 48 bits 'a' de abba1
assert 48 + 44 == 92
# Identidad de 64 bytes
assert (9 + 15) + (5 + 19) + 16 == 24 + 24 + 16 == 48 + 16 == 64  # 64 bytes exactos!

print(f"  [CONTROL 5] Pares Simétricos Reversos de cfob y Identidad de 64B verificados al 100%:")
print(f"    - Extremos + Centro: 4 + 14 + 26 = 44 == len(body_44)")
print(f"    - Par Interno: 9 + 15 = 24 == pi(91)")
print(f"    - Par Externo: 5 + 19 = 24 == pi(91)")
print(f"    - Suma pares: 24 + 24 = 48 (48 bits 'a' de abba1), 48 + 44 = 92")
print(f"    - Identidad 64B: 24 + 24 + 16 = 48 + 16 = 64 bytes exactos!")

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
print("2. CONSTRUCCIÓN DE CANDIDATOS: DUALIDAD QUIRAL, MATRICES 196/192 Y 4 CELDAS NIDO")
print("=" * 80)

def criba_primos(n):
    es_primo = [True] * (n + 1)
    es_primo[0] = es_primo[1] = False
    for p in range(2, int(n**0.5) + 1):
        if es_primo[p]:
            for i in range(p*p, n + 1, p):
                es_primo[i] = False
    return [p for p in range(2, n + 1) if es_primo[p]]

primos_570 = criba_primos(570)
chars_104_faed = "".join(faed_str[p - 1] for p in primos_570)
assert len(chars_104_faed) == 104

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

# (A) Particiones Quirales Reversas [12, 32, 57] (+3=104) y [11, 31, 56] (+6=104) sobre chars_104_faed y abba1
print("  [A] Extrayendo bloques de particiones [12, 32, 57] y [11, 31, 56]...")

# 1. Partición [12, 32, 57, 3] sobre chars_104_faed
p12_faed = chars_104_faed[:12]
p32_faed = chars_104_faed[12:44]
p57_faed = chars_104_faed[44:101]
p3_faed = chars_104_faed[101:104]

candidates.add(p12_faed.encode("ascii"))
candidates.add(p32_faed.encode("ascii"))
candidates.add(p32_faed.encode("ascii")[::-1])
candidates.add(p32_faed.encode("ascii").hex().encode("ascii"))
candidates.add(hashlib.sha256(p32_faed.encode("ascii")).digest())
candidates.add((p12_faed + p32_faed).encode("ascii"))  # 44 chars == len(body_44)

b, h = decode_bigint(p32_faed)
if b:
    candidates.add(b)
    candidates.add(h.encode("ascii"))

# 2. Partición [11, 31, 56, 6] sobre chars_104_faed
p11_faed = chars_104_faed[:11]
p31_faed = chars_104_faed[11:42]
p56_faed = chars_104_faed[42:98]
p6_faed = chars_104_faed[98:104]

candidates.add(p31_faed.encode("ascii"))
candidates.add((p11_faed + p31_faed).encode("ascii"))

# 3. Sobre abba1 (104 bits)
abba1_32 = abba1_str[12:44]
val_32b = int("".join('0' if c == 'a' else '1' for c in abba1_32), 2)
candidates.add(val_32b.to_bytes(4, 'big'))

# (B) Partición Simétrica Reversa [4, 5, 9, 14, 15, 19, 26] sobre chars_104_faed
print("  [B] Ensamblando bloques simétricos reversos de cfob (48B + 16B = 64B)...")

offsets_rev = [0]
for l in z_cfob_rev0:
    offsets_rev.append(offsets_rev[-1] + l)

seg_cfob_rev = [chars_104_faed[offsets_rev[i]:offsets_rev[i+1]] for i in range(7)]

# Par interno 9 + 15 = 24
inner_24_rev = seg_cfob_rev[2] + seg_cfob_rev[4]
assert len(inner_24_rev) == 24
# Par externo 5 + 19 = 24
outer_24_rev = seg_cfob_rev[1] + seg_cfob_rev[5]
assert len(outer_24_rev) == 24

# Bloque de 48 bytes
block_48 = inner_24_rev + outer_24_rev
assert len(block_48) == 48
candidates.add(block_48.encode("ascii"))
candidates.add((outer_24_rev + inner_24_rev).encode("ascii"))

# Acoplamiento con 16B de suf_16 -> 64 bytes exactos!
s64_rev_A = block_48 + suf_16
assert len(s64_rev_A) == 64
candidates.add(s64_rev_A.encode("ascii"))
candidates.add(s64_rev_A.lower().encode("ascii"))
candidates.add(s64_rev_A[:32].encode("ascii"))
candidates.add(s64_rev_A[32:].encode("ascii"))

b, h = decode_bigint(s64_rev_A)
if b:
    candidates.add(b)
    candidates.add(h.encode("ascii"))

# Con separador enter
candidates.add(block_48.encode("ascii") + b"enter" + suf_16.encode("ascii"))
candidates.add(block_48.encode("ascii") + b"\n" + suf_16.encode("ascii"))

# (C) Reversa de agda y cfob y dígitos invertidos
print("  [C] Decodificando reversas de agda y cfob y dígitos invertidos...")

for s_orig in [agda, cfob]:
    s_rev = s_orig[::-1]
    candidates.add(s_rev.encode("ascii"))
    b, h = decode_bigint(s_rev)
    if b:
        candidates.add(b)
        candidates.add(h.encode("ascii"))
    
    # Inversión de dígitos 10 - d
    s_inv = "".join(chr(ord('a') + 9 - (ord(c) - ord('a') + 1)) if c != 'o' else 'o' for c in s_orig)
    candidates.add(s_inv.encode("ascii"))
    b, h = decode_bigint(s_inv)
    if b:
        candidates.add(b)
        candidates.add(h.encode("ascii"))
    
    # Reversa invertida
    s_rev_inv = s_inv[::-1]
    candidates.add(s_rev_inv.encode("ascii"))
    b, h = decode_bigint(s_rev_inv)
    if b:
        candidates.add(b)
        candidates.add(h.encode("ascii"))

# (D) Las 4 Celdas Centrales del Nido (196 - 192 = 4)
print("  [D] Integrando con las 4 celdas centrales del nido y Receta Cósmica...")

# 4 celdas centrales (6,6), (6,7), (7,6), (7,7) del tablero 14x14
# Cargar puzzle o matriz de sumas
nest_tokens = ["nest", "center", "rabbit", "196", "192", "4", "CIV", "104", "thispassword", "enter"]

for nest in ["196-192=4", "nest4", "rabbithole", "center4"]:
    candidates.add(nest.encode("ascii"))
    candidates.add(hashlib.sha256(nest.encode("ascii")).digest())

for p1 in [b"thispassword", b"lastwordsbeforearchichoice"]:
    for sep in ["·".encode("utf-8"), b" ", b"\n", b"enter"]:
        for p2 in [b"matrixsumlist", b"yellowblueprimes", p32_faed.encode("ascii")]:
            candidates.add(p1 + sep + p2)
            candidates.add(p2 + sep + p1)
            for p3 in [b"CIV", b"104", b"196", b"192"]:
                candidates.add(p1 + sep + p2 + sep + p3)

# (E) Expansión combinatoria armónica de 64B y 32B bajo quiralidad
p24_pool = [inner_24_rev, outer_24_rev, dbbi_str[-24:], faed_str[-24:], faed_str[:24]]
p16_pool = [suf_16, M91_str[-16:], dbbi_str[-16:], faed_str[-16:], "ONEEDFUNDSTOLIVE".lower()]

for a in p24_pool[:5]:
    for b_p in p24_pool[:5]:
        for c_p in p16_pool[:5]:
            s_combo = a + b_p + c_p
            if len(s_combo) == 64:
                candidates.add(s_combo.encode("ascii"))
                candidates.add(s_combo.lower().encode("ascii"))
                candidates.add(s_combo[:32].encode("ascii"))
                candidates.add(s_combo[32:].encode("ascii"))
                candidates.add(hashlib.sha256(s_combo.encode("ascii")).digest())
                candidates.add(hashlib.sha256(s_combo.encode("ascii")).hexdigest().encode("ascii"))

for k32 in [p32_faed.encode("ascii"), p31_faed.encode("ascii") + b"a", core_32_yin, (inner_24_rev + suf_16[:8]).encode("ascii"), (outer_24_rev + suf_16[:8]).encode("ascii")]:
    candidates.add(k32)
    candidates.add(k32[::-1])
    candidates.add(k32.hex().encode("ascii"))
    candidates.add(hashlib.sha256(k32).digest())
    candidates.add(hashlib.sha256(k32).hexdigest().encode("ascii"))
    for suf in [b"enter", b"\n", b"\r\n", b"CIV", b"104", b"196", b"192", b"4"]:
        candidates.add(k32 + suf)
        candidates.add(suf + k32)

# Filtrar y asegurar rango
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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.79)")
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
    "paso": "4.79",
    "descripcion": "Ecuación Quiral Directa + Reversa de Ceros: cfob (104+92=196) y agda (91+101=192), y 4 Celdas Nido (196-192=4)",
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

output_path = BASE_DIR / "paso_4_79_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
