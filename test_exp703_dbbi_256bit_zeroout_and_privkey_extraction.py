#!/usr/bin/env python3
"""
Experimento 703 — Desacoplamiento de 256 Bits de DBBI (Zeroing Out y Derivación de Clave Privada):
1. Conversión de dbbi (91 chars, base 9: a..i -> 0..8 y 1..9) a BigInt.
   - Extracción de ventanas de 256 bits (32 bytes): low 256 bits, high 256 bits, big/little endian.
2. Reglas canónicas de Zeroing Out:
   - Zero out de caracteres dominantes ('b', 'e').
   - Zero out en las 24 posiciones primas de dbbi.
   - Zero out basado en la máscara abba1[:91].
   - Zero out de los 7 puntos fijos (FEED, HFD, BEF).
   - Poda de los ~10 caracteres de exceso (91 -> 81 chars, 9^81 ≈ 2^256.7 bits).
3. Evaluación contra oráculo elíptico SECP256K1 (1GSMG1... y 17ucy1...) y candados AES (salph_inner, p32_trailing).
4. Controles positivos: Fase 2 (causality) y Fase 3.2 (jacquefresco).
"""

import os
import sys
import json
import math
import hashlib
import base64
from pathlib import Path
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey

# 1. Controles positivos obligatorios
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_p2["racha"] >= 600, f"Control Fase 2 FAILED: {res_p2}"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
assert res_p32["racha"] >= 400, f"Control Fase 3.2 FAILED: {res_p32}"

print("[+] Controles positivos Fase 2 (racha 600) y Fase 3.2 (racha 400): 100% PASS.")

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()

aes_ops = 0
secp_ops = 0

def test_privkey_32b(key_bytes: bytes, label: str):
    global secp_ops, aes_ops
    if len(key_bytes) != 32:
        return
    secp_ops += 1
    is_m, w_id = check_secp256k1_privkey(key_bytes)
    if is_m:
        print(f"\n[!!!] HIT SECP256K1 BILLETERA ENCONTRADA: {w_id} con {label}!")
        print(f"CLAVE PRIVADA (HEX): {key_bytes.hex()}")
        
    # Evaluar como clave en AES
    for ct_target, name in [(ct_salph, "salphaseion"), (ct_trail, "p32_trailing")]:
        for md_mode in ["sha256", "md5"]:
            aes_ops += 1
            res = evaluar_candidato_aes(ct_target, key_bytes, md=md_mode)
            if res and (res.get("es_valido_pkcs7") or res.get("racha", 0) >= 16):
                print(f"\n[!] HIT AES en {name} ({md_mode}) con {label}: racha={res['racha']}")

# Cargar dbbi y abba1
with open(BASE_DIR / "bloques_salphaseion.json", "r") as f:
    soup_data = json.load(f)

dbbi = soup_data["dbbi"]
abba1 = soup_data["abba1"]
assert len(dbbi) == 91
assert len(abba1) == 104

print(f"[+] dbbi cargado: {len(dbbi)} chars.")
print(f"[+] abba1 cargado: {len(abba1)} chars.")

# ==============================================================================
# FRENTE 1: DBBI BIGINT A 256 BITS DIRECTO
# ==============================================================================
print("\n" + "="*70)
print("FRENTE 1: DBBI BIGINT DIRECTO (BASE 9 -> 256 BITS)")
print("="*70)

for base_conv, label in [(0, "a0_i8"), (1, "a1_i9")]:
    val = 0
    for ch in dbbi:
        d = (ord(ch) - ord('a')) + base_conv
        val = val * 9 + d
        
    # Ventanas de 32 bytes (256 bits)
    # 1. Low 256 bits
    low_256 = val % (1 << 256)
    b_low_be = low_256.to_bytes(32, 'big')
    b_low_le = low_256.to_bytes(32, 'little')
    test_privkey_32b(b_low_be, f"bigint_{label}_low256_be")
    test_privkey_32b(b_low_le, f"bigint_{label}_low256_le")
    
    # 2. High 256 bits
    shift = max(0, val.bit_length() - 256)
    high_256 = (val >> shift) % (1 << 256)
    b_high_be = high_256.to_bytes(32, 'big')
    b_high_le = high_256.to_bytes(32, 'little')
    test_privkey_32b(b_high_be, f"bigint_{label}_high256_be")
    test_privkey_32b(b_high_le, f"bigint_{label}_high256_le")
    
    # 3. Slide por todos los corrimientos de bits (shift = 0..32)
    for s in range(shift + 1):
        mid_256 = (val >> s) % (1 << 256)
        test_privkey_32b(mid_256.to_bytes(32, 'big'), f"bigint_{label}_shift{s}_be")
        test_privkey_32b(mid_256.to_bytes(32, 'little'), f"bigint_{label}_shift{s}_le")

print(f"[+] Frente 1 completado. Total ops SECP256K1: {secp_ops}")

# ==============================================================================
# FRENTE 2: PODA DE LOS ~10 CARACTERES DE EXCESO (91 -> 81 SÍMBOLOS)
# ==============================================================================
print("\n" + "="*70)
print("FRENTE 2: PODA DE 10 CARACTERES EXCEDENTES (81 CARACTERES -> ~256 BITS)")
print("="*70)
# 9^81 = 2^256.76 bits (casi exactamente 256 bits)
# Ventanas deslizantes de 81 caracteres de dbbi (11 ventanas: 0..80, 1..81, ..., 10..90)
for start in range(11):
    slice_81 = dbbi[start : start + 81]
    for base_conv, label in [(0, "a0_i8"), (1, "a1_i9")]:
        val = 0
        for ch in slice_81:
            d = (ord(ch) - ord('a')) + base_conv
            val = val * 9 + d
        b_be = (val % (1 << 256)).to_bytes(32, 'big')
        b_le = (val % (1 << 256)).to_bytes(32, 'little')
        test_privkey_32b(b_be, f"slice81_win{start}_{label}_be")
        test_privkey_32b(b_le, f"slice81_win{start}_{label}_le")

# Poda de 10 caracteres al inicio y final combinados
for k in range(11):
    # k del inicio, 10-k del final
    slice_cut = dbbi[k : 91 - (10 - k)]
    assert len(slice_cut) == 81
    for base_conv, label in [(0, "a0_i8"), (1, "a1_i9")]:
        val = 0
        for ch in slice_cut:
            d = (ord(ch) - ord('a')) + base_conv
            val = val * 9 + d
        b_be = (val % (1 << 256)).to_bytes(32, 'big')
        test_privkey_32b(b_be, f"slice81_split_{k}_{10-k}_{label}")

print(f"[+] Frente 2 completado. Total ops SECP256K1: {secp_ops}")

# ==============================================================================
# FRENTE 3: ZEROING OUT POR MÁSCARAS ESTRUCTURALES
# ==============================================================================
print("\n" + "="*70)
print("FRENTE 3: ZEROING OUT POR MÁSCARAS ESTRUCTURALES")
print("="*70)

# 1. Zero out de caracteres dominantes ('b', 'e')
# Reemplazar 'b' por 0 en la conversión a número
for zero_char in ['b', 'e', 'g', 'i']:
    val = 0
    for ch in dbbi:
        if ch == zero_char:
            d = 0
        else:
            d = (ord(ch) - ord('a')) + 1
        val = val * 9 + d
    test_privkey_32b((val % (1 << 256)).to_bytes(32, 'big'), f"zero_char_{zero_char}_be")
    test_privkey_32b((val % (1 << 256)).to_bytes(32, 'little'), f"zero_char_{zero_char}_le")

# 2. Zero out según abba1 (104 bits, tomar primeros 91 bits)
# abba1: 'a' -> 0, 'b' -> mantener (o viceversa)
for inv in [False, True]:
    val = 0
    for i in range(91):
        ch = dbbi[i]
        bit = abba1[i]
        if (bit == 'a' and not inv) or (bit == 'b' and inv):
            d = 0 # zeroed out
        else:
            d = (ord(ch) - ord('a')) + 1
        val = val * 9 + d
    lbl = "abba1_normal" if not inv else "abba1_inv"
    test_privkey_32b((val % (1 << 256)).to_bytes(32, 'big'), f"zero_{lbl}_be")
    test_privkey_32b((val % (1 << 256)).to_bytes(32, 'little'), f"zero_{lbl}_le")

# 3. Zero out en las posiciones primas (1-based primos <= 91)
def is_p(n):
    if n < 2: return False
    for x in range(2, int(n**0.5) + 1):
        if n % x == 0: return False
    return True

primes_91 = [p for p in range(1, 92) if is_p(p)]
print(f"[+] Total primos <= 91: {len(primes_91)}")

for inv in [False, True]:
    val = 0
    for i in range(1, 92):
        ch = dbbi[i - 1]
        if (i in primes_91 and not inv) or (i not in primes_91 and inv):
            d = 0
        else:
            d = (ord(ch) - ord('a')) + 1
        val = val * 9 + d
    lbl = "primes_zeroed" if not inv else "composites_zeroed"
    test_privkey_32b((val % (1 << 256)).to_bytes(32, 'big'), f"zero_{lbl}_be")
    test_privkey_32b((val % (1 << 256)).to_bytes(32, 'little'), f"zero_{lbl}_le")

print(f"\n[+] Total operaciones AES evaluadas: {aes_ops}")
print(f"[+] Total operaciones SECP256K1 evaluadas: {secp_ops}")
print("[+] Ejecución de Exp 703 finalizada exitosamente.")
