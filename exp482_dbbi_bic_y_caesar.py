#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 482 — Diagnostico estructural profundo de dbbi (91 = 7x13):
1. Bigram IC (solapado y no solapado) de dbbi bajo lecturas en cuadricula 7x13 y 13x7 vs 10,000 barajados.
2. Shifts Cesar (0..25) por fila en s0 = (dbbi - M91) mod 26 (13x7) para detectar palabras inglesas por fila.
"""

import json
import os
import random
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    DBBI = json.load(f)["dbbi"]

M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"


def bigram_ic(s: str, step: int = 1) -> float:
    pairs = [s[i : i + 2] for i in range(0, len(s) - 1, step)]
    n = len(pairs)
    if n < 2:
        return 0.0
    c = Counter(pairs)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def read_grid(s: str, rows: int, cols: int, mode: str) -> str:
    g = [s[r * cols : (r + 1) * cols] for r in range(rows)]
    if mode == "row":
        return s
    if mode == "col":
        return "".join(g[r][c] for c in range(cols) for r in range(rows))
    if mode == "snake_row":
        return "".join(g[r] if r % 2 == 0 else g[r][::-1] for r in range(rows))
    if mode == "snake_col":
        return "".join(
            ("".join(g[r][c] for r in range(rows))) if c % 2 == 0 else ("".join(g[r][c] for r in range(rows - 1, -1, -1)))
            for c in range(cols)
        )
    if mode == "col_rev":
        return "".join(g[r][c] for c in range(cols - 1, -1, -1) for r in range(rows))
    return s


def main():
    rng = random.Random(42)
    chars = list(DBBI)
    null_step1, null_step2 = [], []
    for _ in range(10000):
        rng.shuffle(chars)
        sh = "".join(chars)
        null_step1.append(bigram_ic(sh, 1))
        null_step2.append(bigram_ic(sh, 2))

    print(f"[NULL SHUFFLE n=10000]")
    print(f"  step=1: mean={sum(null_step1)/len(null_step1):.5f}, max={max(null_step1):.5f}")
    print(f"  step=2: mean={sum(null_step2)/len(null_step2):.5f}, max={max(null_step2):.5f}")

    print("\n[DBBI GRID READINGS]")
    for rows, cols in ((7, 13), (13, 7)):
        for mode in ("row", "col", "snake_row", "snake_col", "col_rev"):
            txt = read_grid(DBBI, rows, cols, mode)
            b1 = bigram_ic(txt, 1)
            b2 = bigram_ic(txt, 2)
            p1 = sum(1 for x in null_step1 if x >= b1) / len(null_step1)
            p2 = sum(1 for x in null_step2 if x >= b2) / len(null_step2)
            print(f"  {rows:2d}x{cols:<2d} {mode:10s}: bic1={b1:.5f} (P={p1:.4f}) | bic2={b2:.5f} (P={p2:.4f})")

    # 2. Check s0 = (DBBI - M91) mod 26 row-by-row Caesar shifts
    s0 = "".join(chr((ord(d) - 97 - (ord(m) - 97)) % 26 + 97) for d, m in zip(DBBI, M91))
    words = {"you", "won", "desk", "the", "and", "for", "are", "but", "not", "all", "can", "had", "her", "was", "one", "our", "out", "day", "get", "has", "him", "his", "how", "man", "new", "now", "old", "see", "two", "way", "who", "boy", "did", "its", "let", "put", "say", "she", "too", "use", "yin", "yang", "key", "bit", "win", "two", "six", "ten", "red", "war", "dig", "sha", "aes", "vic", "door", "half", "fund", "live", "seed", "blue", "gold", "pink", "dark", "code", "prim", "zero", "lock", "open", "pass", "word", "last", "next", "true", "good", "luck"}
    print("\n[s0 13x7 ROW CAESAR SHIFTS WITH >=4-CHAR OR MULTIPLE ENGLISH WORDS]")
    for r in range(13):
        row = s0[r * 7 : (r + 1) * 7]
        for sh in range(26):
            shifted = "".join(chr((ord(c) - 97 - sh) % 26 + 97) for c in row)
            hits = [w for w in words if len(w) >= 4 and w in shifted]
            if hits:
                print(f"  r{r:02d} sh={sh:2d}: {shifted}  hits={hits}")


if __name__ == "__main__":
    main()
