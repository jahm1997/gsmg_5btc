#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 474 — Deteccion de transposicion sobre faed CRUDO (570 chars)
Mide si deshacer una transposicion sobre los 570 chars de faed hace saltar
el Bigram IC por encima del maximo barajado (0.015285 en EXP 473), o si
produce ASCII valido al pasar por Base-9 / Base-10 -> Hex / VIC.
"""

import json
import os
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    FAED = json.load(f)["faed"]


def bigram_ic(s: str) -> float:
    bgs = [s[i : i + 2] for i in range(len(s) - 1)]
    n = len(bgs)
    c = Counter(bgs)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def read_col(s: str, width: int, snake=False, rev=False) -> str:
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


def rail_fence_dec(ct: str, rails: int) -> str:
    if rails <= 1 or rails >= len(ct):
        return ct
    n = len(ct)
    pattern = []
    r, step = 0, 1
    for _ in range(n):
        pattern.append(r)
        if r == 0:
            step = 1
        elif r == rails - 1:
            step = -1
        r += step
    pos_by_rail = [[] for _ in range(rails)]
    for idx, pr in enumerate(pattern):
        pos_by_rail[pr].append(idx)
    res = [""] * n
    ci = 0
    for pr in range(rails):
        for idx in pos_by_rail[pr]:
            res[idx] = ct[ci]
            ci += 1
    return "".join(res)


def main():
    keys = [
        "FUBCDORALETHINGKYMVPSJQZXW", "THEMATRIXHASYOU", "CIAOBELLAO", "THISPASSWORD",
        "ENTER", "CAUSALITY", "SALPHASEION", "YINYANG", "YINGYANG", "WARNING", "LOGIC",
        "MATRIXSUMLIST", "YELLOWBLUEPRIMES", "LASTWORDSBEFOREARCHICHOICE",
        "HASHTHETEXT", "JACQUEFRESCO", "GIVEITJUSTONESECOND", "YOUWON", "SEEDS",
        "DESK", "QUIT", "FEAD", "SHABEF", "ANSTOO", "ESTONIA",
    ]

    results = []
    for w in range(2, 61):
        for m, cand in (
            (f"read_col_w{w}", read_col(FAED, w, False, False)),
            (f"read_col_rev_w{w}", read_col(FAED, w, False, True)),
            (f"snake_w{w}", read_col(FAED, w, True, False)),
            (f"untrans_w{w}", untranpose_rect(FAED, w)),
        ):
            results.append((bigram_ic(cand), m, cand[:70]))

    for rails in range(2, 31):
        cand = rail_fence_dec(FAED, rails)
        results.append((bigram_ic(cand), f"rail_{rails}", cand[:70]))

    for k in keys:
        cand = columnar_dec(FAED, k)
        results.append((bigram_ic(cand), f"col_{k}", cand[:70]))

    results.sort(reverse=True)
    print(f"Baseline Bigram IC(FAED) = {bigram_ic(FAED):.6f} | Max barajado EXP473 = 0.015285")
    print("\n=== TOP 15 TRANSPOSICIONES DE FAED CRUDO POR BIGRAM IC ===")
    for bic, mode, prev in results[:15]:
        flag = " <-- > MAX BARAJADO!" if bic > 0.015285 else ""
        print(f"  BigramIC={bic:.6f} | {mode:28s} | {prev}{flag}")


if __name__ == "__main__":
    main()
