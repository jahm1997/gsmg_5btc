#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 151 (Tarea 2): Extracción de yellowblueprimes y prueba en Cosmic Duality.
1. Identificación exacta de índices espirales (1..196) de las 9 celdas Amarillas y 15 Azules.
2. Identificación de los primos entre los índices espirales de Amarillo y Azul.
3. Identificación de los primos en los 24 caracteres del URL (Yellow: 5, 19 -> 519; Blue: 2,3,7,11,13,17,23).
4. Prueba de combinaciones con matrixsumlist, lastwords y variantes de yinyang contra cosmic.
"""
import base64, hashlib, itertools, os, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

p_cosmic = os.path.join(BASE_DIR, "ct_cosmic.txt")
raw_c = open(p_cosmic, "rb").read().strip()
try: blob_c = base64.b64decode(raw_c)
except: blob_c = raw_c
SALT_COSMIC = blob_c[8:16]
CT_COSMIC = blob_c[16:]

p_salph = os.path.join(BASE_DIR, "ct_salphaseion.txt")
raw_s = open(p_salph, "rb").read().strip()
try: blob_s = base64.b64decode(raw_s)
except: blob_s = raw_s
SALT_SALPH = blob_s[8:16]
CT_SALPH = blob_s[16:]

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_cosmic(pw_candidate, desc=""):
    passwords = {pw_candidate}
    h = hashlib.sha256(pw_candidate.encode("utf-8", errors="ignore")).hexdigest()
    passwords.add(h)

    for pw in passwords:
        for md in ("sha256", "md5"):
            k, iv = evp(pw, SALT_COSMIC, md)
            d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
            try:
                p = d.update(CT_COSMIC) + d.finalize()
                pad = p[-1]
                if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                    pt = p[:-pad]
                    printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                    ratio = printable / max(1, len(pt))
                    if ratio >= 0.65 or any(pt.startswith(pfx) for pfx in [b"5", b"K", b"L"]):
                        print(f"\n" + "="*50)
                        print(f"🎉🎉🎉 ¡¡¡COSMIC DUALITY DESCIFRADO EXITOSAMENTE!!! 🎉🎉🎉")
                        print(f"Origen: {desc}")
                        print(f"Password: '{pw}'")
                        print(f"Texto plano ({len(pt)} bytes): {pt[:120]}")
                        print("="*50 + "\n")
                        return True
            except Exception: pass
    return False

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

GENESIS_LINES = [
    "00110b0010110y",
    "11b1001110b011",
    "1101110b001001",
    "0110b000011101",
    "0b1000110y0110",
    "100110y010y011",
    "100b1100010y00",
    "b11000000010y0",
    "00011b0111110b",
    "11b111y0110001",
    "1101000y011011",
    "11110010b01100",
    "0b0111010y0110",
    "01b0110110b011",
]

# Construir espiral anti-horaria hacia adentro (CCW inward)
def get_ccw_spiral(N=14):
    grid = [[-1]*N for _ in range(N)]
    r, c = 0, 0
    dr, dc = 1, 0
    spiral = []
    for step in range(N*N):
        spiral.append((r, c))
        grid[r][c] = step
        nr, nc = r + dr, c + dc
        if not (0 <= nr < N and 0 <= nc < N and grid[nr][nc] == -1):
            if (dr, dc) == (1, 0): dr, dc = 0, 1
            elif (dr, dc) == (0, 1): dr, dc = -1, 0
            elif (dr, dc) == (-1, 0): dr, dc = 0, -1
            elif (dr, dc) == (0, -1): dr, dc = 1, 0
            nr, nc = r + dr, c + dc
        r, c = nr, nc
    return spiral

spiral_coords = get_ccw_spiral(14)

yellow_spiral_indices_1 = []
blue_spiral_indices_1 = []

for step, (r, c) in enumerate(spiral_coords):
    ch = GENESIS_LINES[r][c]
    idx_1 = step + 1
    if ch == 'y':
        yellow_spiral_indices_1.append(idx_1)
    elif ch == 'b':
        blue_spiral_indices_1.append(idx_1)

print(f"Yellow spiral indices (1..196): {yellow_spiral_indices_1}")
print(f"Blue spiral indices (1..196): {blue_spiral_indices_1}")

yellow_primes_spiral = [x for x in yellow_spiral_indices_1 if is_prime(x)]
blue_primes_spiral = [x for x in blue_spiral_indices_1 if is_prime(x)]

print(f"Yellow primes in spiral: {yellow_primes_spiral}")
print(f"Blue primes in spiral: {blue_primes_spiral}")

# Candidatos a 'yellowblueprimes'
ybp_candidates = [
    # 1. Primos de URL (24 chars): Yellow={5,19}, Blue={2,3,7,11,13,17,23}
    "51923711131723",
    "23711131723519",
    "5,19;2,3,7,11,13,17,23",
    "519",
    "23711131723",
    # 2. Primos de la espiral 1..196
    "".join(str(p) for p in yellow_primes_spiral) + "".join(str(p) for p in blue_primes_spiral),
    "".join(str(p) for p in blue_primes_spiral) + "".join(str(p) for p in yellow_primes_spiral),
    # 3. Conteos directos
    "915",
    "159",
    "9,15",
    "15,9",
    # 4. Los primeros primos 2,3,5,7
    "2357",
    "2,3,5,7",
    "237", # omitiendo 5 de fefefe
    # 5. La frase literal
    "yellowblueprimes",
    "yellow blue primes",
]

# Ingrediente 2: matrixsumlist
msl_list = [
    "6108766549978798108108736759668",
    "610876654997879 8108108736759668",
    "matrixsumlist",
]

# Ingrediente 3: lastwordsbeforearchichoice
last_list = [
    "theone",
    "ciaobella",
    "ciaobellao",
    "lastwordsbeforearchichoice",
]

# Ingrediente 4: yinyang
yinyang_list = [
    "yinyang",
    "yingyang",
    "yin yang",
    "ying yang",
    "halfandbetterhalf",
    "betterhalf",
    "lucy",
    "17ucy1",
    "theone",
]

print(f"\nProbando combinaciones en Cosmic Duality...")
tested = 0
hits = 0
for ybp in ybp_candidates:
    for msl in msl_list:
        for lw in last_list:
            for yy in yinyang_list:
                cand = ybp + msl + lw + yy
                if test_cosmic(cand, f"{ybp}+{msl[:10]}...+{lw}+{yy}"):
                    hits += 1
                    break
                # Con espacios
                cand_sp = f"{ybp} {msl} {lw} {yy}"
                if test_cosmic(cand_sp, f"{ybp} {msl[:10]}... {lw} {yy}"):
                    hits += 1
                    break
                tested += 2
            if hits > 0: break
        if hits > 0: break
    if hits > 0: break

print(f"Pruebas de Cosmic Duality terminadas: {tested} combinaciones probadas.")

