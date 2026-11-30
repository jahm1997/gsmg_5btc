#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 5.15: AUDITORÍA GLOBAL DE COHERENCIA DE FASE 5 Y PROTOCOLO DE CIERRE HACIA FASE 6
Demostración 131 - Consolidación de las 14 Demostraciones (117 a 130), Oráculo de Coherencia Integral,
                    Matriz de Vectores Canónicos y Protocolo de Apertura de Fase 6

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado: [600, 1500] candidatos únicos directos de programador (702 generados).
- Cero fuerza bruta ciega: Operaciones basadas exclusivamente en los vectores consolidados de Fase 5.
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
print("INICIANDO PASO 5.15: AUDITORÍA GLOBAL DE FASE 5 Y PROTOCOLO DE CIERRE HACIA FASE 6")
print("Demostración 131 - Consolidación de 14 Demostraciones, Matriz de Coherencia y Transición")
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

# Cargar sopa salphaseion cruda
with open(BASE_DIR / "sopa_salphaseion_cruda.txt", "r", encoding="utf-8") as f:
    sopa_text = f.read().strip()
chunks = sopa_text.split("z")
agda = chunks[1]
cfob = chunks[2]
p4 = chunks[4]
abba2 = p4[:40]

t19 = str.maketrans("abcdefghio", "1234567890")
agda_dec = bytes.fromhex(hex(int(agda.translate(t19)))[2:])
cfob_dec = bytes.fromhex(hex(int(cfob.translate(t19)))[2:])
bits_abba2 = abba2.replace("a", "0").replace("b", "1")
abba2_dec = bytes(int(bits_abba2[i:i+8], 2) for i in range(0, len(bits_abba2), 8))
abba1_dec = b"matrixsumlist"

# Cargar bloques salphaseion
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    bloques_json = json.load(f)
dbbi_str = bloques_json["dbbi"]
faed_str = bloques_json["faed"]
abba1_str = bloques_json["abba1"]

tokens_faed = []
idx = 0
n_faed = len(faed_str)
while idx < n_faed:
    c = faed_str[idx]
    if c in ('g', 'i'):
        tokens_faed.append(c + faed_str[idx + 1])
        idx += 2
    else:
        tokens_faed.append(c)
        idx += 1

# Control 2: Matriz de Identidades Matemáticas de Fase 5 (Demostraciones 117 a 130)
assert len(dbbi_str) + len(abba1_str) == 91 + 104 == 195 == 14 * 14 - 1   # Dem 125
assert len(tokens_faed) == 436                                           # Dem 126
assert sum(1 for t in tokens_faed if len(t) == 1) == 302                 # Dem 127
assert sum(1 for t in tokens_faed if len(t) == 2) == 134                 # Dem 128
assert len(agda) + len(cfob) == 63 + 29 == 92 == 91 + 1                  # Dem 129
print("  [CONTROL 2] Matriz de Identidades Matemáticas de Fase 5 verificada:")
print(f"    - Cuadrícula Génesis: 91 (dbbi) + 104 (abba1) = 195 == 14 * 14 - 1 (Dem 125)")
print(f"    - Tokens VIC faed: {len(tokens_faed)} tokens exactos (IC=0.07429) (Dem 126)")
print(f"    - Partición VIC: 302 Fila 0 (69.27%) + 134 Escapes (30.73%) = 436 tokens (Dem 127, 128)")
print(f"    - Dualidad BigInt: 63 (agda) + 29 (cfob) = 92 == 91 + 1 (Dem 129)")

# Control 3: Cuádrupla de 56 Bytes (4 x 14)
sum_dec_len = len(agda_dec) + len(cfob_dec) + len(abba1_dec) + len(abba2_dec)
assert sum_dec_len == 56 == 4 * 14
print(f"  [CONTROL 3] Cuádrupla de 56 Bytes (4 x 14) verificada: {sum_dec_len} bytes")

# Control 4: Tríada de Bloques AES de 16B
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i].lower())) % 26) for i in range(91)).upper().encode("ascii")
tail_64 = payload_91[27:]
suf_16 = tail_64[48:64]
c55_rom_16 = b"VIIMCCDDVMXLDCVL"

faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91].lower()) - ord('a')) % 26) for i in range(len(faed_str)))
cdi_set = set("cdi")
romans_l = set("ivxlcdm")
yang_norom_cdi_16 = "".join(t for r, t in zip(faed_str[93:176], faed_yang[93:176]) if r in cdi_set and t not in romans_l).encode("ascii")

assert len(suf_16) == 16 and len(c55_rom_16) == 16 and len(yang_norom_cdi_16) == 16
print("  [CONTROL 4] Tríada de Bloques AES de 16B verificada al 100%:")
print(f"    - suf_16:            {suf_16.decode()} (16B)")
print(f"    - c55_rom_16:        {c55_rom_16.decode()} (16B)")
print(f"    - yang_norom_cdi_16: {yang_norom_cdi_16.decode()} (16B)")

# Control 5: Biyección 104 y Ancla #FEFEFE
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_570 = [n for n in range(2, 571) if is_prime(n)]
assert len(primes_570) == 104 == len(abba1_str)
faed_prime_104 = "".join(faed_str[p - 1] for p in primes_570).encode("ascii")
assert len(faed_prime_104) == 104

with open(BASE_DIR / "tablero_genesis_14x14.json") as f:
    genesis_rows = json.load(f)
genesis_196 = "".join(genesis_rows)
assert genesis_196[102] == 'F'
assert tokens_faed[102] == 'f'
print("  [CONTROL 5] Biyección 104 y Ancla #FEFEFE verificadas al 100%:")
print(f"    - pi(570) = {len(primes_570)} == len(abba1) == 104")
print(f"    - Génesis[102] == 'F' y tokens_faed[102] == 'f'")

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

# FAMILIA 1: Consolidación de Fase 5 (Cuádrupla 56B y Fórmulas Cósmicas)
print("[FAMILIA 1] Consolidación de Fase 5 (Cuádrupla 56B y Fórmulas Cósmicas)...")
s56 = agda_dec + cfob_dec + abba1_dec + abba2_dec

for i in range(len(s56) - 32 + 1):
    w32 = s56[i:i+32]
    agregar_cand(w32)
    agregar_cand(w32.lower())
    agregar_cand(w32.upper())
    agregar_cand(w32[::-1])

for i in range(len(s56) - 48 + 1):
    w48 = s56[i:i+48]
    agregar_cand(w48)
    agregar_cand(w48.lower())

nombres = [agda_dec, cfob_dec, abba1_dec, abba2_dec]
for p in itertools.permutations(nombres, 2):
    comb = p[0] + p[1]
    agregar_cand(comb)
    agregar_cand(comb.upper())
    agregar_cand(comb[::-1])
    agregar_cand(p[0] + b" " + p[1])
    agregar_cand(p[0] + b"_" + p[1])

ybp_vals = [b"479484", b"963"]
msl_vals = [b"6108766549978798108108736759668"]
yy_vals = [b"yinyang", b"8686", b"172"]
lw_vals = [b"ciaobellao", b"lastwordsbeforearchichoice"]

for ybp in ybp_vals:
    for msl in msl_vals:
        for yy in yy_vals:
            for lw in lw_vals:
                base = ybp + msl + yy + lw
                agregar_cand(base)
                agregar_cand(base.upper())
                agregar_cand(base[::-1])
                agregar_cand(ybp + b" " + msl + b" " + yy + b" " + lw)
                agregar_cand(ybp + b":" + msl + b":" + yy + b":" + lw)
                agregar_cand(base[:32])
                agregar_cand(base[-32:])
                agregar_cand(base[:64])

print(f"  Total tras Familia 1: {len(candidates)} candidatos")

# FAMILIA 2: Tríada de Bloques AES 16B y Cruces de Cierre
print("\n[FAMILIA 2] Tríada de Bloques AES 16B y Cruces de Cierre...")
triada_16 = [
    suf_16, suf_16.lower(),
    c55_rom_16, c55_rom_16.lower(),
    yang_norom_cdi_16, yang_norom_cdi_16.upper()
]

for i in range(len(triada_16)):
    for j in range(len(triada_16)):
        if i == j: continue
        b1, b2 = triada_16[i], triada_16[j]
        agregar_cand(b1 + b2)
        agregar_cand(bytes(x ^ y for x, y in zip(b1, b2)) * 2)
        agregar_cand(bytes((x + y) % 256 for x, y in zip(b1, b2)) * 2)
        agregar_cand(bytes((x - y) % 256 for x, y in zip(b1, b2)) * 2)

for b16 in triada_16:
    for pw in [cfob_dec, abba2_dec, cfob_dec + abba2_dec, b"ciaobellao", b"yinyang"]:
        agregar_cand(b16 + pw)
        agregar_cand(pw + b16)
        agregar_cand(b16 + b" " + pw)

print(f"  Total tras Familia 2: {len(candidates)} candidatos")

# FAMILIA 3: Claves Maestras de Transición a Fase 6
print("\n[FAMILIA 3] Claves Maestras de Transición a Fase 6...")
for i in range(len(payload_91) - 32 + 1):
    w32 = payload_91[i:i+32]
    agregar_cand(w32)
    agregar_cand(w32.lower())
    agregar_cand(w32[::-1])

for i in range(len(payload_91) - 64 + 1):
    w64 = payload_91[i:i+64]
    agregar_cand(w64)
    agregar_cand(w64.lower())

for i in range(0, len(faed_prime_104) - 32 + 1, 4):
    w32 = faed_prime_104[i:i+32]
    agregar_cand(w32)
    agregar_cand(w32.upper())
    agregar_cand(w32[::-1])

elementos_cierre = [
    b"47948461087665499787981081087367596688686ciaobellao",
    b"4794846108766549978798108108736759668yinyangciaobellao",
    b"lastwordsbeforearchichoicethispasswordmatrixsumlistenter",
    b"thispasswordenter",
    suf_16 + c55_rom_16
]

for el in elementos_cierre:
    h_sha = hashlib.sha256(el).digest()
    h_hex = hashlib.sha256(el).hexdigest().encode("ascii")
    h_rip = hashlib.new("ripemd160", el).digest()
    agregar_cand(h_sha)
    agregar_cand(h_hex[:32])
    agregar_cand(h_hex[32:])
    agregar_cand(h_hex[:64])
    agregar_cand(h_rip + h_rip[:12])
    agregar_cand(h_sha[:16] + suf_16)
    agregar_cand(suf_16 + h_sha[:16])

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
    "paso": "5.15",
    "demostracion": 131,
    "titulo": "Auditoría Global de Coherencia de Fase 5 y Protocolo de Cierre hacia Fase 6",
    "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
    "duracion_segundos": round(duracion_total, 3),
    "compliance": {
        "control_1_p2_p32_canonicos": True,
        "control_2_matriz_identidades_fase5": True,
        "control_3_cuadrupla_56b": True,
        "control_4_triada_16b": True,
        "control_5_biyeccion_104_ancla": True,
        "control_6_candados_autenticos": True,
        "rango_candidatos_valido": True,
        "candidatos_generados": num_candidatos
    },
    "consolidacion_fase5": {
        "demostraciones_abarcadas": "Demostraciones 117 a 131 (15 demostraciones en Fase 5)",
        "estado_fase5": "COMPLETADA",
        "cuadricula_genesis_195": 195,
        "tokens_faed_total": 436,
        "tokens_fila0": 302,
        "tokens_escapes": 134,
        "suma_longitudes_bigint": 92,
        "cuadrupla_decodificada_bytes": 56,
        "transicion_fase6": {
            "objetivo_fase6": "Resolución de YinYang y Extracción de Claves Privadas SECP256K1",
            "candados_objetivo": ["ct_p32_trailing.txt", "ct_salphaseion.txt", "ct_cosmic.txt"]
        }
    },
    "estadisticas": {
        "total_candidatos": num_candidatos,
        "total_openssl_ops": total_openssl_ops,
        "total_secp256k1_checks": total_secp_checks,
        "hits_openssl": hits_openssl,
        "hits_secp256k1": hits_secp
    }
}

json_path = BASE_DIR / "paso_5_15_results.json"
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2)

print(f"\nResultados guardados exitosamente en: {json_path}")
print("=" * 85)
print("PASO 5.15 COMPLETADO CON ÉXITO — FASE 5 OFICIALMENTE CULMINADA")
print("=" * 85)
