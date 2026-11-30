#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 495 — Auditoria estadistica y decodificacion de la Opcion A (42 pares en 7x13 sin C12):
1. Monte Carlo (n=10,000) sobre dbbi barajado para medir P(IC >= obs) y P(uniq <= 24).
2. Valores de los 42 pares en Base-9 (a=0..i=8), Base-10 (a=1..i=9), ASCII directo, mod 26, y XOR con C12.
3. Evaluacion de sustitucion monoalfabetica (sin palabras inyectadas, usando bigramas del monologo del autor)
   sobre los 42 tokens vs 20 controles barajados.
"""

import json
import math
import os
import random
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    DBBI = json.load(f)["dbbi"]


def ic_tokens(tokens) -> float:
    n = len(tokens)
    if n < 2:
        return 0.0
    c = Counter(tokens)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def get_opcion_a(s: str):
    rows = [s[r * 13 : (r + 1) * 13] for r in range(7)]
    pairs = [row[c : c + 2] for row in rows for c in (0, 2, 4, 6, 8, 10)]
    c12 = "".join(row[12] for row in rows)
    return pairs, c12


def main():
    pairs, c12 = get_opcion_a(DBBI)
    obs_ic = ic_tokens(pairs)
    obs_uniq = len(set(pairs))
    print(f"=== 1. OPCION A (42 pares) Y C12 ===")
    print(f"  42 pares: {' '.join(pairs)}")
    print(f"  C12: {c12}")
    print(f"  obs_IC = {obs_ic:.5f} | uniq = {obs_uniq}")

    # Monte Carlo barajando DBBI completo (n=10,000)
    rng = random.Random(42)
    chars = list(DBBI)
    sh_ics, sh_uniqs = [], []
    for _ in range(10000):
        rng.shuffle(chars)
        p_sh, _ = get_opcion_a("".join(chars))
        sh_ics.append(ic_tokens(p_sh))
        sh_uniqs.append(len(set(p_sh)))
    p_ic = sum(x >= obs_ic for x in sh_ics) / len(sh_ics)
    p_uniq = sum(x <= obs_uniq for x in sh_uniqs) / len(sh_uniqs)
    print(f"  Monte Carlo (n=10,000 barajados de DBBI):")
    print(f"    mean_IC={sum(sh_ics)/len(sh_ics):.5f}, max_IC={max(sh_ics):.5f}, P(IC >= {obs_ic:.5f}) = {p_ic:.4f}")
    print(f"    mean_uniq={sum(sh_uniqs)/len(sh_uniqs):.2f}, min_uniq={min(sh_uniqs)}, P(uniq <= {obs_uniq}) = {p_uniq:.4f}")

    # Valores en Base-9 (a=0..i=8) y Base-10 (a=1..i=9)
    b9 = [(ord(p[0]) - 97) * 9 + (ord(p[1]) - 97) for p in pairs]
    b10 = [(ord(p[0]) - 96) * 10 + (ord(p[1]) - 96) for p in pairs]
    print(f"\n=== 2. VALORES NUMERICOS DE LOS 42 PARES ===")
    print(f"  Base-9 (a=0..i=8) : {b9}")
    print(f"  Base-10 (a=1..i=9): {b10}")
    print(f"  Base-9 + 48       : {''.join(chr(v + 48) if 32 <= v + 48 <= 126 else '.' for v in b9)}")
    print(f"  Base-9 + 65       : {''.join(chr(v + 65) if 32 <= v + 65 <= 126 else '.' for v in b9)}")
    print(f"  Base-9 + 97 (mod) : {''.join(chr((v % 26) + 97) for v in b9)}")
    print(f"  Base-10 mod 26    : {''.join(chr((v % 26) + 97) for v in b10)}")
    print(f"  Base-10 - 1 mod26 : {''.join(chr(((v - 1) % 26) + 97) for v in b10)}")

    # Por fila (6 pares por fila)
    print("\n  Por fila (Base-9 a=0..i=8):")
    for r in range(7):
        row_b9 = b9[r * 6 : (r + 1) * 6]
        row_b10 = b10[r * 6 : (r + 1) * 6]
        print(f"    F{r}: b9={row_b9} | b10={row_b10} | C12={c12[r]}")

    # 3. Modelo de bigramas del monologo real del autor (sin contaminacion)
    mono_path = os.path.join(BASE_DIR, "architect_full_monologue.txt")
    with open(mono_path, "r", encoding="utf-8") as f:
        mono = "".join(ch for ch in f.read().lower() if "a" <= ch <= "z")

    bg_counts = Counter(mono[i : i + 2] for i in range(len(mono) - 1))
    total_bg = sum(bg_counts.values())
    bg_log = {
        a + b: math.log((bg_counts[a + b] + 0.5) / (total_bg + 0.5 * 676))
        for a in "abcdefghijklmnopqrstuvwxyz"
        for b in "abcdefghijklmnopqrstuvwxyz"
    }

    def score_text(txt: str) -> float:
        return sum(bg_log[txt[i : i + 2]] for i in range(len(txt) - 1))

    def solve_sa(tok_list, seed=1):
        r = random.Random(seed)
        uniq = sorted(set(tok_list))
        # Mapeo inicial por frecuencia
        freq_tok = [k for k, _ in Counter(tok_list).most_common()]
        eng_freq = list("etaoinshrdlcumwfgypbvkjxqz")
        mapping = {t: eng_freq[i] for i, t in enumerate(freq_tok)}
        unused = [c for c in eng_freq if c not in mapping.values()]

        cur_txt = "".join(mapping[t] for t in tok_list)
        cur_sc = score_text(cur_txt)
        best_sc, best_txt = cur_sc, cur_txt

        for step in range(4000):
            temp = max(0.05, 2.0 * (1.0 - step / 4000.0))
            if unused and r.random() < 0.3:
                t1 = r.choice(uniq)
                c_new = r.choice(unused)
                c_old = mapping[t1]
                mapping[t1] = c_new
                unused[unused.index(c_new)] = c_old
                nxt_txt = "".join(mapping[t] for t in tok_list)
                nxt_sc = score_text(nxt_txt)
                if nxt_sc > cur_sc or r.random() < math.exp((nxt_sc - cur_sc) / temp):
                    cur_sc, cur_txt = nxt_sc, nxt_txt
                    if cur_sc > best_sc:
                        best_sc, best_txt = cur_sc, cur_txt
                else:
                    mapping[t1] = c_old
                    unused[unused.index(c_old)] = c_new
            else:
                t1, t2 = r.sample(uniq, 2)
                mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
                nxt_txt = "".join(mapping[t] for t in tok_list)
                nxt_sc = score_text(nxt_txt)
                if nxt_sc > cur_sc or r.random() < math.exp((nxt_sc - cur_sc) / temp):
                    cur_sc, cur_txt = nxt_sc, nxt_txt
                    if cur_sc > best_sc:
                        best_sc, best_txt = cur_sc, cur_txt
                else:
                    mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
        return best_sc, best_txt

    print("\n=== 3. SUSTITUCION MONOALFABETICA (BIGRAMAS REALES DEL AUTOR, 42 TOKENS) ===")
    real_runs = [solve_sa(pairs, seed=s) for s in range(10)]
    real_best_sc, real_best_txt = max(real_runs, key=lambda x: x[0])
    print(f"  Real best score (10 restarts): {real_best_sc:.2f} -> {real_best_txt}")

    ctrl_scores = []
    for s in range(20):
        p_sh = pairs[:]
        random.Random(100 + s).shuffle(p_sh)
        sc, _ = solve_sa(p_sh, seed=s)
        ctrl_scores.append(sc)
    mean_c = sum(ctrl_scores) / len(ctrl_scores)
    std_c = (sum((x - mean_c) ** 2 for x in ctrl_scores) / len(ctrl_scores)) ** 0.5
    z = (real_best_sc - mean_c) / std_c if std_c > 0 else 0.0
    print(f"  Control barajado (n=20): mean={mean_c:.2f}, max={max(ctrl_scores):.2f}, z={z:+.2f}")


if __name__ == "__main__":
    main()
