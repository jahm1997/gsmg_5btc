#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AUDITORÍA EXHAUSTIVA DE IDEA 1: 'yellowblueprimes' A PARTIR DE LOS PRIMOS DE ULAM (8k+7)
======================================================================================
Objetivo: Explorar a fondo y de manera concluyente todas las variantes humanas
derivadas de la progresión Ulam 8k+7 y las 24 celdas coloreadas de puzzle.png.

Oráculos Evaluados:
- salph_inner (80B)
- p32_trailing (80B)
- cosmic (1328B - Cofre BTC)
- urlblob (32B)
"""

import json
import base64
import hashlib
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fname):
    with open(f"{BASE_DIR}/{fname}", "r") as f:
        data = base64.b64decode(f.read().strip())
        return data[8:16], data[16:]

oracles = {
    "salph_inner": load_oracle("ct_salphaseion.txt"),
    "p32_trailing": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt")
}

def evp_kdf(password: bytes, salt: bytes, md_name='md5'):
    out = b""
    prev = b""
    while len(out) < 48:
        h = hashlib.new(md_name)
        if prev:
            h.update(prev)
        h.update(password)
        h.update(salt)
        prev = h.digest()
        out += prev
    return out[:32], out[32:48]

def h8_involution(b):
    if isinstance(b, str): b = b.encode('utf-8', errors='ignore')
    return bytes([int(f'{x:08b}'[::-1], 2) for x in b[::-1]])

def test_oracle_hit(cand, label=""):
    if not cand: return False
    cand_bytes = cand.encode('utf-8', errors='ignore') if isinstance(cand, str) else cand
    for oname, (salt, ct) in oracles.items():
        for md in ['md5', 'sha256']:
            k, iv = evp_kdf(cand_bytes, salt, md)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                    plain = pt[:-pad]
                    printable = sum(1 for b in plain if 32 <= b <= 126 or b in (10, 13)) / len(plain)
                    if printable > 0.65:
                        print(f"\n🔥🔥🔥 [ORACLE HIT {md.upper()}] Oracle: {oname} | Label: {label} | PT: {plain[:100]} 🔥🔥🔥")
                        return True
            except: pass
    return False

# 1. Definición exacta de las 24 celdas y la progresión 8k+7
# k=0..23 -> 8k+7
# Primos: 7 (B), 23 (Y), 31 (Y), 47 (Y), 71 (B), 79 (B), 103 (B), 127 (Y), 151 (B), 167 (B), 191 (B)
ALL_11_PRIMES = [7, 23, 31, 47, 71, 79, 103, 127, 151, 167, 191]
YELLOW_PRIMES = [23, 31, 47, 127] # 4 primos
BLUE_PRIMES   = [7, 71, 79, 103, 151, 167, 191] # 7 primos

# Variantes de 'yellowblueprimes' derivadas de Ulam:
ybp_candidates = [
    # 1. Concatenación de los 11 primos en orden Ulam
    "".join(str(p) for p in ALL_11_PRIMES), # '72331477179103127151167191'
    
    # 2. Separados por color (Yellow primero, luego Blue)
    "".join(str(p) for p in YELLOW_PRIMES) + "".join(str(p) for p in BLUE_PRIMES), # '23314712777179103151167191'
    # Blue primero, luego Yellow
    "".join(str(p) for p in BLUE_PRIMES) + "".join(str(p) for p in YELLOW_PRIMES), # '77179103151167191233147127'
    
    # 3. Sumas de los primos
    str(sum(YELLOW_PRIMES)), # '228'
    str(sum(BLUE_PRIMES)),   # '769'
    f"{sum(YELLOW_PRIMES)}{sum(BLUE_PRIMES)}", # '228769'
    f"{sum(BLUE_PRIMES)}{sum(YELLOW_PRIMES)}", # '769228'
    str(sum(ALL_11_PRIMES)), # '997' (¡997 es un número primo, el mayor primo de 3 dígitos!)
    
    # 4. Los índices k donde 8k+7 es primo:
    # k amarillos: 2, 3, 5, 15 -> '23515'
    # k azules: 0, 8, 9, 12, 18, 20, 23 -> '08912182023'
    "".join(str(k) for k in [2, 3, 5, 15]), # '23515'
    "".join(str(k) for k in [0, 8, 9, 12, 18, 20, 23]), # '08912182023'
    "2351508912182023",
    "0891218202323515",
    
    # 5. La pista ASCII 127 aislada como el único primo de Ulam amarillo de 3 dígitos
    "127",
    
    # 6. Variantes con palabras explícitas
    f"yellow{sum(YELLOW_PRIMES)}blue{sum(BLUE_PRIMES)}",
    f"blue{sum(BLUE_PRIMES)}yellow{sum(YELLOW_PRIMES)}",
    f"yellow{sum(YELLOW_PRIMES)}blue{sum(BLUE_PRIMES)}primes{sum(ALL_11_PRIMES)}",
    "yellow228blue769",
    "blue769yellow228"
]

print(f"Total variantes de YBP generadas: {len(ybp_candidates)}")

# 2. Las piezas compañeras de la Fórmula Cósmica
MAT_SUM_LIST = [
    "6108766549978798108108736759668", # Número completo
    "matrixsumlist"                    # Nombre literal
]

ARCHI_LIST = [
    "lastwordsbeforearchichoice",
    "hope",
    "Hope..",
    "Hope.",
    "choice"
]

YY_LIST = [
    "yinyang",
    "cosmicduality",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa", # Billetera de Lucy
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe", # Billetera GSMG
    "lucy",
    "duality"
]

SEPARATORS = ["", " ", ".", "\n", ":"]

hits = 0
total_tested = 0

print("Iniciando evaluación sistemática de IDEA 1...")

# Batería A: YBP como clave directa aislada (en salph_inner, p32, cosmic, urlblob)
for ybp in ybp_candidates:
    total_tested += 1
    if test_oracle_hit(ybp, f"Direct YBP: {ybp}"): hits += 1
    if test_oracle_hit(hashlib.sha256(ybp.encode()).hexdigest(), f"SHA256 YBP: {ybp}"): hits += 1
    if test_oracle_hit(h8_involution(ybp), f"H8 YBP: {ybp}"): hits += 1

# Batería B: Ensamble Cósmico Completo (YBP . matrixsumlist . archi . yinyang)
for ybp in ybp_candidates:
    for mat in MAT_SUM_LIST:
        for archi in ARCHI_LIST:
            for yy in YY_LIST:
                for sep in SEPARATORS:
                    p = f"{ybp}{sep}{mat}{sep}{archi}{sep}{yy}"
                    total_tested += 1
                    
                    # 1. Texto crudo
                    if test_oracle_hit(p, f"Cosmic Direct"): hits += 1
                    # 2. SHA256 hex
                    h = hashlib.sha256(p.encode()).hexdigest()
                    if test_oracle_hit(h, f"Cosmic SHA256 Hex"): hits += 1
                    # 3. Transformación Involutiva H8 (reverse bits, reverse bytes)
                    inv_b = h8_involution(p)
                    if test_oracle_hit(inv_b, f"Cosmic H8 Involution"): hits += 1
                    # 4. SHA256 de la transformación H8
                    inv_h = hashlib.sha256(inv_b).hexdigest()
                    if test_oracle_hit(inv_h, f"Cosmic H8 SHA256"): hits += 1

print(f"\nResultados de la Auditoría Exhaustiva de IDEA 1:")
print(f"Total combinaciones evaluadas: {total_tested * 4} operaciones criptográficas.")
print(f"Hits válidos encontrados: {hits}")

