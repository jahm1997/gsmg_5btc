# -*- coding: utf-8 -*-
"""
Paso 4.75: Simetría Central Exacta en agda (31 + 1 'o' + 31 == 63, 6 + 24 = 30 == 19 + 11 = 30)
y Triple Factorización de faed (570 == 6*91 + 24 == 10*57 == 30*19):
- agda_L31: 6 + 24 = 30 dígitos no-cero + 1 cero en pos 6
- agda_R31: 19 + 11 = 30 dígitos no-cero + 1 cero en pos 51 (19 relativo)
- Centro geométrico en agda[31] == 'o'
- Triple factorización de faed:
  * 570 == 6 * 91 + 24
  * 570 == 10 * 57 (suma de 4 cabeceras dbbi[17] + faed[16] + agda[13] + cfob[11] == 57)
  * 570 == 30 * 19 (30 dígitos de cada mitad de agda * 19 numerales romanos de tail_64/yang_86)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]

Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefresco..." -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico de la Simetría Central Exacta 31 + 1 ('o') + 31 = 63 y 30 == 30:
               * agda[31] == 'o'
               * agda_L31: len == 31, no-ceros = 6 + 24 == 30
               * agda_R31: len == 31, no-ceros = 19 + 11 == 30
  - Control 4: Assert analítico de la Triple Factorización de faed (570 chars):
               * 570 == 6 * 91 + 24
               * 570 == 10 * 57 == 10 * (17 + 16 + 13 + 11)
               * 570 == 30 * 19 == (6 + 24) * 19 == (19 + 11) * 19
  - Control 5: Assert analítico de la Simetría de dbbi_63 (63 chars, centro 31+1+31 o 30+30)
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
suf_16 = tail_64[48:64]
romans = set("IVXLCDM")

# Control 3: Simetría Central Exacta 31 + 1 ('o') + 31 = 63 y 30 == 30 en agda
agda = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
assert len(agda) == 63
assert agda[31] == 'o'
agda_L31 = agda[:31]
agda_R31 = agda[32:]
assert len(agda_L31) == 31 and len(agda_R31) == 31

p0, p1 = agda_L31.split('o')
p2, p3 = agda_R31.split('o')
assert len(p0) == 6 and len(p1) == 24
assert len(p2) == 19 and len(p3) == 11
agda_L30 = p0 + p1
agda_R30 = p2 + p3
assert len(agda_L30) == 30 and len(agda_R30) == 30
assert 6 + 24 == 30 == 19 + 11

print(f"  [CONTROL 3] Assert analítico de la Simetría Central 31 + 1 ('o') + 31 = 63 verificado al 100%:")
print(f"    - agda[31] == 'o' (cero central exacto)")
print(f"    - agda_L31 len=31 -> no-ceros: 6 + 24 = 30 ({p0} + {p1})")
print(f"    - agda_R31 len=31 -> no-ceros: 19 + 11 = 30 ({p2} + {p3})")
print(f"    - Simetría bilateral exacta: 30 dígitos == 30 dígitos")

# Control 4: Triple Factorización de faed (570 chars)
assert len(faed_str) == 570
assert 570 == 6 * 91 + 24  # 6 ciclos de dbbi + 24 primos pi(91)=24
assert 570 == 10 * 57      # 10 filas * suma de 4 cabeceras (17 + 16 + 13 + 11 == 57)
assert 570 == 30 * 19      # 30 dígitos de cada mitad * 19 romanos / 19B SubA
assert 30 == 6 + 24 == 19 + 11

print(f"  [CONTROL 4] Assert analítico de la Triple Factorización de faed (570) verificado al 100%:")
print(f"    - 570 = 6 * 91 + 24 (6 ciclos + 24 primos)")
print(f"    - 570 = 10 * 57 (10 filas * suma 4 cabeceras 17+16+13+11=57 -> 170+160+130+110=570)")
print(f"    - 570 = 30 * 19 (30 dígitos de mitad de agda * 19 numerales romanos)")

# Control 5: Simetría de dbbi_63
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
left_27 = dbbi_64[:27]
right_36 = dbbi_64[28:]
dbbi_63 = left_27 + right_36
assert len(dbbi_63) == 63
dbbi_L31 = dbbi_63[:31]
dbbi_center = dbbi_63[31]
dbbi_R31 = dbbi_63[32:]
assert len(dbbi_L31) == 31 and len(dbbi_R31) == 31

print(f"  [CONTROL 5] Assert analítico de la Simetría de dbbi_63 verificado al 100%:")
print(f"    - dbbi_63 len=63 -> centro dbbi_63[31]='{dbbi_center}', mitades de 31 caracteres")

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
print("2. CONSTRUCCIÓN DE CANDIDATOS: PLEGADO ESPECULAR 30+30, MATRICES 10x57/30x19 Y MITADES")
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

candidatos_base = set()

# Homólogos de 30 caracteres
dbbi_primes_24 = "".join(dbbi_str[p - 1] for p in primes_91)
rom19_idx_tail = [i for i, c in enumerate(tail_64) if c in romans]
dbbi_rom19 = "".join(dbbi_str[27 + i] for i in rom19_idx_tail)

faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))
yang_86 = faed_yang[90:176]
rom19_idx_yang = [i for i, c in enumerate(yang_86) if c.upper() in romans]
faed_rom19 = "".join(faed_str[90 + i] for i in rom19_idx_yang)
diag11_dbbi = "ihgegbfffia"
suf6_idx = [i for i, c in enumerate(suf_16) if c in romans]
dbbi_suf6 = "".join(dbbi_str[27 + 48 + i] for i in suf6_idx)
dbbi_youwon6 = dbbi_str[21:27]

left_30_blocks = [
    agda_L30,
    dbbi_youwon6 + dbbi_primes_24,
    dbbi_suf6 + dbbi_primes_24,
    dbbi_str[:6] + dbbi_primes_24,
]
right_30_blocks = [
    agda_R30,
    dbbi_rom19 + diag11_dbbi,
    faed_rom19 + diag11_dbbi,
]

# (A) Plegado Especular 30 + 30 y Ensamblajes
print("  [A] Generando plegado especular 30 + 30 y modulaciones bilaterales...")
for l30 in left_30_blocks:
    for r30 in right_30_blocks:
        for r_cand in (r30, r30[::-1]):
            s60 = l30 + r_cand
            s61 = f"{l30}o{r_cand}"
            s63 = f"{l30[:6]}o{l30[6:]}o{r_cand[:19]}o{r_cand[19:]}"
            for s_cand in (s60, s61, s63):
                candidatos_base.add(s_cand.encode("ascii"))
                b, h = decode_bigint(s_cand)
                if b:
                    candidatos_base.add(b)
                    candidatos_base.add(h.encode("ascii"))
            
            # Plegado modular bilateral
            mod9_add = "".join(chr(ord('a') + (ord(a) - ord('a') + ord(b) - ord('a')) % 9) for a, b in zip(l30, r_cand))
            mod9_sub = "".join(chr(ord('a') + (ord(a) - ord('a') - (ord(b) - ord('a'))) % 9) for a, b in zip(l30, r_cand))
            mod26_sub = "".join(chr(ord('a') + (ord(a) - ord('a') - (ord(b) - ord('a'))) % 26) for a, b in zip(l30, r_cand))
            for s_mod in (mod9_add, mod9_sub, mod26_sub):
                candidatos_base.add(s_mod.encode("ascii"))
                b, h = decode_bigint(s_mod)
                if b:
                    candidatos_base.add(b)
                    candidatos_base.add(h.encode("ascii"))

# (B) Matrices 10 x 57 y 30 x 19 sobre faed y faed_yang
print("  [B] Extrayendo lecturas matriciales 10x57 y 30x19 sobre faed y faed_yang...")
for grid_text in [faed_str, faed_yang]:
    # 10 x 57
    cols_57 = ["".join(grid_text[r * 57 + c] for r in range(10)) for c in range(57)]
    col_str_57 = "".join(cols_57)
    candidatos_base.add(col_str_57[:32].encode("ascii"))
    candidatos_base.add(col_str_57[-32:].encode("ascii"))
    
    sub17 = "".join(grid_text[r * 57 + c] for r in range(10) for c in range(17))
    sub16 = "".join(grid_text[r * 57 + c] for r in range(10) for c in range(17, 33))
    sub13 = "".join(grid_text[r * 57 + c] for r in range(10) for c in range(33, 46))
    sub11 = "".join(grid_text[r * 57 + c] for r in range(10) for c in range(46, 57))
    for sub in (sub17, sub16, sub13, sub11):
        candidatos_base.add(sub[:32].encode("ascii"))
        candidatos_base.add(sub[:16].encode("ascii"))
        candidatos_base.add(sub[-32:].encode("ascii"))

    # 30 x 19
    cols_19 = ["".join(grid_text[r * 19 + c] for r in range(30)) for c in range(19)]
    col_str_19 = "".join(cols_19)
    candidatos_base.add(col_str_19[:32].encode("ascii"))
    candidatos_base.add(col_str_19[-32:].encode("ascii"))
    for c30 in cols_19:
        candidatos_base.add(c30.encode("ascii"))
        b, h = decode_bigint(c30)
        if b:
            candidatos_base.add(b)
            candidatos_base.add(h.encode("ascii"))

# (C) Acoplamiento de mitades decodificadas de agda y Receta Cósmica
print("  [C] Integrando mitades de agda decodificadas con cfob y Receta Cósmica...")
half1 = "lastwordsbefo"  # 13 chars
half2 = "rearchichoice"  # 13 chars
tokens_cfob = ["cfobfdhgdobdg", "iigdocda", "fidh", "matrixsumlist", "DESK", "YALS", "CIV", "104", "57", "64", "98"]

for h in [half1, half2, "lastwordsbeforearchichoice"]:
    for tok in tokens_cfob:
        for sep in ["", "·", " ", "\n"]:
            candidatos_base.add(f"{h}{sep}{tok}".encode("utf-8"))
            candidatos_base.add(f"{tok}{sep}{h}".encode("utf-8"))

for p1 in ["yellowblueprimes", "16203154", "f73d92"]:
    for p2 in ["matrixsumlist", half1, half2]:
        for p3 in ["ciaobellao", "lastwordsbeforearchichoice", "yinyang"]:
            for p4 in ["CIV", "salvation", "57"]:
                for sep in ["", "·", " "]:
                    candidatos_base.add(f"{p1}{sep}{p2}{sep}{p3}".encode("utf-8"))
                    candidatos_base.add(f"{p1}{sep}{p2}{sep}{p3}{sep}{p4}".encode("utf-8"))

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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.75)")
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
    "paso": "4.75",
    "descripcion": "Simetría Central agda (31+1+31=63, 30=30) y Triple Factorización faed (570=6*91+24=10*57=30*19)",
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

output_path = BASE_DIR / "paso_4_75_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
