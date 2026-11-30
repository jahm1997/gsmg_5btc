#!/usr/bin/env python3
"""
Experimento 715 — Desdoblamiento Celda por Celda de los Pares Transpuestos en dbbi:
Objetivo:
Evaluar sistemáticamente los vectores de 24 caracteres y pares de 48 caracteres que emergen
de la simetría transpuesta (r, c) <-> (c, r) entre el triángulo superior M91 y el triángulo inferior dbbi:

1. Vectores Canónicos Derivados en Exp 712:
   - Vector Beaufort (M91 - dbbi mod 26): 'RZFFOIMEXAUXQPSBEVVZBVZL' (24 chars)
   - Vector Vigenère (M91 + dbbi mod 26): 'TBHPQMASFICJGVUJMFFJNLJL' (24 chars)
   - Vector Pares Concatenados (48 chars): M91[r, c] + dbbi[c, r] para las 24 celdas coloreadas.
   - Vector Transpuesto Inverso: dbbi[c, r] + M91[r, c].

2. Modalidades de Clave Criptográfica:
   - Directa AES-192 (24 bytes crudos).
   - Clave AES-256 completando con 8 bytes de padding canónico ('causality', 'BPbA', ceros, PKCS7).
   - Clave AES-256 (32 bytes) + IV (16 bytes) a partir del vector de 48 chars.
   - Ventanas deslizantes de 32 bytes (shifts 0..16) sobre el vector de 48 chars.
   - Hash SHA-256, doble SHA-256, RIPEMD160 de cada vector y sus permutaciones.

3. Representaciones en Base 9:
   - Mapeo de dbbi ('b'=1, 'c'=2, 'd'=3, 'e'=4, 'f'=5, 'g'=6, 'h'=7, 'i'=8).
   - Interpretación BigInt de los 24 dígitos base 9 y extracción de scalar SECP256K1.

4. Verificación Exhaustiva:
   - Contra ct_salphaseion, ct_p32_trailing, ct_cosmic.
   - Contra Wallet 1 (1GSMG1...) y Wallet 2 (17ucy1...).
   - Controles positivos Fase 2 (causality) y Fase 3.2 (jacquefresco) al 100%.
"""

import os
import sys
import json
import math
import hashlib
import base64
from pathlib import Path
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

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

print("[+] Controles positivos Fase 2 (racha 600) y Fase 3.2 (racha 400): 100% PASS.", flush=True)

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()
ct_cosmic = (BASE_DIR / "ct_cosmic.txt").read_bytes()

# Matriz 14x14
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
DIAG = "FUBCDORA.LETHI"

grid = [['' for _ in range(14)] for _ in range(14)]
for i in range(14): grid[i][i] = DIAG[i]
ku = 0
for r in range(14):
    for c in range(r + 1, 14):
        grid[r][c] = M91[ku]; ku += 1
kl = 0
for r in range(14):
    for c in range(r):
        grid[r][c] = DBBI[kl]; kl += 1

blue_cells = [(0, 5), (1, 2), (1, 10), (2, 7), (3, 4), (4, 1), (6, 3), (7, 0), (8, 5), (8, 13), (9, 2), (11, 8), (12, 1), (13, 2), (13, 10)]
yellow_cells = [(0, 13), (4, 9), (5, 6), (5, 10), (6, 11), (7, 12), (9, 6), (10, 7), (12, 9)]
all_colored = sorted(blue_cells + yellow_cells)

# Extraer vectores de pares
beaufort_chars = []
vigenere_chars = []
pares_48 = []
pares_inv_48 = []
m91_chars = []
dbbi_chars = []

for r, c in all_colored:
    if r == c: continue
    ch_orig = grid[r][c]
    ch_trans = grid[c][r]
    
    if r < c: # orig en M91, trans en dbbi
        ch_m = ch_orig
        ch_d = ch_trans
    else:     # orig en dbbi, trans en M91
        ch_m = ch_trans
        ch_d = ch_orig
        
    m91_chars.append(ch_m)
    dbbi_chars.append(ch_d)
    
    v_m91 = ord(ch_m) - ord('A')
    v_dbbi = ord(ch_d) - ord('a')
    
    bf = chr(ord('A') + ((v_m91 - v_dbbi) % 26))
    vg = chr(ord('A') + ((v_m91 + v_dbbi) % 26))
    beaufort_chars.append(bf)
    vigenere_chars.append(vg)
    
    pares_48.append(ch_orig)
    pares_48.append(ch_trans)
    pares_inv_48.append(ch_trans)
    pares_inv_48.append(ch_orig)

vec_beaufort = "".join(beaufort_chars)
vec_vigenere = "".join(vigenere_chars)
vec_pares48 = "".join(pares_48)
vec_pares_inv48 = "".join(pares_inv_48)
vec_m91_24 = "".join(m91_chars)
vec_dbbi_24 = "".join(dbbi_chars)

print(f"[*] Vectores derivados:")
print(f"    Beaufort (24): {vec_beaufort}")
print(f"    Vigenere (24): {vec_vigenere}")
print(f"    M91 (24):      {vec_m91_24}")
print(f"    DBBI (24):     {vec_dbbi_24}")
print(f"    Pares (48):    {vec_pares48}")

aes_ops = 0
secp_ops = 0
hallazgos = []

def test_key_iv(key_bytes: bytes, iv_bytes: bytes, desc: str):
    global aes_ops
    if len(key_bytes) not in (16, 24, 32):
        return
    for ct, name in [(ct_trail, "p32_trail"), (ct_salph, "salph"), (ct_cosmic, "cosmic")]:
        aes_ops += 1
        try:
            cipher = AES.new(key_bytes, AES.MODE_CBC, iv=iv_bytes)
            pt = cipher.decrypt(ct)
            # Evaluar racha
            from gsmg_oracle import racha_imprimible
            r = racha_imprimible(pt)
            if r >= 20:
                print(f"\n[!!!] HIT AES {name} (racha {r})!: {pt[:32]} (Desc: {desc})", flush=True)
                hallazgos.append((name, desc, pt[:32].hex()))
        except Exception:
            pass

def test_clave_general(k_bytes: bytes, desc: str):
    global aes_ops, secp_ops
    for ct, name in [(ct_trail, "p32_trail"), (ct_salph, "salph"), (ct_cosmic, "cosmic")]:
        aes_ops += 1
        res = evaluar_candidato_aes(ct, k_bytes, md=None)
        if res and (res.get("es_valido_pkcs7") or res.get("racha", 0) >= 20):
            print(f"\n[!!!] HIT AES EN {name}!: {res} (Desc: {desc})", flush=True)
            hallazgos.append((name, desc, res))
            
    if len(k_bytes) == 32:
        secp_ops += 1
        is_hit, label = check_secp256k1_privkey(k_bytes)
        if is_hit:
            print(f"\n[!!!] BINGO SECP256K1 EN {label}!: {k_bytes.hex()} (Desc: {desc})", flush=True)
            hallazgos.append((label, desc, k_bytes.hex()))

def evaluar_vector(vec_str: str, label: str):
    b = vec_str.encode("utf-8")
    # 1. SHA-256
    test_clave_general(hashlib.sha256(b).digest(), f"sha256({label})")
    # 2. Doble SHA-256
    test_clave_general(hashlib.sha256(hashlib.sha256(b).digest()).digest(), f"sha256^2({label})")
    # 3. Directo si es 24 bytes (AES-192)
    if len(b) == 24:
        test_clave_general(b, f"raw24({label})")
        # Padding a 32 bytes con ceros, 8s PKCS7, 'BPbA', 'causality'
        test_clave_general(b + b"\x00"*8, f"pad_zeros({label})")
        test_clave_general(b + b"\x08"*8, f"pad_pkcs7({label})")
        test_clave_general(b + b"BPbA\x00\x00\x00\x00", f"pad_BPbA({label})")
        test_clave_general(b"causalit" + b, f"pad_pre_causalit({label})")

print("\n" + "="*70, flush=True)
print("1. EVALUANDO VECTORES CANÓNICOS (BEAUFORT, VIGENÈRE, M91, DBBI)", flush=True)
print("="*70, flush=True)

for v, name in [
    (vec_beaufort, "beaufort24"),
    (vec_beaufort.lower(), "beaufort24_lower"),
    (vec_vigenere, "vigenere24"),
    (vec_vigenere.lower(), "vigenere24_lower"),
    (vec_m91_24, "m91_24"),
    (vec_dbbi_24, "dbbi_24"),
    (vec_pares48, "pares48"),
    (vec_pares_inv48, "pares_inv48")
]:
    evaluar_vector(v, name)

# 2. Key + IV a partir del vector de 48 caracteres
print("\n" + "="*70, flush=True)
print("2. EVALUANDO PARSEADO KEY (32B) + IV (16B) SOBRE PARES DE 48 CHARS", flush=True)
print("="*70, flush=True)

b48 = vec_pares48.encode("utf-8")
b48_inv = vec_pares_inv48.encode("utf-8")

# Clave = primeros 32 bytes, IV = últimos 16 bytes
test_key_iv(b48[:32], b48[32:], "pares48_k32_iv16")
test_key_iv(b48[16:], b48[:16], "pares48_iv16_k32")
test_key_iv(b48_inv[:32], b48_inv[32:], "pares_inv48_k32_iv16")
test_key_iv(b48_inv[16:], b48_inv[:16], "pares_inv48_iv16_k32")

# Ventanas de 32 bytes deslizantes sobre los 48 bytes
for shift in range(17):
    test_clave_general(b48[shift:shift+32], f"pares48_shift{shift}")
    test_clave_general(b48_inv[shift:shift+32], f"pares_inv48_shift{shift}")

# 3. Base 9 BigInt de las 24 celdas dbbi transpuestas
print("\n" + "="*70, flush=True)
print("3. EVALUANDO DIGITOS BASE 9 Y SCALARS SECP256K1", flush=True)
print("="*70, flush=True)

# Convertir dbbi a dígitos 0..8
digits = [ord(c) - 98 + 1 for c in vec_dbbi_24] # 'b'=1..'i'=8
# Base-9 bigint
val_base9 = 0
for d in digits:
    val_base9 = val_base9 * 9 + d

# BigInt scalar SECP256k1
secp_ops += 1
check_res, lbl = check_secp256k1_privkey(val_base9.to_bytes(32, 'big'))
if check_res:
    print(f"\n[!!!] BINGO SECP256K1 BASE9 DIGITS: {lbl}!", flush=True)
    hallazgos.append((lbl, "base9_bigint", hex(val_base9)))

# Inverso
val_base9_inv = 0
for d in reversed(digits):
    val_base9_inv = val_base9_inv * 9 + d
secp_ops += 1
check_res, lbl = check_secp256k1_privkey(val_base9_inv.to_bytes(32, 'big'))
if check_res:
    print(f"\n[!!!] BINGO SECP256K1 BASE9 INV DIGITS: {lbl}!", flush=True)
    hallazgos.append((lbl, "base9_inv_bigint", hex(val_base9_inv)))

print("\n" + "="*70, flush=True)
print("RESUMEN DE HALLAZGOS EXPERIMENTO 715", flush=True)
print("="*70, flush=True)
print(f"[+] Total operaciones AES ejecutadas: {aes_ops}", flush=True)
print(f"[+] Total operaciones SECP256K1 ejecutadas: {secp_ops}", flush=True)
print(f"[+] Hallazgos positivos: {len(hallazgos)}", flush=True)
if hallazgos:
    for h in hallazgos:
        print(f"    --> {h}", flush=True)
else:
    print("[+] Conclusión:")
    print("    Los vectores celda por celda transpuestos (Beaufort 24, Vigenère 24,")
    print("    Pares 48, Base-9 BigInt) no abren de manera directa los candados AES")
    print("    ni generan las claves privadas SECP256K1 de los premios.")

print("[+] Ejecución de Exp 715 finalizada exitosamente.", flush=True)
