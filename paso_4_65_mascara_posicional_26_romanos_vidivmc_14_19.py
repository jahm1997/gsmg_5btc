# -*- coding: utf-8 -*-
"""
Paso 4.65: Criptoanálisis de la Máscara Posicional de 26 Numerales Romanos (7 + 0 + 19 = 26),
la Firma Latina VIDIVMC (VIDI / VIC / DIVM=1506), los 14 No-Romanos del Sad Board
y la Proyección sobre M91, dbbi y faed
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]

Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico de la Partición Romana 7 + 0 + 19 = 26 en payload_91:
               * prefix_21: 7 romanos == "VIDIVMC" en índices 1-based [1, 4, 7, 9, 14, 17, 21]
                 ([1, 4, 21] -> "VIC", [1, 4, 7, 9] -> "VIDI"), 14 no-romanos (21 - 7 = 14)
               * YOUWON: 0 romanos
               * tail_64: 19 romanos y 45 no-romanos (19 + 45 = 64)
               * Total: 7 + 0 + 19 == 26 romanos (idx_rom_26) y 65 no-romanos (idx_norom_65)
  - Control 4: Assert analítico de proyecciones sobre M91 y dbbi:
               * idx_rom_26 extrae 26 caracteres exactos de M91 y dbbi
               * idx_norom_pref14 extrae 14 caracteres exactos (ancho del Sad Board)
  - Control 5: Assert analítico de los 6 ciclos de 91 de faed (570 = 6 * 91 + 24, pi(91)=24,
               con testigos "goodesk" en [90:97] y "handy" en [171:176] en (faed + M91) mod 26)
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
assert payload_91[21:27] == "YOUWON"

pref21 = payload_91[:21]
youwon = payload_91[21:27]
tail64 = payload_91[27:]

ROMAN = {'I', 'V', 'X', 'L', 'C', 'D', 'M'}
ROMAN_VALS = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}

# Control 3: Partición Romana 7 + 0 + 19 = 26
idx_rom_pref7_0based = [i for i, c in enumerate(pref21) if c in ROMAN]
idx_rom_pref7_1based = [i + 1 for i in idx_rom_pref7_0based]
idx_norom_pref14 = [i for i, c in enumerate(pref21) if c not in ROMAN]

assert idx_rom_pref7_1based == [1, 4, 7, 9, 14, 17, 21]
letras_pref7 = "".join(pref21[i] for i in idx_rom_pref7_0based)
assert letras_pref7 == "VIDIVMC"
assert "".join(pref21[i - 1] for i in [1, 4, 21]) == "VIC"
assert "".join(pref21[i - 1] for i in [1, 4, 7, 9]) == "VIDI"
assert "".join(pref21[i - 1] for i in [7, 9, 14, 17]) == "DIVM"
assert sum(ROMAN_VALS[c] for c in "DIVM") == 1506
assert len(idx_norom_pref14) == 14

idx_rom_youwon = [i for i, c in enumerate(youwon) if c in ROMAN]
assert len(idx_rom_youwon) == 0

idx_rom_tail19 = [i for i, c in enumerate(tail64) if c in ROMAN]
idx_norom_tail45 = [i for i, c in enumerate(tail64) if c not in ROMAN]
assert len(idx_rom_tail19) == 19
assert len(idx_norom_tail45) == 45
assert 19 + 45 == 64

idx_rom_26 = [i for i, c in enumerate(payload_91) if c in ROMAN]
idx_norom_65 = [i for i, c in enumerate(payload_91) if c not in ROMAN]
assert len(idx_rom_26) == 26
assert len(idx_norom_65) == 65
assert 26 + 65 == 91

print(f"  [CONTROL 3] Partición Romana 7 + 0 + 19 = 26 verificada al 100%:")
print(f"    - prefix_21 (21 chars): 7 romanos == '{letras_pref7}' en 1-based {idx_rom_pref7_1based}")
print(f"      * VIC en [1, 4, 21] | VIDI en [1, 4, 7, 9] | DIVM (suma 1506) en [7, 9, 14, 17]")
print(f"      * 14 caracteres no-romanos (exacto ancho 14 del Sad Board)")
print(f"    - YOUWON (6 chars): 0 romanos (100% intacto)")
print(f"    - tail_64 (64 chars): 19 romanos (19B Subcadena A) + 45 no-romanos = 64")
print(f"    - Total payload_91: 26 romanos (26 letras del alfabeto) + 65 no-romanos = 91")

# Control 4: Proyecciones sobre M91 y dbbi
m91_rom26 = "".join(M91_str[i] for i in idx_rom_26)
dbbi_rom26 = "".join(dbbi_str[i] for i in idx_rom_26)
assert len(m91_rom26) == 26
assert len(dbbi_rom26) == 26

m91_pref14 = "".join(M91_str[i] for i in idx_norom_pref14)
dbbi_pref14 = "".join(dbbi_str[i] for i in idx_norom_pref14)
assert len(m91_pref14) == 14
assert len(dbbi_pref14) == 14

print(f"  [CONTROL 4] Proyecciones posicionales verificadas al 100%:")
print(f"    - M91 proyectado en idx_rom_26:   '{m91_rom26}' (26 caracteres)")
print(f"    - dbbi proyectado en idx_rom_26:  '{dbbi_rom26}' (26 caracteres)")
print(f"    - M91 proyectado en pref_norom14: '{m91_pref14}' (14 caracteres)")
print(f"    - dbbi proyectado en pref_norom14:'{dbbi_pref14}' (14 caracteres)")

# Control 5: Assert analítico de los 6 ciclos de 91 de faed
assert len(faed_str) == 570
assert 570 == 6 * 91 + 24
# 24 coincide exactamente con pi(91) = 24
faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))
assert len(faed_yang) == 570
assert faed_yang[90:97] == "goodesk"
assert faed_yang[171:176] == "handy"
print(f"  [CONTROL 5] 6 Ciclos de 91 de faed verificados al 100%:")
print(f"    - 570 = 6 * 91 + 24 (residuo 24 = pi(91) celdas primas)")
print(f"    - Testigo 'goodesk' en [90:97] y 'handy' en [171:176]")

# Control 6: Verificación estructural de los 3 candados auténticos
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
print("2. CONSTRUCCIÓN DE CANDIDATOS: MÁSCARAS ROMANAS, SUSTITUCIÓN Y RECETA CÓSMICA")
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

# --- (A) Proyección de las Máscaras Posicionales Romanas ---
print("  [A] Construyendo proyecciones de las máscaras romanas sobre M91, dbbi y faed...")

masks_91 = [
    ("rom_26", idx_rom_26),
    ("norom_65", idx_norom_65),
    ("rom_pref7", idx_rom_pref7_0based),
    ("norom_pref14", idx_norom_pref14),
    ("rom_tail19", [i + 27 for i in idx_rom_tail19]),
    ("norom_tail45", [i + 27 for i in idx_norom_tail45]),
]

streams_91 = [
    ("M91", M91_str),
    ("M91_upper", M91_str.upper()),
    ("dbbi", dbbi_str),
    ("dbbi_1_9", "".join(str(ord(c) - ord('a') + 1) for c in dbbi_str)),
    ("dbbi_0_8", "".join(str(ord(c) - ord('a')) for c in dbbi_str)),
]

for k in range(6):
    streams_91.append((f"faed_{k}", faed_str[k * 91:(k + 1) * 91]))
    streams_91.append((f"faed_yang_{k}", faed_yang[k * 91:(k + 1) * 91]))

for s_name, s_val in streams_91:
    for m_name, m_idx in masks_91:
        extracted = "".join(s_val[i] for i in m_idx)
        registrar(extracted)
        registrar(extracted.upper())
        registrar(extracted.lower())

# --- (B) Sustitución Monoalfabética inducida por la Biyección de 26 Romanos ---
print("  [B] Construyendo alfabetos y sustituciones monoalfabéticas...")

seen = set()
perm_alpha = []
for c in m91_rom26.upper():
    if c not in seen and 'A' <= c <= 'Z':
        seen.add(c)
        perm_alpha.append(c)
for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    if c not in seen:
        seen.add(c)
        perm_alpha.append(c)

sub_map = {chr(ord('A') + i): perm_alpha[i] for i in range(26)}
inv_sub_map = {perm_alpha[i]: chr(ord('A') + i) for i in range(26)}

for target in [tail64, pref21, payload_91, "".join(pref21[i] for i in idx_norom_pref14)]:
    t1 = "".join(sub_map.get(c, c) for c in target)
    t2 = "".join(inv_sub_map.get(c, c) for c in target)
    registrar(t1)
    registrar(t1.lower())
    registrar(t2)
    registrar(t2.lower())

# --- (C) Cruces con VIDI, VIDIVICI, VENIVIDIVICI, VIDIVMC, DIVM, VIC, DESK, GOODESK, HANDY, YOUWON ---
print("  [C] Construyendo cruces con firmas latinas y Receta Cósmica...")

keywords = [
    "VIDI", "VIDIVICI", "VENIVIDIVICI", "VIDIVMC", "DIVM", "1506",
    "VIC", "104", "CIV", "DESK", "GOODESK", "HANDY", "YOUWON",
    "vidi", "vidivici", "venividivici", "vidivmc", "divm",
]

for kw in keywords:
    registrar(kw)
    registrar(f"{kw}\nenter")
    registrar(f"thispassword\n{kw}")

for kw1 in ["VIDI", "VIDIVMC", "DIVM", "VIC", "CIV"]:
    for kw2 in ["DESK", "GOODESK", "HANDY", "YOUWON", "104", "1506"]:
        registrar(f"{kw1}{kw2}")
        registrar(f"{kw1}_{kw2}")
        registrar(f"{kw1}·{kw2}")

# Integración en Receta Cósmica
p1_opts = ["yellowblueprimes", "VIDIVMC", "VIDI", "DIVM", "1506", "1665", "479484", "16203154"]
p2_opts = ["matrixsumlist", "6108766549978798108108736759668", "CIV"]
p3_opts = ["ciaobellao", "lastwordsbeforearchichoice"]
p4_opts = ["yinyang", "VIDIVMC", "VIDI", "GOODESK", "HANDY", "DESK", "104", "42"]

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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.65)")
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
    "paso": "4.65",
    "descripcion": "Criptoanálisis de Máscaras Posicionales Romanas (7+0+19=26), VIDIVMC, 14 No-Romanos y Proyecciones",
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

output_path = BASE_DIR / "paso_4_65_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados_json, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
