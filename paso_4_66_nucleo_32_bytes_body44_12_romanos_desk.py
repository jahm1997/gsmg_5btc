# -*- coding: utf-8 -*-
"""
Paso 4.66: Criptoanálisis del Núcleo de 32 Bytes de body_44 (core_32_yin = 256 bits),
los 12 Numerales Romanos (XCXDDVMXMLDX), el Equilibrio Taijitu 12=12 (heibefffgifa / sagkpklbedsf)
y la Apertura de Candados Auténticos
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]

Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico de la descomposición romana de tail_64 (44 + 4 + 16 = 64):
               * body_44 = tail_64[0:44]: exactamente 12 numerales romanos ("XCXDDVMXMLDX")
                 y 32 caracteres no-romanos (core_32_yin = "PKWGBNAGJGUNNPABTAFPAAJYZBUWERNY", len=32)
               * DESK = tail_64[44:48]: 1 romano ("D") y 3 no-romanos ("ESK")
               * suf_16 = tail_64[48:64]: 6 romanos ("XCMVDL") y 10 no-romanos ("UOBAJQTSGA")
               * Suma de romanos en tail_64: 12 + 1 + 6 == 19. Suma de no-romanos: 32 + 3 + 10 == 45
  - Control 4: Assert analítico del Equilibrio Taijitu 12 = 12 de Génesis
               (yin_12 = "heibefffgifa", yang_12 = "sagkpklbedsf"), biyectivo con los 12 romanos de body_44
  - Control 5: Assert analítico de las 32 posiciones no-romanas de body_44 (idx_core32_global)
               proyectadas sobre M91, dbbi y faed (produciendo buffers exactos de 32 bytes)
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

ROMAN = {'I', 'V', 'X', 'L', 'C', 'D', 'M'}

# Control 3: Descomposición romana de tail_64 (44 + 4 + 16 = 64)
body_44 = tail_64[:44]
desk = tail_64[44:48]
suf16 = tail_64[48:64]

assert len(body_44) == 44
assert len(desk) == 4 and desk == "DESK"
assert len(suf16) == 16 and suf16 == "UOBXCAMVDJLQTSGA"

rom_body = "".join(c for c in body_44 if c in ROMAN)
core_32_yin = "".join(c for c in body_44 if c not in ROMAN)
assert rom_body == "XCXDDVMXMLDX"
assert len(rom_body) == 12
assert core_32_yin == "PKWGBNAGJGUNNPABTAFPAAJYZBUWERNY"
assert len(core_32_yin) == 32

rom_desk = "".join(c for c in desk if c in ROMAN)
norom_desk = "".join(c for c in desk if c not in ROMAN)
assert rom_desk == "D" and len(rom_desk) == 1
assert norom_desk == "ESK" and len(norom_desk) == 3

rom_suf16 = "".join(c for c in suf16 if c in ROMAN)
norom_suf16 = "".join(c for c in suf16 if c not in ROMAN)
assert rom_suf16 == "XCMVDL" and len(rom_suf16) == 6
assert norom_suf16 == "UOBAJQTSGA" and len(norom_suf16) == 10

assert len(rom_body) + len(rom_desk) + len(rom_suf16) == 19
assert len(core_32_yin) + len(norom_desk) + len(norom_suf16) == 45
assert 19 + 45 == 64

print(f"  [CONTROL 3] Descomposición romana de tail_64 (44 + 4 + 16 = 64) verificada al 100%:")
print(f"    - body_44 (44B): 12 romanos ('{rom_body}') + 32 no-romanos core_32_yin ('{core_32_yin}')")
print(f"    - DESK (4B): 1 romano ('{rom_desk}') + 3 no-romanos ('{norom_desk}')")
print(f"    - suf_16 (16B): 6 romanos ('{rom_suf16}') + 10 no-romanos ('{norom_suf16}')")
print(f"    - Suma total tail_64: 12 + 1 + 6 = 19 romanos | 32 + 3 + 10 = 45 no-romanos (total 64)")

# Control 4: Equilibrio Taijitu 12 = 12 de Génesis
yin_12 = "heibefffgifa"
yang_12 = "sagkpklbedsf"
assert len(yin_12) == 12
assert len(yang_12) == 12
assert len(rom_body) == 12
print(f"  [CONTROL 4] Equilibrio Taijitu 12 = 12 verificado al 100%:")
print(f"    - Triángulo Yin Génesis (12 celdas):  '{yin_12}'")
print(f"    - Triángulo Yang Génesis (12 celdas): '{yang_12}'")
print(f"    - 12 Numerales Romanos de body_44:    '{rom_body}' (biyectivo 12=12)")

# Control 5: Proyección de las 32 posiciones no-romanas de body_44
idx_core32_in_body = [i for i, c in enumerate(body_44) if c not in ROMAN]
idx_core32_global = [i + 27 for i in idx_core32_in_body]
assert len(idx_core32_global) == 32

m91_core32 = "".join(M91_str[i] for i in idx_core32_global)
dbbi_core32 = "".join(dbbi_str[i] for i in idx_core32_global)
assert len(m91_core32) == 32
assert len(dbbi_core32) == 32

print(f"  [CONTROL 5] Proyección de 32 posiciones de body_44 verificada al 100%:")
print(f"    - M91 proyectado (32B):  '{m91_core32}'")
print(f"    - dbbi proyectado (32B): '{dbbi_core32}'")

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
print("2. CONSTRUCCIÓN DE CANDIDATOS: NÚCLEOS 32B, BIYECCIÓN 12=12 Y RECETA CÓSMICA")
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

faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))

# --- (A) Núcleos de 32 Bytes y Biparticiones de 64 Bytes ---
print("  [A] Construyendo núcleos de 32 bytes y biparticiones de 64 bytes...")

cores_32 = [
    ("core_32_yin", core_32_yin),
    ("m91_core32", m91_core32.upper()),
    ("dbbi_core32", dbbi_core32.upper()),
]

for k in range(6):
    f_chunk = faed_str[k * 91:(k + 1) * 91]
    fy_chunk = faed_yang[k * 91:(k + 1) * 91]
    cores_32.append((f"faed_core32_{k}", "".join(f_chunk[i] for i in idx_core32_global).upper()))
    cores_32.append((f"faed_yang_core32_{k}", "".join(fy_chunk[i] for i in idx_core32_global).upper()))

for name, c32 in cores_32:
    registrar(c32)
    registrar(c32.lower())
    registrar(c32.encode("ascii"))
    registrar(c32.encode("ascii")[::-1])  # Little-endian

    # Conversión Base-26 a escalar de 32 bytes
    val_b26 = 0
    for ch in c32.upper():
        if 'A' <= ch <= 'Z':
            val_b26 = val_b26 * 26 + (ord(ch) - ord('A'))
    try:
        b26_bytes = val_b26.to_bytes(32, "big")
        registrar(b26_bytes)
    except Exception:
        pass

# XOR de los 3 núcleos base (32 bytes crudos)
b_core = core_32_yin.encode("ascii")
b_m91 = m91_core32.upper().encode("ascii")
b_dbbi = dbbi_core32.upper().encode("ascii")
xor_32 = bytes(a ^ b ^ c for a, b, c in zip(b_core, b_m91, b_dbbi))
registrar(xor_32)
registrar(xor_32.hex())

# Biparticiones de 64 bytes (HALF + LUCY)
for k in range(3):
    fy_c = cores_32[3 + 2 * k][1]
    registrar(core_32_yin + fy_c)
    registrar(fy_c + core_32_yin)
    registrar(f"{core_32_yin}\n{fy_c}")
    registrar(f"{core_32_yin}\nenter\n{fy_c}")
    registrar(f"{core_32_yin}DESK{fy_c}")

# --- (B) Interacción Biyectiva 12 <-> 12 (rom_12, yin_12, yang_12) ---
print("  [B] Construyendo interacciones modulares 12 <-> 12 y claves Vigenère / Beaufort...")

rom_12 = "XCXDDVMXMLDX"
yin_12_u = yin_12.upper()
yang_12_u = yang_12.upper()

def mod_add12(s1, s2):
    return "".join(chr((ord(s1[i]) - ord('A') + ord(s2[i]) - ord('A')) % 26 + ord('A')) for i in range(12))

def mod_sub12(s1, s2):
    return "".join(chr((ord(s1[i]) - ord(s2[i])) % 26 + ord('A')) for i in range(12))

keys_12 = [
    rom_12, yin_12_u, yang_12_u,
    mod_add12(rom_12, yin_12_u), mod_sub12(rom_12, yin_12_u),
    mod_add12(rom_12, yang_12_u), mod_sub12(rom_12, yang_12_u),
    mod_add12(yin_12_u, yang_12_u), mod_sub12(yin_12_u, yang_12_u),
]

for k12 in keys_12:
    registrar(k12)
    registrar(k12.lower())
    for target in (core_32_yin, suf16, tail_64):
        # Vigenère
        vig = "".join(chr((ord(target[i]) - ord('A') + ord(k12[i % 12]) - ord('A')) % 26 + ord('A')) for i in range(len(target)))
        registrar(vig)
        registrar(vig.lower())
        # Beaufort
        beau = "".join(chr((ord(k12[i % 12]) - ord(target[i])) % 26 + ord('A')) for i in range(len(target)))
        registrar(beau)
        registrar(beau.lower())

# --- (C) Integración con la Receta Cósmica y Directivas de Terminal ---
print("  [C] Integrando núcleo 32B y claves 12B en la Receta Cósmica...")

p1_opts = ["yellowblueprimes", core_32_yin, rom_12, "1665", "479484", "16203154"]
p2_opts = ["matrixsumlist", "6108766549978798108108736759668", "CIV"]
p3_opts = ["ciaobellao", "lastwordsbeforearchichoice"]
p4_opts = ["yinyang", core_32_yin, "DESK", "GOODESK", "104", "42"]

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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.66)")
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
    "paso": "4.66",
    "descripcion": "Criptoanálisis del Núcleo de 32 Bytes de body_44, 12 Romanos, Taijitu 12=12 y Apertura de Candados",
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

output_path = BASE_DIR / "paso_4_66_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados_json, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
