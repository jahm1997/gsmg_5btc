#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 168: Pipeline Completo Invertido (El Camino Inverso al 75%).
Ejecuta cada paso de las Fases 0 a 3.2 aplicando inversión total:
1. Matriz Génesis invertida (0 <-> 1):
   - Lecturas en espiral CCW, CW y Centrífuga.
   - Listas de sumas de matriz invertidas (14 - x):
     Rows_inv: [8, 4, 6, 7, 8, 8, 9, 10, 5, 5, 7, 6, 7, 5]
     Cols_inv: [6, 4, 6, 4, 6, 7, 11, 8, 7, 9, 5, 8, 8, 6]
2. Transformación Bitwise NOT (~x) de 'theseedisplanted' y hashes inversos.
3. Opuestos semánticos de las contraseñas históricas:
   - 'theflowerblossoms...' -> marchita / fruto / cosecha
   - 'causality' -> acausality / randomness / synchronicity / free will / choice
   - 'theone' -> thezero / themany / nobody / smith
4. Receta Cósmica H8 con ingredientes invertidos.
5. Evaluación contra los 4 oráculos AES.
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

# Inversión de matriz: 1 - x
inv_grid = [[1 - x for x in row] for row in grid]

print("=== 1. CÁLCULO DE SUMAS DE MATRIZ INVERTIDAS ===")
rows_inv = [sum(r) for r in inv_grid]
cols_inv = [sum(inv_grid[r][c] for r in range(14)) for c in range(14)]
print(f"Rows invertidas: {rows_inv} (suma={sum(rows_inv)})")
print(f"Cols invertidas: {cols_inv} (suma={sum(cols_inv)})")

matrixsum_inv_cands = [
    "".join(map(str, rows_inv)) + "".join(map(str, cols_inv)),
    "".join(f"{x:02d}" for x in rows_inv) + "".join(f"{x:02d}" for x in cols_inv),
    "".join(hex(x)[2:] for x in rows_inv) + "".join(hex(x)[2:] for x in cols_inv),
    "".join(map(str, cols_inv)) + "".join(map(str, rows_inv)),
]
print("Candidatos matrixsumlist invertidos:", matrixsum_inv_cands[0])

print("\n=== 2. LECTURA EN ESPIRAL INVERTIDA ===")
# Espiral CCW
def generate_ccw_spiral(N=14):
    g = [[-1]*N for _ in range(N)]
    r, c = 0, 0
    dr, dc = 1, 0
    spiral = []
    for _ in range(N*N):
        spiral.append((r, c))
        g[r][c] = 1
        nr, nc = r + dr, c + dc
        if not (0 <= nr < N and 0 <= nc < N and g[nr][nc] == -1):
            if (dr, dc) == (1, 0): dr, dc = 0, 1
            elif (dr, dc) == (0, 1): dr, dc = -1, 0
            elif (dr, dc) == (0, -1): dr, dc = 1, 0
            elif (dr, dc) == (-1, 0): dr, dc = 0, -1
            nr, nc = r + dr, c + dc
        r, c = nr, nc
    return spiral

spiral_coords = generate_ccw_spiral(14)

# Bits leídos en la espiral sobre la matriz invertida
inv_bits = [str(inv_grid[r][c]) for r, c in spiral_coords]
inv_bit_str = "".join(inv_bits)

# Decodificación en bytes ASCII
inv_bytes = bytearray()
for i in range(0, 192, 8):
    inv_bytes.append(int(inv_bit_str[i:i+8], 2))

print(f"Bytes de la espiral invertida: {bytes(inv_bytes).hex()}")
# Reversa de bytes
inv_bytes_rev = bytes(inv_bytes)[::-1]

cands = set()
cands.add(inv_bit_str)
cands.add(bytes(inv_bytes).hex())
cands.add(bytes(inv_bytes_rev).hex())

for m_inv in matrixsum_inv_cands:
    cands.add(m_inv)
    cands.add(m_inv[::-1])

print("\n=== 3. OPUESTOS SEMÁNTICOS Y DUALIDAD INVERSA ===")
opposites = [
    # Opuestos de 'theseedisplanted'
    "theseedisunplanted", "theflowerwithers", "thetreeiscut", "theharvestisreaped",
    "harvest", "withering", "root", "unplanted", "death", "decay",
    # Opuestos de 'theflowerblossomsthroughwhatseemstobeaconcretesurface'
    "theflowerwithersthroughwhatseemstobeaconcretesurface",
    "theseeddecaysthroughwhatseemstobeaconcretesurface",
    "theconcretesurfacecrushestheflower",
    # Opuestos de 'choiceisanillusion...' y 'causality'
    "choiceisreal", "freewill", "fate", "destiny",
    "acausality", "synchronicity", "randomness", "chaos",
    # Opuestos de 'theone' / 'ciaobella'
    "thezero", "themany", "nobody", "thearchitect", "agentsmith",
    "ciaobello", "addiobella", "addiobello",
    # Inversos de los tokens de la sopa
    "exit", "leave", "thatpassword", "ourlasthintisyourfirstcommand"
]

for opp in opposites:
    cands.add(opp)
    cands.add(opp.upper())
    cands.add(opp.title())
    cands.add(hashlib.sha256(opp.encode()).hexdigest())

print("\n=== 4. RECETA CÓSMICA INVERTIDA ===")
# Cruces de ingredientes originales con sus contrapartes invertidas
yellowblue_cands = ["51923711131723", "23711131723519", "2476", "100", "95"]
yinyang_cands = ["yangyin", "yang yin", "yin", "yang", "wuji", "chaos", "balance", "0101", "1010"]

for ms in matrixsum_inv_cands[:2]:
    for ac in ["theone", "thezero", "freewill", "agentsmith", "ciaobella"]:
        for yb in yellowblue_cands:
            for yy in yinyang_cands:
                for sep in ["", " "]:
                    combo = f"{yb}{sep}{ms}{sep}{ac}{sep}{yy}"
                    cands.add(combo)
                    cands.add(hashlib.sha256(combo.encode()).hexdigest())

print(f"[*] Total de candidatos generados en el pipeline invertido: {len(cands)}")
hits = 0
for cand in sorted(cands):
    if test_pw(cand, f"Inv_Pipeline: {cand[:30]}"):
        hits += 1
        break

print(f"[+] Fin Experimento 168. Probados: {len(cands)}. Hits reales: {hits}")

