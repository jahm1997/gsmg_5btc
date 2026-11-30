#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 164: El Vector de Traslación (4, 4), Rotaciones 90°/180°/270° y Fusión Yin-Yang.
Descubrimiento de la simetría:
  5 de las 9 celdas amarillas son traslaciones exactas de celdas azules por el vector (4, 4):
  - (4, 9) <-> (0, 5)
  - (5, 6) <-> (1, 2)
  - (6, 11) <-> (2, 7)
  - (10, 7) <-> (6, 3)
  - (12, 9) <-> (8, 5)
  Además: (4, 1) [Azul] + (4, 4) -> (8, 5) [Azul] + (4, 4) -> (12, 9) [Amarillo] (¡Salto 4x4 doble!).

Evaluamos:
1. Índices de espiral de los 5 pares coincidentes.
2. Matrices resultantes de rotar el tablero 90°, 180° y 270° y aplicar XOR con el original.
3. El vector de desplazamiento (4, 4) como clave o modificador de 'yinyang'.
4. Prueba contra los 4 oráculos AES (salph_inner, p32_trailing, cosmic, urlblob).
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

# Espiral CCW para obtener el índice de cada celda
def generate_ccw_spiral(N=14):
    g = [[-1]*N for _ in range(N)]
    r, c = 0, 0
    dr, dc = 1, 0
    spiral = []
    for step in range(N*N):
        spiral.append((r, c))
        g[r][c] = step
        nr, nc = r + dr, c + dc
        if not (0 <= nr < N and 0 <= nc < N and g[nr][nc] == -1):
            if (dr, dc) == (1, 0): dr, dc = 0, 1
            elif (dr, dc) == (0, 1): dr, dc = -1, 0
            elif (dr, dc) == (-1, 0): dr, dc = 0, -1
            elif (dr, dc) == (0, -1): dr, dc = 1, 0
            nr, nc = r + dr, c + dc
        r, c = nr, nc
    return {coord: idx for idx, coord in enumerate(spiral)}

spiral_idx = generate_ccw_spiral(14)

# Los 5 pares coincidentes (Amarillo, Azul):
pairs = [
    ((4, 9), (0, 5)),
    ((5, 6), (1, 2)),
    ((6, 11), (2, 7)),
    ((10, 7), (6, 3)),
    ((12, 9), (8, 5))
]

print("=== ÍNDICES DE ESPIRAL DE LOS 5 PARES COINCIDENTES (4, 4) ===")
y_indices = []
b_indices = []
diff_indices = []
for (yr, yc), (br, bc) in pairs:
    y_idx = spiral_idx[(yr, yc)]
    b_idx = spiral_idx[(br, bc)]
    diff = abs(y_idx - b_idx)
    y_indices.append(y_idx)
    b_indices.append(b_idx)
    diff_indices.append(diff)
    print(f"  Amarillo {yr,yc} (idx {y_idx:3d}) <-> Azul {br,bc} (idx {b_idx:3d}) | Dif: {diff:3d}")

print("Indices Amarillo:", y_indices)
print("Indices Azul:    ", b_indices)
print("Diferencias:     ", diff_indices)

cands = set()

# Cadenas de índices
cands.add("".join(map(str, diff_indices)))
cands.add("".join(map(str, y_indices)))
cands.add("".join(map(str, b_indices)))

# Rotaciones de la matriz 14x14
# 90° CW: r, c -> c, 13-r
# 180°: r, c -> 13-r, 13-c
# 270° CW: r, c -> 13-c, r
def rotate_grid(g, deg):
    if deg == 90:
        return [[g[13-c][r] for c in range(14)] for r in range(14)]
    elif deg == 180:
        return [[g[13-r][13-c] for c in range(14)] for r in range(14)]
    elif deg == 270:
        return [[g[c][13-r] for c in range(14)] for r in range(14)]
    return g

print("\n=== ROTACIONES DEL TABLERO Y XOR CON ORIGINAL ===")
for deg in (90, 180, 270):
    rot_g = rotate_grid(grid, deg)
    # XOR con el original celda a celda
    xor_bits = []
    for r in range(14):
        for c in range(14):
            xor_bits.append(str(grid[r][c] ^ rot_g[r][c]))
    xor_str = "".join(xor_bits)
    cands.add(xor_str)
    
    # Bytes de los 196 bits (24 bytes + 4 bits)
    raw_b = bytearray()
    for i in range(0, 192, 8):
        raw_b.append(int(xor_str[i:i+8], 2))
    cands.add(bytes(raw_b).hex())
    cands.add(bytes(raw_b[::-1]).hex())
    print(f"  Rotación {deg}°: {xor_str[:30]}... (hex: {bytes(raw_b).hex()[:24]}...)")

# Candidatos del vector (4, 4) y traslación
for term in ["44", "4,4", "(4,4)", "fourfour", "diagonalshift", "yinyangshift", "offset44"]:
    cands.add(term)
    cands.add(hashlib.sha256(term.encode()).hexdigest())

# Cruce en receta cósmica
yellowblue = "51923711131723"
matrix = "6108766549978798108108736759668"
archichoice = "theone"

for diff_str in ["".join(map(str, diff_indices)), "".join(map(str, y_indices)), "44"]:
    for sep in ["", " "]:
        cands.add(f"{yellowblue}{sep}{matrix}{sep}{archichoice}{sep}{diff_str}")

print(f"\n[*] Evaluando {len(cands)} candidatos derivados de la simetría 4x4 y rotaciones...")
hits = 0
for cand in sorted(cands):
    if test_pw(cand, f"Sym_4x4: {cand[:30]}"):
        hits += 1
        break

print(f"[+] Fin Experimento 164. Hits reales: {hits}")

