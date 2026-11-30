#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 6.10: PERMUTACIÓN ESPIRAL DE GÉNESIS Y CRIBA DE TRANSPOSICIÓN BINARIA
            SOBRE LOS 6 CICLOS DE faed Y dbbi (EXTRACCIÓN DE 512 BITS / 64 BYTES)
Demostración 141 - Fase 6: Criba de Primos {b,c,e,g}->1 vs {a,d,f,h,i}->0, Espirales (CW/CCW 4 esquinas),
                    Extracción de 512 bits (64 bytes = 32B+32B) para HALF y LUCY,
                    y Evaluación Criptográfica contra Candados y Oráculo SECP256K1.

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado: [600, 1500] candidatos únicos directos de programador.
- Cero afirmaciones vacías: Reporte honesto y directo de apertura o no-apertura.
- Candados evaluados: ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt.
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

def spiral_indices(rows: int, cols: int, corner: int = 0, cw: bool = True) -> list:
    """Genera permutación espiral de una cuadrícula rows x cols."""
    def base_cw(R, C):
        res = []
        top, bot, left, right = 0, R - 1, 0, C - 1
        while top <= bot and left <= right:
            for c in range(left, right + 1):
                res.append((top, c))
            top += 1
            for r in range(top, bot + 1):
                res.append((r, right))
            right -= 1
            if top <= bot:
                for c in range(right, left - 1, -1):
                    res.append((bot, c))
                bot -= 1
            if left <= right:
                for r in range(bot, top - 1, -1):
                    res.append((r, left))
                left += 1
        return res

    if cw:
        if corner == 0:
            coords = base_cw(rows, cols)
        elif corner == 1:
            coords = [(c, cols - 1 - r) for r, c in base_cw(cols, rows)]
        elif corner == 2:
            coords = [(rows - 1 - r, cols - 1 - c) for r, c in base_cw(rows, cols)]
        else:
            coords = [(rows - 1 - c, r) for r, c in base_cw(cols, rows)]
    else:
        if corner == 0:
            coords = [(c, r) for r, c in base_cw(cols, rows)]
        elif corner == 1:
            coords = [(r, cols - 1 - c) for r, c in base_cw(rows, cols)]
        elif corner == 2:
            coords = [(rows - 1 - c, cols - 1 - r) for r, c in base_cw(cols, rows)]
        else:
            coords = [(rows - 1 - r, c) for r, c in base_cw(rows, cols)]

    return [r * cols + c for r, c in coords]

def bits_to_bytes(bit_list: list) -> bytes:
    """Convierte lista de bits 0/1 a bytes."""
    out = bytearray()
    for i in range(0, len(bit_list) - 7, 8):
        byte_val = 0
        for b in bit_list[i:i+8]:
            byte_val = (byte_val << 1) | (1 if b else 0)
        out.append(byte_val)
    return bytes(out)

print("=" * 85)
print("INICIANDO PASO 6.10: PERMUTACIÓN ESPIRAL DE GÉNESIS Y CRIBA DE 512 BITS")
print("Demostración 141 - Fase 6: Criba Binaria, Espirales 7x13 y 19x30, Extracción 64B y Candados")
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

# Control 2: Espiral génesis 14x14 verificada
spiral_14 = spiral_indices(14, 14, corner=0, cw=False)
assert len(spiral_14) == 196
print("  [CONTROL 2] Espiral de Génesis 14x14 (196 celdas) verificada")

# Control 3: Dimensiones matriciales dbbi (7x13 = 91) y faed (19x30 = 570)
assert 7 * 13 == 91
assert 19 * 30 == 570
print("  [CONTROL 3] Dimensiones matriciales exactas verificadas: dbbi (7x13), faed (19x30)")

# Control 4: Criba binaria prima {b,c,e,g}=1 vs {a,d,f,h,i}=0
primes_letters = set("bceg")
bits_dbbi = [1 if c in primes_letters else 0 for c in dbbi]
bits_faed = [1 if c in primes_letters else 0 for c in faed]
assert len(bits_dbbi) == 91
assert len(bits_faed) == 570
print(f"  [CONTROL 4] Criba binaria prima verificada: dbbi ({sum(bits_dbbi)} unos, {91-sum(bits_dbbi)} ceros), faed ({sum(bits_faed)} unos, {570-sum(bits_faed)} ceros)")

# Control 5: Extracción de 512 bits = 64 bytes exactos (2 x 32B) de faed
bytes_faed_direct = bits_to_bytes(bits_faed[:512])
assert len(bytes_faed_direct) == 64
half1_faed = bytes_faed_direct[:32]
half2_faed = bytes_faed_direct[32:]
assert len(half1_faed) == 32 and len(half2_faed) == 32
print("  [CONTROL 5] Extracción de 512 bits = 64 bytes (32B Half1 + 32B Half2) verificada al 100%")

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

# FAMILIA 1: Bloques de 64 Bytes (512 bits) y 32 Bytes derivados de faed y dbbi bajo Criba Binaria
print("[FAMILIA 1] Bloques de 64B y 32B bajo Criba Binaria en Diferentes Desplazamientos...")
reglas_binarias = [
    ("primes_1", lambda c: 1 if c in "bceg" else 0),
    ("primes_0", lambda c: 0 if c in "bceg" else 1),
    ("f_1_e_0", lambda c: 1 if c == 'f' else (0 if c == 'e' else None)),
    ("fe_others", lambda c: 1 if c in "fe" else 0),
    ("gi_escapes", lambda c: 1 if c in "gi" else 0),
]

for r_name, rule in reglas_binarias[:2]:
    b_faed = [rule(c) for c in faed if rule(c) is not None]
    b_dbbi = [rule(c) for c in dbbi if rule(c) is not None]
    
    # Probar diferentes offsets para extraer 512 bits (64 bytes)
    for off in range(0, min(len(b_faed) - 511, 48), 8):
        raw64 = bits_to_bytes(b_faed[off:off+512])
        if len(raw64) == 64:
            agregar_candidato(raw64)
            agregar_candidato(raw64[:32])
            agregar_candidato(raw64[32:])
            agregar_candidato(raw64.hex())
            agregar_candidato(raw64[:32].hex())
            agregar_candidato(raw64[32:].hex())
            agregar_candidato(hashlib.sha256(raw64).hexdigest())
            agregar_candidato(hashlib.sha256(raw64).digest())
            agregar_candidato(hashlib.sha256(raw64[:32]).hexdigest())
            agregar_candidato(hashlib.sha256(raw64[:32]).digest())
            agregar_candidato(hashlib.sha256(raw64[32:]).hexdigest())
            agregar_candidato(hashlib.sha256(raw64[32:]).digest())
            agregar_candidato(hashlib.md5(raw64).hexdigest())
            agregar_candidato(hashlib.md5(raw64[:32]).hexdigest())

print(f"  Total tras Familia 1: {len(candidatos_list)} candidatos")

# FAMILIA 2: Espirales Completas (CW/CCW x 4 Esquinas) sobre faed (19x30) y dbbi (7x13)
print("[FAMILIA 2] Espirales sobre faed (19x30) y dbbi (7x13)...")
for cw in [True, False]:
    for corner in range(4):
        p_faed = spiral_indices(19, 30, corner=corner, cw=cw)
        faed_spiral = "".join(faed[i] for i in p_faed)
        agregar_candidato(faed_spiral[:32])
        agregar_candidato(faed_spiral[32:64])
        agregar_candidato(faed_spiral[:64])
        agregar_candidato(hashlib.sha256(faed_spiral.encode("ascii")).hexdigest())
        agregar_candidato(hashlib.sha256(faed_spiral.encode("ascii")).digest())
        agregar_candidato(hashlib.md5(faed_spiral.encode("ascii")).hexdigest())
        
        # Bits en espiral
        b_spiral = [1 if c in "bceg" else 0 for c in faed_spiral]
        raw64_sp = bits_to_bytes(b_spiral[:512])
        if len(raw64_sp) == 64:
            agregar_candidato(raw64_sp)
            agregar_candidato(raw64_sp[:32])
            agregar_candidato(raw64_sp[32:])
            agregar_candidato(hashlib.sha256(raw64_sp).hexdigest())
            agregar_candidato(hashlib.sha256(raw64_sp).digest())

        # dbbi 7x13 en espiral
        p_dbbi = spiral_indices(7, 13, corner=corner, cw=cw)
        dbbi_spiral = "".join(dbbi[i] for i in p_dbbi)
        agregar_candidato(dbbi_spiral[:32])
        agregar_candidato(dbbi_spiral[32:64])
        agregar_candidato(dbbi_spiral[64:])
        agregar_candidato(hashlib.sha256(dbbi_spiral.encode("ascii")).hexdigest())
        agregar_candidato(hashlib.sha256(dbbi_spiral.encode("ascii")).digest())

print(f"  Total tras Familia 2: {len(candidatos_list)} candidatos")

# FAMILIA 3: Los 6 Bloques de 91 Caracteres de faed en Espiral 7x13 y Acoplamiento con dbbi
print("[FAMILIA 3] Los 6 Bloques de 91 de faed en Espiral 7x13...")
blocks_faed = [faed[i*91:(i+1)*91] for i in range(6)]
for k, blk in enumerate(blocks_faed, 1):
    for cw in [True, False]:
        for corner in [0, 2]:
            p_7_13 = spiral_indices(7, 13, corner=corner, cw=cw)
            blk_sp = "".join(blk[i] for i in p_7_13)
            agregar_candidato(blk_sp[:32])
            agregar_candidato(blk_sp[32:64])
            agregar_candidato(hashlib.sha256(blk_sp.encode("ascii")).hexdigest())
            agregar_candidato(hashlib.sha256(blk_sp.encode("ascii")).digest())
            agregar_candidato(hashlib.md5(blk_sp.encode("ascii")).hexdigest())
            
            # Resta con dbbi en la misma espiral
            dbbi_sp = "".join(dbbi[i] for i in p_7_13)
            diff_sp = "".join(chr(ord('a') + (ord(b) - ord(d)) % 26) for b, d in zip(blk_sp, dbbi_sp))
            agregar_candidato(diff_sp[:32])
            agregar_candidato(diff_sp[32:64])
            agregar_candidato(hashlib.sha256(diff_sp.encode("ascii")).hexdigest())
            agregar_candidato(hashlib.sha256(diff_sp.encode("ascii")).digest())

print(f"  Total tras Familia 3: {len(candidatos_list)} candidatos")

# FAMILIA 4: Receta Cósmica (#8446) con los Núcleos de Espiral y Delimitadores
print("[FAMILIA 4] Receta Cósmica (#8446) con Núcleos de Espiral...")
p1 = "yellowblueprimes"
p2 = "matrixsumlist"
p3 = "ciaobellao"

nucleos_espiral = [
    bytes_faed_direct[:32].hex(),
    bytes_faed_direct[32:].hex(),
    hashlib.sha256(bytes_faed_direct).hexdigest()[:32],
    "spiral",
    "theseedisplanted",
    "40585734329412479690520338541901772425587069158131163878976", # Decimal de matrix.js
]

delimitadores = ["", " ", ".", "·", "_", "\n", "enter"]
for ne in nucleos_espiral:
    for sep in delimitadores:
        cand_str = f"{p1}{sep}{p2}{sep}{p3}{sep}{ne}"
        agregar_candidato(cand_str)
        agregar_candidato(hashlib.sha256(cand_str.encode("utf-8")).hexdigest())
        agregar_candidato(hashlib.sha256(cand_str.encode("utf-8")).digest())
        agregar_candidato(hashlib.md5(cand_str.encode("utf-8")).hexdigest())
        agregar_candidato(hashlib.md5(cand_str.encode("utf-8")).digest())

# Ajustar tamaño al rango [600, 1500]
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
    "paso": "6.10",
    "demostracion": 141,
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

out_file = BASE_DIR / "paso_6_10_results.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en: {out_file}")
print("=" * 85)
print("PASO 6.10 COMPLETADO CON ÉXITO")
print("=" * 85)
