#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 469 — Auditoria matematica e ingenieria inversa de dbbi (91) vs M91 (s0)
1. Imprimir las matrices 13x7 y 7x13 de dbbi, s0 = (dbbi-M91)%26, (M91-dbbi)%26 y (dbbi+M91)%26.
2. Control Monte Carlo (10,000 simulaciones de cadenas aleatorias a..i - M91 mod 26) para
   medir el p-valor real de encontrar palabras como "YOUWON" + "DESK" en s0.
3. Probar desplazamientos circulares de M91 (0..90) y M91[::-1] contra dbbi.
4. Probar tokenizacion VIC de dbbi con escapes (1,4) -> 84 tokens (y todos los pares de escapes).
"""

import json
import os
import random
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    DBBI = json.load(f)["dbbi"]

M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
assert len(DBBI) == 91 and len(M91) == 91


def mod26_sub(a: str, b: str) -> str:
    return "".join(chr(((ord(a[i]) - ord(b[i])) % 26) + 97) for i in range(len(a)))


def mod26_add(a: str, b: str) -> str:
    return "".join(chr(((ord(a[i]) + ord(b[i]) - 194) % 26) + 97) for i in range(len(a)))


def vic_split(digits: str, e1: str, e2: str):
    toks = []
    i = 0
    while i < len(digits):
        if digits[i] in (e1, e2) and i + 1 < len(digits):
            toks.append(digits[i : i + 2])
            i += 2
        else:
            toks.append(digits[i])
            i += 1
    return toks


def ic(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def main():
    s0 = mod26_sub(DBBI, M91)
    s_rev = mod26_sub(M91, DBBI)
    s_add = mod26_add(DBBI, M91)

    print("=== GRIDS 7x13 (7 filas x 13 cols) ===")
    for name, txt in (("DBBI", DBBI), ("M91", M91), ("s0=(DBBI-M91)%26", s0)):
        print(f"\n[{name}]")
        for r in range(7):
            print(f"  r{r}: {txt[r*13:(r+1)*13]}")

    print("\n=== GRIDS 13x7 (13 filas x 7 cols) de s0 ===")
    for r in range(13):
        print(f"  r{r:02d}: {s0[r*7:(r+1)*7]}")

    print(f"\nIC(DBBI)={ic(DBBI):.4f} | IC(s0)={ic(s0):.4f} | IC(M91-DBBI)={ic(s_rev):.4f} | IC(DBBI+M91)={ic(s_add):.4f}")

    # 2. Control Monte Carlo: que tan raro es que un string aleatorio a..i de long 91
    #    al restarle M91 mod 26 produzca substrings en ingles (ej. YOUWON + DESK)?
    WORDS_4 = {"that", "with", "have", "this", "will", "your", "from", "they", "know", "want",
               "been", "good", "much", "some", "time", "very", "when", "come", "here", "just",
               "like", "long", "make", "many", "more", "only", "over", "such", "take", "than",
               "them", "well", "were", "what", "desk", "quit", "seed", "keys", "half", "live",
               "fund", "need", "won", "you", "yinyang", "yin", "yang"}
    rng = random.Random(42)
    hits_2words = 0
    hits_ic_ge_s0 = 0
    ic_s0 = ic(s0)
    trials = 10000
    for _ in range(trials):
        rand_ai = "".join(chr(rng.randint(97, 105)) for _ in range(91))
        sub = mod26_sub(rand_ai, M91)
        if ic(sub) >= ic_s0:
            hits_ic_ge_s0 += 1
        found = [w for w in WORDS_4 if len(w) >= 4 and w in sub]
        if len(found) >= 2:
            hits_2words += 1

    print(f"\n[MONTE CARLO n={trials}]")
    print(f"  P(IC >= {ic_s0:.4f}) = {hits_ic_ge_s0/trials:.4f}")
    print(f"  P(>=2 palabras de 4+ letras en a..i - M91) = {hits_2words/trials:.4f}")

    # 3. Desplazamientos circulares de M91 y M91[::-1]
    print("\n[DESPLAZAMIENTOS CIRCULARES M91 vs DBBI]")
    best_shifts = []
    for rev_m in (False, True):
        m_base = M91[::-1] if rev_m else M91
        for sh in range(91):
            m_rot = m_base[sh:] + m_base[:sh]
            cand = mod26_sub(DBBI, m_rot)
            found = [w for w in WORDS_4 if w in cand]
            best_shifts.append((ic(cand), len(found), rev_m, sh, found, cand[:50]))
    best_shifts.sort(key=lambda x: (x[1], x[0]), reverse=True)
    for ic_v, nf, rm, sh, found, prev in best_shifts[:8]:
        print(f"  rev={rm} sh={sh:2d} words={nf} {found} IC={ic_v:.4f} -> {prev}")

    # 4. Tokenizacion VIC de dbbi (a..i -> 1..9) para todos los pares de escapes
    db_19 = "".join(str(ord(c) - 96) for c in DBBI)
    print("\n[VIC TOKENIZACION DE DBBI (1..9)]")
    vic_res = []
    for e1 in "123456789":
        for e2 in "123456789":
            if e1 >= e2:
                continue
            toks = vic_split(db_19, e1, e2)
            vic_res.append((ic(toks), len(toks), e1, e2, toks[:15]))
    vic_res.sort(reverse=True)
    for ic_v, ln, e1, e2, prev in vic_res[:8]:
        print(f"  escapes=({e1},{e2}) len={ln:2d} IC={ic_v:.4f} | head={prev}")
    # Mostrar especificamente escapes (1,4)
    toks14 = vic_split(db_19, "1", "4")
    print(f"  escapes=(1,4) [One for one, four for one]: len={len(toks14)} IC={ic(toks14):.4f} | head={toks14[:20]}")


if __name__ == "__main__":
    main()
