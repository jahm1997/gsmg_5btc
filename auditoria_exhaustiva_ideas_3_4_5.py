#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AUDITORÍA EXHAUSTIVA DE IDEAS 3, 4 Y 5:
=====================================
IDEA 3: Sustituciones canónicas de {yellow, blue, primes} con {6, 35, 210, 45, 82, 127, 2357}
IDEA 4: Involución H8 del autor (reverse bits in each byte, reverse bytes)
IDEA 5: Dualidad YinYang con billetera de Lucy (17ucy...), GSMG, y citas del Arquitecto

Evaluación masiva contra los 4 oráculos AES:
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

# Listas canónicas
YBP_LIST = [
    # Parejas canónicas 6 y 35 (Primorial 210)
    "635210", "356210", "6.35.210", "35.6.210", "6 35 210", "35 6 210",
    "635", "356", "6.35", "35.6", "6 35", "35 6",
    "210",
    
    # Primos canónicos 2, 3, 5, 7
    "6352357", "3562357", "2357", "2.3.5.7", "2,3,5,7", "2 3 5 7",
    "2357111317",
    
    # Parejas canónicas 45 y 82 (Suma 127)
    "4582127", "8245127", "45.82.127", "82.45.127", "45 82 127",
    "4582", "8245", "45.82", "82.45", "45 82",
    "127",
    
    # Semánticos
    "yellow6blue35", "blue35yellow6",
    "yellow45blue82", "blue82yellow45",
    "yellow6blue35primes210",
    "yellowblueprimes"
]

MAT_LIST = [
    "6108766549978798108108736759668", # Número completo
    "matrixsumlist"                    # Nombre
]

ARCHI_LIST = [
    "lastwordsbeforearchichoice",
    "hope",
    "Hope..",
    "Hope.",
    "choice",
    "She is going to die and there is nothing that you can do to stop it.",
    "sheisgoingtodieandthereisnothingthatyoucandotostopit",
    "The problem is choice.",
    "theproblemischoice"
]

YY_LIST = [
    "yinyang",
    "cosmicduality",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa", # Lucy
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe", # GSMG
    "lucy",
    "ycul",
    "betterhalf",
    "duality"
]

SEPARATORS = ["", " ", ".", "\n", ":"]

hits = 0
total_tested = 0

print(f"Iniciando evaluación masiva de Ideas 3, 4 y 5...")
print(f"YBP: {len(YBP_LIST)} | MAT: {len(MAT_LIST)} | ARCHI: {len(ARCHI_LIST)} | YY: {len(YY_LIST)} | SEP: {len(SEPARATORS)}")

for ybp in YBP_LIST:
    for mat in MAT_LIST:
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
                    # 3. Involución H8 directa
                    inv_b = h8_involution(p)
                    if test_oracle_hit(inv_b, f"Cosmic H8 Involution"): hits += 1
                    # 4. SHA256 de Involución H8
                    inv_h = hashlib.sha256(inv_b).hexdigest()
                    if test_oracle_hit(inv_h, f"Cosmic H8 SHA256"): hits += 1

print(f"\nResultados de la Auditoría Exhaustiva de Ideas 3, 4 y 5:")
print(f"Total combinaciones evaluadas: {total_tested * 4} operaciones criptográficas.")
print(f"Hits válidos encontrados: {hits}")

