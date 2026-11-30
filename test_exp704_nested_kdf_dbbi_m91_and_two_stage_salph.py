#!/usr/bin/env python3
"""
Experimento 704 — KDF Anidado dbbi/M91 y Cadena Dual SHA-256 (salph_inner):
1. Cruce algebraico sistemático M91 x dbbi:
   - s0 = (dbbi - M91) mod 26
   - s1 = (M91 - dbbi) mod 26
   - tail64, head48 (culmina en DESK), tail16 (dimensión IV/bloque AES)
2. Doble SHA-256 ('shabef ... shabef anstoo enter'):
   - Hash(candidato) -> AES(salph_inner) -> Hash(salida) -> AES(cosmic/p32_trailing)
   - PBKDF2(candidato, salt_blob, iter in [1, 14, 91, 196, 1000, 2048])
3. Evaluación contra oráculo elíptico SECP256K1 (1GSMG1... y 17ucy1...) y candados AES.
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
ct_cosmic = (BASE_DIR / "ct_cosmic.txt").read_bytes()

# Cargar bloques
with open(BASE_DIR / "bloques_salphaseion.json", "r") as f:
    soup_data = json.load(f)

dbbi = soup_data["dbbi"]
abba1 = soup_data["abba1"]

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
tail64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
head48 = tail64[:48]
tail16 = tail64[48:]

aes_ops = 0
secp_ops = 0

def test_kdf_cand(key_candidate: bytes, label: str):
    global aes_ops, secp_ops
    if not key_candidate:
        return
        
    # Test SECP256K1 si mide 32 bytes
    if len(key_candidate) == 32:
        secp_ops += 1
        is_m, w_id = check_secp256k1_privkey(key_candidate)
        if is_m:
            print(f"\n[!!!] HIT SECP256K1 BILLETERA ENCONTRADA: {w_id} con {label}!")
            
    # Test AES sobre los 3 candados
    for ct_target, name in [(ct_salph, "salphaseion"), (ct_trail, "p32_trailing"), (ct_cosmic, "cosmic")]:
        for md_mode in ["sha256", "md5"]:
            aes_ops += 1
            res = evaluar_candidato_aes(ct_target, key_candidate, md=md_mode)
            if res and (res.get("es_valido_pkcs7") or res.get("racha", 0) >= 16):
                print(f"\n[!] HIT AES en {name} ({md_mode}) con {label}: racha={res['racha']}, val={res['es_valido_pkcs7']}")

# ==============================================================================
# FRENTE 1: DERIVACIONES DIRECTAS Y HASHES DE TAIL64, HEAD48, TAIL16 Y S0
# ==============================================================================
print("\n" + "="*70)
print("FRENTE 1: TAIL64, HEAD48, TAIL16 Y SUSTRACCIÓN M91/DBBI")
print("="*70)

# Calcular s0 y s1 completos
s0_chars = []
s1_chars = []
for k in range(91):
    v_dbbi = ord(dbbi[k]) - ord('a')
    v_m91 = ord(M91[k]) - ord('A')
    s0_chars.append(chr(ord('A') + ((v_dbbi - v_m91) % 26)))
    s1_chars.append(chr(ord('A') + ((v_m91 - v_dbbi) % 26)))

s0 = "".join(s0_chars)
s1 = "".join(s1_chars)

base_strings = [
    tail64,
    head48,
    tail16,
    s0,
    s1,
    M91,
    dbbi,
    "DESK",
    "YOUWON",
    "DFUNDSTOLIVE",
    "YOUWONDESK",
    "DESKUOB",
]

for s in base_strings:
    b = s.encode('utf-8')
    h256 = hashlib.sha256(b).digest()
    h256_hex = hashlib.sha256(b).hexdigest().encode('ascii')
    h_double = hashlib.sha256(h256).digest()
    
    test_kdf_cand(b, f"raw_{s[:12]}")
    test_kdf_cand(h256, f"sha256_raw_{s[:12]}")
    test_kdf_cand(h256_hex, f"sha256_hex_{s[:12]}")
    test_kdf_cand(h_double, f"double_sha256_{s[:12]}")
    
    # Cruces con 'enter' y 'anstoo'
    for suffix in ["enter", "\n", "anstoo", "shabef"]:
        b_suf = f"{s}{suffix}".encode('utf-8')
        test_kdf_cand(b_suf, f"suf_{s[:8]}_{suffix}")
        test_kdf_cand(hashlib.sha256(b_suf).digest(), f"sha_suf_{s[:8]}_{suffix}")
        test_kdf_cand(hashlib.sha256(b_suf).hexdigest().encode('ascii'), f"shahex_suf_{s[:8]}_{suffix}")

print(f"[+] Frente 1 completado. Total ops AES: {aes_ops}")

# ==============================================================================
# FRENTE 2: PBKDF2 CON ITERACIONES ANATÓMICAS
# ==============================================================================
print("\n" + "="*70)
print("FRENTE 2: PBKDF2 CON ITERACIONES ANATÓMICAS (14, 91, 196, 1000, 2048)")
print("="*70)

# Extraer salts oficiales
salt_salph = ct_salph[8:16]
salt_trail = ct_trail[8:16]

ITERS = [1, 14, 91, 196, 570, 1000, 2048]

for s in [tail64, head48, tail16, s0, M91, "causality", "theseedisplanted"]:
    b = s.encode('utf-8')
    for it in ITERS:
        # PBKDF2 con salt_salph
        key_salph = hashlib.pbkdf2_hmac('sha256', b, salt_salph, it, dklen=32)
        test_kdf_cand(key_salph, f"pbkdf2_salph_it{it}_{s[:8]}")
        
        # PBKDF2 con salt_trail
        key_trail = hashlib.pbkdf2_hmac('sha256', b, salt_trail, it, dklen=32)
        test_kdf_cand(key_trail, f"pbkdf2_trail_it{it}_{s[:8]}")

print(f"\n[+] Total operaciones AES evaluadas: {aes_ops}")
print(f"[+] Total operaciones SECP256K1 evaluadas: {secp_ops}")
print("[+] Ejecución de Exp 704 finalizada exitosamente.")
