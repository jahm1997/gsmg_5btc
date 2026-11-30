#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AUDITORÍA DE IDEA 2: MAPEO DE DBBI (91 CHARS) SOBRE EL TRIÁNGULO SUPERIOR (91 CELDAS)
====================================================================================
En el triángulo superior de puzzle.png (c > r) hay EXACTAMENTE 12 celdas coloreadas:
- 6 Azules:  [(0, 5), (1, 2), (1, 10), (2, 7), (3, 4), (8, 13)]
- 6 Amarillas: [(0, 13), (4, 9), (5, 6), (5, 10), (6, 11), (7, 12)]

Extraeremos los caracteres de dbbi en esas 12 celdas bajo los 4 órdenes de lectura
canónicos y evaluaremos contra los oráculos AES.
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

dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'
upper_blue = [(0, 5), (1, 2), (1, 10), (2, 7), (3, 4), (8, 13)]
upper_yellow = [(0, 13), (4, 9), (5, 6), (5, 10), (6, 11), (7, 12)]

# Órdenes de las 91 celdas del triángulo superior:
orders = {}

# 1. Raster (fila por fila, c > r)
cells_raster = []
for r in range(14):
    for c in range(r + 1, 14):
        cells_raster.append((r, c))
orders["raster"] = cells_raster

# 2. Columnar (columna por columna, r < c)
cells_col = []
for c in range(1, 14):
    for r in range(c):
        cells_col.append((r, c))
orders["columnar"] = cells_col

# 3. Diagonales paralelas a la diagonal principal (k = c - r, k=1..13)
cells_diag = []
for k in range(1, 14):
    for r in range(14 - k):
        c = r + k
        cells_diag.append((r, c))
orders["diagonals"] = cells_diag

# 4. Diagonales antidiagonales (k = r + c)
cells_antidiag = []
for s in range(1, 27):
    for r in range(14):
        c = s - r
        if 0 <= c < 14 and c > r:
            cells_antidiag.append((r, c))
orders["antidiagonals"] = cells_antidiag

hits = 0
MAT_SUM = "6108766549978798108108736759668"
ARCHI = "lastwordsbeforearchichoice"
YY = "yinyang"

print("Evaluando extracciones de dbbi en las celdas coloreadas del triángulo superior...")

for oname, cell_list in orders.items():
    if len(cell_list) != 91:
        continue
    # Mapa de celda -> carácter de dbbi
    cell_to_char = {cell_list[i]: dbbi[i] for i in range(91)}
    
    blue_str = "".join(cell_to_char[cell] for cell in upper_blue)
    yellow_str = "".join(cell_to_char[cell] for cell in upper_yellow)
    both_str = yellow_str + blue_str
    inv_str = blue_str + yellow_str
    
    print(f"\nOrden [{oname}]:")
    print(f"  Yellow (6): {yellow_str}")
    print(f"  Blue   (6): {blue_str}")
    print(f"  Combined  : {both_str}")
    
    # Probar como claves directas
    for cand in [yellow_str, blue_str, both_str, inv_str]:
        if test_oracle_hit(cand, f"UpperTri {oname}: {cand}"): hits += 1
        if test_oracle_hit(hashlib.sha256(cand.encode()).hexdigest(), f"SHA256 UpperTri {oname}"): hits += 1
        
        # En la fórmula cósmica
        for sep in ["", " ", "."]:
            p = f"{cand}{sep}{MAT_SUM}{sep}{ARCHI}{sep}{YY}"
            if test_oracle_hit(p, f"Cosmic UpperTri {oname}"): hits += 1
            if test_oracle_hit(hashlib.sha256(p.encode()).hexdigest(), f"Cosmic SHA256 UpperTri {oname}"): hits += 1

print(f"\nTotal hits en IDEA 2: {hits}")

