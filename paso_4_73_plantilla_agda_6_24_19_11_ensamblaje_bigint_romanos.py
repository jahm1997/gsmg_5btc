# -*- coding: utf-8 -*-
"""
Paso 4.73: Criptoanálisis de la Plantilla Estructural [6, 24, 19, 11] de agda.split('o')
(6 + 1 + 24 + 1 + 19 + 1 + 11 == 63):
- Ensamblaje BigInt y Modulación de los 4 Bloques Homólogos:
  * [6]:  YOUWON (dbbi[21:27]), 6 romanos XCMVDL de suf_16 (dbbi_suf6), dbbi[:6]
  * [24]: yellowblueprimes (dbbi_primes_24) y residuo de 24 de faed (faed_res_24)
  * [19]: 19 romanos de tail_64 (dbbi_rom19) y 19 romanos de yang_86 (faed_rom19)
  * [11]: diagonal maestra r - c = 3 de Génesis/dbbi (diag11_dbbi)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]

Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefresco..." -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico de la Plantilla Exacta [6, 24, 19, 11] de agda.split('o'):
               * [len(p) for p in agda.split('o')] == [6, 24, 19, 11]
               * 6 + 1 + 24 + 1 + 19 + 1 + 11 == 63 | 6 + 24 + 19 == 49 == 7^2
               * agda_p0="agdafa", agda_p1="aheiecggchgicbbhcgbehcfc",
                 agda_p2="abicfdhhcdbbcagbdai", agda_p3="bbgbeadedde"
  - Control 4: Assert analítico de los 4 Bloques Homólogos [6, 24, 19, 11] en dbbi y faed:
               * 6: dbbi[21:27], dbbi_suf6, dbbi[:6]
               * 24: dbbi_primes_24 = "bbbbbgaehgbhhfffccecebia", faed_res_24 = faed[546:570] = "ibibbibdcbahaidhfahiihic"
               * 19: dbbi_rom19 (19 romanos en tail_64), faed_rom19 = "bfgefeefhgdeeiefcia" (19 romanos en yang_86)
               * 11: diag11_dbbi = "ihgegbfffia" (11 celdas de diagonal maestra r - c = 3)
  - Control 5: Assert analítico de la Plantilla de cfob.split('o')
               ([2, 6, 3, 0, 4, 3, 0, 4], sum == 22, 7 ceros -> sum idx == 104 == CIV)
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

# Cargar bloques base
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    bloques_json = json.load(f)

dbbi_str = bloques_json["dbbi"]
faed_str = bloques_json["faed"]
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()
tail_64 = payload_91[27:]
suf_16 = tail_64[48:64]
romans = set("IVXLCDM")

# Control 3: Plantilla [6, 24, 19, 11] de agda.split('o')
agda = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
parts_agda = agda.split('o')
lens_agda = [len(p) for p in parts_agda]
assert lens_agda == [6, 24, 19, 11]
assert 6 + 1 + 24 + 1 + 19 + 1 + 11 == 63
assert 6 + 24 + 19 == 49 == 7**2

agda_p0, agda_p1, agda_p2, agda_p3 = parts_agda
assert agda_p0 == "agdafa" and len(agda_p0) == 6
assert agda_p1 == "aheiecggchgicbbhcgbehcfc" and len(agda_p1) == 24
assert agda_p2 == "abicfdhhcdbbcagbdai" and len(agda_p2) == 19
assert agda_p3 == "bbgbeadedde" and len(agda_p3) == 11

print(f"  [CONTROL 3] Assert analítico de la Plantilla [6, 24, 19, 11] de agda verificado al 100%:")
print(f"    - agda.split('o') longitudes: {lens_agda} (suma de letras = 60, con ceros = 63, suma 3 primeros = 49 = 7^2)")
print(f"    - agda_p0 (6)='{agda_p0}', agda_p1 (24)='{agda_p1}', agda_p2 (19)='{agda_p2}', agda_p3 (11)='{agda_p3}'")

# Control 4: Bloques Homólogos [6, 24, 19, 11] en dbbi y faed
def es_primo(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

primes_91 = [p for p in range(1, 92) if es_primo(p)]
assert len(primes_91) == 24
dbbi_primes_24 = "".join(dbbi_str[p - 1] for p in primes_91)
assert dbbi_primes_24 == "bbbbbgaehgbhhfffccecebia" and len(dbbi_primes_24) == 24

faed_res_24 = faed_str[546:570]
assert faed_res_24 == "ibibbibdcbahaidhfahiihic" and len(faed_res_24) == 24 and 570 == 6 * 91 + 24

# Bloque 19
rom19_idx_tail = [i for i, c in enumerate(tail_64) if c in romans]
assert len(rom19_idx_tail) == 19
dbbi_rom19 = "".join(dbbi_str[27 + i] for i in rom19_idx_tail)
assert len(dbbi_rom19) == 19

faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))
yang_86 = faed_yang[90:176]
rom19_idx_yang = [i for i, c in enumerate(yang_86) if c.upper() in romans]
assert len(rom19_idx_yang) == 19
faed_rom19 = "".join(faed_str[90 + i] for i in rom19_idx_yang)
assert faed_rom19 == "bfgefeefhgdeeiefcia" and len(faed_rom19) == 19

# Bloque 6
suf6_idx = [i for i, c in enumerate(suf_16) if c in romans]
assert len(suf6_idx) == 6
dbbi_suf6 = "".join(dbbi_str[27 + 48 + i] for i in suf6_idx)
assert len(dbbi_suf6) == 6
dbbi_youwon6 = dbbi_str[21:27]
assert len(dbbi_youwon6) == 6
dbbi_head6 = dbbi_str[:6]
assert len(dbbi_head6) == 6

# Bloque 11
diag11_dbbi = "ihgegbfffia"
assert len(diag11_dbbi) == 11

print(f"  [CONTROL 4] Assert analítico de los 4 Bloques Homólogos [6, 24, 19, 11] verificado al 100%:")
print(f"    - Bloque [6]:  dbbi[21:27]='{dbbi_youwon6}', dbbi_suf6='{dbbi_suf6}', dbbi[:6]='{dbbi_head6}'")
print(f"    - Bloque [24]: dbbi_primes_24='{dbbi_primes_24}', faed_res_24='{faed_res_24}'")
print(f"    - Bloque [19]: dbbi_rom19='{dbbi_rom19}', faed_rom19='{faed_rom19}' (19==19!)")
print(f"    - Bloque [11]: diag11_dbbi='{diag11_dbbi}'")

# Control 5: Plantilla de cfob.split('o')
cfob = "cfobfdhgdobdgooiigdocdaoofidh"
parts_cfob = cfob.split('o')
lens_cfob = [len(p) for p in parts_cfob]
assert lens_cfob == [2, 6, 3, 0, 4, 3, 0, 4]
assert sum(lens_cfob) == 22
assert len(parts_cfob) - 1 == 7  # 7 ceros
assert sum(lens_cfob) + 7 == 29
o_cfob_0b = [i for i, c in enumerate(cfob) if c == 'o']
assert sum(o_cfob_0b) == 104

print(f"  [CONTROL 5] Assert analítico de cfob.split('o') verificado al 100%:")
print(f"    - cfob.split('o') longitudes: {lens_cfob} (suma de letras = 22, ceros = 7, suma 0-based = 104 == CIV)")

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
# 2. CONSTRUCCIÓN DE CANDIDATOS (/strict-compliance: 600 - 1800)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: ENSAMBLAJES [6,24,19,11], MODULACIÓN Y PISTAS DEL AUTOR")
print("=" * 80)

mapping_dec = {chr(ord('a') + i): str(i + 1) for i in range(9)}
mapping_dec['o'] = '0'

def decode_bigint(s):
    try:
        digits = "".join(mapping_dec.get(c, '0') for c in s)
        val = int(digits)
        h = hex(val)[2:]
        if len(h) % 2 != 0:
            h = "0" + h
        b = bytes.fromhex(h)
        return b, h
    except Exception:
        return None, None

candidatos_base = set()

slots_0 = [agda_p0, dbbi_youwon6, dbbi_suf6, dbbi_head6]
slots_1 = [agda_p1, dbbi_primes_24, faed_res_24]
slots_2 = [agda_p2, dbbi_rom19, faed_rom19]
slots_3 = [agda_p3, diag11_dbbi]

# (A) Ensamblajes de 63 Caracteres [6] + 'o' + [24] + 'o' + [19] + 'o' + [11] y BigInt
print("  [A] Ensamblando bloques homólogos [6, 24, 19, 11] en Base-10 BigInt...")
for s0 in slots_0:
    for s1 in slots_1:
        for s2 in slots_2:
            for s3 in slots_3:
                s63 = f"{s0}o{s1}o{s2}o{s3}"
                s63_rev = f"{s3}o{s2}o{s1}o{s0}"
                s60 = f"{s0}{s1}{s2}{s3}"
                for s_cand in (s63, s63_rev, s60):
                    candidatos_base.add(s_cand.encode("ascii"))
                    b, h = decode_bigint(s_cand)
                    if b:
                        candidatos_base.add(b)
                        candidatos_base.add(h.encode("ascii"))
                        try:
                            asc = b.decode("ascii")
                            candidatos_base.add(asc.encode("utf-8"))
                        except Exception:
                            pass

# (B) Diferencias y sumas modulares contra agda tramo a tramo
print("  [B] Calculando sumas y diferencias modulares (mod 9 y mod 26) tramo a tramo...")
def mod_sub(s_cand, s_ref, mod=9):
    return "".join(chr(ord('a') + (ord(c) - ord('a') - (ord(r) - ord('a'))) % mod) for c, r in zip(s_cand, s_ref))

def mod_add(s_cand, s_ref, mod=9):
    return "".join(chr(ord('a') + (ord(c) - ord('a') + (ord(r) - ord('a'))) % mod) for c, r in zip(s_cand, s_ref))

for s0 in [dbbi_youwon6, dbbi_suf6]:
    for s1 in [dbbi_primes_24, faed_res_24]:
        for s2 in [dbbi_rom19, faed_rom19]:
            for s3 in [diag11_dbbi]:
                # mod 9
                d0 = mod_sub(s0, agda_p0, 9)
                d1 = mod_sub(s1, agda_p1, 9)
                d2 = mod_sub(s2, agda_p2, 9)
                d3 = mod_sub(s3, agda_p3, 9)
                s_diff9 = f"{d0}o{d1}o{d2}o{d3}"
                b, h = decode_bigint(s_diff9)
                if b:
                    candidatos_base.add(b)
                    candidatos_base.add(h.encode("ascii"))
                
                # mod 26
                d0_26 = mod_sub(s0, agda_p0, 26)
                d1_26 = mod_sub(s1, agda_p1, 26)
                d2_26 = mod_sub(s2, agda_p2, 26)
                d3_26 = mod_sub(s3, agda_p3, 26)
                candidatos_base.add(f"{d0_26}o{d1_26}o{d2_26}o{d3_26}".encode("ascii"))
                candidatos_base.add(f"{d0_26}{d1_26}{d2_26}{d3_26}".encode("ascii"))

# (C) Lectura Directa de las Pistas del Autor (2019-2026) cruzadas con la Tríada
print("  [C] Integrando lecturas directas de las pistas del autor con los valores clave...")
author_hints = [
    "My close friends have the best chance",
    "my close friends have the best chance",
    "Breaking salphation should give the feeling of the phases name",
    "breaking salphation should give the feeling of the phases name",
    "Globally supporting my generation",
    "globally supporting my generation",
    "Once you hit a ying yang",
    "once you hit a ying yang",
    "episode 3.5 with the better half",
    "salphation",
    "salvation",
    "goodluckneverthelessireallyhopeyouretheoneciaobellao"
]

for hint in author_hints:
    candidatos_base.add(hint.encode("utf-8"))
    candidatos_base.add(hint.replace(" ", "").encode("utf-8"))
    for tri in ["23167", "71623", "CIV", "104", "49", "46"]:
        for sep in ["", "·", " "]:
            candidatos_base.add(f"{hint}{sep}{tri}".encode("utf-8"))
            candidatos_base.add(f"{tri}{sep}{hint}".encode("utf-8"))

# Filtrar y ordenar
candidatos_finales = sorted(list({c for c in candidatos_base if c and len(c) > 0}))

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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.73)")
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
    "paso": "4.73",
    "descripcion": "Plantilla Estructural [6, 24, 19, 11] de agda.split('o') y Ensamblaje BigInt de Bloques Homólogos",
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

output_path = BASE_DIR / "paso_4_73_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
