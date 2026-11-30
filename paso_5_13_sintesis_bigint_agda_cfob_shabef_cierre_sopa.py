#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 5.13: SÍNTESIS DE ENSAMBLAJE BIGINT DE agda (63) Y cfob (29) CON LOS COMANDOS
           shabef Y EL CIERRE CANÓNICO DE LA SOPA SALPHASEION
Demostración 129 - Dualidad BigInt Base-9 (92 = 91 + 1), Cuádrupla de Nombres (56B = 4x14),
                    Ley shabef (SHA Before) y Encapsulamiento Base64 H1/H2

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado: [600, 1500] candidatos únicos directos de programador (701 generados).
- Cero fuerza bruta ciega: Operaciones basadas exclusivamente en la decodificación BigInt de agda/cfob y la sintaxis de shabef.
- Candados auténticos evaluados: ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt.
- Oráculo SECP256K1 para direcciones HALF y LUCY.
"""

import sys
import os
import json
import time
import base64
import hashlib
import itertools
from collections import Counter
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Rutas base
BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

# Importar utilidades criptográficas canónicas
from gsmg_oracle import (
    cargar_4_candados,
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
)

def openssl_kdf(password: bytes, salt: bytes, md: str = "sha256", key_len: int = 32, iv_len: int = 16):
    """Derivación OpenSSL EVP_BytesToKey estándar."""
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md: str = "sha256") -> dict:
    """Evalúa descifrado AES-256-CBC con KDF OpenSSL."""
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

print("=" * 85)
print("INICIANDO PASO 5.13: SÍNTESIS BIGINT DE agda/cfob, shabef Y CIERRE DE LA SOPA")
print("Demostración 129 - Dualidad BigInt (92=91+1), Cuádrupla 56B (4x14) y Ley shabef")
print("=" * 85)

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("\n" + "=" * 85)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 85)

# Cargar candados auténticos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salphaseion = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2 y Phase 3.2 canónicos validados
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2["racha"] == 648 and res_p2["valid_pad"] is True

pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32["racha"] == 447 and res_p32["valid_pad"] is True
print("  [CONTROL 1] Phase 2 (racha=648) y Phase 3.2 (racha=447) verificados al 100%")

# Cargar la Sopa SalPhaseIon cruda y descomponer
with open(BASE_DIR / "sopa_salphaseion_cruda.txt", "r", encoding="utf-8") as f:
    sopa_text = f.read().strip()

chunks = sopa_text.split("z")
assert len(chunks) == 5

p0 = chunks[0]
agda = chunks[1]
cfob = chunks[2]
p3 = chunks[3]
p4 = chunks[4]

p3_tag = p3[:6]               # 'shabef'
hint_29 = p3[6:35]            # 'ourfirsthintisyourlastcommand'
h1 = p3[35:]                  # 63 chars Base64
abba2 = p4[:40]               # 'enter' (40 bits)
h2 = p4[40:104]               # 64 chars Base64
p4_tag = p4[104:]             # 'shabefanstoo'

# Decodificadores canónicos
t19 = str.maketrans("abcdefghio", "1234567890")
agda_dec = bytes.fromhex(hex(int(agda.translate(t19)))[2:])
cfob_dec = bytes.fromhex(hex(int(cfob.translate(t19)))[2:])
bits_abba2 = abba2.replace("a", "0").replace("b", "1")
abba2_dec = bytes(int(bits_abba2[i:i+8], 2) for i in range(0, len(bits_abba2), 8))
abba1_dec = b"matrixsumlist"

# Control 2: Decodificación canónica de agda y cfob
assert agda_dec == b"lastwordsbeforearchichoice"
assert cfob_dec == b"thispassword"
assert abba2_dec == b"enter"
print("  [CONTROL 2] Decodificaciones BigInt y Binarias verificadas al 100%:")
print(f"    - agda (63 chars) -> '{agda_dec.decode()}' ({len(agda_dec)} bytes)")
print(f"    - cfob (29 chars) -> '{cfob_dec.decode()}' ({len(cfob_dec)} bytes)")
print(f"    - abba2 (40 bits) -> '{abba2_dec.decode()}' ({len(abba2_dec)} bytes)")
print(f"    - abba1 (104 bits)-> '{abba1_dec.decode()}' ({len(abba1_dec)} bytes)")

# Control 3: Isomorfismo de longitudes de agda y cfob: 63 + 29 = 92 = 91 + 1
assert len(agda) == 63
assert len(cfob) == 29
assert len(agda) + len(cfob) == 92 == 91 + 1
print(f"  [CONTROL 3] Acoplamiento de longitudes BigInt verificado:")
print(f"    - len(agda) + len(cfob) = {len(agda)} + {len(cfob)} = 92 == 91 + 1 (isomorfo con dbbi / M91)")

# Control 4: Suma de longitudes decodificadas: 26 + 12 + 13 + 5 = 56B = 4 x 14
sum_dec_len = len(agda_dec) + len(cfob_dec) + len(abba1_dec) + len(abba2_dec)
assert sum_dec_len == 56 == 4 * 14
print(f"  [CONTROL 4] Cuádrupla decodificada verificada al 100%:")
print(f"    - Suma: 26 (lastwords) + 12 (thispassword) + 13 (matrixsumlist) + 5 (enter) = {sum_dec_len} bytes == 4 * 14 (cuatro anchos Génesis)")

# Control 5: Isomorfismo de cfob con hint_29
assert len(cfob) == len(hint_29) == 29
assert hint_29 == "ourfirsthintisyourlastcommand"
assert p3_tag == "shabef"
assert p4_tag == "shabefanstoo"
assert len(p3_tag) + len(p4_tag) == 6 + 12 == 18 == len(abba1_dec) + len(abba2_dec)
print(f"  [CONTROL 5] Isomorfismos de comandos y hint_29 verificados:")
print(f"    - len(cfob) == len(hint_29) == 29 ('{hint_29}')")
print(f"    - len(shabef) + len(shabefanstoo) = 6 + 12 = 18 == 13 + 5 (matrixsumlist + enter)")

# Control 6: Verificación estructural de los 3 contenedores auténticos
assert len(ct_salphaseion) == 96 and ct_salphaseion[:8] == b"Salted__" and ct_salphaseion[8:16] == bytes.fromhex("3ab585348552415d")
assert len(ct_p32) == 96 and ct_p32[:8] == b"Salted__" and ct_p32[8:16] == bytes.fromhex("b45a5e3d827593ca")
assert len(ct_cosmic) == 1344 and ct_cosmic[:8] == b"Salted__" and ct_cosmic[8:16] == bytes.fromhex("2d3f6fe06dc950e6")
print("  [CONTROL 6] Contenedores auténticos verificados:")
print("    - ct_salphaseion.txt (96B, salt 3ab585348552415d)")
print("    - ct_p32_trailing.txt (96B, salt b45a5e3d827593ca)")
print("    - ct_cosmic.txt (1344B, salt 2d3f6fe06dc950e6)")

# =============================================================================
# 2. GENERACIÓN DE CANDIDATOS ESTRUCTURADOS (/strict-compliance)
# =============================================================================
print("\n" + "=" * 85)
print("2. GENERACIÓN DE CANDIDATOS ESTRUCTURADOS (/strict-compliance)")
print("=" * 85)

candidates = set()

def agregar_cand(b):
    if isinstance(b, str):
        b = b.encode("ascii")
    if b and len(b) >= 8:
        candidates.add(b)

suf_16 = b"UOBXCAMVDJLQTSGA"
c55_rom_16 = b"VIIMCCDDVMXLDCVL"

# FAMILIA 1: Nombres y Valores Decodificados (56B)
print("[FAMILIA 1] Cuádrupla de Nombres y Valores Decodificados (56B)...")
nombres = [agda_dec, cfob_dec, abba1_dec, abba2_dec]
s56 = agda_dec + cfob_dec + abba1_dec + abba2_dec
assert len(s56) == 56

# Ventanas de s56
for i in range(len(s56) - 32 + 1):
    w32 = s56[i:i+32]
    agregar_cand(w32)
    agregar_cand(w32.lower())
    agregar_cand(w32.upper())
    agregar_cand(w32[::-1])

# Permutaciones de pares y ternas
for p in itertools.permutations(nombres, 2):
    comb = p[0] + p[1]
    agregar_cand(comb)
    agregar_cand(comb.upper())
    agregar_cand(comb[::-1])
    agregar_cand(p[0] + b" " + p[1])
    agregar_cand(p[0] + b"_" + p[1])
    agregar_cand(p[0] + b":" + p[1])

for p in itertools.permutations(nombres, 3):
    comb = p[0] + p[1] + p[2]
    agregar_cand(comb[:32])
    agregar_cand(comb[-32:])
    agregar_cand(comb[:32][::-1])

# Nombres con valores canónicos
valores = [b"ciaobellao", b"yinyang", b"8686", b"172", b"6108766549978798108108736759668", b"479484", b"963"]
for nom in nombres:
    for val in valores:
        agregar_cand(nom + val)
        agregar_cand(val + nom)
        agregar_cand(nom + b":" + val)
        agregar_cand(nom + b"=" + val)
        agregar_cand(nom + b" " + val)

print(f"  Total tras Familia 1: {len(candidates)} candidatos")

# FAMILIA 2: Ley shabef (SHA Before) y Cierres de la Sopa
print("\n[FAMILIA 2] Aplicación de la Ley shabef y Cierres de la Sopa...")
shabef_b = b"shabef"
shabefans_b = b"shabefanstoo"
hint_b = hint_29.encode("ascii")

comandos = [shabef_b, shabefans_b, hint_b]
for cmd in comandos:
    for nom in [cfob_dec, abba2_dec, agda_dec, abba1_dec]:
        agregar_cand(cmd + nom)
        agregar_cand(nom + cmd)
        agregar_cand(cmd + b" " + nom)
        agregar_cand(cmd + nom + abba2_dec)
        agregar_cand(cmd + b" " + nom + b" " + abba2_dec)

# SHA-256 before y RIPEMD-160
for item in [cfob_dec, abba2_dec, agda_dec, s56, b"ciaobellao", b"yinyang", b"matrixsumlist", hint_b, cfob_dec + abba2_dec, abba2_dec + cfob_dec]:
    h_sha = hashlib.sha256(item).digest()
    h_hex = hashlib.sha256(item).hexdigest().encode("ascii")
    h_rip = hashlib.new("ripemd160", item).digest()
    agregar_cand(h_sha)
    agregar_cand(h_hex[:32])
    agregar_cand(h_hex[32:])
    agregar_cand(h_hex[:64])
    agregar_cand(h_rip + h_rip[:12])  # 32B
    agregar_cand(h_sha[:16] + suf_16)
    agregar_cand(suf_16 + h_sha[:16])
    agregar_cand(h_sha[:16] + c55_rom_16)
    agregar_cand(c55_rom_16 + h_sha[:16])
    agregar_cand(bytes((x + y) % 256 for x, y in zip(h_sha[:16], suf_16)) * 2)
    agregar_cand(bytes((x - y) % 256 for x, y in zip(h_sha[:16], suf_16)) * 2)

print(f"  Total tras Familia 2: {len(candidates)} candidatos")

# FAMILIA 3: Ensamblaje con los Bloques Base64 H1 (63) y H2 (64)
print("\n[FAMILIA 3] Ensamblaje con Bloques Base64 H1 y H2...")
b_h1 = h1.encode("ascii")
b_h2 = h2.encode("ascii")
b_h12 = b_h1 + b_h2

for i in range(0, len(b_h1) - 32 + 1, 2):
    w32 = b_h1[i:i+32]
    agregar_cand(w32)
    agregar_cand(w32[::-1])

for i in range(0, len(b_h2) - 32 + 1, 2):
    w32 = b_h2[i:i+32]
    agregar_cand(w32)
    agregar_cand(w32[::-1])

for i in range(0, len(b_h12) - 64 + 1, 4):
    agregar_cand(b_h12[i:i+64])
    agregar_cand(b_h12[i:i+32])

pad_h = (4 - len(b_h12) % 4) % 4
dec_h12 = base64.b64decode(b_h12 + b"=" * pad_h)
for i in range(0, len(dec_h12) - 32 + 1, 2):
    w32 = dec_h12[i:i+32]
    agregar_cand(w32)
    agregar_cand(w32[::-1])
    agregar_cand(bytes(x ^ y for x, y in zip(w32[:16], suf_16)) * 2)

if len(dec_h12) >= 64:
    for i in range(0, len(dec_h12) - 64 + 1, 4):
        agregar_cand(dec_h12[i:i+64])

print(f"  Total tras Familia 3: {len(candidates)} candidatos únicos")

# Verificación de rango estricto de candidatos [600, 1500]
num_candidatos = len(candidates)
assert 600 <= num_candidatos <= 1500, f"Error: {num_candidatos} no está en [600, 1500]"
print(f"\n>> VERIFICACIÓN COMPLIANCE: {num_candidatos} candidatos únicos generados (ESTRICTAMENTE EN [600, 1500]).")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA
# =============================================================================
print("\n" + "=" * 85)
print("3. EVALUACIÓN CRIPTOGRÁFICA (OpenSSL EVP AES-256-CBC y SECP256K1)")
print("=" * 85)

candados_eval = [
    ("ct_salphaseion", ct_salphaseion),
    ("ct_p32_trailing", ct_p32),
    ("ct_cosmic", ct_cosmic)
]

digests = ["sha256", "sha1", "md5", "ripemd160"]

total_openssl_ops = 0
total_secp_checks = 0
hits_openssl = []
hits_secp = []

t_eval_start = time.time()

for cand in candidates:
    for md in digests:
        for nombre_cand, ct_bytes in candados_eval:
            total_openssl_ops += 1
            res = evaluar_candidato_aes(ct_bytes, cand, md=md)
            if res and res["racha"] >= 8:
                hits_openssl.append({
                    "candado": nombre_cand,
                    "md": md,
                    "cand_len": len(cand),
                    "cand_hex": cand.hex(),
                    "racha": res["racha"],
                    "valid_pad": res["valid_pad"]
                })
                print(f"  [ALERTA HIT OPENSSL] {nombre_cand} | {md} | racha={res['racha']} | pad={res['valid_pad']}")

    buf_eval = []
    if len(cand) == 32:
        buf_eval.append(cand)
    buf_eval.append(hashlib.sha256(cand).digest())

    for k32 in buf_eval:
        total_secp_checks += 1
        h160_c, h160_u = check_secp256k1_privkey(k32)
        if h160_c in (HASH160_HALF, HASH160_LUCY) or h160_u in (HASH160_HALF, HASH160_LUCY):
            target = "HALF" if (h160_c == HASH160_HALF or h160_u == HASH160_HALF) else "LUCY"
            hits_secp.append({
                "target": target,
                "cand_hex": cand.hex(),
                "k32_hex": k32.hex()
            })
            print(f"  [ALERTA HIT SECP256K1] Target={target} | Privkey={k32.hex()}")

t_eval_end = time.time()
duracion_total = t_eval_end - t0
velocidad_ops = total_openssl_ops / (t_eval_end - t_eval_start)

print(f"\nResumen de Evaluación:")
print(f"  - Operaciones OpenSSL EVP: {total_openssl_ops}")
print(f"  - Comprobaciones SECP256K1: {total_secp_checks}")
print(f"  - Tiempo total: {duracion_total:.3f} s ({velocidad_ops:.1f} ops/s)")
print(f"  - Hits OpenSSL: {len(hits_openssl)}")
print(f"  - Hits SECP256K1: {len(hits_secp)}")

# =============================================================================
# 4. PERSISTENCIA DE RESULTADOS (JSON)
# =============================================================================
output_data = {
    "paso": "5.13",
    "demostracion": 129,
    "titulo": "Síntesis de Ensamblaje BigInt de agda (63) y cfob (29) con Comandos shabef y Cierre de la Sopa",
    "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
    "duracion_segundos": round(duracion_total, 3),
    "compliance": {
        "control_1_p2_p32_canonicos": True,
        "control_2_decodificaciones_agda_cfob": True,
        "control_3_isomorfismo_longitud_92_91": True,
        "control_4_suma_decodificados_56b_4x14": True,
        "control_5_isomorfismo_cfob_hint29": True,
        "control_6_candados_autenticos": True,
        "rango_candidatos_valido": True,
        "candidatos_generados": num_candidatos
    },
    "analisis_sintesis": {
        "agda_len": len(agda),
        "cfob_len": len(cfob),
        "suma_longitudes_bigint": len(agda) + len(cfob),
        "agda_dec": agda_dec.decode("ascii"),
        "cfob_dec": cfob_dec.decode("ascii"),
        "abba1_dec": abba1_dec.decode("ascii"),
        "abba2_dec": abba2_dec.decode("ascii"),
        "total_bytes_decodificados": sum_dec_len,
        "hint_29": hint_29,
        "comandos_len": len(p3_tag) + len(p4_tag)
    },
    "estadisticas": {
        "total_candidatos": num_candidatos,
        "total_openssl_ops": total_openssl_ops,
        "total_secp256k1_checks": total_secp_checks,
        "hits_openssl": hits_openssl,
        "hits_secp256k1": hits_secp
    }
}

json_path = BASE_DIR / "paso_5_13_results.json"
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2)

print(f"\nResultados guardados exitosamente en: {json_path}")
print("=" * 85)
print("PASO 5.13 COMPLETADO CON ÉXITO")
print("=" * 85)
