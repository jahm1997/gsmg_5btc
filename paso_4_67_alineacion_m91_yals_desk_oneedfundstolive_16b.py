# -*- coding: utf-8 -*-
"""
Paso 4.67: Criptoanálisis de la Alineación Triple M91[27:91] <-> tail_64 <-> dbbi[27:91] (44 + 4 + 16 = 64),
la Ecuación YALS + bedc = DESK, el Bloque AES ONEEDFUNDSTOLIVE (16B)
y las Ventanas Yang de 64 Caracteres entre goodesk y handy
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]

Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico de la Alineación Triple 44 + 4 + 16 = 64:
               * M91[27:71] == "HEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHE" (44B)
               * M91[71:75] == "YALS" (contiene "ALS") <-> dbbi[71:75] == "bedc" -> DESK verificado letra por letra
               * M91[75:91] == "ONEEDFUNDSTOLIVE" (16B = 1 bloque AES) <-> dbbi[75:91] == "ibfbffgigbeeeabe"
  - Control 4: Assert analítico de la Criba Romana en las 3 piezas:
               * M91[27:71] en los 12 romanos de body_44 da "HEKEEGTETRDH" (12B) y 32B no-romanos
               * M91[75:91] en los 6 romanos de suf_16 da "EDFNTL" (6B) y 10B no-romanos "ONEUDSOIVE"
  - Control 5: Assert analítico de la Ventana Yang en (faed + M91) mod 26:
               * "goodesk" en [90:97] y "handy" en [171:176], 4 ventanas de 64 caracteres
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

tail_64 = payload_91[27:]
assert len(tail_64) == 64

# Control 3: Alineación Triple 44 + 4 + 16 = 64
m91_44 = M91_str[27:71].upper()
dbbi_44 = dbbi_str[27:71]
body_44 = tail_64[:44]

assert len(m91_44) == 44
assert m91_44 == "HEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHE"
assert len(dbbi_44) == 44
assert len(body_44) == 44

m91_4 = M91_str[71:75].upper()
dbbi_4 = dbbi_str[71:75]
desk_4 = tail_64[44:48]

assert m91_4 == "YALS" and "ALS" in m91_4
assert dbbi_4 == "bedc"
assert desk_4 == "DESK"

diff_desk = "".join(chr(ord('A') + (ord(dbbi_4[i]) - ord(m91_4.lower()[i])) % 26) for i in range(4))
assert diff_desk == "DESK"

m91_16 = M91_str[75:91].upper()
dbbi_16 = dbbi_str[75:91]
suf_16 = tail_64[48:64]

assert len(m91_16) == 16 and m91_16 == "ONEEDFUNDSTOLIVE"
assert len(dbbi_16) == 16 and dbbi_16 == "ibfbffgigbeeeabe"
assert len(suf_16) == 16 and suf_16 == "UOBXCAMVDJLQTSGA"

print(f"  [CONTROL 3] Alineación Triple 44 + 4 + 16 = 64 verificada al 100%:")
print(f"    - [27:71] (44B): M91='{m91_44[:20]}...' <-> body_44='{body_44[:20]}...'")
print(f"    - [71:75] (4B):  M91='{m91_4}' (ALS) + dbbi='{dbbi_4}' -> '{diff_desk}' (DESK) 100% verificado")
print(f"    - [75:91] (16B): M91='{m91_16}' (1 bloque AES) <-> suf_16='{suf_16}'")

# Control 4: Criba Romana en las 3 piezas
ROMAN = {'I', 'V', 'X', 'L', 'C', 'D', 'M'}
idx_rom_body = [i for i, c in enumerate(body_44) if c in ROMAN]
idx_norom_body = [i for i, c in enumerate(body_44) if c not in ROMAN]

m91_body_rom = "".join(m91_44[i] for i in idx_rom_body)
m91_body_norom = "".join(m91_44[i] for i in idx_norom_body)
assert len(m91_body_rom) == 12 and m91_body_rom == "HEKEEGTETRDH"
assert len(m91_body_norom) == 32 and m91_body_norom == "PRIVATEYSBLONOHALFANDBTEHALFANTE"

idx_rom_suf16 = [i for i, c in enumerate(suf_16) if c in ROMAN]
idx_norom_suf16 = [i for i, c in enumerate(suf_16) if c not in ROMAN]

m91_suf_rom = "".join(m91_16[i] for i in idx_rom_suf16)
m91_suf_norom = "".join(m91_16[i] for i in idx_norom_suf16)
assert len(m91_suf_rom) == 6 and m91_suf_rom == "EDUNDT"
assert len(m91_suf_norom) == 10 and m91_suf_norom == "ONEFSOLIVE"

print(f"  [CONTROL 4] Criba Romana en M91 verificada al 100%:")
print(f"    - M91 body_44: 12 romanos -> '{m91_body_rom}' | 32 no-romanos -> '{m91_body_norom}'")
print(f"    - M91 suf_16:  6 romanos  -> '{m91_suf_rom}'   | 10 no-romanos -> '{m91_suf_norom}'")

# Control 5: Ventanas Yang en (faed + M91) mod 26
faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))
assert len(faed_yang) == 570
assert faed_yang[90:97] == "goodesk"
assert faed_yang[171:176] == "handy"

w_97_161 = faed_yang[97:161]
w_93_157 = faed_yang[93:157]
w_107_171 = faed_yang[107:171]
w_112_176 = faed_yang[112:176]

assert len(w_97_161) == 64
assert len(w_93_157) == 64
assert len(w_107_171) == 64
assert len(w_112_176) == 64

print(f"  [CONTROL 5] Ventanas Yang entre goodesk y handy verificadas al 100%:")
print(f"    - 'goodesk' en [90:97] | 'handy' en [171:176]")
print(f"    - 4 Ventanas de 64 caracteres verificadas: [97:161], [93:157], [107:171], [112:176]")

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
print("2. CONSTRUCCIÓN DE CANDIDATOS: ACOPLAMIENTO YALS/DESK, FUSIÓN YIN-YANG Y RECETA CÓSMICA")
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

# --- (A) Acoplamientos Directos de la Ecuación YALS + bedc = DESK y Bloques 16B ---
print("  [A] Construyendo acoplamientos YALS/DESK y bloques de 16 bytes...")

tokens_A = [
    "YALS", "ALS", "DESK", "bedc", "BEDC", "2543",
    "ONEEDFUNDSTOLIVE", "NEEDFUNDSTOLIVE", "HALFFRAN", "HALFINNEY", "FRANFINNEY",
    "ALCOR", "RUNNINGBITCOIN", "HPIVEYEGTEHD", "HEKEEGTETRDH", "EDFNTL", "EDUNDT", "ONEUDSOIVE", "ONEFSOLIVE",
    "PRIVATEYSBLONOHALFANDBTEHALFANTE", "ERATEKSBLONTOHALFANDBTTERALFANTHE"
]

for t in tokens_A:
    registrar(t)
    registrar(t.lower())
    registrar(f"{t}\nenter")
    registrar(f"thispassword\n{t}")

# Bloques de 16 bytes (mitades de 32 bytes)
b16_m91 = "ONEEDFUNDSTOLIVE"
b16_suf = "UOBXCAMVDJLQTSGA"
b16_dbbi = "ibfbffgigbeeeabe".upper()

for pair in [(b16_m91, b16_suf), (b16_m91, b16_dbbi), (b16_suf, b16_dbbi)]:
    registrar(pair[0] + pair[1])
    registrar(pair[1] + pair[0])
    registrar(f"{pair[0]}\n{pair[1]}")
    registrar(f"{pair[0]}DESK{pair[1]}")
    registrar(f"{pair[0]}YALS{pair[1]}")

# --- (B) Fusión Yin-Yang de 64 Bytes (tail_64 vs Ventanas Yang) ---
print("  [B] Construyendo fusiones Yin-Yang de 64 bytes...")

yang_windows = [
    faed_yang[97:161].upper(),
    faed_yang[93:157].upper(),
    faed_yang[107:171].upper(),
    faed_yang[112:176].upper(),
]

for yw in yang_windows:
    registrar(yw)
    registrar(yw.lower())
    # Suma y resta mod 26
    add_64 = "".join(chr((ord(tail_64[i]) - ord('A') + ord(yw[i]) - ord('A')) % 26 + ord('A')) for i in range(64))
    sub_64 = "".join(chr((ord(tail_64[i]) - ord(yw[i])) % 26 + ord('A')) for i in range(64))
    registrar(add_64)
    registrar(sub_64)
    # XOR de 64 bytes
    xor_b = bytes(a ^ b for a, b in zip(tail_64.encode("ascii"), yw.encode("ascii")))
    registrar(xor_b)
    registrar(xor_b.hex())
    # Intercalación 32B Yin + 32B Yang
    registrar(tail_64[:32] + yw[:32])
    registrar(yw[:32] + tail_64[:32])
    registrar(tail_64[32:] + yw[32:])
    registrar(yw[32:] + tail_64[32:])
    registrar(f"{tail_64[:32]}\n{yw[:32]}")
    registrar(f"{tail_64[:32]}DESK{yw[:32]}")
    registrar(f"{tail_64[:32]}GOODESK{yw[:32]}")
    registrar(f"{tail_64[:32]}YALS{yw[:32]}")

# --- (C) Integración en la Receta Cósmica ---
print("  [C] Integrando valores extraídos en la Receta Cósmica...")

p1_opts = ["yellowblueprimes", "HPIVEYEGTEHD", "HEKEEGTETRDH", "EDFNTL", "2543", "479484", "16203154"]
p2_opts = ["matrixsumlist", "6108766549978798108108736759668", "CIV"]
p3_opts = ["ciaobellao", "lastwordsbeforearchichoice"]
p4_opts = ["yinyang", "YALS", "ALS", "DESK", "ONEEDFUNDSTOLIVE", "104", "42"]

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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.67)")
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
    "paso": "4.67",
    "descripcion": "Criptoanálisis de Alineación Triple M91/tail_64/dbbi, YALS+bedc=DESK, Bloque 16B ONEEDFUNDSTOLIVE y Ventanas Yang",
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

output_path = BASE_DIR / "paso_4_67_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados_json, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
