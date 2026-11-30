#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 470b — Auditoria cientifica de faed (570) como tablero VIC de 25 tokens
1. Control Monte Carlo (barajar faed 2,000 veces conservando frecuencias exactas)
   para medir si IC=0.07429 y resto=0 con escapes ('g','i') son senal real o artefacto.
2. Revisar todos los 36 pares de escapes (e1, e2) en faed directo y faed[::-1].
3. Si (g, i) es senal real, mostrar frecuencias exactas de los 25 tokens y probar
   sustitucion pura sin sesgo de palabras del puzzle.
"""

import json
import os
import random
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    FAED = json.load(f)["faed"]


def vic_split(s: str, e1: str, e2: str):
    toks = []
    i = 0
    while i < len(s):
        if s[i] in (e1, e2) and i + 1 < len(s):
            toks.append(s[i : i + 2])
            i += 2
        else:
            toks.append(s[i])
            i += 1
    rem = 1 if i != len(s) else 0
    # Nota: si el ultimo char es escape sin pareja, queda como token suelto de long 1
    trailing_esc = len(s) > 0 and len(toks[-1]) == 1 and toks[-1] in (e1, e2)
    return toks, trailing_esc


def ic(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def main():
    # 1. Todos los pares de escapes en FAED y FAED[::-1]
    print("=== TODOS LOS PARES DE ESCAPES EN FAED (directo y reverso) ===")
    for direction, s in (("FAED", FAED), ("FAED_REV", FAED[::-1])):
        res = []
        letters = "abcdefghi"
        for i in range(9):
            for j in range(i + 1, 9):
                e1, e2 = letters[i], letters[j]
                toks, trail = vic_split(s, e1, e2)
                single_pct = sum(1 for t in toks if len(t) == 1) / len(toks)
                res.append((ic(toks), len(toks), len(set(toks)), single_pct, trail, e1, e2))
        res.sort(reverse=True)
        print(f"\n[{direction}] Top 6 por IC:")
        for ic_v, ln, uniq, spct, trail, e1, e2 in res[:6]:
            print(f"  ({e1},{e2}) len={ln} uniq={uniq} single={spct*100:.1f}% trail_esc={trail} IC={ic_v:.5f}")

    # 2. Control Monte Carlo para ('g','i') en FAED
    toks_gi, _ = vic_split(FAED, "g", "i")
    ic_real = ic(toks_gi)
    rng = random.Random(123)
    chars = list(FAED)
    ge_count = 0
    ics = []
    trials = 2000
    for _ in range(trials):
        rng.shuffle(chars)
        t_shuf, _ = vic_split("".join(chars), "g", "i")
        v = ic(t_shuf)
        ics.append(v)
        if v >= ic_real:
            ge_count += 1
    mean_ic = sum(ics) / trials
    print(f"\n=== MONTE CARLO ('g','i') sobre FAED barajado (n={trials}) ===")
    print(f"  IC real = {ic_real:.5f} | IC medio barajado = {mean_ic:.5f} | max barajado = {max(ics):.5f}")
    print(f"  P(IC_barajado >= IC_real) = {ge_count/trials:.4f}")

    # 3. Tabla de frecuencias de los 25 tokens de ('g','i')
    cnt = Counter(toks_gi)
    print("\n=== FRECUENCIAS DE LOS 25 TOKENS ('g','i') EN FAED ===")
    for tok, c in cnt.most_common():
        print(f"  {tok:2s} : {c:3d} ({c/len(toks_gi)*100:5.2f}%)")


if __name__ == "__main__":
    main()
