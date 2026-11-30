# -*- coding: utf-8 -*-
"""
Paso 4.68: Criptoanálisis del Bloque Yang de 86 Caracteres faed_yang[90:176],
la Geometría 7 + 74 + 5 = 86 (12 de Frontera = Triángulo Yang), el Tramo de 83 Caracteres DESK..HANDY
(83 Bloques AES de Cosmic), la Criba de 19 Numerales Romanos (Suma 4888) y el Legado de Hal Finney
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]

Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico de la Geometría Exacta del Bloque Yang en faed_yang:
               * faed_yang[90:97] == "goodesk" (7 chars) y faed_yang[171:176] == "handy" (5 chars)
               * len(faed_yang[90:176]) == 86 (86 celdas blancas Yang de Génesis 14x14)
               * 7 + 5 == 12 (12 celdas coloreadas del triángulo Yang de Génesis)
               * Interior estricto len(faed_yang[97:171]) == 74
               * Tramo desk (93) a fin handy (176) == 83 (83 bloques AES de Cosmic, 1328 // 16 == 83)
  - Control 4: Assert analítico de la Criba Romana en yang_86, yang_int_74 y yang_83:
               * yang_86: 19 romanos ("ddxlxicxlmdivlidcmd", suma 4888) y 67 no-romanos
               * yang_int_74: 17 romanos ("dxlxicxlmdivlidcm", suma 3888) y 57 no-romanos
               * yang_83: 19 romanos ("ddxlxicxlmdivlidcmd", suma 4888) y 64 no-romanos (exacto 64B)
               * Proyecciones sobre faed y M91 cíclico
  - Control 5: Assert analítico del Homenaje a Hal Finney en Yin:
               * M91[71:75] == "yals" (ALS), ("bedc" - "yals") mod 26 == "DESK", no-romanos M91[75:91] == "ONEFSOLIVE"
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

# Cargar textos base
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    bloques_json = json.load(f)

dbbi_str = bloques_json["dbbi"]
faed_str = bloques_json["faed"]
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()

payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()
tail_64 = payload_91[27:]

faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))

# Control 3: Geometría Exacta del Bloque Yang
assert faed_yang[90:97] == "goodesk"
assert faed_yang[171:176] == "handy"

yang_86 = faed_yang[90:176]
yang_int_74 = faed_yang[97:171]
yang_83 = faed_yang[93:176]

assert len(yang_86) == 86
assert 7 + 5 == 12  # Testigos frontera: goodesk (7) + handy (5) = 12 celdas Yang coloreadas
assert len(yang_int_74) == 74  # Interior estricto: 86 - 12 = 74
assert len(yang_83) == 83  # Tramo desk (93) a handy (176) = 83 caracteres

# Verificación de bloques AES de ct_cosmic.txt
# ct_cosmic tiene 1344B = 16B Salted__ + 1328B ciphertext. 1328 / 16 == 83 bloques exactos!
assert (len(ct_cosmic) - 16) // 16 == 83
print(f"  [CONTROL 3] Geometría Exacta del Bloque Yang verificada al 100%:")
print(f"    - Bloque Yang enmarcado: len(faed_yang[90:176]) = {len(yang_86)} (86 celdas blancas Yang Génesis)")
print(f"    - Testigos frontera: 'goodesk' (7) + 'handy' (5) = 12 (12 celdas coloreadas Yang Génesis)")
print(f"    - Interior estricto: {len(yang_int_74)} caracteres (86 - 12 = 74)")
print(f"    - Tramo desk..handy: {len(yang_83)} caracteres == 83 bloques AES de Cosmic (1328 / 16 = 83!)")

# Control 4: Criba de Numerales Romanos en yang_86, yang_int_74 y yang_83
ROMAN = {'i', 'v', 'x', 'l', 'c', 'd', 'm'}
ROMAN_VALS = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100, 'd': 500, 'm': 1000}

rom_86 = "".join(c for c in yang_86 if c in ROMAN)
norom_86 = "".join(c for c in yang_86 if c not in ROMAN)
assert len(rom_86) == 19 and rom_86 == "ddxlxicxlmdivlidcmd"
assert len(norom_86) == 67
sum_rom_86 = sum(ROMAN_VALS[c] for c in rom_86)
assert sum_rom_86 == 4888

rom_74 = "".join(c for c in yang_int_74 if c in ROMAN)
norom_74 = "".join(c for c in yang_int_74 if c not in ROMAN)
assert len(rom_74) == 17 and rom_74 == "dxlxicxlmdivlidcm"
assert len(norom_74) == 57
sum_rom_74 = sum(ROMAN_VALS[c] for c in rom_74)
assert sum_rom_74 == 3888

rom_83 = "".join(c for c in yang_83 if c in ROMAN)
norom_83 = "".join(c for c in yang_83 if c not in ROMAN)
assert len(rom_83) == 19 and rom_83 == "ddxlxicxlmdivlidcmd"
assert len(norom_83) == 64  # Exactamente 64 no-romanos en yang_83 == longitud de tail_64!
sum_rom_83 = sum(ROMAN_VALS[c] for c in rom_83)
assert sum_rom_83 == 4888

# Proyecciones sobre faed y M91 cíclico
idx_rom_86_global = [90 + i for i, c in enumerate(yang_86) if c in ROMAN]
idx_norom_86_global = [90 + i for i, c in enumerate(yang_86) if c not in ROMAN]

faed_rom_proj = "".join(faed_str[i] for i in idx_rom_86_global)
m91_rom_proj = "".join(M91_str[i % 91] for i in idx_rom_86_global)
assert len(faed_rom_proj) == 19
assert len(m91_rom_proj) == 19

print(f"  [CONTROL 4] Criba Romana en Bloque Yang verificada al 100%:")
print(f"    - yang_86:     19 romanos ('{rom_86}', suma {sum_rom_86}) + 67 no-romanos")
print(f"      * Isomorfismo Yin-Yang: 19 romanos en tail_64 (Yin) == 19 romanos en yang_86 (Yang)!")
print(f"    - yang_int_74: 17 romanos ('{rom_74}', suma {sum_rom_74}) + 57 no-romanos")
print(f"    - yang_83:     19 romanos + 64 no-romanos (exactamente 64B no-romanos == longitud tail_64!)")
print(f"    - Proyección en faed (19B): '{faed_rom_proj}' | en M91 (19B): '{m91_rom_proj}'")

# Control 5: Homenaje a Hal Finney en Yin
assert M91_str[71:75] == "yals" and "als" in M91_str[71:75]
diff_desk = "".join(chr(ord('A') + (ord(dbbi_str[71 + i]) - ord(M91_str[71 + i])) % 26) for i in range(4))
assert diff_desk == "DESK"
# No-romanos de M91[75:91]
idx_norom_suf16 = [i for i, c in enumerate(tail_64[48:64]) if c not in {'I', 'V', 'X', 'L', 'C', 'D', 'M'}]
m91_16 = M91_str[75:91].upper()
m91_norom10 = "".join(m91_16[i] for i in idx_norom_suf16)
assert m91_norom10 == "ONEFSOLIVE"
print(f"  [CONTROL 5] Homenaje a Hal Finney verificado al 100%:")
print(f"    - M91[71:75] = 'yals' (ALS) + dbbi = 'bedc' -> '{diff_desk}' (DESK)")
print(f"    - No-romanos en M91[75:91] = '{m91_norom10}' (10 chars exactos)")

# Control 6: Verificación estructural de candados auténticos
assert len(ct_salphaseion) == 96 and ct_salphaseion[8:16].hex() == "3ab585348552415d"
assert len(ct_p32_trail) == 96 and ct_p32_trail[8:16].hex() == "b45a5e3d827593ca"
assert len(ct_cosmic) == 1344 and ct_cosmic[8:16].hex() == "2d3f6fe06dc950e6"

candados_eval = {
    "ct_salphaseion.txt": ct_salphaseion,
    "ct_p32_trailing.txt": ct_p32_trail,
    "ct_cosmic.txt": ct_cosmic
}
print(f"  [CONTROL 6] Candados auténticos verificados con salts estructurales:")
print(f"    - ct_salphaseion.txt: 96B, salt = {ct_salphaseion[8:16].hex()}")
print(f"    - ct_p32_trailing.txt: 96B, salt = {ct_p32_trail[8:16].hex()}")
print(f"    - ct_cosmic.txt: 1344B, salt = {ct_cosmic[8:16].hex()}")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS QUIRÚRGICOS (800 <= N <= 2500)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: CRIBA YANG, ACOPLAMIENTO 19=19 Y RECETA CÓSMICA")
print("=" * 80)

candidatos_base = set()

def registrar(c):
    if c is None:
        return
    if isinstance(c, str):
        c = c.strip().encode("utf-8")
    if isinstance(c, (bytes, bytearray)):
        b = bytes(c)
        if len(b) > 0:
            candidatos_base.add(b)

# --- (A) Extractos de la Criba Romana sobre yang_86, yang_int_74 y yang_83 ---
print("  [A] Construyendo extractos de la criba romana sobre bloques Yang...")

targets_yang = [
    ("yang_86", yang_86),
    ("yang_int_74", yang_int_74),
    ("yang_83", yang_83),
]

for name, s in targets_yang:
    registrar(s)
    registrar(s.upper())
    roms = "".join(c for c in s if c in ROMAN)
    noroms = "".join(c for c in s if c not in ROMAN)
    registrar(roms)
    registrar(roms.upper())
    registrar(noroms)
    registrar(noroms.upper())
    for repl in ('0', 'o', 'a'):
        z1 = "".join(repl if c in ROMAN else c for c in s)
        z2 = "".join(c if c in ROMAN else repl for c in s)
        registrar(z1)
        registrar(z1.upper())
        registrar(z2)
        registrar(z2.upper())
    # Ventanas de 32B y 64B de no-romanos
    if len(noroms) >= 32:
        registrar(noroms[:32])
        registrar(noroms[:32].upper())
        registrar(noroms[-32:])
        registrar(noroms[-32:].upper())
    if len(noroms) >= 64:
        registrar(noroms[:64])
        registrar(noroms[:64].upper())

# Proyecciones sobre faed y M91
for name, s, start_idx in [("yang_86", yang_86, 90), ("yang_int_74", yang_int_74, 97)]:
    idx_rom = [start_idx + i for i, c in enumerate(s) if c in ROMAN]
    idx_norom = [start_idx + i for i, c in enumerate(s) if c not in ROMAN]
    registrar("".join(faed_str[i] for i in idx_rom))
    registrar("".join(faed_str[i] for i in idx_rom).upper())
    registrar("".join(faed_str[i] for i in idx_norom))
    registrar("".join(faed_str[i] for i in idx_norom).upper())
    registrar("".join(M91_str[i % 91] for i in idx_rom))
    registrar("".join(M91_str[i % 91] for i in idx_rom).upper())
    registrar("".join(M91_str[i % 91] for i in idx_norom))
    registrar("".join(M91_str[i % 91] for i in idx_norom).upper())

# --- (B) Acoplamiento Yin-Yang Simétrico ---
print("  [B] Construyendo acoplamientos Yin-Yang simétricos y sumas romanas...")

core_32_yin = "".join(c for c in tail_64[:44] if c not in {'I', 'V', 'X', 'L', 'C', 'D', 'M'})
norom_m91_32 = "PRIVATEYSBLONOHALFANDBTEHALFANTE"
yang_32_a = "".join(c for c in yang_86 if c not in ROMAN)[:32].upper()
yang_32_b = "".join(c for c in yang_83 if c not in ROMAN)[:32].upper()

for yin_32 in [core_32_yin, norom_m91_32]:
    for y_32 in [yang_32_a, yang_32_b]:
        registrar(yin_32 + y_32)
        registrar(y_32 + yin_32)
        registrar(f"{yin_32}\n{y_32}")
        registrar(f"{yin_32}DESK{y_32}")
        registrar(f"{yin_32}GOODESK{y_32}")
        registrar(f"{yin_32}HANDY{y_32}")

# Sumas romanas
sums_yin = ["1665", "5860", "7472"]
sums_yang = ["4888", "3888"]
for sy in sums_yin:
    for sya in sums_yang:
        registrar(f"{sy}{sya}")
        registrar(f"{sy}_{sya}")
        registrar(f"{sy}·{sya}")

# --- (C) Legado de Hal & Fran Finney + Receta Cósmica ---
print("  [C] Integrando Legado Finney y Receta Cósmica...")

finney_tokens = [
    "ONEFSOLIVE", "YALS", "ALS", "EDUNDT", "GOODESK", "HANDY",
    "Running Bitcoin", "runningbitcoin", "RUNNINGBITCOIN",
    "Hal Finney", "halfinney", "HALFINNEY",
    "Fran Finney", "franfinney", "FRANFINNEY",
    "ddxlxicxlmdivlidcmd", "DDXLXICXLMDIVLIDCMD",
    "4888", "3888", "83", "86", "74"
]

for ft in finney_tokens:
    registrar(ft)
    registrar(f"{ft}\nenter")
    registrar(f"thispassword\n{ft}")

p1_opts = ["yellowblueprimes", "ONEFSOLIVE", "EDUNDT", "DDXLXICXLMDIVLIDCMD", "4888", "479484", "16203154"]
p2_opts = ["matrixsumlist", "6108766549978798108108736759668", "CIV"]
p3_opts = ["ciaobellao", "lastwordsbeforearchichoice"]
p4_opts = ["yinyang", "GOODESK", "HANDY", "YALS", "ALS", "104", "42"]

for p1 in p1_opts:
    for p2 in p2_opts:
        for p3 in p3_opts:
            # 4 Pilares
            for p4 in p4_opts:
                for sep in ["·", "", " "]:
                    registrar(f"{p1}{sep}{p2}{sep}{p3}{sep}{p4}".encode("utf-8"))
                    if sep == "·":
                        registrar(f"{p1}{sep}{p2}{sep}{p3}{sep}{p4}".encode("latin-1"))
            # 3 Pilares
            for sep in ["·", " · ", "", " ", "\n", "enter"]:
                registrar(f"{p1}{sep}{p2}{sep}{p3}".encode("utf-8"))
                if "·" in sep:
                    registrar(f"{p1}{sep}{p2}{sep}{p3}".encode("latin-1"))

print(f"Total candidatos base únicos generados: {len(candidatos_base)}")
assert 800 <= len(candidatos_base) <= 2500, f"Error: candidatos ({len(candidatos_base)}) fuera del rango [800, 2500]"
print(f"Verificación de rango: {len(candidatos_base)} está estrictamente entre 800 y 2500 candidatos únicos.")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA UNIVERSAL BAJO LA LEY 'shabef' Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP Y SECP256K1")
print("=" * 80)

total_evaluaciones = 0
total_secp = 0
secp_hits = []
hits_salphaseion = []
hits_p32 = []
hits_cosmic = []

secp_vistos = set()

for idx, b_cand in enumerate(candidatos_base):
    if (idx + 1) % 500 == 0 or (idx + 1) == len(candidatos_base):
        elapsed = time.time() - t0
        rate = total_evaluaciones / elapsed if elapsed > 0 else 0
        print(f"  Progreso: {idx + 1}/{len(candidatos_base)} candidatos | Ops OpenSSL: {total_evaluaciones} | Ops/s: {rate:.1f}")

    h_sha = hashlib.sha256(b_cand)
    hex_lower = h_sha.hexdigest().encode("ascii")
    hex_upper = hex_lower.upper()
    raw_digest = h_sha.digest()
    double_hex = hashlib.sha256(hex_lower).hexdigest().encode("ascii")

    passwords_eval = [
        ("sha256_hex_lower", hex_lower),
        ("sha256_hex_upper", hex_upper),
        ("sha256_raw_bytes", raw_digest),
        ("double_sha256_hex", double_hex),
        ("raw_text_direct", b_cand),
    ]

    # Comprobación SECP256K1 sobre buffers >= 32 bytes contra HALF y LUCY
    if len(b_cand) >= 32:
        for slice_cand in (b_cand[:32], b_cand[-32:], raw_digest):
            if slice_cand not in secp_vistos:
                secp_vistos.add(slice_cand)
                total_secp += 1
                hit_secp, name_secp = check_secp256k1_privkey(slice_cand)
                if hit_secp:
                    print(f"\n🔥🔥🔥 ¡¡¡SECP256K1 HIT DIRECTO: {name_secp}!!! 🔥🔥🔥")
                    secp_hits.append({"hit": name_secp, "source": b_cand[:64].hex()})

    for pw_type, pw_bytes in passwords_eval:
        for md in ("sha256", "md5"):
            for ct_name, ct_bytes in candados_eval.items():
                total_evaluaciones += 1
                res = evaluar_candidato_aes(ct_bytes, pw_bytes, md=md)
                if res and res["valid_pad"] and res["racha"] >= 16:
                    info = {
                        "cand_base": b_cand[:40].decode("utf-8", "ignore"),
                        "pw_type": pw_type,
                        "md": md,
                        "ct": ct_name,
                        "racha": res["racha"],
                        "pt_hex": res["pt_padded"][:32].hex()
                    }
                    if ct_name == "ct_salphaseion.txt":
                        print(f"\n🔥🔥🔥 ¡¡¡HIT EN SALPHASEION: racha={res['racha']}!!! 🔥🔥🔥")
                        hits_salphaseion.append(info)
                    elif ct_name == "ct_p32_trailing.txt":
                        print(f"\n🔥🔥🔥 ¡¡¡HIT EN P32_TRAILING: racha={res['racha']}!!! 🔥🔥🔥")
                        hits_p32.append(info)
                    elif ct_name == "ct_cosmic.txt":
                        print(f"\n🔥🔥🔥 ¡¡¡HIT EN COSMIC: racha={res['racha']}!!! 🔥🔥🔥")
                        hits_cosmic.append(info)

elapsed_total = time.time() - t0
rate_total = total_evaluaciones / elapsed_total if elapsed_total > 0 else 0

print("\n" + "=" * 80)
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.68)")
print("=" * 80)
print(f"Total candidatos base evaluados: {len(candidatos_base)}")
print(f"Total evaluaciones OpenSSL EVP:  {total_evaluaciones}")
print(f"Total evaluaciones SECP256K1:   {total_secp}")
print(f"SECP Hits directos:             {len(secp_hits)}")
print(f"Hits en ct_salphaseion.txt:     {len(hits_salphaseion)}")
print(f"Hits en ct_p32_trailing.txt:    {len(hits_p32)}")
print(f"Hits en ct_cosmic.txt:          {len(hits_cosmic)}")
print(f"Tiempo total:                   {elapsed_total:.2f} s ({rate_total:.1f} ops/s)")

# =============================================================================
# 4. PERSISTENCIA DE RESULTADOS
# =============================================================================
resultados_json = {
    "paso": "4.68",
    "descripcion": "Criptoanálisis del Bloque Yang 86B (goodesk..handy), Geometría 7+74+5=86, Tramo 83B y Criba Romana 19=19",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": total_evaluaciones,
    "total_evaluaciones_secp": total_secp,
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salphaseion),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salphaseion,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic,
    "tiempo_segundos": round(elapsed_total, 2)
}

output_path = BASE_DIR / "paso_4_68_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados_json, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
