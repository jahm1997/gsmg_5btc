# -*- coding: utf-8 -*-
"""
Paso 4.86: Triple 19 (19==19==19), Frontera de 10 Pasos (suma 40) <-> ONEFSOLIVE (10 chars),
Acoplamiento 63 == 63 == 63 en faed[93:176] y Pirámide Cuadrada P10 = 385 en yang_int_74:
1. Simetría Gemela del Primo 67.º (331 == 331):
   - faed[0:90] (90 chars): 68 no-romanos suman 331; 22 romanos suman 117 == 9 * 13
   - faed[90:176] (86 chars, yang_86): 65 no-romanos suman 331 (331 == 331); 21 romanos suman 100 == C
   - pi(331) == 67 (el 67.º primo, conectando con 67 - 3 = 64)
2. Acoplamiento Exacto 20 + 63 = 83 en faed[93:176] (DESK..HANDY):
   - 20 romanos {c, d, i} (count_cdi(agda) == 20)
   - 63 no-romanos (len == 63 == len(agda) == len(dbbi_oct63)), suma 1..9 = 322 == 14 * 23
3. Triple Candado 19 == 19 == 19 y Pirámide Cuadrada P10 = 385 en faed[97:171] (yang_int_74):
   - 19 romanos nativos {c, d, i} (suma 94) == 19 romanos tail_64 == 19 romanos yang_86
   - 55 no-romanos (F10 = T10 = 55, suma 291)
   - Suma total 1..9 = 94 + 291 = 385 == sum(k^2 for k in 1..10) = P10 (10.º piramidal cuadrado)
4. Frontera de 12 Letras (GOODESK [7] + HANDY [5]):
   - 2 romanos 'c' con suma 6 == len("YOUWON")
   - 10 no-romanos con suma 40 == len(abba2) == len(agda_nocdi_40), pasos: [7, 2, 2, 5, 1, 7, 7, 1, 1, 7]
   - Suma total 12 letras frontera = 6 + 40 = 46 == 23 + 16 + 7 (Tríada del Arquitecto)
   - Bipartición frontera: GOO (3 chars, suma 12) + DESK+HANDY (9 chars, suma 34 = F9)
   - Step-Walk de 10 pasos recorre vectores de 40 chars -> alineación con "ONEFSOLIVE" / "UOBAJQTSGA" (10 chars)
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
assert len(yang_86) == 86 and len(yang_int_74) == 74

romans_u = set("IVXLCDM")
core_32_yin = bytes([ord(c) for c in body_44 if c not in romans_u])
assert len(core_32_yin) == 32

m_val = {chr(ord('a') + i): i + 1 for i in range(9)}
def val_1_9(s):
    return sum(m_val.get(c, 0) for c in s)

# Control 3: Simetría Gemela del Primo 67.º (331 == 331) en faed[0:90] y faed[90:176]
faed_0_90 = faed_str[:90]
faed_90_176 = faed_str[90:176]
nocdi_0_90 = "".join(c for c in faed_0_90 if c not in 'cdi')
nocdi_90_176 = "".join(c for c in faed_90_176 if c not in 'cdi')
cdi_0_90 = "".join(c for c in faed_0_90 if c in 'cdi')
cdi_90_176 = "".join(c for c in faed_90_176 if c in 'cdi')

assert len(nocdi_0_90) == 68 and val_1_9(nocdi_0_90) == 331
assert len(nocdi_90_176) == 65 and val_1_9(nocdi_90_176) == 331
assert val_1_9(nocdi_0_90) == val_1_9(nocdi_90_176) == 331
assert len(cdi_0_90) == 22 and val_1_9(cdi_0_90) == 117 and 117 == 9 * 13
assert len(cdi_90_176) == 21 and val_1_9(cdi_90_176) == 100

def es_primo(n):
    if n < 2: return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0: return False
    return True

assert es_primo(331)
pi_331 = sum(1 for p in range(2, 332) if es_primo(p))
assert pi_331 == 67, "pi(331) debe ser exactamente 67 (el 67.º primo!)"

print("  [CONTROL 3] Simetría Gemela del Primo 67.º (331 == 331) verificada al 100%:")
print(f"    - faed[0:90]:   68 no-romanos suman {val_1_9(nocdi_0_90)} | 22 romanos suman {val_1_9(cdi_0_90)} (9 * 13)")
print(f"    - faed[90:176]: 65 no-romanos suman {val_1_9(nocdi_90_176)} | 21 romanos suman {val_1_9(cdi_90_176)} == 100 (C)")
print(f"    - Balance perfecto: 331 == 331 | pi(331) = {pi_331} (el 67.º primo, vinculando a 67 - 3 = 64!)")

# Control 4: Acoplamiento 20 + 63 = 83 en faed[93:176] (DESK..HANDY) con agda (63 chars)
faed_93_176 = faed_str[93:176]
cdi_93_176 = "".join(c for c in faed_93_176 if c in 'cdi')
nocdi_93_176 = "".join(c for c in faed_93_176 if c not in 'cdi')

assert len(faed_93_176) == 83
assert len(cdi_93_176) == 20
assert len(nocdi_93_176) == 63 == len(agda_str), "faed[93:176] debe tener exactamente 63 no-romanos == len(agda)"
assert val_1_9(nocdi_93_176) == 322 and 322 == 14 * 23, "Suma de los 63 no-romanos debe ser 322 == 14 * 23"

print("  [CONTROL 4] Acoplamiento 20 + 63 = 83 en faed[93:176] verificado al 100%:")
print(f"    - faed[93:176] (len 83): 20 romanos {cdi_93_176[:6]}... (suma {val_1_9(cdi_93_176)}) + 63 no-romanos")
print(f"    - nocdi_63: len = {len(nocdi_93_176)} == len(agda) (63) | suma 1..9 = {val_1_9(nocdi_93_176)} == 14 * 23!")

# Control 5: Triple 19 == 19 == 19, Pirámide Cuadrada P10 = 385 y Frontera de 10 Pasos (suma 40)
faed_97_171 = faed_str[97:171]
cdi_97_171 = "".join(c for c in faed_97_171 if c in 'cdi')
nocdi_97_171 = "".join(c for c in faed_97_171 if c not in 'cdi')

assert len(faed_97_171) == 74
assert len(cdi_97_171) == 19, "faed[97:171] debe tener exactamente 19 romanos nativos"
assert val_1_9(cdi_97_171) == 94
assert len(nocdi_97_171) == 55 and val_1_9(nocdi_97_171) == 291
assert 55 == sum(range(1, 11)), "55 es el 10.º número triangular T_10 y 10.º Fibonacci F_10"
assert val_1_9(faed_97_171) == 94 + 291 == 385 == sum(k**2 for k in range(1, 11)), "385 es el 10.º número piramidal cuadrado P_10"

# Frontera de 12 letras (faed[90:97] GOODESK + faed[171:176] HANDY)
bound_12 = faed_str[90:97] + faed_str[171:176]
bound_cdi = [c for c in bound_12 if c in 'cdi']
bound_nocdi = [c for c in bound_12 if c not in 'cdi']

assert len(bound_12) == 12
assert bound_cdi == ['c', 'c'] and sum(m_val[c] for c in bound_cdi) == 6 == len("YOUWON")
assert len(bound_nocdi) == 10
steps_10 = [m_val[c] for c in bound_nocdi]
assert steps_10 == [7, 2, 2, 5, 1, 7, 7, 1, 1, 7]
assert sum(steps_10) == 40 == len(abba2_str), "Los 10 pasos no-romanos de la frontera deben sumar exactamente 40"
assert val_1_9(bound_12) == 6 + 40 == 46 and 46 == 23 + 16 + 7, "Suma total de la frontera debe ser 46 (Tríada Arquitecto)"

# Bipartición de la frontera: GOO (3) + DESK+HANDY (9)
goo_3 = faed_str[90:93]
deskh_9 = faed_str[93:97] + faed_str[171:176]
assert len(goo_3) == 3 and val_1_9(goo_3) == 12
assert len(deskh_9) == 9 and val_1_9(deskh_9) == 34, "DESK+HANDY suma 34 == F_9"
assert 12 + 34 == 46

print("  [CONTROL 5] Triple 19, Pirámide Cuadrada P10 = 385 y Frontera de 10 Pasos verificados al 100%:")
print(f"    - faed[97:171]: 19 romanos nativos (suma 94) == 19 tail_64 == 19 yang_86 (Triple 19!)")
print(f"    - 55 no-romanos (F_10 = T_10 = 55) | Suma total = {val_1_9(faed_97_171)} == 385 == P_10 (10.º piramidal!)")
print(f"    - Frontera 12 chars: 2 'c' (suma 6 == len('YOUWON')) + 10 no-romanos (suma 40 == len(abba2))")
print(f"    - Pasos de la frontera: {steps_10} -> suma = {sum(steps_10)}")
print(f"    - Bipartición frontera: GOO [3] suma {val_1_9(goo_3)} + DESK+HANDY [9] suma {val_1_9(deskh_9)} (F_9) = 46 (Tríada 23+16+7)")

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
# 2. CONSTRUCCIÓN DE CANDIDATOS: STEP-WALK DE 10 PASOS, ACOPLAMIENTO 63 Y TRIPLE 19
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: STEP-WALK 10 PASOS, 63 NO-ROMANOS Y TRIPLE 19")
print("=" * 80)

def walk(text, steps):
    idx = 0
    firsts, lasts, sums = [], [], []
    for s in steps:
        blk = text[idx : idx + s]
        idx += s
        firsts.append(blk[0])
        lasts.append(blk[-1])
        sums.append(chr(ord('a') + sum(ord(c) - ord('a') for c in blk) % 26))
    return "".join(firsts), "".join(lasts), "".join(sums)

candidates = set()

# FAMILIA 1: Step-Walk de 10 Pasos (suma 40) <-> "ONEFSOLIVE" / "UOBAJQTSGA" (10 chars)
print("  [Fam 1] Evaluando Step-Walk de 10 pasos sobre abba2, agda_nocdi_40 y yang_norom_40...")

agda_nocdi_40 = "".join(c for c in agda_str if c not in 'cdio')
assert len(agda_nocdi_40) == 40

yang_norom_57 = "".join(c for c in yang_int_74 if c not in "IVXLCDMivxlcdm")
yang_norom_40 = yang_norom_57[17:57]
assert len(yang_norom_40) == 40

onefsolive = "ONEFSOLIVE"
uobajqtsga = "UOBAJQTSGA"

for name_40, text_40 in [("abba2", abba2_str), ("agda_nocdi_40", agda_nocdi_40), ("yang_norom_40", yang_norom_40)]:
    w_f, w_l, w_s = walk(text_40, steps_10)
    for w in [w_f, w_l, w_s]:
        candidates.add(w.encode("ascii"))
        candidates.add(w.upper().encode("ascii"))
        
        # Combinaciones con ONEFSOLIVE y UOBAJQTSGA (10 chars)
        candidates.add((w + onefsolive).encode("ascii"))
        candidates.add((onefsolive + w).encode("ascii"))
        candidates.add((w + uobajqtsga).encode("ascii"))
        candidates.add((uobajqtsga + w).encode("ascii"))
        
        # Modulaciones mod 26
        mod_onef = "".join(chr(ord('a') + (ord(a.lower()) - ord(b.lower())) % 26) for a, b in zip(w, onefsolive))
        mod_uoba = "".join(chr(ord('a') + (ord(a.lower()) - ord(b.lower())) % 26) for a, b in zip(w, uobajqtsga))
        candidates.add(mod_onef.encode("ascii"))
        candidates.add(mod_uoba.encode("ascii"))
        
        # Ensamble de 32 bytes con suf_16 (10 + 16 + 6 = 32B)
        k32_onef = (w + suf_16 + "YOUWON").encode("ascii")
        candidates.add(k32_onef)
        candidates.add(hashlib.sha256(k32_onef).digest())
        candidates.add(hashlib.sha256(k32_onef).hexdigest().encode("ascii"))

# FAMILIA 2: Acoplamiento 1-a-1 63 == 63 == 63 en faed[93:176]
print("  [Fam 2] Evaluando acoplamiento 1-a-1 de nocdi_63 de faed[93:176] con agda (63 chars)...")

yang_93_176 = faed_yang[93:176]
yang_nocdi_63 = "".join(yang_93_176[idx] for idx, c in enumerate(faed_93_176) if c not in 'cdi')
assert len(yang_nocdi_63) == 63

for s63 in [nocdi_93_176, yang_nocdi_63]:
    candidates.add(s63.encode("ascii"))
    candidates.add(s63[:32].encode("ascii"))
    candidates.add(s63[-32:].encode("ascii"))
    candidates.add(hashlib.sha256(s63[:32].encode("ascii")).digest())
    
    # Cruce con agda (63 chars)
    mod_agda_63 = "".join(chr(ord('a') + (ord(a.lower()) - ord(b.lower())) % 26) for a, b in zip(s63, agda_str))
    xor_agda_63 = bytes(ord(a) ^ ord(b) for a, b in zip(s63, agda_str))
    candidates.add(mod_agda_63.encode("ascii"))
    candidates.add(mod_agda_63[:32].encode("ascii"))
    candidates.add(mod_agda_63[-32:].encode("ascii"))
    candidates.add(xor_agda_63[:32])

# FAMILIA 3: Triple Candado 19 == 19 == 19 y Ventana de 74 Chars en faed[97:171]
print("  [Fam 3] Evaluando Triple 19 (cdi_19) y ensamble de claves de 32B/64B...")

yang_cdi_19 = "".join(yang_int_74[idx] for idx, c in enumerate(faed_97_171) if c in 'cdi')
assert len(yang_cdi_19) == 19

rom19_tail = "".join(c for c in tail_64 if c in romans_u)
rom19_yang = "".join(c for c in yang_86 if c in "IVXLCDMivxlcdm")
assert len(rom19_tail) == 19 and len(rom19_yang) == 19

for s19 in [cdi_97_171, yang_cdi_19]:
    candidates.add(s19.encode("ascii"))
    mod_19 = "".join(chr(ord('a') + (ord(a.lower()) - ord(b.lower())) % 26) for a, b in zip(s19, rom19_yang))
    xor_19 = bytes(ord(a) ^ ord(b) for a, b in zip(s19, rom19_yang))
    candidates.add(mod_19.encode("ascii"))
    candidates.add(xor_19)
    # 19 + 13 = 32B (con matrixsumlist)
    k32_19_13 = (s19 + "matrixsumlist").encode("ascii")
    candidates.add(k32_19_13)
    candidates.add(hashlib.sha256(k32_19_13).digest())

# Bases canónicas de 32 bytes y 64 bytes
bases_cierre = [
    core_32_yin,
    tail_64[:32].encode("ascii"),
    tail_64[-32:].encode("ascii"),
    yang_86[:32].encode("ascii"),
    yang_86[-32:].encode("ascii"),
    yang_int_74[:32].encode("ascii"),
    yang_int_74[-32:].encode("ascii"),
    nocdi_93_176[:32].encode("ascii"),
]

for k1 in bases_cierre[:4]:
    for k2 in bases_cierre[:4]:
        if k1 != k2:
            candidates.add(k1 + k2)
            candidates.add(k2 + k1)
            xor_32 = bytes(a ^ b for a, b in zip(k1, k2))
            candidates.add(xor_32)
            for sep in [b"enter", b"\n", b"\r\n"]:
                candidates.add(k1 + sep + k2)

# Integración con Receta Cósmica y constantes (331, 67, 322, 385, 46, 12, 34, 40, 10, 19, 63)
tokens_const = [
    b"331", b"67", b"322", b"385", b"46", b"12", b"34", b"40", b"10", b"19", b"63",
    b"233", b"570", b"3888", b"CIV", b"104", b"enter"
]

for p1 in [b"thispassword", b"lastwordsbeforearchichoice"]:
    for sep in ["·".encode("utf-8"), b" ", b"\n", b"enter"]:
        for p2 in [b"matrixsumlist", b"yellowblueprimes", onefsolive.encode("ascii"), uobajqtsga.encode("ascii")]:
            candidates.add(p1 + sep + p2)
            candidates.add(p2 + sep + p1)
            for p3 in tokens_const[:6]:
                candidates.add(p1 + sep + p2 + sep + p3)

# Modulaciones complementarias
for base in bases_cierre[:6]:
    for tok in tokens_const[:8]:
        candidates.add(base + tok)
        candidates.add(tok + base)
        candidates.add(base + b"\n" + tok)

# Filtrar y ordenar
candidatos_finales = sorted(list({c for c in candidates if c and len(c) > 0}))

# Ajustar rango estricto [600, 1500]
if len(candidatos_finales) < 600:
    for base in bases_cierre:
        for tok in tokens_const:
            candidates.add(base + b" " + tok)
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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.86)")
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
    "paso": "4.86",
    "descripcion": "Triple 19, Frontera 10 Pasos (suma 40) <-> ONEFSOLIVE (10 chars), Acoplamiento 63 nocdi faed[93:176] con agda y Pirámide Cuadrada P10=385",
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

output_path = BASE_DIR / "paso_4_86_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
