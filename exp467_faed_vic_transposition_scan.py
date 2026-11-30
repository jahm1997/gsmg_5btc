#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 467 — Auditoria de Transposicion sobre los 436 tokens VIC de faed
Hipotesis de autor:
  faed (570 chars) -> 436 tokens VIC con IC = 0.07429 (identico al ingles).
  Si el texto conserva IC = 0.07429 pero no se lee de izquierda a derecha,
  entonces (a) hubo una transposicion antes del checkerboard (ej. ancho 14
  "as wide as the first one seen", o clave columnar del puzzle), o
  (b) falta una sustitucion/transposicion adicional sobre los 436 tokens.
"""

import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, "faed_100_percent_canonical_vic.txt"), "r", encoding="utf-8") as f:
    CANON = f.read().strip().upper()

with open(os.path.join(BASE_DIR, "faed_vic_annealing_best.txt"), "r", encoding="utf-8") as f:
    ANNEAL = f.read().strip().upper()

# Palabras y trigramas fuertes en ingles + palabras clave del puzzle
WORDS_STRONG = (
    "THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "BUT",
    "HIS", "FROM", "THEY", "SAY", "HER", "SHE", "WILL", "ONE", "ALL", "WOULD",
    "THERE", "THEIR", "WHAT", "OUT", "ABOUT", "WHO", "GET", "WHICH", "WHEN",
    "YIN", "YANG", "YINYANG", "YINGYANG", "SALVATION", "PRIVATE", "KEY",
    "PASSWORD", "BITCOIN", "SECRET", "DOOR", "PRIME", "MATRIX", "CHOICE",
)
COMMON_BIGRAMS = set(
    "TH HE IN ER AN RE ON AT EN ND TI ES OR TE OF ED IS IT AL AR ST TO NT NG SE HA AS OU IO LE VE CO ME DE HI RI RO IC NE EA RA CE LI CH LL BE MA SI OM UR".split()
)


def score_english(s: str) -> tuple[int, int, list[str]]:
    clean = re.sub(r"[^A-Z]", "", s)
    bg = sum(1 for i in range(len(clean) - 1) if clean[i : i + 2] in COMMON_BIGRAMS)
    found = [w for w in WORDS_STRONG if len(w) >= 4 and w in clean]
    wscore = sum(len(w) * 3 for w in found)
    return bg + wscore, bg, found


def transpose_rect(s: str, width: int, snake=False, rev=False) -> str:
    # Leer por columnas como si estuviera escrito en filas de ancho `width`
    rows = (len(s) + width - 1) // width
    grid = []
    for r in range(rows):
        row = list(s[r * width : (r + 1) * width])
        if snake and r % 2 == 1:
            row.reverse()
        grid.append(row)
    out = []
    cols = range(width - 1, -1, -1) if rev else range(width)
    for c in cols:
        for r in range(rows):
            if c < len(grid[r]):
                out.append(grid[r][c])
    return "".join(out)


def untranpose_rect(s: str, width: int) -> str:
    # Inverso: el texto se escribio por filas y se leyo por columnas
    n = len(s)
    rows = n // width
    rem = n % width
    col_lens = [rows + (1 if c < rem else 0) for c in range(width)]
    cols = []
    pos = 0
    for ln in col_lens:
        cols.append(s[pos : pos + ln])
        pos += ln
    out = []
    for r in range(rows + (1 if rem else 0)):
        for c in range(width):
            if r < len(cols[c]):
                out.append(cols[c][r])
    return "".join(out)


def columnar_dec(ct: str, key: str) -> str:
    cols = len(key)
    if cols <= 1 or cols >= len(ct):
        return ct
    order = sorted(range(cols), key=lambda i: (key[i], i))
    rows = len(ct) // cols
    rem = len(ct) % cols
    col_lens = [rows + (1 if c < rem else 0) for c in range(cols)]
    grid = [""] * cols
    pos = 0
    for c in order:
        ln = col_lens[c]
        grid[c] = ct[pos : pos + ln]
        pos += ln
    out = []
    for r in range(rows + (1 if rem else 0)):
        for c in range(cols):
            if r < len(grid[c]):
                out.append(grid[c][r])
    return "".join(out)


def main():
    keys = [
        "FUBCDORALETHINGKYMVPSJQZXW",
        "THEMATRIXHASYOU",
        "CIAOBELLAO",
        "THISPASSWORD",
        "CAUSALITY",
        "SALPHASEION",
        "YINYANG",
        "YINGYANG",
        "WARNING",
        "LOGIC",
        "ARCHITECT",
        "HASHTHETEXT",
        "YELLOWBLUEPRIMES",
        "MATRIXSUMLIST",
        "LASTWORDSBEFOREARCHICHOICE",
        "ESTONIA",
        "GIVEITJUSTONESECOND",
        "JACQUEFRESCO",
    ]

    for name, txt in (("CANON_436", CANON), ("ANNEAL_436", ANNEAL)):
        base_sc, base_bg, base_w = score_english(txt)
        print(f"=== {name} (len={len(txt)}) base_score={base_sc} bigrams={base_bg} words={base_w} ===")
        best = []

        # 1. Anchos 2..60 (lectura por columnas y su inverso)
        for w in range(2, 61):
            for mode, cand in (
                (f"read_col_w{w}", transpose_rect(txt, w, snake=False, rev=False)),
                (f"read_col_rev_w{w}", transpose_rect(txt, w, snake=False, rev=True)),
                (f"snake_col_w{w}", transpose_rect(txt, w, snake=True, rev=False)),
                (f"untrans_w{w}", untranpose_rect(txt, w)),
            ):
                sc, bg, found = score_english(cand)
                best.append((sc, bg, found, mode, cand[:100]))
                best.append((sc, bg, found, mode + "_rev", cand[::-1][:100]))

        # 2. Claves columnares del puzzle
        for k in keys:
            cand = columnar_dec(txt, k)
            sc, bg, found = score_english(cand)
            best.append((sc, bg, found, f"col_{k}", cand[:100]))
            cand_r = cand[::-1]
            sc_r, bg_r, found_r = score_english(cand_r)
            best.append((sc_r, bg_r, found_r, f"col_{k}_rev", cand_r[:100]))

        best.sort(key=lambda x: x[0], reverse=True)
        for sc, bg, found, mode, prev in best[:8]:
            print(f"  score={sc:3d} bg={bg:3d} words={found} | {mode} -> {prev}")


if __name__ == "__main__":
    main()
