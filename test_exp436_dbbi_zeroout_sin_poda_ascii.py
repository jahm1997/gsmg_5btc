"""
test_exp436_dbbi_zeroout_sin_poda_ascii.py
Experimento 436:
Analisis de 'dbbi' bajo la hipotesis de sustitucion de 0 por simbolos sobre-representados ('b' y 'e'),
SIN podar por texto ASCII imprimible.
"""

import os
import sys
import json
import base64
import hashlib
import random

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r") as f:
    bloques = json.load(f)

# dbbi es string directo en bloques_salphaseion.json
dbbi_raw = bloques["dbbi"]
print(f"dbbi cargado: len = {len(dbbi_raw)}: {dbbi_raw[:30]}...")

# 1. ct_salphaseion.txt (salph_inner)
with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "r") as f:
    ct_salph_b64 = f.read().strip()
ct_salph_raw = base64.b64decode(ct_salph_b64)

# 2. ct_p32_trailing.txt
with open(os.path.join(BASE_DIR, "ct_p32_trailing.txt"), "r") as f:
    ct_p32_b64 = f.read().strip()
ct_p32_raw = base64.b64decode(ct_p32_b64)

print(f"salph_inner raw CT len = {len(ct_salph_raw)} (salt: {ct_salph_raw[8:16].hex()})")
print(f"p32_trailing raw CT len = {len(ct_p32_raw)} (salt: {ct_p32_raw[8:16].hex()})")

# Letra a digito
L2D = {c: str(ord(c) - ord('a') + 1) for c in 'abcdefghi'}

pos_b = [i for i, c in enumerate(dbbi_raw) if c == 'b']
pos_e = [i for i, c in enumerate(dbbi_raw) if c == 'e']
print(f"Posiciones de 'b': {len(pos_b)}")
print(f"Posiciones de 'e': {len(pos_e)}")

PRIMOS_91 = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89}

transformaciones = []

# Base 0: sin ceros
d_base = [L2D[c] for c in dbbi_raw]
transformaciones.append(("dbbi_base_sin_ceros", "".join(d_base)))

# T1: 'b' en primos -> 0
d_t1 = list(d_base)
for i in pos_b:
    if (i + 1) in PRIMOS_91: d_t1[i] = '0'
transformaciones.append(("b_en_primos_a_cero", "".join(d_t1)))

# T2: 'e' en primos -> 0
d_t2 = list(d_base)
for i in pos_e:
    if (i + 1) in PRIMOS_91: d_t2[i] = '0'
transformaciones.append(("e_en_primos_a_cero", "".join(d_t2)))

# T3: 'b' y 'e' en primos -> 0
d_t3 = list(d_base)
for i in pos_b + pos_e:
    if (i + 1) in PRIMOS_91: d_t3[i] = '0'
transformaciones.append(("be_en_primos_a_cero", "".join(d_t3)))

# T4: Alternancia de b (cada segunda b es un cero)
d_t4 = list(d_base)
for idx, p in enumerate(pos_b):
    if idx % 2 == 1: d_t4[p] = '0'
transformaciones.append(("b_alternadas_a_cero", "".join(d_t4)))

# T5: Alternancia de e (cada segunda e es un cero)
d_t5 = list(d_base)
for idx, p in enumerate(pos_e):
    if idx % 2 == 1: d_t5[p] = '0'
transformaciones.append(("e_alternadas_a_cero", "".join(d_t5)))

# T6: Ambas alternadas
d_t6 = list(d_base)
for idx, p in enumerate(pos_b):
    if idx % 2 == 1: d_t6[p] = '0'
for idx, p in enumerate(pos_e):
    if idx % 2 == 1: d_t6[p] = '0'
transformaciones.append(("be_alternadas_frecuencia_normalizada", "".join(d_t6)))

print(f"Total transformaciones estructurales a evaluar: {len(transformaciones)}")

def probar_candidato_en_candados(clave_candidata: bytes, desc: str):
    pases = [
        clave_candidata,
        hashlib.sha256(clave_candidata).digest(),
        hashlib.sha256(clave_candidata).hexdigest().encode(),
        hashlib.sha256(hashlib.sha256(clave_candidata).digest()).digest(),
        hashlib.sha256(hashlib.sha256(clave_candidata).hexdigest().encode()).hexdigest().encode()
    ]
    
    for ct_name, ct_bytes in [("salph_inner", ct_salph_raw), ("p32_trailing", ct_p32_raw)]:
        salt = ct_bytes[8:16]
        ct_enc = ct_bytes[16:]
        for p in pases:
            key, iv = gsmg_oracle.openssl_kdf(p, salt)
            pt = gsmg_oracle.decrypt_aes_cbc_key_iv(ct_enc, key, iv)
            eval_res = gsmg_oracle.evaluate_plaintext(pt)
            if eval_res is not None:
                print(f"[!] HIT EN {ct_name} con {desc}! Resultado: {eval_res}")
                return True
    return False

hits = 0
for name, digits in transformaciones:
    val_int = int(digits)
    bit_len = val_int.bit_length()
    byte_len = (bit_len + 7) // 8
    val_bytes = val_int.to_bytes(byte_len, 'big')
    
    secp_eval = gsmg_oracle.check_secp256k1_matches(val_bytes)
    if secp_eval:
        print(f"[!] HIT SECP256K1 DIRECTO en {name}: {secp_eval}")
        hits += 1
        
    hit_salph = probar_candidato_en_candados(digits.encode(), f"digits_{name}")
    hit_bytes = probar_candidato_en_candados(val_bytes, f"bytes_{name}")
    if hit_salph or hit_bytes:
        hits += 1

print(f"Fase 1 completada. Hits estructurales: {hits}")

# Muestreo Monte Carlo sin poda ASCII (5,000 particiones de normalizacion de b y e)
random.seed(42)
print("Iniciando muestreo Monte Carlo de 5,000 particiones de ceros en b y e...")
for step in range(5000):
    k_b = 10
    k_e = 9
    zeros_b = set(random.sample(pos_b, k_b))
    zeros_e = set(random.sample(pos_e, k_e))
    
    d_list = list(d_base)
    for p in zeros_b | zeros_e:
        d_list[p] = '0'
    d_str = "".join(d_list)
    val = int(d_str)
    b_len = (val.bit_length() + 7) // 8
    val_b = val.to_bytes(b_len, 'big')
    
    secp_check = gsmg_oracle.check_secp256k1_matches(val_b)
    if secp_check:
        print(f"[!] HIT SECP256K1 en step {step}!: {secp_check}")
        hits += 1
        break

print(f"Fin de Experimento 436. Total hits encontrados: {hits}")
