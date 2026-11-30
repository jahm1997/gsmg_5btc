#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 497 — Paso 2:
1. Tablero 7x13 sin columnas anomalas [C04, C06, C10] -> 7x10 = 70 chars (misma longitud que salph_70).
2. Operacion H8 'C [DEL] o' -> borrar las 8 'c' de dbbi -> 83 chars en alfabeto de 8 simbolos (3 bits exactos).
Evalua estructura, IC, texto emergente, bytes y oraculo AES/secp256k1.
"""

import base64
import hashlib
import json
import os
from collections import Counter
import gsmg_oracle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    BLOQUES = json.load(f)
DBBI = BLOQUES["dbbi"]
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
S0 = "".join(chr(((ord(DBBI[i]) - ord(M91[i])) % 26) + 97) for i in range(91))

# Leer los 70 chars Base64 de ct_salphaseion.txt (si aplica)
with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "r", encoding="utf-8") as f:
    SALPH_B64 = "".join(f.read().split())

def ic(s: str) -> float:
    n = len(s)
    if n < 2:
        return 0.0
    c = Counter(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))

def ascii_run(bs: bytes) -> int:
    best = cur = 0
    for b in bs:
        if 32 <= b <= 126:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best

def main():
    print("=== EXP 497: PASO 2 — TABLERO 7x10 (70 CHARS) Y OPERACION C [DEL] o (83 CHARS) ===")

    # 1. Tablero 7x13 sin [C04, C06, C10] -> 7x10 = 70 chars
    keep_cols = [c for c in range(13) if c not in (4, 6, 10)]
    dbbi_70_row = "".join(DBBI[r * 13 + c] for r in range(7) for c in keep_cols)
    m91_70_row = "".join(M91[r * 13 + c] for r in range(7) for c in keep_cols)
    s0_70_row = "".join(S0[r * 13 + c] for r in range(7) for c in keep_cols)

    dbbi_70_col = "".join(DBBI[r * 13 + c] for c in keep_cols for r in range(7))
    s0_70_col = "".join(S0[r * 13 + c] for c in keep_cols for r in range(7))

    # Tambien las 3 columnas [C04, C06, C10] extraidas (21 chars = 7x3)
    cols_21_row = "".join(DBBI[r * 13 + c] for r in range(7) for c in (4, 6, 10))
    cols_21_col = "".join(DBBI[r * 13 + c] for c in (4, 6, 10) for r in range(7))
    s0_21_row = "".join(S0[r * 13 + c] for r in range(7) for c in (4, 6, 10))
    s0_21_col = "".join(S0[r * 13 + c] for c in (4, 6, 10) for r in range(7))

    print(f"dbbi_70 (filas): {dbbi_70_row} | IC={ic(dbbi_70_row):.5f}")
    print(f"s0_70 (filas):   {s0_70_row} | IC={ic(s0_70_row):.5f}")
    print(f"s0_70 (cols):    {s0_70_col} | IC={ic(s0_70_col):.5f}")
    print(f"cols_21 (dbbi):  row={cols_21_row} | col={cols_21_col}")
    print(f"cols_21 (s0):    row={s0_21_row} | col={s0_21_col}")

    # SalPhaseIon Base64 info
    print(f"SALPH_B64 len={len(SALPH_B64)}: {SALPH_B64[:70]}...")

    # 2. Operacion C [DEL] o -> borrar 'c' de dbbi -> 83 chars con 8 simbolos {a,b,d,e,f,g,h,i}
    dbbi_no_c = DBBI.replace("c", "")
    # Tambien reemplazar 'c' por 'o' (C DEL o)
    dbbi_c_to_o = DBBI.replace("c", "o")
    print(f"\ndbbi sin 'c' (len={len(dbbi_no_c)}): {dbbi_no_c} | IC={ic(dbbi_no_c):.5f}")
    print(f"Simbolos unicos en dbbi_no_c ({len(set(dbbi_no_c))}): {sorted(set(dbbi_no_c))}")

    # Convertir los 83 simbolos de dbbi_no_c a 3 bits por simbolo (249 bits -> 31 bytes)
    alpha8 = "abdefghi"
    octal_map_0 = {ch: i for i, ch in enumerate(alpha8)}
    bits_msb = "".join(f"{octal_map_0[ch]:03b}" for ch in dbbi_no_c)
    # 249 bits -> cortar ultimo bit o primer bit para tener 248 bits = 31 bytes
    bs_drop_last = bytes(int(bits_msb[i:i+8], 2) for i in range(0, 248, 8))
    bs_drop_first = bytes(int(bits_msb[1+i:1+i+8], 2) for i in range(0, 248, 8))
    print(f"Octal 83x3=249b -> 31B (drop last):  run={ascii_run(bs_drop_last)} hex={bs_drop_last.hex()}")
    print(f"Octal 83x3=249b -> 31B (drop first): run={ascii_run(bs_drop_first)} hex={bs_drop_first.hex()}")

    # 3. Evaluacion oracular de todas las cadenas derivadas
    cands = [
        dbbi_70_row, dbbi_70_col, m91_70_row, s0_70_row, s0_70_col,
        cols_21_row, cols_21_col, s0_21_row, s0_21_col,
        dbbi_no_c, dbbi_c_to_o,
        s0_70_row.upper(), s0_70_col.upper(),
        dbbi_no_c.upper(), dbbi_c_to_o.upper(),
        bs_drop_last.hex(), bs_drop_first.hex(),
    ]
    cands = list(dict.fromkeys(cands))

    blob_files = {
        "salph": "ct_salphaseion.txt",
        "p32": "ct_p32_trailing.txt",
        "cosmic": "ct_cosmic.txt",
    }
    blobs = {}
    for bname, fname in blob_files.items():
        with open(os.path.join(BASE_DIR, fname), "rb") as f:
            blobs[bname] = base64.b64decode(b"".join(f.read().split()))

    hits = 0
    total = 0
    for cand in cands:
        for ptype, pw in [("raw", cand.encode()), ("sha256hex", hashlib.sha256(cand.encode()).hexdigest().encode())]:
            for bname, bdata in blobs.items():
                for md in ("sha256", "md5"):
                    total += 1
                    res = gsmg_oracle.evaluar_candidato_aes(bdata, pw, md=md)
                    if res is not None:
                        hits += 1
                        print(f"[HIT!] {bname} | md={md} | {ptype} | cand={cand[:40]} | {res['tipo']}")
    print(f"Evaluacion oracular completada: {total} pruebas -> {hits} hits.")

if __name__ == "__main__":
    main()
