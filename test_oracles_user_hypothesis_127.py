#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EVALUACIÓN DE LA HIPÓTESIS PRIMA 127 (BLUE=82, YELLOW=45, TOTAL=127, SUMA_91=512)
================================================================================
Comprobación contra los 4 oráculos AES:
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

# 1. Definición de candidatos base
prime_24 = "bbbbbgaehgbhhfffccecebia"
mask_24 = "111101110011110110010010" # 1=Blue, 0=Yellow

blue_chars = "".join(c for c, b in zip(prime_24, mask_24) if b == '1')
yellow_chars = "".join(c for c, b in zip(prime_24, mask_24) if b == '0')

val_map = {'a': 0, 'b': 1, 'c': 2, 'd': 3, 'e': 5, 'f': 7, 'g': 11, 'h': 13, 'i': 17}

blue_vals = [val_map[c] for c in blue_chars]
yellow_vals = [val_map[c] for c in yellow_chars]

blue_vals_str = "".join(str(v) for v in blue_vals)
yellow_vals_str = "".join(str(v) for v in yellow_vals)

candidates = [
    # Valores numéricos
    "82", "45", "127", "512", "385",
    "8245", "4582",
    "yellow45blue82", "blue82yellow45",
    "yellow45", "blue82",
    "45.82", "82.45",
    "45 82", "82 45",
    
    # Secuencias de caracteres
    prime_24, blue_chars, yellow_chars,
    yellow_chars + blue_chars, blue_chars + yellow_chars,
    
    # Secuencias de valores
    yellow_vals_str + blue_vals_str,
    blue_vals_str + yellow_vals_str,
    "".join(str(val_map[c]) for c in prime_24),
    
    # Combinaciones con 0 y 11 (posiciones 45 y 82)
    "011", "110", "0.11", "11.0",
    "yellow0blue11", "blue11yellow0"
]

print(f"Probando {len(candidates)} candidatos base directamente en los 4 oráculos...")
hits = 0
for c in candidates:
    if test_oracle_hit(c, f"Base direct: {c}"): hits += 1
    if test_oracle_hit(hashlib.sha256(c.encode()).hexdigest(), f"Base sha256: {c}"): hits += 1

# 2. Probar en la fórmula cósmica: YBP · matrixsumlist · lastwordsbeforearchichoice · yinyang
MAT_SUM = "6108766549978798108108736759668"
ARCHI = "lastwordsbeforearchichoice"
YY_LIST = ["yinyang", "cosmicduality", "127", "512", "385"]

print("Probando en la receta de Cosmic Duality...")
for ybp in ["4582", "8245", "yellow45blue82", "blue82yellow45", "45", "82", "127", "512", yellow_chars, blue_chars, yellow_vals_str+blue_vals_str]:
    for yy in YY_LIST:
        for sep in ["", " ", ".", "\n"]:
            p = f"{ybp}{sep}{MAT_SUM}{sep}{ARCHI}{sep}{yy}"
            if test_oracle_hit(p, f"Cosmic: ybp={ybp}, yy={yy}, sep='{sep}'"): hits += 1
            if test_oracle_hit(hashlib.sha256(p.encode()).hexdigest(), f"Cosmic sha256: ybp={ybp}, yy={yy}"): hits += 1

print(f"Total hits encontrados: {hits}")

