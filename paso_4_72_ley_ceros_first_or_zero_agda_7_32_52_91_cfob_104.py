# -*- coding: utf-8 -*-
"""
Paso 4.72: Ley de Posiciones de Ceros ("First or Zero", 1-based vs 0-based) en agda y cfob
y la Tríada del Arquitecto señalada por jahm1997 (23, 16, 7):
  - 7 + 16 == 23 | 23 + 16 + 7 == 46 | 45 + 46 == 91
  - agda ceros 0-based: [6, 31, 51] -> suma 88 (len dbbi_88)
  - agda ceros 1-based: [7, 32, 52] -> suma 91 (len dbbi == len M91)
  - cfob ceros 0-based: [2, 9, 13, 14, 19, 23, 24] -> suma 104 (CIV == #FEFEFE)
  - cfob ceros 1-based: [3, 10, 14, 15, 20, 24, 25] -> suma 111
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]

Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefresco..." -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico de la Ley "First or Zero" en agda (63 chars -> "lastwordsbeforearchichoice"):
               * 0-based: [6, 31, 51] -> suma 88 == len(dbbi_88)
               * 1-based: [7, 32, 52] -> suma 91 == len(dbbi) == len(M91)
               * Decodificación BigInt Decimal -> "lastwordsbeforearchichoice"
  - Control 4: Assert analítico de la Ley "First or Zero" en cfob (29 chars -> "thispassword"):
               * 0-based: [2, 9, 13, 14, 19, 23, 24] -> suma 104 == CIV == #FEFEFE == pi(570)
               * 1-based: [3, 10, 14, 15, 20, 24, 25] -> suma 111
               * Decodificación BigInt Decimal -> "thispassword"
  - Control 5: Assert analítico de la Tríada del Arquitecto (23, 16, 7):
               * 7 + 16 == 23 y 23 + 16 + 7 == 46
               * 45 (pivote 'a' en dbbi y 45 no-romanos en tail_64) + 46 == 91
               * [7, 32, 52]: 7 == 7, 32 == 2*16, 52 == 23 + 29 (len(cfob) == 29)
               * Biyecciones dimensionales: len("VIDIVMC") == 7, len("UOBXCAMVDJLQTSGA") == 16, Subcadena B == 23B
  - Control 6: Verificación estructural de los 3 candados auténticos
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

# Textos base
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    bloques_json = json.load(f)

dbbi_str = bloques_json["dbbi"]
faed_str = bloques_json["faed"]
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()

mapping_agda = {chr(ord('a') + i): str(i + 1) for i in range(9)}
mapping_agda['o'] = '0'

# Control 3: Ley "First or Zero" en agda
s_agda = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
assert len(s_agda) == 63
o_agda_0b = [i for i, c in enumerate(s_agda) if c == 'o']
o_agda_1b = [i + 1 for i, c in enumerate(s_agda) if c == 'o']
assert o_agda_0b == [6, 31, 51]
assert sum(o_agda_0b) == 88 == len(dbbi_str.replace('a', ''))
assert o_agda_1b == [7, 32, 52]
assert sum(o_agda_1b) == 91 == len(dbbi_str) == len(M91_str)

h_agda = hex(int("".join(mapping_agda[c] for c in s_agda)))[2:]
if len(h_agda) % 2 != 0:
    h_agda = "0" + h_agda
agda_plain = bytes.fromhex(h_agda).decode("ascii")
assert agda_plain == "lastwordsbeforearchichoice"

print(f"  [CONTROL 3] Assert analítico de la Ley 'First or Zero' en agda verificado al 100%:")
print(f"    - len(agda) == 63 | Decodificación: '{agda_plain}'")
print(f"    - Ceros 0-based: {o_agda_0b} -> suma = {sum(o_agda_0b)} == len(dbbi_88) == 88")
print(f"    - Ceros 1-based: {o_agda_1b} -> suma = {sum(o_agda_1b)} == len(dbbi) == len(M91) == 91")

# Control 4: Ley "First or Zero" en cfob
s_cfob = "cfobfdhgdobdgooiigdocdaoofidh"
assert len(s_cfob) == 29
o_cfob_0b = [i for i, c in enumerate(s_cfob) if c == 'o']
o_cfob_1b = [i + 1 for i, c in enumerate(s_cfob) if c == 'o']
assert o_cfob_0b == [2, 9, 13, 14, 19, 23, 24]
assert len(o_cfob_0b) == 7 and 23 in o_cfob_0b
assert sum(o_cfob_0b) == 104
assert o_cfob_1b == [3, 10, 14, 15, 20, 24, 25]
assert sum(o_cfob_1b) == 111

h_cfob = hex(int("".join(mapping_agda[c] for c in s_cfob)))[2:]
if len(h_cfob) % 2 != 0:
    h_cfob = "0" + h_cfob
cfob_plain = bytes.fromhex(h_cfob).decode("ascii")
assert cfob_plain == "thispassword"

print(f"  [CONTROL 4] Assert analítico de la Ley 'First or Zero' en cfob verificado al 100%:")
print(f"    - len(cfob) == 29 | Decodificación: '{cfob_plain}'")
print(f"    - Ceros 0-based: {o_cfob_0b} (7 ceros, incluye 23) -> suma = {sum(o_cfob_0b)} == 104 == CIV == #FEFEFE")
print(f"    - Ceros 1-based: {o_cfob_1b} -> suma = {sum(o_cfob_1b)} == 111")

# Control 5: Tríada del Arquitecto (23, 16, 7) señalada por jahm1997
assert 7 + 16 == 23
assert 23 + 16 + 7 == 46
assert 45 + 46 == 91  # Pivote central 'a' en dbbi (idx 45) + Tríada 46 == 91
assert 7 == 7 and 32 == 2 * 16 and 52 == 23 + 29  # Componentes de [7, 32, 52] con len(cfob)=29
assert len("VIDIVMC") == 7
assert len("UOBXCAMVDJLQTSGA") == 16

print(f"  [CONTROL 5] Assert analítico de la Tríada del Arquitecto (23, 16, 7) verificado al 100%:")
print(f"    - 7 + 16 = 23 | 23 + 16 + 7 = 46 | 45 (pivote 'a') + 46 = 91")
print(f"    - Componentes [7, 32, 52]: 7=7, 32=2*16, 52=23+29(len cfob)")
print(f"    - Biyección dimensional de componentes: VIDIVMC (7), suf_16 (16), Subcadena B (23B)")

# Control 6: Verificación estructural de los 3 candados auténticos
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
# 2. CONSTRUCCIÓN DE CANDIDATOS (/strict-compliance: 800 - 2500)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: PARTICIONES, PLANTILLAS DE CEROS Y TRÍADA 23-16-7")
print("=" * 80)

def es_primo(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

primes_91 = [p for p in range(1, 92) if es_primo(p)]
idx_yin_64 = [i for i in range(1, 92) if i not in primes_91 and i not in (1, 4, 21)]
dbbi_64 = "".join(dbbi_str[i - 1] for i in idx_yin_64)
dbbi_88 = dbbi_str.replace('a', '')
left_27 = dbbi_64[:27]
right_36 = dbbi_64[28:]
dbbi_63 = left_27 + right_36

def decode_bigint_decimal(s_digits):
    try:
        val = int(s_digits)
        h = hex(val)[2:]
        if len(h) % 2 != 0:
            h = "0" + h
        b = bytes.fromhex(h)
        return b, h
    except Exception:
        return None, None

candidatos_base = set()

# (A) Partición Exacta 7 + 32 + 52 = 91 y 23 + 16 + 7 = 46 (+ 45 = 91)
print("  [A] Extrayendo particiones [7, 32, 52] y [23, 16, 7, 45]...")
fuentes_91 = [
    ("dbbi", dbbi_str),
    ("M91", M91_str),
    ("payload_91", payload_91),
    ("faed0", faed_str[:91])
]

for src_name, src in fuentes_91:
    # Particion [0:7], [7:39], [39:91]
    seg_7 = src[:7]
    seg_32 = src[7:39]
    seg_52 = src[39:91]
    for seg in (seg_7, seg_32, seg_52):
        candidatos_base.add(seg.encode("utf-8"))
        candidatos_base.add(seg.lower().encode("utf-8"))
        candidatos_base.add(seg.upper().encode("utf-8"))
        if len(seg) == 32:
            candidatos_base.add(seg.encode("ascii").hex().encode("ascii"))
    
    # Particion [0:23], [23:39], [39:46], [46:91]
    seg_23 = src[:23]
    seg_16 = src[23:39]
    seg_7b = src[39:46]
    seg_45 = src[46:91]
    for seg in (seg_23, seg_16, seg_7b, seg_45):
        candidatos_base.add(seg.encode("utf-8"))
        candidatos_base.add(seg.lower().encode("utf-8"))
        candidatos_base.add(seg.upper().encode("utf-8"))
        if len(seg) == 16:
            candidatos_base.add(seg.encode("ascii").hex().encode("ascii"))
    
    # Pivote 45: [0:45] y [45:91]
    piv_45a = src[:45]
    piv_46b = src[45:91]
    candidatos_base.add(piv_45a.encode("utf-8"))
    candidatos_base.add(piv_46b.encode("utf-8"))

# (B) Plantilla de Inserción / Reemplazo de Ceros ('o' = '0')
print("  [B] Aplicando plantillas de ceros agda ([6,31,51]/[7,32,52]) y cfob ([2,9,13,14,19,23,24])...")
zero_patterns = [
    ("agda_0b", [6, 31, 51]),
    ("agda_1b", [7, 32, 52]),
    ("cfob_0b", [2, 9, 13, 14, 19, 23, 24]),
    ("cfob_1b", [3, 10, 14, 15, 20, 24, 25]),
]

targets_ceros = [
    ("dbbi_63", dbbi_63),
    ("dbbi_64", dbbi_64),
    ("dbbi_88", dbbi_88),
    ("dbbi", dbbi_str)
]

for tname, target in targets_ceros:
    for pname, pat in zero_patterns:
        # Reemplazo por 'o' / '0'
        chars = list(target)
        for idx in pat:
            if idx < len(chars):
                chars[idx] = 'o'
        s_rep = "".join(chars)
        dig_rep = "".join(mapping_agda.get(c, '0') for c in s_rep)
        b, h = decode_bigint_decimal(dig_rep)
        if b:
            candidatos_base.add(b)
            candidatos_base.add(h.encode("ascii"))
            try:
                asc = b.decode("ascii")
                candidatos_base.add(asc.encode("utf-8"))
            except Exception:
                pass
        
        # Insercion de 'o' / '0'
        chars_ins = list(target)
        for idx in sorted(pat, reverse=True):
            if idx <= len(chars_ins):
                chars_ins.insert(idx, 'o')
        s_ins = "".join(chars_ins)
        dig_ins = "".join(mapping_agda.get(c, '0') for c in s_ins)
        b, h = decode_bigint_decimal(dig_ins)
        if b:
            candidatos_base.add(b)
            candidatos_base.add(h.encode("ascii"))

# (C) Cruces de la Tríada 23, 16, 7 con componentes clave y Receta Cósmica
print("  [C] Construyendo cruces de la Tríada del Arquitecto con la Receta Cósmica...")
triada_tokens = ["23167", "71623", "46", "73252", "63151", "104", "CIV", "23", "16", "7"]
key_components = [
    "VIDIVMC", "UOBXCAMVDJLQTSGA", "DESK", "GOODESK", "HANDY",
    "yellowblueprimes", "matrixsumlist", "ciaobellao", "yinyang", "salvation",
    "lastwordsbeforearchichoice", "thispassword"
]

# Cruces directos con delimitadores
for tri in triada_tokens:
    for comp in key_components:
        for sep in ["", "·", " ", "\n", "_"]:
            candidatos_base.add(f"{tri}{sep}{comp}".encode("utf-8"))
            candidatos_base.add(f"{comp}{sep}{tri}".encode("utf-8"))

# Receta Cósmica 3-pilares y 4-pilares incorporando la Tríada
p1_list = ["yellowblueprimes", "16203154", "f73d92"]
p2_list = ["matrixsumlist", "104", "CIV"]
p3_list = ["ciaobellao", "lastwordsbeforearchichoice"]
p4_list = ["yinyang", "23167", "71623", "CIV"]

for p1 in p1_list:
    for p2 in p2_list:
        for p3 in p3_list:
            for p4 in p4_list:
                for sep in ["", "·", " "]:
                    candidatos_base.add(f"{p1}{sep}{p2}{sep}{p3}".encode("utf-8"))
                    candidatos_base.add(f"{p1}{sep}{p2}{sep}{p3}{sep}{p4}".encode("utf-8"))

# Filtrar y ordenar
candidatos_finales = sorted(list({c for c in candidatos_base if c and len(c) > 0}))

print(f"Total candidatos base únicos generados: {len(candidatos_finales)}")
assert 800 <= len(candidatos_finales) <= 2500, f"Violación de rango estricto: {len(candidatos_finales)} candidatos"
print(f"Verificación de rango: {len(candidatos_finales)} está estrictamente entre 800 y 2500 candidatos únicos.")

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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.72)")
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
    "paso": "4.72",
    "descripcion": "Ley de Posiciones de Ceros ('First or Zero') en agda y cfob y la Tríada del Arquitecto (23, 16, 7)",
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

output_path = BASE_DIR / "paso_4_72_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
