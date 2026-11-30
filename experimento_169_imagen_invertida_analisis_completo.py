#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 169: Análisis Completo de la Imagen Invertida del Usuario (media_1794151383850_8b6e2c59.png).
Extrae la matriz exacta 14x14 pixel-a-pixel y prueba:
1. Lectura en espiral CCW, CW, de afuera hacia adentro y de adentro hacia afuera (centrífuga).
2. Interpretación estándar (Negro/Azul=1, Blanco/Amarillo=0) sobre la imagen invertida.
3. Interpretación dual (Blanco/Amarillo=1, Negro/Azul=0).
4. Cálculo de row-sums y col-sums exactos de la imagen invertida.
5. Conversión a ASCII, Hex, SHA-256 de todas las cadenas resultantes.
6. Cruce dentro de la Receta Cósmica H8 como nuevo 'matrixsumlist' y como 'yinyang'.
7. Prueba contra los 4 oráculos AES (salph_inner, p32_trailing, cosmic, urlblob).
"""
import base64
import hashlib
import json
import os
import re
import sys
from PIL import Image
import numpy as np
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

# Cargar imagen corregida del usuario
p_user = r"C:\Users\jahm1997/.gemini/antigravity/brain/357acab8-20e9-4477-80d1-fd5a000ec0fd/.user_uploaded/media_1794151383850_8b6e2c59.png"
arr_u = np.array(Image.open(p_user).convert("RGB"))
y0, x0 = 23, 23
cell_size = 49

# Construir matrices binarias según distintas interpretaciones de colores:
# Matriz A: Negro/Azul = 1, Blanco/Amarillo = 0
# Matriz B: Blanco/Amarillo = 1, Negro/Azul = 0
grid_A = []
grid_B = []

for r in range(14):
    row_A = []
    row_B = []
    for c in range(14):
        cy = int(y0 + (r + 0.5) * cell_size)
        cx = int(x0 + (c + 0.5) * cell_size)
        patch = arr_u[cy-2:cy+3, cx-2:cx+3].mean(axis=(0,1))
        rv, gv, bv = patch
        
        is_yellow = (rv > 200 and gv > 200 and bv < 120)
        is_blue = (bv > 150 and rv < 100)
        is_black = (rv < 50 and gv < 50 and bv < 50)
        is_white = not (is_yellow or is_blue or is_black)
        
        # En el puzzle original: Negro y Azul eran 1; Blanco y Amarillo eran 0
        val_A = 1 if (is_black or is_blue) else 0
        val_B = 1 - val_A
        
        row_A.append(val_A)
        row_B.append(val_B)
    grid_A.append(row_A)
    grid_B.append(row_B)

print("=== MATRICES EXTRAÍDAS ===")
# Generar trayectorias de espiral
def get_spirals(N=14):
    # CCW Inward (original)
    g = [[-1]*N for _ in range(N)]
    r, c = 0, 0
    dr, dc = 1, 0
    ccw = []
    for _ in range(N*N):
        ccw.append((r, c))
        g[r][c] = 1
        nr, nc = r + dr, c + dc
        if not (0 <= nr < N and 0 <= nc < N and g[nr][nc] == -1):
            if (dr, dc) == (1, 0): dr, dc = 0, 1
            elif (dr, dc) == (0, 1): dr, dc = -1, 0
            elif (dr, dc) == (0, -1): dr, dc = 1, 0
            elif (dr, dc) == (-1, 0): dr, dc = 0, -1
            nr, nc = r + dr, c + dc
        r, c = nr, nc
        
    # CW Inward (manecillas del reloj)
    g = [[-1]*N for _ in range(N)]
    r, c = 0, 0
    dr, dc = 0, 1
    cw = []
    for _ in range(N*N):
        cw.append((r, c))
        g[r][c] = 1
        nr, nc = r + dr, c + dc
        if not (0 <= nr < N and 0 <= nc < N and g[nr][nc] == -1):
            if (dr, dc) == (0, 1): dr, dc = 1, 0
            elif (dr, dc) == (1, 0): dr, dc = 0, -1
            elif (dr, dc) == (0, -1): dr, dc = -1, 0
            elif (dr, dc) == (-1, 0): dr, dc = 0, 1
            nr, nc = r + dr, c + dc
        r, c = nr, nc
        
    return {
        "ccw_inward": ccw,
        "ccw_outward": ccw[::-1],
        "cw_inward": cw,
        "cw_outward": cw[::-1]
    }

spirals = get_spirals(14)

cands = set()

print("\n=== LECTURAS EN ESPIRAL SOBRE LA IMAGEN INVERTIDA ===")
for g_name, g_mat in [("Matriz_A_Invertida", grid_A), ("Matriz_B_DobleInvertida", grid_B)]:
    for s_name, coords in spirals.items():
        bits = "".join(str(g_mat[r][c]) for r, c in coords)
        cands.add(bits)
        cands.add(bits[::-1])
        
        # Bytes MSB
        b_msb = bytearray()
        for i in range(0, 192, 8):
            b_msb.append(int(bits[i:i+8], 2))
        
        txt_msb = bytes(b_msb).decode("latin1", errors="ignore")
        cands.add(txt_msb)
        cands.add(bytes(b_msb).hex())
        cands.add(bytes(b_msb[::-1]).hex())
        
        # Bytes LSB
        b_lsb = bytearray()
        for i in range(0, 192, 8):
            b_lsb.append(int(bits[i:i+8][::-1], 2))
        txt_lsb = bytes(b_lsb).decode("latin1", errors="ignore")
        cands.add(txt_lsb)
        cands.add(bytes(b_lsb).hex())
        
        pr = sum(1 for b in b_msb if 32 <= b < 127)
        if pr >= 15:
            print(f"  [{g_name} | {s_name}]: texto legible: {txt_msb!r}")

# Row sums y Col sums de la matriz invertida
r_sums = [sum(r) for r in grid_A]
c_sums = [sum(grid_A[r][c] for r in range(14)) for c in range(14)]
sum_list_str = "".join(map(str, r_sums)) + "".join(map(str, c_sums))
print(f"\nMatrix Sum List Invertida: {sum_list_str}")
cands.add(sum_list_str)
cands.add(sum_list_str[::-1])

# Cruce en Receta Cósmica H8
yellowblue = "51923711131723"
archichoice = "theone"

for s_cand in [sum_list_str, "theseedisplanted", "theflowerwithers"]:
    for sep in ["", " "]:
        cands.add(f"{yellowblue}{sep}{sum_list_str}{sep}{archichoice}{sep}{s_cand}")
        cands.add(f"{yellowblue}{sep}{s_cand}{sep}{archichoice}{sep}{sum_list_str}")

print(f"\n[*] Evaluando {len(cands)} candidatos derivados de la imagen invertida...")
hits = 0
for cand in sorted(cands):
    if test_pw(cand, f"Inv_Grid_Test: {cand[:30]}"):
        hits += 1
        break

print(f"[+] Fin Experimento 169. Probados: {len(cands)}. Hits reales: {hits}")

