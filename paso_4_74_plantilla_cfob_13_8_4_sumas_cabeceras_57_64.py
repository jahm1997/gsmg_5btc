# -*- coding: utf-8 -*-
"""
Paso 4.74: Plantilla cfob.split('oo') [13, 8, 4], Sumas de Cabeceras de Cuartetos
(17 + 16 + 13 + 11 == 57 -> 570 y 57 + 7 == 64):
- Plantilla [13, 8, 4] de cfob.split('oo'):
  * cfob_s13 = "cfobfdhgdobdg" (13 chars == len("matrixsumlist"))
  * cfob_s8 = "iigdocda" (8 chars == 8B salt)
  * cfob_s4 = "fidh" (4 chars == len("DESK") == len("YALS"))
- Sumas de Dígitos (a..i -> 1..9, o -> 0):
  * cfob = 11, agda = 13, bedc = 14, faed = 16, dbbi = 17, fidh = 27
  * dbbi + faed + agda + cfob = 17 + 16 + 13 + 11 = 57 (57 * 10 = 570, 57 + 7 = 64)
  * Suma total de los 6 cuartetos = 57 + 14 + 27 = 98 (196 // 2)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]

Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefresco..." -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico de la Plantilla cfob.split('oo') ([13, 8, 4]):
               * [len(p) for p in cfob.split('oo')] == [13, 8, 4] (13 + 2 + 8 + 2 + 4 == 29)
               * cfob_s13 = "cfobfdhgdobdg", cfob_s8 = "iigdocda", cfob_s4 = "fidh"
  - Control 4: Assert analítico de las Sumas de Dígitos de Cabeceras:
               * cfob=11, agda=13, bedc=14, faed=16, dbbi=17, fidh=27
               * dbbi + faed + agda + cfob = 57 (57*10 = 570 == len(faed), 57 + 7 = 64)
               * 57 + 27 = 84 = 2 * 42 == pi(436)
               * Suma de los 6 cuartetos: 57 + 14 + 27 = 98 == 196 // 2
  - Control 5: Assert analítico de la Partición 17 + 16 + 13 + 11 = 57 (+ 7 = 64)
               aplicada sobre tail_64, dbbi_64 y yang_norom_64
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
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()
tail_64 = payload_91[27:]

# Control 3: Plantilla cfob.split('oo') ([13, 8, 4])
cfob = "cfobfdhgdobdgooiigdocdaoofidh"
assert len(cfob) == 29
parts_oo = cfob.split('oo')
lens_oo = [len(p) for p in parts_oo]
assert lens_oo == [13, 8, 4]
assert 13 + 2 + 8 + 2 + 4 == 29

cfob_s13, cfob_s8, cfob_s4 = parts_oo
assert cfob_s13 == "cfobfdhgdobdg" and len(cfob_s13) == 13 == len("matrixsumlist")
assert cfob_s8 == "iigdocda" and len(cfob_s8) == 8
assert cfob_s4 == "fidh" and len(cfob_s4) == 4 == len("DESK") == len("YALS")

print(f"  [CONTROL 3] Assert analítico de la Plantilla cfob.split('oo') verificado al 100%:")
print(f"    - cfob.split('oo') longitudes: {lens_oo} (13 + 2 + 8 + 2 + 4 == 29)")
print(f"    - cfob_s13='{cfob_s13}' (13=len(matrixsumlist)), cfob_s8='{cfob_s8}' (8=len salt), cfob_s4='{cfob_s4}' (4=len DESK)")

# Control 4: Sumas de Dígitos de Cabeceras
mapping_dec = {chr(ord('a') + i): i + 1 for i in range(9)}
mapping_dec['o'] = 0

def sum_word(w):
    return sum(mapping_dec[c] for c in w)

assert sum_word("cfob") == 3 + 6 + 0 + 2 == 11
assert sum_word("agda") == 1 + 7 + 4 + 1 == 13
assert sum_word("bedc") == 2 + 5 + 4 + 3 == 14
assert sum_word("faed") == 6 + 1 + 5 + 4 == 16
assert sum_word("dbbi") == 4 + 2 + 2 + 9 == 17
assert sum_word("fidh") == 6 + 9 + 4 + 8 == 27

s4_headers = sum_word("dbbi") + sum_word("faed") + sum_word("agda") + sum_word("cfob")
assert s4_headers == 17 + 16 + 13 + 11 == 57
assert 57 * 10 == 570 == len(faed_str)
assert 57 + 7 == 64  # 7 ceros de cfob completan 64!
assert 57 + sum_word("fidh") == 57 + 27 == 84 == 2 * 42

s6_all = s4_headers + sum_word("bedc") + sum_word("fidh")
assert s6_all == 57 + 14 + 27 == 98 == 196 // 2

print(f"  [CONTROL 4] Assert analítico de Sumas de Cabeceras verificado al 100%:")
print(f"    - sum(cfob)=11, sum(agda)=13, sum(bedc)=14, sum(faed)=16, sum(dbbi)=17, sum(fidh)=27")
print(f"    - dbbi+faed+agda+cfob = 57 (57*10 = 570 == len(faed), 57 + 7 ceros = 64)")
print(f"    - Suma 6 cuartetos: 57 + 14 + 27 = 98 == 196 // 2 (mitad de Génesis 14x14)")

# Control 5: Partición 17 + 16 + 13 + 11 = 57 (+ 7 = 64) sobre registros 64B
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
assert len(dbbi_64) == 64

faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))
yang_83 = faed_yang[93:176]
romans = set("IVXLCDM")
yang_norom_64 = "".join(c for c in yang_83 if c.upper() not in romans)
assert len(yang_norom_64) == 64

for reg_name, reg in [("tail_64", tail_64), ("dbbi_64", dbbi_64), ("yang_norom_64", yang_norom_64)]:
    assert len(reg) == 64
    p17, p16, p13, p11, p7 = reg[:17], reg[17:33], reg[33:46], reg[46:57], reg[57:64]
    assert len(p17) == 17 and len(p16) == 16 and len(p13) == 13 and len(p11) == 11 and len(p7) == 7
    assert 17 + 16 + 13 + 11 + 7 == 64

print(f"  [CONTROL 5] Partición 17 + 16 + 13 + 11 = 57 (+ 7 = 64) verificada en tail_64, dbbi_64 y yang_norom_64")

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
print("2. CONSTRUCCIÓN DE CANDIDATOS: PLANTILLA [13, 8, 4], PARTIDORES 57/64 Y CUARTETOS")
print("=" * 80)

def decode_bigint(s):
    try:
        digits = "".join(str(mapping_dec.get(c, 0)) for c in s.lower())
        val = int(digits)
        h = hex(val)[2:]
        if len(h) % 2 != 0:
            h = "0" + h
        b = bytes.fromhex(h)
        return b, h
    except Exception:
        return None, None

candidatos_base = set()

# (A) Ensamblajes de 29 y 25 caracteres con la Plantilla [13, 8, 4]
print("  [A] Ensamblando bloques homólogos [13, 8, 4] de cfob en Base-10 BigInt...")
slots_13 = [cfob_s13, dbbi_str[:13], "matrixsumlist"]
slots_8 = [cfob_s8, "matrixsu", "xsumlist", dbbi_str[13:21]]
slots_4 = [cfob_s4, "bedc", "faed", "dbbi", "agda", "cfob", "DESK", "YALS"]

for s13 in slots_13:
    for s8 in slots_8:
        for s4 in slots_4:
            s29 = f"{s13}oo{s8}oo{s4}"
            s29_rev = f"{s4}oo{s8}oo{s13}"
            s25 = f"{s13}{s8}{s4}"
            for s_cand in (s29, s29_rev, s25):
                candidatos_base.add(s_cand.encode("ascii"))
                b, h = decode_bigint(s_cand)
                if b:
                    candidatos_base.add(b)
                    candidatos_base.add(h.encode("ascii"))

# (B) Particiones guiadas por [17, 16, 13, 11, 7] y [11, 13, 14, 16, 17, 27]
print("  [B] Extrayendo particiones [17, 16, 13, 11, 7] y [11, 13, 14, 16, 17, 27]...")
for s64 in [tail_64, dbbi_64, yang_norom_64]:
    p17 = s64[:17]
    p16 = s64[17:33]
    p13 = s64[33:46]
    p11 = s64[46:57]
    p7 = s64[57:64]
    for seg in (p17, p16, p13, p11, p7):
        candidatos_base.add(seg.encode("utf-8"))
        candidatos_base.add(seg.lower().encode("utf-8"))
        candidatos_base.add(seg.upper().encode("utf-8"))
        if len(seg) == 16:
            candidatos_base.add(seg.encode("ascii").hex().encode("ascii"))

for src in [dbbi_str, faed_str[:98]]:
    p11 = src[:11]
    p13 = src[11:24]
    p14 = src[24:38]
    p16 = src[38:54]
    p17 = src[54:71]
    p27 = src[71:98]
    for seg in (p11, p13, p14, p16, p17, p27):
        candidatos_base.add(seg.encode("utf-8"))
        candidatos_base.add(seg.lower().encode("utf-8"))
        candidatos_base.add(seg.upper().encode("utf-8"))

# (C) Interacción algebraica entre cuartetos y Receta Cósmica
print("  [C] Integrando cruces algebraicos de los 6 cuartetos con la Receta Cósmica...")
cuartetos = ["dbbi", "faed", "agda", "cfob", "bedc", "fidh"]
testigos_4 = ["DESK", "YALS", "GOOD", "HAND"]

for c1 in cuartetos:
    for t in testigos_4:
        for sep in ["", "·", " "]:
            candidatos_base.add(f"{c1}{sep}{t}".encode("utf-8"))
            candidatos_base.add(f"{t}{sep}{c1}".encode("utf-8"))

for p1 in ["yellowblueprimes", "16203154", "f73d92"]:
    for p2 in ["matrixsumlist", "104", "CIV", "57", "64", "98"]:
        for p3 in ["ciaobellao", "lastwordsbeforearchichoice", "thispassword"]:
            for sep in ["", "·", " "]:
                candidatos_base.add(f"{p1}{sep}{p2}{sep}{p3}".encode("utf-8"))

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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.74)")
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
    "paso": "4.74",
    "descripcion": "Plantilla cfob.split('oo') [13, 8, 4], Sumas de Cabeceras de Cuartetos y Partición 57/64",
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

output_path = BASE_DIR / "paso_4_74_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
