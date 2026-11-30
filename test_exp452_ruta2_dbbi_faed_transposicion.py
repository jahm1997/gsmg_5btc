"""
test_exp452_ruta2_dbbi_faed_transposicion.py
Ruta 2 (SalPhaseIon) - Exp 452:
Evaluación sistemática de capas previas de transposición y modulación en dbbi (91 = 7x13)
y faed (570 = 19x30) antes de conversión numérica y frente a salph_inner / ct_cosmic.
Bajo protocolo /strict-compliance.
"""

import os
import sys
import re
import base64
import hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8") as f:
    sopa = f.read().strip()

sec0 = sopa.split("z")[0]
m = re.search(r"([ab]{104})", sec0)
dbbi = sec0[:m.start()]
faed = sec0[m.end():]

with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))
with open(os.path.join(BASE_DIR, "ct_cosmic.txt"), "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

A1Z9 = {c: str(ord(c) - ord('a') + 1) for c in 'abcdefghi'}
BIFID = {'d': '0', 'b': '1', 'i': '2', 'f': '3', 'h': '4', 'c': '5', 'e': '6', 'g': '7', 'a': '8', 'k': '9'}

def read_spiral_rect(grid, rows, cols, ccw=True):
    visited = [[False] * cols for _ in range(rows)]
    out = []
    r, c = 0, 0
    dr, dc = (1, 0) if ccw else (0, 1)
    for _ in range(rows * cols):
        out.append(grid[r][c])
        visited[r][c] = True
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and not visited[nr][nc]:
            r, c = nr, nc
        else:
            if ccw:
                if (dr, dc) == (1, 0): dr, dc = 0, 1
                elif (dr, dc) == (0, 1): dr, dc = -1, 0
                elif (dr, dc) == (-1, 0): dr, dc = 0, -1
                elif (dr, dc) == (0, -1): dr, dc = 1, 0
            else:
                if (dr, dc) == (0, 1): dr, dc = 1, 0
                elif (dr, dc) == (1, 0): dr, dc = 0, -1
                elif (dr, dc) == (0, -1): dr, dc = -1, 0
                elif (dr, dc) == (-1, 0): dr, dc = 0, 1
            r, c = r + dr, c + dc
    return "".join(out)

def matrix_transforms(seq: str, rows: int, cols: int):
    grid = [list(seq[r*cols:(r+1)*cols]) for r in range(rows)]
    res = {}
    res["cols"] = "".join(grid[r][c] for c in range(cols) for r in range(rows))
    res["cols_rev"] = res["cols"][::-1]
    res["spiral_ccw"] = read_spiral_rect(grid, rows, cols, ccw=True)
    res["spiral_cw"] = read_spiral_rect(grid, rows, cols, ccw=False)
    res["spiral_ccw_rev"] = res["spiral_ccw"][::-1]
    res["spiral_cw_rev"] = res["spiral_cw"][::-1]
    res["rev"] = seq[::-1]
    return res

# 1. Transposiciones de dbbi (7x13, 13x7) y faed (19x30, 30x19, 15x38, 10x57)
variants = []
for t_name, t_seq in matrix_transforms(dbbi, 7, 13).items():
    variants.append((f"dbbi_7x13_{t_name}", t_seq))
for t_name, t_seq in matrix_transforms(dbbi, 13, 7).items():
    variants.append((f"dbbi_13x7_{t_name}", t_seq))

for r, c in [(19, 30), (30, 19), (15, 38), (10, 57)]:
    for t_name, t_seq in matrix_transforms(faed, r, c).items():
        variants.append((f"faed_{r}x{c}_{t_name}", t_seq))

# 2. Modulación cíclica de dbbi por matrixsumlist (28 sumas) y por 'matrixsumlist' (13 bytes)
R_SUMS = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
C_SUMS = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
SUMS_28 = R_SUMS + C_SUMS
MSL_ORD = [ord(c) - ord('a') for c in "matrixsumlist"]

candidatos = {}

def register_bytes(desc: str, b: bytes):
    if not b:
        return
    if b not in candidatos:
        candidatos[b] = desc
    h_hex = hashlib.sha256(b).hexdigest().encode("ascii")
    if h_hex not in candidatos:
        candidatos[h_hex] = f"{desc} [sha256_hex]"
    h_dig = hashlib.sha256(b).digest()
    if h_dig not in candidatos:
        candidatos[h_dig] = f"{desc} [sha256_dig]"

for v_name, v_seq in variants:
    # A) Cadena directa
    register_bytes(f"{v_name}_ascii", v_seq.encode("ascii"))
    # B) Conversión numérica A1Z9 y BIFID -> bytes big-endian
    for mp_name, mp in [("A1Z9", A1Z9), ("BIFID", BIFID)]:
        digs = "".join(mp[c] for c in v_seq)
        val10 = int(digs, 10)
        b10 = val10.to_bytes((val10.bit_length() + 7) // 8, "big")
        register_bytes(f"{v_name}_{mp_name}_b10", b10)
        if all(32 <= x <= 126 for x in b10):
            print(f"[!!! TEXTO IMPRIMIBLE DIRECTO] {v_name}_{mp_name}_b10: {b10}")
        digs_b9 = "".join(str(int(ch) - 1) for ch in digs) if mp_name == "A1Z9" else digs
        val9 = int(digs_b9, 9)
        b9 = val9.to_bytes((val9.bit_length() + 7) // 8, "big")
        register_bytes(f"{v_name}_{mp_name}_b9", b9)

# C) Modulación directa de dbbi con SUMS_28 y MSL_ORD en mod 9 y mod 10
for mp_name, mp in [("A1Z9", A1Z9), ("BIFID", BIFID)]:
    d_nums = [int(mp[c]) for c in dbbi]
    for key_name, k_arr in [("SUMS28", SUMS_28), ("MSL13", MSL_ORD)]:
        for op_name, op in [("sub", lambda a, b: a - b), ("add", lambda a, b: a + b)]:
            for mod in [9, 10]:
                res_d = "".join(str(op(d_nums[i], k_arr[i % len(k_arr)]) % mod) for i in range(len(d_nums)))
                val = int(res_d, 10 if mod == 10 else 9)
                if val > 0:
                    b_out = val.to_bytes((val.bit_length() + 7) // 8, "big")
                    register_bytes(f"dbbi_{mp_name}_{op_name}_{key_name}_mod{mod}", b_out)
                    if all(32 <= x <= 126 for x in b_out):
                        print(f"[!!! TEXTO IMPRIMIBLE DIRECTO] dbbi_{mp_name}_{op_name}_{key_name}_mod{mod}: {b_out}")

print(f"Total variantes transpuestas: {len(variants)}")
print(f"Total candidatos únicos a evaluar: {len(candidatos)}")

hits = []
total_evals = 0
for key_b, desc in candidatos.items():
    for md in ["sha256", "md5"]:
        for ct_name, ct_raw in [("salph_inner", ct_salph), ("cosmic", ct_cosmic)]:
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_raw, key_b, md=md)
            if res:
                hits.append((ct_name, desc, md, res))

print(f"\n=== RESULTADOS EXP 452 (RUTA 2) ===")
print(f"Total evaluaciones AES: {total_evals}")
print(f"Total HITS reales: {len(hits)}")
for h in hits:
    print("[!] HIT:", h)
