#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 163: Validación Matemática y Criptográfica de las Ideas Geométricas del Usuario:
1. Plegado del cuadrado 14x14 (Simetría Yin-Yang):
   - Plegado horizontal, vertical, diagonal y central (180°).
   - Relación entre celdas Amarillas y Azules al plegar.
   - Plegado diagonal -> 91 celdas (¡Longitud exacta de dbbi!).
2. Proyección / "Bajar los amarillos hasta que peguen con los negros" (distancias / coordenadas).
3. Espirales con giros y ángulos alternos basados en los números del puzzle.
4. Prueba de todos los resultados como claves contra los 4 oráculos AES.
"""
import base64
import hashlib
import json
import os
import sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fn):
    p = os.path.join(BASE_DIR, fn)
    raw = open(p, "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt"),
}

B58_CHARS = set(b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_pw(pw, desc=""):
    passwords = {pw}
    try:
        h = hashlib.sha256(pw.encode()).hexdigest()
        passwords.add(h)
    except: pass

    for p_cand in passwords:
        for oname, (salt, ct) in ORACLES.items():
            for md in ("sha256", "md5"):
                k, iv = evp(p_cand, salt, md)
                d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                try:
                    p = d.update(ct) + d.finalize()
                    pad = p[-1]
                    if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                        pt = p[:-pad]
                        printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                        ratio = printable / max(1, len(pt))
                        
                        is_wif = False
                        if pt and pt[0:1] in (b"5", b"K", b"L") and len(pt) >= 51:
                            if all(c in B58_CHARS for c in pt[:51]):
                                is_wif = True

                        if ratio >= 0.70 or is_wif:
                            print(f"\n" + "="*50)
                            print(f"🎉🎉🎉 ¡¡¡HIT CONFIRMADO REAL EN {oname} ({md})!!! 🎉🎉🎉")
                            print(f"Desc: {desc}")
                            print(f"Clave: '{p_cand}'")
                            print(f"Ratio: {ratio:.2f} | Es WIF: {is_wif}")
                            print(f"Plaintext ({len(pt)} bytes): {pt[:120]}")
                            print("="*50 + "\n")
                            return True
                except: pass
    return False

# Matriz 14x14
grid = [
    [0,0,1,1,0,1,0,0,1,0,1,1,0,0],
    [1,1,1,1,0,0,1,1,1,0,1,0,1,1],
    [1,1,0,1,1,1,0,1,0,0,1,0,0,1],
    [0,1,1,0,1,0,0,0,0,1,1,1,0,1],
    [0,1,1,0,0,0,1,1,0,0,0,1,1,0],
    [1,0,0,1,1,0,0,0,1,0,0,0,1,1],
    [1,0,0,1,1,1,0,0,0,1,0,0,0,0],
    [1,1,1,0,0,0,0,0,0,0,1,0,0,0],
    [0,0,0,1,1,1,0,1,1,1,1,1,0,1],
    [1,1,1,1,1,1,0,0,1,1,0,0,0,1],
    [1,1,0,1,0,0,0,0,0,1,1,0,1,1],
    [1,1,1,1,0,0,1,0,1,0,1,1,0,0],
    [0,1,0,1,1,1,0,1,0,0,0,1,1,0],
    [0,1,1,0,1,1,0,1,1,0,1,0,1,1]
]

blue_coords = {(0,5),(1,2),(1,10),(2,7),(3,4),(4,1),(6,3),(7,0),(8,5),(8,13),(9,2),(11,8),(12,1),(13,2),(13,10)}
yellow_coords = {(0,13),(4,9),(5,6),(5,10),(6,11),(7,12),(9,6),(10,7),(12,9)}

print("=== 1. ANÁLISIS DE PLEGADO (SIMETRÍA YIN-YANG) ===")

# A. Plegado Diagonal (Main diagonal: r, c <-> c, r)
# Corta el cuadrado en 2 triángulos de 91 celdas cada uno (T13 = 14*13/2 = 91)
diag_matches = []
diag_xor_bits = []
for r in range(14):
    for c in range(r + 1, 14): # estrictamente sobre la diagonal (91 celdas)
        orig = grid[r][c]
        fold = grid[c][r]
        diag_xor_bits.append(str(orig ^ fold))
        
        is_blue_orig = (r, c) in blue_coords
        is_yellow_orig = (r, c) in yellow_coords
        is_blue_fold = (c, r) in blue_coords
        is_yellow_fold = (c, r) in yellow_coords
        
        if (is_yellow_orig and is_blue_fold) or (is_blue_orig and is_yellow_fold):
            diag_matches.append(((r, c), (c, r), "Yellow<->Blue"))

print(f"Plegado Diagonal Principal: {len(diag_xor_bits)} bits (¡91 bits!). Matches Amarillo-Azul: {len(diag_matches)}")
for m in diag_matches:
    print(f"  Match: {m[0]} <-> {m[1]} ({m[2]})")

# B. Plegado Anti-diagonal (r, c <-> 13-c, 13-r)
anti_matches = []
anti_xor_bits = []
for r in range(14):
    for c in range(14 - r - 1): # 91 celdas
        r_f, c_f = 13 - c, 13 - r
        orig = grid[r][c]
        fold = grid[r_f][c_f]
        anti_xor_bits.append(str(orig ^ fold))
        if ((r, c) in yellow_coords and (r_f, c_f) in blue_coords) or ((r, c) in blue_coords and (r_f, c_f) in yellow_coords):
            anti_matches.append(((r, c), (r_f, c_f)))
print(f"Plegado Anti-diagonal: {len(anti_xor_bits)} bits. Matches Amarillo-Azul: {len(anti_matches)}")

# C. Plegado Central / Rotación 180° (Yin-Yang clásico: r, c <-> 13-r, 13-c)
rot_matches = []
rot_xor_bits = []
for r in range(7): # Mitad superior (14*7 = 98 celdas)
    for c in range(14):
        r_f, c_f = 13 - r, 13 - c
        orig = grid[r][c]
        fold = grid[r_f][c_f]
        rot_xor_bits.append(str(orig ^ fold))
        if ((r, c) in yellow_coords and (r_f, c_f) in blue_coords) or ((r, c) in blue_coords and (r_f, c_f) in yellow_coords):
            rot_matches.append(((r, c), (r_f, c_f)))
print(f"Rotación 180° (Yin-Yang): {len(rot_xor_bits)} bits. Matches Amarillo-Azul: {len(rot_matches)}")
for m in rot_matches:
    print(f"  Match 180°: {m[0]} <-> {m[1]}")

print("\n=== 2. BAJAR LOS AMARILLOS HASTA QUE PEGUEN CON LOS NEGROS (GRAVEDAD) ===")
# Para cada celda amarilla, bajamos en la misma columna (dr=+1) hasta encontrar un negro (grid[r][c] == 1)
gravity_distances = []
gravity_landings = []
for r, c in sorted(yellow_coords):
    # buscar hacia abajo
    hit_r = None
    dist = 0
    for test_r in range(r + 1, 14):
        dist += 1
        if grid[test_r][c] == 1:
            hit_r = test_r
            break
    if hit_r is not None:
        gravity_distances.append(dist)
        gravity_landings.append((hit_r, c))
        print(f"  Amarillo en ({r:2d}, {c:2d}) baja {dist} celdas -> choca con negro en ({hit_r:2d}, {c:2d})")
    else:
        print(f"  Amarillo en ({r:2d}, {c:2d}) cae al fondo sin chocar con negro")

print("Distancias de caída de amarillos:", gravity_distances)
dist_str = "".join(map(str, gravity_distances))
print("Secuencia de distancias:", dist_str)

print("\n=== 3. EVALUACIÓN CRIPTOGRÁFICA DE LOS RESULTADOS GEOMÉTRICOS ===")
cands = set()

# Plegado 91 bits
diag_b_str = "".join(diag_xor_bits)
cands.add(diag_b_str)
anti_b_str = "".join(anti_xor_bits)
cands.add(anti_b_str)
rot_b_str = "".join(rot_xor_bits)
cands.add(rot_b_str)

# Conversión a bytes de los 91 bits
for s_bits in [diag_b_str, anti_b_str]:
    # 91 bits = 11 bytes + 3 bits
    b_arr = bytearray()
    for i in range(0, 88, 8):
        b_arr.append(int(s_bits[i:i+8], 2))
    cands.add(bytes(b_arr).hex())
    cands.add(bytes(b_arr[::-1]).hex())

# Secuencias numéricas de la gravedad
cands.add(dist_str)
cands.add(dist_str[::-1])
cands.add(hashlib.sha256(dist_str.encode()).hexdigest())

# Cruce con la receta cósmica H8: ¿Es dist_str el yinyang faltante?
yellowblue = "51923711131723"
matrix = "6108766549978798108108736759668"
archichoice = "theone"

for sep in ["", " "]:
    cands.add(f"{yellowblue}{sep}{matrix}{sep}{archichoice}{sep}{dist_str}")
    cands.add(f"{yellowblue}{sep}{matrix}{sep}{archichoice}{sep}{diag_b_str}")

print(f"Probando {len(cands)} candidatos geométricos generados...")
hits = 0
for cand in sorted(cands):
    if test_pw(cand, f"Geometric_Test: {cand[:30]}"):
        hits += 1
        break

print(f"[+] Fin Experimento 163. Hits reales: {hits}")

