#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 494 — Verificacion de "First or zero" (a=0..i=8):
1. Octal puro (a=0..h=7) en dbbi tras quitar/tratar las 4 'i' (87 = 29*3 -> 29 ternas octales).
2. Base-9 por caracter (ternas y pares) en dbbi y faed (lineal y 7x13/13x7/transpuestas).
3. Hex / Decimal por pares y ternas en faed (570 = 285*2 = 190*3, donde g=6 e i=8).
4. VIC checkerboard sobre dbbi usando b(1) y e(4) como escapes ("One for one, four for one" con a=0).
"""

import json
import os
import random
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    BLOQUES = json.load(f)

DBBI = BLOQUES["dbbi"]
FAED = BLOQUES["faed"]


def ic_tokens(tokens) -> float:
    n = len(tokens)
    if n < 2:
        return 0.0
    c = Counter(tokens)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def printable_ratio(vals):
    if not vals:
        return 0.0, ""
    pr = sum(32 <= v <= 126 for v in vals)
    txt = "".join(chr(v) if 32 <= v <= 126 else "." for v in vals)
    return pr / len(vals), txt


def check_base_groups(label: str, s: str, base: int, width: int, zero_based: bool = True):
    off = 97 if zero_based else 96
    max_d = base - 1
    digs = [ord(ch) - off for ch in s]
    if any(d < 0 or d > max_d for d in digs):
        return
    vals = []
    for i in range(0, len(digs) - width + 1, width):
        v = 0
        for d in digs[i : i + width]:
            v = v * base + d
        vals.append(v)
    for add_off in (0, 32, 48, 65, 97):
        shifted = [v + add_off for v in vals]
        rat, txt = printable_ratio(shifted)
        if rat >= 0.85:
            print(f"  [BASE-{base} w={width} z={zero_based} +{add_off:2d}] {label:24s} ({len(vals):3d} ch) print={rat:.2f} -> {txt[:100]}")


def main():
    i_pos = [idx for idx, ch in enumerate(DBBI) if ch == "i"]
    print(f"=== 1. POSICIONES DE 'i' EN dbbi (total={len(i_pos)}) ===")
    print(f"  Indices 0-based de 'i': {i_pos}")
    segs = DBBI.split("i")
    print(f"  Segmentos entre 'i' ({[len(x) for x in segs]}): {segs}")

    g7 = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]
    col_stream = "".join(g7[r][c] for c in range(13) for r in range(7))
    streams_dbbi = {
        "row_full": DBBI,
        "row_no_i": DBBI.replace("i", ""),
        "row_i->a": DBBI.replace("i", "a"),
        "col_full": col_stream,
        "col_no_i": col_stream.replace("i", ""),
        "col_i->a": col_stream.replace("i", "a"),
    }

    print("\n=== 2. OCTAL PURO (a=0..h=7) EN dbbi SIN 'i' (87 = 29x3) ===")
    for name in ("row_no_i", "row_i->a", "col_no_i", "col_i->a"):
        s = streams_dbbi[name]
        for start in range(3):
            sub = s[start:]
            check_base_groups(f"{name}[{start}:]", sub, 8, 3, zero_based=True)
            # Mostrar exactamente los valores octales de 3 digitos para row_no_i[0:] y col_no_i[0:]
            if start == 0 and "no_i" in name:
                digs = [ord(c) - 97 for c in sub]
                vals = [digs[k] * 64 + digs[k + 1] * 8 + digs[k + 2] for k in range(0, len(digs) - 2, 3)]
                txt = "".join(chr(v) if 32 <= v <= 126 else f"\\x{v:02x}" for v in vals)
                print(f"  [OCTAL RAW {name}] ({len(vals)} bytes): vals={vals}")
                print(f"    chr: {txt}")

    print("\n=== 3. BASE-9 POR CARACTER (PARES Y TERNAS) EN dbbi Y faed ===")
    for name, s in streams_dbbi.items():
        for zb in (True, False):
            for w in (2, 3):
                for start in range(w):
                    check_base_groups(f"dbbi_{name}[{start}:]", s[start:], 9, w, zero_based=zb)

    # faed (570 = 285*2 = 190*3) en base 9, base 10, base 16 (pares y ternas)
    for zb in (True, False):
        for base in (9, 10, 16):
            for w in (2, 3):
                check_base_groups(f"faed_lin", FAED, base, w, zero_based=zb)
        # Tambien transpuestas de faed en anchos divisores de 570: 2, 3, 5, 6, 10, 15, 19, 30, 38, 57, 95, 114, 190, 285
        for cols in (2, 3, 5, 6, 10, 15, 19, 30, 38, 57, 95, 114, 190, 285):
            rows = 570 // cols
            f_col = "".join(FAED[r * cols + c] for c in range(cols) for r in range(rows))
            for base in (9, 10, 16):
                for w in (2, 3):
                    check_base_groups(f"faed_col(w={cols})", f_col, base, w, zero_based=zb)

    print("\n=== 4. VIC CHECKERBOARD CON ESCAPES b(1) Y e(4) ('First or zero' a=0) ===")
    def vic_tokenize(s: str, escapes=("b", "e")):
        toks = []
        i = 0
        while i < len(s):
            if s[i] in escapes and i + 1 < len(s):
                toks.append(s[i : i + 2])
                i += 2
            else:
                toks.append(s[i])
                i += 1
        return toks

    for lbl, s in [("row", DBBI), ("col", col_stream)]:
        toks = vic_tokenize(s, ("b", "e"))
        obs_ic = ic_tokens(toks)
        rng = random.Random(42)
        chars = list(s)
        sh_ics = []
        for _ in range(5000):
            rng.shuffle(chars)
            sh_ics.append(ic_tokens(vic_tokenize("".join(chars), ("b", "e"))))
        pval = sum(x >= obs_ic for x in sh_ics) / len(sh_ics)
        print(f"  VIC(b,e) {lbl}: n_toks={len(toks)} uniq={len(set(toks))} obs_IC={obs_ic:.5f} mean_shuf={sum(sh_ics)/len(sh_ics):.5f} P={pval:.4f}")


if __name__ == "__main__":
    main()
