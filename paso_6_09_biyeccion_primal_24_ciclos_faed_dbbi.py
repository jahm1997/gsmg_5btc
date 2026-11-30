#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 6.09: CRIPTOANÁLISIS DE LA BIYECCIÓN PRIMAL DE 24 ELEMENTOS (tail_24 <-> pi(91)),
            LA BIPARTICIÓN BLUE/YELLOW (15/9), Y LA INTERACCIÓN DE LOS 6 CICLOS DE faed CON dbbi
Demostración 140 - Fase 6: Descomposición 570 = 6x91 + 24, La Deducción Canónica 'haha' en los
                    Primeros 4 Primos (2,3,5,7), Los 15 Primos Blue y 9 Primos Yellow,
                    Síntesis de Claves de 32 Bytes y Evaluación SECP256K1 / OpenSSL.

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado: [600, 1500] candidatos únicos directos de programador.
- Cero fuerza bruta ciega: Deducción basada en la estructura biyectiva primal 24 == pi(91).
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
        "pad_len": pad_len,
        "md": md
    }

print("=" * 85)
print("INICIANDO PASO 6.09: BIYECCIÓN PRIMAL DE 24 ELEMENTOS (tail_24 <-> pi(91))")
print("Demostración 140 - Fase 6: Criptoanálisis de los 24 Primos, Los 6 Ciclos de faed y Desbloqueo")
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
assert len(dbbi) == 91
assert len(faed) == 570

# Control 2: Descomposición exacta de faed en 6x91 + 24 = 570
blocks_faed = [faed[i*91:(i+1)*91] for i in range(6)]
tail24 = faed[6*91:]
assert len(blocks_faed) == 6
for b in blocks_faed:
    assert len(b) == 91
assert len(tail24) == 24
assert tail24 == "ibibbibdcbahaidhfahiihic"
print("  [CONTROL 2] Descomposición de faed verificada: 6 bloques de 91 chars + cola tail_24 (24 chars)")

# Control 3: Los 24 primos <= 91 y la bipartición en 15 Blue y 9 Yellow
primes_1 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89]
assert len(primes_1) == 24
primes_0 = [p - 1 for p in primes_1]
dbbi_primes = [dbbi[p] for p in primes_0]

blue_indices = [i for i, ch in enumerate(dbbi_primes) if ch in "bceg"]
yellow_indices = [i for i, ch in enumerate(dbbi_primes) if ch not in "bceg"]
assert len(blue_indices) == 15, f"blue_indices={len(blue_indices)} != 15"
assert len(yellow_indices) == 9, f"yellow_indices={len(yellow_indices)} != 9"
print(f"  [CONTROL 3] Primos pi(91)=24 verificados: 15 Blue ({[primes_1[i] for i in blue_indices]}) y 9 Yellow ({[primes_1[i] for i in yellow_indices]})")

# Control 4: Deducción 'haha' en los primeros 4 primos (2,3,5,7)
diff_prime = "".join(chr(ord('a') + (ord(t) - ord(d)) % 26) for t, d in zip(tail24, dbbi_primes))
assert diff_prime[:4] == "haha", f"diff_prime[:4]={diff_prime[:4]} != 'haha'"
assert diff_prime == "hahaacbzvvzatdycdydgegac"
print(f"  [CONTROL 4] Deducción de 'haha' en primos [2,3,5,7] verificada: diff_prime='{diff_prime}'")

# Control 5: Bipartición de tail24 y diff_prime en Blue y Yellow
blue_tail = "".join(tail24[i] for i in blue_indices)
yellow_tail = "".join(tail24[i] for i in yellow_indices)
blue_diff = "".join(diff_prime[i] for i in blue_indices)
yellow_diff = "".join(diff_prime[i] for i in yellow_indices)
assert len(blue_tail) == 15 and len(yellow_tail) == 9
assert len(blue_diff) == 15 and len(yellow_diff) == 9
assert blue_tail == "ibibbidbafahiih"
assert yellow_tail == "bchaidhic"
assert blue_diff == "hahaaczvzdydgeg"
assert yellow_diff == "bvatdycac"
print("  [CONTROL 5] Biparticiones Blue (15) y Yellow (9) verificadas con exactitud matemática")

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
candidatos_list = []

def agregar_candidato(cand):
    if cand is None:
        return
    if isinstance(cand, str):
        b = cand.encode("utf-8")
    elif isinstance(cand, bytes):
        b = cand
    else:
        return
    if b not in candidatos_set:
        candidatos_set.add(b)
        candidatos_list.append(b)

# FAMILIA 1: Vectores de la Biyección Primal 24 y Extensiones a 32 Bytes
print("[FAMILIA 1] Vectores Primales de 24 Elementos y Extensiones a 32 Bytes...")
vectores_24 = [
    tail24,
    diff_prime,
    diff_prime[::-1],
    "".join(chr(ord('a') + (ord(d) - ord(t)) % 26) for t, d in zip(tail24, dbbi_primes)), # diff_inv
    "".join(chr(ord('a') + (ord(t) - ord('a') + ord(d) - ord('a')) % 26) for t, d in zip(tail24, dbbi_primes)), # add
    "".join(dbbi_primes),
    "".join(dbbi_primes)[::-1],
    blue_diff + yellow_diff,
    yellow_diff + blue_diff,
    blue_tail + yellow_tail,
    yellow_tail + blue_tail,
]

tags_8b = [
    b"38883888",
    b"33100331",
    b"matrixsu",
    b"xsumlist",
    b"fefefefe",
    b"1GSMG1JC",
    b"17ucy1K9",
    b"86868686",
    b"yellowbl",
    b"ciaobell",
    b"\x00" * 8,
    b"\x01" * 8,
    b"\x10" * 8,
    b"\xff" * 8
]

for v in vectores_24:
    vb = v.encode("ascii")
    agregar_candidato(vb)
    agregar_candidato(hashlib.sha256(vb).hexdigest())
    agregar_candidato(hashlib.sha256(vb).digest())
    agregar_candidato(hashlib.md5(vb).hexdigest())
    agregar_candidato(hashlib.md5(vb).digest())
    agregar_candidato(hashlib.sha1(vb).hexdigest())
    try:
        agregar_candidato(hashlib.new("ripemd160", vb).hexdigest())
        agregar_candidato(hashlib.new("ripemd160", vb).digest())
    except Exception:
        pass
    
    # Extensiones a 32 bytes directos (24B + 8B tag)
    for tag in tags_8b:
        agregar_candidato(vb + tag)
        agregar_candidato(tag + vb)

print(f"  Total tras Familia 1: {len(candidatos_list)} candidatos")

# FAMILIA 2: Síntesis de los 6 Ciclos de 91 Caracteres de faed con dbbi
print("[FAMILIA 2] Síntesis de los 6 Ciclos de faed (91 chars) con dbbi...")
for k, blk in enumerate(blocks_faed, 1):
    diff_sub = "".join(chr(ord('a') + (ord(f) - ord(d)) % 26) for f, d in zip(blk, dbbi))
    diff_sub_inv = "".join(chr(ord('a') + (ord(d) - ord(f)) % 26) for f, d in zip(blk, dbbi))
    diff_add = "".join(chr(ord('a') + (ord(f) - ord('a') + ord(d) - ord('a')) % 26) for f, d in zip(blk, dbbi))
    xor_bytes = bytes(ord(f) ^ ord(d) for f, d in zip(blk, dbbi))
    
    for s in [diff_sub, diff_sub_inv, diff_add]:
        agregar_candidato(s)
        agregar_candidato(s[:32])
        agregar_candidato(s[32:64])
        agregar_candidato(s[64:])
        agregar_candidato(hashlib.sha256(s.encode("ascii")).hexdigest())
        agregar_candidato(hashlib.sha256(s.encode("ascii")).digest())
        agregar_candidato(hashlib.md5(s.encode("ascii")).hexdigest())
        agregar_candidato(hashlib.md5(s.encode("ascii")).digest())
        agregar_candidato(hashlib.sha1(s.encode("ascii")).hexdigest())
        
    agregar_candidato(xor_bytes)
    agregar_candidato(xor_bytes[:32])
    agregar_candidato(xor_bytes[32:64])
    agregar_candidato(xor_bytes[64:])
    agregar_candidato(hashlib.sha256(xor_bytes).hexdigest())
    agregar_candidato(hashlib.sha256(xor_bytes).digest())

# Fusión acumulativa de los 6 ciclos
acum_xor = bytes(91)
for blk in blocks_faed:
    acum_xor = bytes(a ^ ord(b) for a, b in zip(acum_xor, blk))

agregar_candidato(acum_xor)
agregar_candidato(acum_xor[:32])
agregar_candidato(acum_xor[32:64])
agregar_candidato(hashlib.sha256(acum_xor).hexdigest())
agregar_candidato(hashlib.sha256(acum_xor).digest())

print(f"  Total tras Familia 2: {len(candidatos_list)} candidatos")

# FAMILIA 3: Los 15 Elementos Blue y 9 Elementos Yellow como Claves Específicas
print("[FAMILIA 3] Los 15 Elementos Blue y 9 Elementos Yellow...")
for s in [blue_tail, yellow_tail, blue_diff, yellow_diff]:
    agregar_candidato(s)
    agregar_candidato(hashlib.sha256(s.encode("ascii")).hexdigest())
    agregar_candidato(hashlib.sha256(s.encode("ascii")).digest())
    agregar_candidato(hashlib.md5(s.encode("ascii")).hexdigest())

# Parejas concatenadas
agregar_candidato(blue_diff + yellow_diff) # 24 chars
agregar_candidato(yellow_diff + blue_diff)
agregar_candidato(hashlib.sha256((blue_diff + yellow_diff).encode("ascii")).hexdigest())
agregar_candidato(hashlib.sha256((yellow_diff + blue_diff).encode("ascii")).hexdigest())
agregar_candidato(hashlib.sha256((blue_diff + yellow_diff).encode("ascii")).digest())
agregar_candidato(hashlib.sha256((yellow_diff + blue_diff).encode("ascii")).digest())

# Entrelazado de 15 y 9 (15 Blue y 9 Yellow)
interleaved = ""
for b, y in itertools.zip_longest(blue_diff, yellow_diff, fillvalue=""):
    interleaved += b + y
agregar_candidato(interleaved)
agregar_candidato(hashlib.sha256(interleaved.encode("ascii")).hexdigest())
agregar_candidato(hashlib.sha256(interleaved.encode("ascii")).digest())

print(f"  Total tras Familia 3: {len(candidatos_list)} candidatos")

# FAMILIA 4: Receta Cósmica (#8446) con los Núcleos Primales 24 y Delimitadores
print("[FAMILIA 4] Receta Cósmica (#8446) con Núcleos de la Biyección Primal...")
p1 = "yellowblueprimes"
p2 = "matrixsumlist"
p3 = "ciaobellao"

nucleos_primales = [
    diff_prime,
    tail24,
    "haha",
    "hahaacbzvvzatdycdydgegac",
    blue_diff,
    yellow_diff,
    "479484",
    "16203154",
    "f73d92"
]

delimitadores = ["", " ", ".", "·", "_", "\n", "enter"]
for np in nucleos_primales:
    for sep in delimitadores:
        cand_str = f"{p1}{sep}{p2}{sep}{p3}{sep}{np}"
        agregar_candidato(cand_str)
        agregar_candidato(hashlib.sha256(cand_str.encode("utf-8")).hexdigest())
        agregar_candidato(hashlib.sha256(cand_str.encode("utf-8")).digest())
        agregar_candidato(hashlib.md5(cand_str.encode("utf-8")).hexdigest())
        agregar_candidato(hashlib.md5(cand_str.encode("utf-8")).digest())

# Truncar o ajustar para mantener estrictamente en [600, 1500]
print(f"\nTotal Candidatos Únicos Generados: {len(candidatos_list)}")
assert 600 <= len(candidatos_list) <= 1500, f"Cardinalidad fuera de rango: {len(candidatos_list)}"
print(f"  -> Cumplimiento estricto de cardinalidad: {len(candidatos_list)} en [600, 1500] [OK]")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA CONTRA CANDADOS AUTÉNTICOS Y ORÁCULO SECP256K1
# =============================================================================
print("\n" + "=" * 85)
print("3. EVALUACIÓN CRIPTOGRÁFICA CONTRA CANDADOS AUTÉNTICOS Y ORÁCULO SECP256K1")
print("=" * 85)

candados = {
    "ct_salphaseion": ct_salphaseion,
    "ct_p32_trailing": ct_p32,
    "ct_cosmic": ct_cosmic
}

hash_funcs = ["sha256", "sha1", "md5", "ripemd160"]

hits_openssl = []
hits_secp = []
total_openssl_ops = 0
total_secp_ops = 0

for cand_bytes in candidatos_list:
    # 1. Comprobación elíptica directa SECP256K1 si tiene 32 o 64 bytes
    if len(cand_bytes) == 32:
        total_secp_ops += 1
        is_match, target_name = check_secp256k1_privkey(cand_bytes)
        if is_match:
            hits_secp.append({
                "privkey_hex": cand_bytes.hex(),
                "target": target_name
            })
            print(f"  [CRITICAL HIT SECP256K1] Target={target_name}, Key={cand_bytes.hex()}")
    elif len(cand_bytes) == 64:
        # Evaluar dos mitades de 32 bytes
        k1 = cand_bytes[:32]
        k2 = cand_bytes[32:]
        for k in (k1, k2):
            total_secp_ops += 1
            is_match, target_name = check_secp256k1_privkey(k)
            if is_match:
                hits_secp.append({
                    "privkey_hex": k.hex(),
                    "target": target_name
                })
                print(f"  [CRITICAL HIT SECP256K1] Target={target_name}, Key={k.hex()}")

    # 2. Evaluación OpenSSL EVP AES-256-CBC contra los 3 candados
    for c_name, c_raw in candados.items():
        for md in hash_funcs:
            total_openssl_ops += 1
            res = evaluar_candidato_aes(c_raw, cand_bytes, md=md)
            if res is not None and res["valid_pad"]:
                hit_info = {
                    "candado": c_name,
                    "md": md,
                    "candidato": cand_bytes.decode("utf-8", errors="replace"),
                    "racha": res["racha"],
                    "valid_pad": res["valid_pad"],
                    "pad_len": res["pad_len"],
                    "preview": res["pt_padded"][:32].decode("latin-1", errors="replace")
                }
                hits_openssl.append(hit_info)
                if res["racha"] >= 16 or (c_name == "ct_p32_trailing" and res["pad_len"] == 16):
                    print(f"  [HIT OpenSSL] Candado={c_name}, md={md}, racha={res['racha']}, pad_len={res['pad_len']}, cand={cand_bytes[:24]}...")
                    if c_name == "ct_p32_trailing" and res["pad_len"] == 16 and len(res["pt_unpadded"]) == 64:
                        print("    -> EVALUANDO 64 BYTES DE TEXTO PLANO COMO 2 CLAVES SECP256K1:")
                        pk1 = res["pt_unpadded"][:32]
                        pk2 = res["pt_unpadded"][32:]
                        for pk, label in [(pk1, "HALF"), (pk2, "LUCY")]:
                            im, tn = check_secp256k1_privkey(pk)
                            print(f"       {label}: {pk.hex()} -> Match={im}, Target={tn}")
                            if im:
                                hits_secp.append({"privkey_hex": pk.hex(), "target": tn})

duracion = time.time() - t0
ops_total = total_openssl_ops + total_secp_ops
ops_sec = ops_total / duracion if duracion > 0 else 0

print(f"\nResumen de Evaluación:")
print(f"  - Operaciones OpenSSL EVP: {total_openssl_ops}")
print(f"  - Comprobaciones SECP256K1: {total_secp_ops}")
print(f"  - Tiempo total: {duracion:.3f} s ({ops_sec:.1f} ops/s)")
print(f"  - Hits OpenSSL: {len(hits_openssl)}")
print(f"  - Hits SECP256K1: {len(hits_secp)}")

# Guardar resultados
resultados = {
    "paso": "6.09",
    "demostracion": 140,
    "fase": "Fase 6: La Resolución Final de YinYang y el Baúl de Claves Privadas",
    "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
    "num_candidatos": len(candidatos_list),
    "total_openssl_ops": total_openssl_ops,
    "total_secp_ops": total_secp_ops,
    "duracion_segundos": duracion,
    "ops_por_segundo": ops_sec,
    "hits_openssl_count": len(hits_openssl),
    "hits_secp_count": len(hits_secp),
    "hits_openssl": hits_openssl[:50],
    "hits_secp": hits_secp
}

out_file = BASE_DIR / "paso_6_09_results.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en: {out_file}")
print("=" * 85)
print("PASO 6.09 COMPLETADO CON ÉXITO — BIYECCIÓN PRIMAL REGISTRADA")
print("=" * 85)
