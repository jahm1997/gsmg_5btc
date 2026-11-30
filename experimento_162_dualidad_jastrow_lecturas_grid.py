#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 162: La Perspectiva del Pato (Duck) en la Cuadrícula Génesis 14x14.
Aplica la Dualidad de Jastrow / Inversión de Perspectiva a la matriz 14x14:
1. Inversión binaria (0 <-> 1, Amarillo/Blanco = 1, Azul/Negro = 0).
2. Espiral en sentido horario (CW) vs anti-horario (CCW).
3. Espiral centrífuga (desde el centro hacia afuera).
4. Barridos Boustrophedon (serpiente) por filas y por columnas.
5. Inversión LSB/MSB y reversa de bytes (regla H8).
6. Prueba contra los 4 oráculos AES.
"""
import base64
import hashlib
import json
import os
import re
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

# Cargar la matriz exacta de 14x14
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

N = 14

def get_traversals():
    traversals = {}
    
    # 1. CCW Inward (Original Conejo)
    visited = [[False]*N for _ in range(N)]
    r, c = 0, 0
    dr, dc = 1, 0
    ccw = []
    for _ in range(N*N):
        ccw.append((r, c))
        visited[r][c] = True
        nr, nc = r + dr, c + dc
        if not (0 <= nr < N and 0 <= nc < N and not visited[nr][nc]):
            if (dr, dc) == (1, 0): dr, dc = 0, 1
            elif (dr, dc) == (0, 1): dr, dc = -1, 0
            elif (dr, dc) == (0, -1): dr, dc = 1, 0
            elif (dr, dc) == (-1, 0): dr, dc = 0, -1
            nr, nc = r + dr, c + dc
        r, c = nr, nc
    traversals["ccw_inward"] = ccw
    traversals["ccw_outward"] = ccw[::-1]
    
    # 2. CW Inward (Pato / Sentido Horario)
    visited = [[False]*N for _ in range(N)]
    r, c = 0, 0
    dr, dc = 0, 1 # hacia la derecha
    cw = []
    for _ in range(N*N):
        cw.append((r, c))
        visited[r][c] = True
        nr, nc = r + dr, c + dc
        if not (0 <= nr < N and 0 <= nc < N and not visited[nr][nc]):
            if (dr, dc) == (0, 1): dr, dc = 1, 0 # abajo
            elif (dr, dc) == (1, 0): dr, dc = 0, -1 # izquierda
            elif (dr, dc) == (0, -1): dr, dc = -1, 0 # arriba
            elif (dr, dc) == (-1, 0): dr, dc = 0, 1 # derecha
            nr, nc = r + dr, c + dc
        r, c = nr, nc
    traversals["cw_inward"] = cw
    traversals["cw_outward"] = cw[::-1]
    
    # 3. Row-major y Boustrophedon
    row_major = [(r, c) for r in range(N) for c in range(N)]
    traversals["row_major"] = row_major
    traversals["row_major_rev"] = row_major[::-1]
    
    boustro_row = []
    for r in range(N):
        cols = list(range(N)) if r % 2 == 0 else list(range(N-1, -1, -1))
        for c in cols:
            boustro_row.append((r, c))
    traversals["boustro_row"] = boustro_row
    
    # 4. Col-major y Boustrophedon
    col_major = [(r, c) for c in range(N) for r in range(N)]
    traversals["col_major"] = col_major
    
    boustro_col = []
    for c in range(N):
        rows = list(range(N)) if c % 2 == 0 else list(range(N-1, -1, -1))
        for r in rows:
            boustro_col.append((r, c))
    traversals["boustro_col"] = boustro_col
    
    return traversals

traversals = get_traversals()
print(f"[*] Generadas {len(traversals)} trayectorias de lectura para el tablero 14x14.")

candidates = set()

for name, coords in traversals.items():
    for invert in (False, True):
        bits = []
        for r, c in coords:
            val = grid[r][c]
            if invert:
                val = 1 - val
            bits.append(str(val))
        
        bit_str = "".join(bits)
        
        # Probar como cadena binaria cruda
        candidates.add(bit_str)
        
        # Probar agrupando en 8 bits (196 bits = 24 bytes + 4 bits sobrantes)
        for bit_order in ("msb", "lsb"):
            raw_bytes = bytearray()
            for i in range(0, 192, 8):
                chunk = bit_str[i:i+8]
                if bit_order == "lsb":
                    chunk = chunk[::-1]
                raw_bytes.append(int(chunk, 2))
            
            # Formatos de texto
            txt = bytes(raw_bytes).decode("latin1", errors="ignore")
            printable = sum(1 for b in raw_bytes if 32 <= b < 127)
            if printable >= 16:
                clean = re.sub(r'[^a-zA-Z0-9_./-]', '', txt)
                if len(clean) >= 10:
                    candidates.add(clean)
                    print(f"  [Texto legible detectado en {name} (inv={invert}, {bit_order})]: {clean!r}")
            
            candidates.add(bytes(raw_bytes).hex())
            # Regla H8: reversa completa de bytes
            candidates.add(bytes(raw_bytes[::-1]).hex())

print(f"[*] Total de candidatos generados a partir de las geometrías: {len(candidates)}")
tested = 0
hits = 0
for cand in sorted(candidates):
    tested += 1
    if test_pw(cand, f"Geometry_Duck: {cand[:30]}"):
        hits += 1
        break

print(f"[+] Fin Experimento 162. Probados: {tested}. Hits reales: {hits}")

