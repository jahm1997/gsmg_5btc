#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 473 — Por que domina 'g' (107 = 18.8%) en faed (570)?
1. Matriz de transiciones y longitudes de racha (runs) de cada letra a..i.
2. Control Monte Carlo de IC de bigramas (faed real vs 2,000 barajados):
   mide si existe estructura secuencial real mas alla de las frecuencias individuales.
3. Estadistica de segmentos al partir faed por 'g', por 'i' o por 'e'.
"""

import json
import os
import random
import re
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    FAED = json.load(f)["faed"]


def bigram_ic(s: str) -> float:
    bgs = [s[i : i + 2] for i in range(len(s) - 1)]
    n = len(bgs)
    c = Counter(bgs)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def main():
    print(f"FAED len = {len(FAED)}")

    # 1. Rachas maximas por letra
    print("\n=== 1. RACHAS CONSECUTIVAS (len >= 2) ===")
    for ch in "abcdefghi":
        runs = [len(m.group(0)) for m in re.finditer(f"{ch}+", FAED)]
        long_runs = sorted([r for r in runs if r >= 2], reverse=True)
        print(f"  {ch} (total={FAED.count(ch):3d}): runs>=2 -> {long_runs[:15]}")

    # 2. Control Monte Carlo de IC de bigramas
    real_bg_ic = bigram_ic(FAED)
    rng = random.Random(2026)
    chars = list(FAED)
    bg_ics = []
    ge = 0
    trials = 2000
    for _ in range(trials):
        rng.shuffle(chars)
        v = bigram_ic("".join(chars))
        bg_ics.append(v)
        if v >= real_bg_ic:
            ge += 1
    print(f"\n=== 2. CONTROL MONTE CARLO DE BIGRAMAS (n={trials}) ===")
    print(f"  Bigram IC real = {real_bg_ic:.6f} | media barajado = {sum(bg_ics)/trials:.6f} | max = {max(bg_ics):.6f}")
    print(f"  P(Bigram_IC_barajado >= real) = {ge/trials:.4f}")

    # 3. Bigramas mas frecuentes y mas raros (esperado vs observado)
    c1 = Counter(FAED)
    n = len(FAED)
    bg_obs = Counter(FAED[i : i + 2] for i in range(n - 1))
    anomalies = []
    for a in "abcdefghi":
        for b in "abcdefghi":
            exp = (c1[a] / n) * (c1[b] / n) * (n - 1)
            obs = bg_obs[a + b]
            z = (obs - exp) / (exp ** 0.5) if exp > 0 else 0
            anomalies.append((abs(z), z, a + b, obs, exp))
    anomalies.sort(reverse=True)
    print("\n=== 3. TOP 12 BIGRAMAS ANOMALOS (observado vs esperado) ===")
    for _, z, bg, obs, exp in anomalies[:12]:
        print(f"  {bg}: obs={obs:2d} exp={exp:5.1f} (z={z:+5.2f})")

    # 4. Partir por 'g'
    chunks = [x for x in FAED.split("g") if x]
    lens = Counter(len(x) for x in chunks)
    print(f"\n=== 4. SEGMENTOS AL PARTIR POR 'g' (non-empty={len(chunks)}) ===")
    print("  distribucion de longitudes:", sorted(lens.items()))


if __name__ == "__main__":
    main()
