#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 472 — Auditoria de asimetria posicional en faed (570 chars)
Si faed esta formado por bloques de ancho k (2, 3, 5, 6, 10, 15, 19, 30),
la distribucion de a..i (y en especial g=107, i=75) debe ser asimetrica segun pos % k.
"""

import json
import os
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    FAED = json.load(f)["faed"]


def chi2_mod(s: str, k: int):
    # Tabla k x 9 de frecuencias observadas vs esperadas
    n = len(s)
    total_c = Counter(s)
    rows = [Counter(s[i] for i in range(r, n, k)) for r in range(k)]
    row_lens = [len(range(r, n, k)) for r in range(k)]
    chi2 = 0.0
    for r in range(k):
        for ch in "abcdefghi":
            exp = row_lens[r] * (total_c[ch] / n)
            if exp > 0:
                obs = rows[r][ch]
                chi2 += ((obs - exp) ** 2) / exp
    df = (k - 1) * 8
    # z-score aproximado de chi2: (chi2 - df) / sqrt(2 * df)
    z = (chi2 - df) / ((2 * df) ** 0.5)
    return chi2, df, z, rows


def main():
    print(f"FAED len = {len(FAED)}")
    print("\n=== TEST CHI-CUADRADO POSICIONAL (DIVISORES DE 570 + 7, 9, 14) ===")
    for k in (2, 3, 5, 6, 7, 9, 10, 14, 15, 19, 30):
        chi2, df, z, rows = chi2_mod(FAED, k)
        print(f"  mod {k:2d}: chi2={chi2:6.2f} (df={df:3d}) | z={z:+5.2f}")
        if k in (2, 3, 5) or z >= 2.0:
            for r in range(k):
                dist = " ".join(f"{ch}:{rows[r][ch]:2d}" for ch in "abcdefghi")
                print(f"    r={r:2d}: {dist}")

    # Tambien chequear bigramas adyacentes mas frecuentes en bloques de 2 (285 pares) y 3 (190 tercias)
    pairs = [FAED[i : i + 2] for i in range(0, len(FAED), 2)]
    triples = [FAED[i : i + 3] for i in range(0, len(FAED), 3)]
    print("\n=== TOP 12 PARES (de 285) ===")
    print(" ", Counter(pairs).most_common(12))
    print("\n=== TOP 12 TERCIAS (de 190) ===")
    print(" ", Counter(triples).most_common(12))


if __name__ == "__main__":
    main()
