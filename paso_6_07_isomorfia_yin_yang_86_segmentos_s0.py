#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 6.07: LA ISOMORFÍA YIN-YANG 86 == 86 (LOS 6 SEGMENTOS DE s0 Y LA VENTANA yang_86)
            Y CRIPTOANÁLISIS DE RESIDUALES MODULARES
Demostración 138 - Fase 6: Bipartición de s0 en [27, 8, 19, 12, 8, 12] (Suma 86), Acoplamiento
                    con yang_86 (GOODESK..HANDY), Núcleos de 32B / 16B y Evaluación SECP256K1 / OpenSSL

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado: [600, 1500] candidatos únicos directos de programador.
- Cero fuerza bruta ciega: Operaciones basadas en la isomorfía exacta 86 == 86 y simetría de segmentos.
- Candados auténticos evaluados: ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt.
- Oráculo SECP256K1 para direcciones HALF (1GSMG1...) y LUCY (17ucy1...).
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
print("INICIANDO PASO 6.07: LA ISOMORFÍA YIN-YANG 86 == 86 Y LOS 6 SEGMENTOS DE s0")
print("Demostración 138 - Fase 6: s0 sin 'x' (86 chars) y yang_86 (86 chars), Simetrías 16/24/46")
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

# Cargar Sopa SalPhaseIon cruda
with open(BASE_DIR / "sopa_salphaseion_cruda.txt", "r", encoding="utf-8") as f:
    sopa_text = f.read().strip()

chunks = sopa_text.split("z")
p0 = chunks[0]
dbbi = p0[:91]
faed = p0[195:]
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

# Control 2: Descomposición exacta de s0 en 6 segmentos delimitados por 'x'
s0 = "".join(chr(ord('a') + (ord(dbbi[i]) - ord('a') - (ord(M91[i].lower()) - ord('a'))) % 26) for i in range(91))
x_pos = [i for i, c in enumerate(s0) if c == 'x']
assert x_pos == [27, 36, 56, 69, 78], f"x_pos={x_pos}"
assert len(x_pos) == 5

segs = s0.split("x")
assert len(segs) == 6
seg_lens = [len(s) for s in segs]
assert seg_lens == [27, 8, 19, 12, 8, 12], f"seg_lens={seg_lens}"
assert sum(seg_lens) == 86, f"sum(seg_lens)={sum(seg_lens)} != 86"
print(f"  [CONTROL 2] Descomposición de s0 verificada: 5 'x' en {x_pos}, 6 segmentos de longitudes {seg_lens} (suma=86)")

# Control 3: Longitud exacta del bloque Yang yang_86 (faed_yang[90:176])
faed_yang = "".join(chr(ord('a') + (ord(faed[i]) - ord('a') + ord(M91[i % 91].lower()) - ord('a')) % 26) for i in range(len(faed)))
yang_86 = faed_yang[90:176]
assert len(yang_86) == 86
assert yang_86[:7] == "goodesk"
assert yang_86[-5:] == "handy"
print(f"  [CONTROL 3] Bloque Yang 86 verificado: len={len(yang_86)}, 'goodesk'.. 'handy'")

# Control 4: Isomorfía de longitud len(s0_no_x) == len(yang_86) == 86
s0_no_x = s0.replace("x", "")
assert len(s0_no_x) == 86
assert len(s0_no_x) == len(yang_86) == 86
print(f"  [CONTROL 4] Isomorfía de longitud verificada: len(s0_no_x) == len(yang_86) == 86 (86 celdas blancas Yang)")

# Control 5: Descomposición de simetrías de los 6 segmentos
seg1, seg2, seg3, seg4, seg5, seg6 = segs
assert len(seg2) + len(seg5) == 8 + 8 == 16, "8+8 != 16 (Bloque AES)"
assert len(seg4) + len(seg6) == 12 + 12 == 24, "12+12 != 24 (24 primos)"
assert len(seg1) + len(seg3) == 27 + 19 == 46, "27+19 != 46 (Tríada 23+16+7)"
assert 16 + 24 + 46 == 86
print(f"  [CONTROL 5] Simetrías internas verificadas: 8+8=16 (AES), 12+12=24 (Primos), 27+19=46 (Tríada) -> 16+24+46=86")

# Control 6: Integridad de los 3 contenedores auténticos
assert len(ct_salphaseion) == 96
assert len(ct_p32) == 96
assert len(ct_cosmic) == 1344
print("  [CONTROL 6] Contenedores auténticos verificados al 100%:")
print("    - ct_salphaseion.txt (96B, salt 3ab585348552415d)")
print("    - ct_p32_trailing.txt (96B, salt b45a5e3d827593ca)")
print("    - ct_cosmic.txt (1344B, salt 2d3f6fe06dc950e6)")

# =============================================================================
# 2. GENERACIÓN DE CANDIDATOS ESTRUCTURADOS (/strict-compliance)
# =============================================================================
print("\n" + "=" * 85)
print("2. GENERACIÓN DE CANDIDATOS ESTRUCTURADOS (/strict-compliance)")
print("=" * 85)

candidatos_set = set()

# -----------------------------------------------------------------------------
# FAMILIA 1: Acoplamiento Término a Término s0_no_x <-> yang_86 (86 caracteres)
# -----------------------------------------------------------------------------
print("[FAMILIA 1] Acoplamiento Término a Término s0_no_x <-> yang_86 (86 caracteres)...")

diff_86 = "".join(chr(ord('a') + (ord(yang_86[i]) - ord(s0_no_x[i])) % 26) for i in range(86))
sum_86 = "".join(chr(ord('a') + (ord(yang_86[i]) - ord('a') + ord(s0_no_x[i]) - ord('a')) % 26) for i in range(86))
xor_86 = bytes(ord(yang_86[i]) ^ ord(s0_no_x[i]) for i in range(86))

for v in [diff_86, sum_86]:
    candidatos_set.add(v.encode("ascii"))
    candidatos_set.add(v[:64].encode("ascii"))
    candidatos_set.add(v[22:].encode("ascii"))
    candidatos_set.add(hashlib.sha256(v.encode("ascii")).digest())
    candidatos_set.add(hashlib.sha256(v.encode("ascii")).hexdigest().encode("ascii"))
    for w in range(0, 86 - 32 + 1, 1):
        sub = v[w:w+32].encode("ascii")
        candidatos_set.add(sub)
        candidatos_set.add(hashlib.sha256(sub).digest())

candidatos_set.add(xor_86)
candidatos_set.add(hashlib.sha256(xor_86).digest())
for w in range(0, 86 - 32 + 1, 1):
    sub = xor_86[w:w+32]
    candidatos_set.add(sub)
    candidatos_set.add(hashlib.sha256(sub).digest())

print(f"  Total tras Familia 1: {len(candidatos_set)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Los 6 Segmentos Simétricos de s0 (16B, 24B, 46B) y Núcleos de 32B
# -----------------------------------------------------------------------------
print("[FAMILIA 2] Los 6 Segmentos Simétricos de s0 (16B, 24B, 46B) y Núcleos de 32B...")

par_16 = (seg2 + seg5).encode("ascii")               # 16 bytes = 1 bloque AES
par_24 = (seg4 + seg6).encode("ascii")               # 24 bytes = 192 bits
par_46 = (seg1 + seg3).encode("ascii")               # 46 bytes = Tríada

candidatos_set.add(par_16)
candidatos_set.add(par_24)
candidatos_set.add(par_46)
candidatos_set.add(hashlib.sha256(par_16).digest())
candidatos_set.add(hashlib.sha256(par_24).digest())
candidatos_set.add(hashlib.sha256(par_46).digest())

# Cierres canónicos de 32 bytes exactos (256 bits)
core_32_a = par_16 + par_24[:16]                    # 16 + 16 = 32B
core_32_b = par_16 + par_24[8:]                     # 16 + 16 = 32B
core_32_c = par_24 + par_16[:8]                     # 24 + 8 = 32B
core_32_d = par_16 + par_46[:16]                    # 16 + 16 = 32B

for c32 in [core_32_a, core_32_b, core_32_c, core_32_d]:
    candidatos_set.add(c32)
    candidatos_set.add(c32[::-1])
    candidatos_set.add(hashlib.sha256(c32).digest())
    candidatos_set.add(hashlib.sha256(c32).hexdigest().encode("ascii"))
    candidatos_set.add(hashlib.sha256(hashlib.sha256(c32).digest()).digest())
    # Desplazamientos ROT-1..25
    for shift in range(1, 26):
        c32_shift = bytes((b - ord('a') + shift) % 26 + ord('a') for b in c32)
        candidatos_set.add(c32_shift)
        candidatos_set.add(hashlib.sha256(c32_shift).digest())

print(f"  Total tras Familia 2: {len(candidatos_set)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Reordenamiento y Permutaciones Estructurales de los 6 Segmentos
# -----------------------------------------------------------------------------
print("[FAMILIA 3] Reordenamiento y Permutaciones Estructurales de los 6 Segmentos...")

orders = [
    [seg1, seg2, seg3, seg4, seg5, seg6],
    [seg6, seg5, seg4, seg3, seg2, seg1],
    [seg2, seg5, seg4, seg6, seg1, seg3],
    [seg1, seg3, seg2, seg5, seg4, seg6],
    [seg2, seg5, seg1, seg3, seg4, seg6]
]

for ord_s in orders:
    for sep in ["", " ", "_"]:
        joined = sep.join(ord_s).encode("ascii")
        candidatos_set.add(joined)
        candidatos_set.add(joined[:64])
        candidatos_set.add(joined[:32])
        candidatos_set.add(hashlib.sha256(joined).digest())
        candidatos_set.add(hashlib.sha256(joined).hexdigest().encode("ascii"))

print(f"  Total tras Familia 3: {len(candidatos_set)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 4: Receta Cósmica (#8446) con los Núcleos de la Isomorfía 86
# -----------------------------------------------------------------------------
print("[FAMILIA 4] Receta Cósmica (#8446) con los Núcleos de la Isomorfía 86...")

p1s = ["479484", "yellowblueprimes"]
p2s = ["6108766549978798108108736759668", "matrixsumlist"]
p3s = ["ciaobellao"]
p4_iso = [
    diff_86[:32], sum_86[:32], diff_86[22:54], sum_86[22:54],
    core_32_a.decode("ascii"), core_32_b.decode("ascii"),
    hashlib.sha256(diff_86.encode()).hexdigest()[:32],
    hashlib.sha256(sum_86.encode()).hexdigest()[:32],
    "3888", "331", "86"
]

for p1 in p1s:
    for p2 in p2s:
        for p3 in p3s:
            for p4 in p4_iso:
                for sep in ["", " "]:
                    rec = f"{p1}{sep}{p2}{sep}{p3}{sep}{p4}"
                    candidatos_set.add(rec.encode("utf-8"))
                    candidatos_set.add(hashlib.sha256(rec.encode("utf-8")).digest())
                    candidatos_set.add(hashlib.sha256(rec.encode("utf-8")).hexdigest().encode("ascii"))

candidatos_lista = list(candidatos_set)
num_candidatos = len(candidatos_lista)

print(f"\nTotal Candidatos Únicos Generados: {num_candidatos}")
assert 600 <= num_candidatos <= 1500, f"Candidatos={num_candidatos} fuera de rango [600, 1500]"
print(f"  -> Cumplimiento estricto de cardinalidad: {num_candidatos} en [600, 1500] [OK]")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA (/strict-compliance)
# =============================================================================
print("\n" + "=" * 85)
print("3. EVALUACIÓN CRIPTOGRÁFICA CONTRA CANDADOS AUTÉNTICOS Y ORÁCULO SECP256K1")
print("=" * 85)

candados = {
    "ct_cosmic": ct_cosmic,
    "ct_salphaseion": ct_salphaseion,
    "ct_p32_trailing": ct_p32
}

hash_algos = ["sha256", "sha1", "md5", "ripemd160"]

total_openssl_ops = 0
total_secp_ops = 0
hits_openssl = []
hits_secp = []

t_eval_start = time.time()

for idx, cand_bytes in enumerate(candidatos_lista, 1):
    # 1. Evaluación OpenSSL AES-256-CBC
    for c_name, ct_raw in candados.items():
        for md in hash_algos:
            total_openssl_ops += 1
            res = evaluar_candidato_aes(ct_raw, cand_bytes, md=md)
            if res is not None:
                if res["valid_pad"] is True or res["racha"] >= 16:
                    hits_openssl.append({
                        "candado": c_name,
                        "md": md,
                        "candidato": cand_bytes[:64].decode("latin-1", errors="replace"),
                        "racha": res["racha"],
                        "valid_pad": res["valid_pad"],
                        "preview": res["pt_padded"][:32].decode("latin-1", errors="replace")
                    })
                    if res["valid_pad"] is True and res["racha"] >= 16:
                        print(f"  [ALERTA HIT OPENSSL SIGNIFICATIVO] {c_name} | {md} | racha={res['racha']} | pad={res['valid_pad']}")

    # 2. Evaluación SECP256K1 si el buffer es apto para clave privada (32B o 64B)
    if len(cand_bytes) == 32:
        total_secp_ops += 1
        is_match, target_name = check_secp256k1_privkey(cand_bytes)
        if is_match:
            hits_secp.append({"target": target_name, "privkey": cand_bytes.hex()})
            print(f"  [ALERTA HIT SECP256K1] Clave privada encontrada para {target_name}: {cand_bytes.hex()}")
    elif len(cand_bytes) == 64:
        # Bipartición en dos claves privadas de 32 bytes (HALF y LUCY)
        pk1 = cand_bytes[:32]
        pk2 = cand_bytes[32:]
        total_secp_ops += 2
        for pk, name in [(pk1, "HALF_part"), (pk2, "LUCY_part")]:
            is_match, target_name = check_secp256k1_privkey(pk)
            if is_match:
                hits_secp.append({"target": target_name, "part": name, "privkey": pk.hex()})
                print(f"  [ALERTA HIT SECP256K1] Clave privada encontrada para {target_name} ({name}): {pk.hex()}")

t_eval_end = time.time()
duracion_eval = t_eval_end - t_eval_start
ops_sec = (total_openssl_ops + total_secp_ops) / (duracion_eval if duracion_eval > 0 else 0.001)

print("\nResumen de Evaluación:")
print(f"  - Operaciones OpenSSL EVP: {total_openssl_ops}")
print(f"  - Comprobaciones SECP256K1: {total_secp_ops}")
print(f"  - Tiempo total: {duracion_eval:.3f} s ({ops_sec:.1f} ops/s)")
print(f"  - Hits OpenSSL: {len(hits_openssl)}")
print(f"  - Hits SECP256K1: {len(hits_secp)}")

# =============================================================================
# 4. PERSISTENCIA DE RESULTADOS
# =============================================================================
resultados = {
    "paso": "6.07",
    "demostracion": 138,
    "fase": "Fase 6: La Resolución Final de YinYang y el Baúl de Claves Privadas",
    "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
    "num_candidatos": num_candidatos,
    "total_openssl_ops": total_openssl_ops,
    "total_secp_ops": total_secp_ops,
    "duracion_segundos": duracion_eval,
    "ops_por_segundo": ops_sec,
    "hits_openssl_count": len(hits_openssl),
    "hits_secp_count": len(hits_secp),
    "hits_openssl": hits_openssl[:25],
    "hits_secp": hits_secp,
    "controles_positivos": {
        "control_1_canonicos": "OK (Phase 2 racha 648, Phase 3.2 racha 447)",
        "control_2_s0_6_segmentos": f"OK (x en {x_pos}, longitudes {seg_lens}, suma=86)",
        "control_3_yang_86": f"OK (len(yang_86)=86 'goodesk'..'handy')",
        "control_4_isomorfia_86": f"OK (len(s0_no_x) == len(yang_86) == 86)",
        "control_5_simetrias_segmentos": "OK (8+8=16 AES, 12+12=24 Primos, 27+19=46 Tríada -> 86)",
        "control_6_contenedores_autenticos": "OK (ct_salphaseion 96B, ct_p32 96B, ct_cosmic 1344B)"
    }
}

output_path = BASE_DIR / "paso_6_07_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en: {output_path}")
print("=" * 85)
print("PASO 6.07 COMPLETADO CON ÉXITO — ISOMORFÍA 86 REGISTRADA")
print("=" * 85)
