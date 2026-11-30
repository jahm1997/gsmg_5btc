#!/usr/bin/env python3
"""
Exp 521 (Frente 3 - Via 2: Criptoanalisis estadistico y Simulated Annealing sin diccionario):
Analiza faed (570 chars) y dbbi (91 chars) de sopa_salphaseion_cruda.txt:
1) Perfil estadistico exacto: frecuencias {a..i}, IoC para periodos 1..25, IoC de pares y triplas.
2) Detector matematico de Straddling Checkerboard (2 o 3 prefijos sobre {a..i}, 36 + 84 casos,
   en orden directo e inverso) midiendo el IoC de tokens resultantes vs English IC (~0.0667).
3) Control positivo obligatorio de Simulated Annealing sobre texto ingles real cifrado con
   Straddling Checkerboard sintetico, seguido de SA sobre faed (285 pares y mejor Straddling).
"""

import math
import random
import time
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Log-frecuencias aproximadas de bigramas comunes en ingles (para scorer rapido y limpio)
COMMON_BIGRAMS = {
    "TH": 3.56, "HE": 3.07, "IN": 2.43, "ER": 2.05, "AN": 1.99, "RE": 1.85,
    "ON": 1.76, "AT": 1.49, "EN": 1.45, "ND": 1.35, "TI": 1.34, "ES": 1.34,
    "OR": 1.28, "TE": 1.20, "OF": 1.17, "ED": 1.17, "IS": 1.13, "IT": 1.12,
    "AL": 1.09, "AR": 1.07, "ST": 1.05, "TO": 1.04, "NT": 1.04, "NG": 0.95,
    "SE": 0.93, "HA": 0.93, "AS": 0.87, "OU": 0.87, "IO": 0.83, "LE": 0.83,
    "VE": 0.83, "CO": 0.79, "ME": 0.79, "DE": 0.76, "HI": 0.76, "RI": 0.73,
    "RO": 0.73, "IC": 0.70, "NE": 0.69, "EA": 0.69, "RA": 0.69, "CE": 0.65,
    "LI": 0.62, "CH": 0.60, "LL": 0.58, "BE": 0.58, "MA": 0.57, "SI": 0.55,
    "OM": 0.55, "UR": 0.54,
}
COMMON_TRIGRAMS = {
    "THE": 4.0, "AND": 2.5, "ING": 2.2, "HER": 1.8, "HAT": 1.5, "HIS": 1.5,
    "THA": 1.5, "ERE": 1.4, "FOR": 1.4, "ENT": 1.4, "ION": 1.4, "TER": 1.3,
    "WAS": 1.3, "YOU": 1.3, "ITH": 1.3, "VER": 1.2, "ALL": 1.2, "WIT": 1.2,
    "THI": 1.2, "TIO": 1.2,
}
ENG_FREQ = "ETAOINSHRDLCUMWFGYPBVKJXQZ"


def load_dbbi_faed():
    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0 = raw.split("z")[0]
    # p0 = dbbi (91) + abba1 (104) + faed (570)
    dbbi = p0[:91]
    faed = p0[91 + 104 :]
    assert len(dbbi) == 91 and len(faed) == 570
    return dbbi, faed


def index_of_coincidence(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def periodic_ioc(seq, period: int) -> float:
    cols = [seq[i::period] for i in range(period)]
    return sum(index_of_coincidence(col) for col in cols) / period


def parse_straddling(seq: str, prefixes: set):
    tokens = []
    i = 0
    n = len(seq)
    while i < n:
        if seq[i] in prefixes and i + 1 < n:
            tokens.append(seq[i : i + 2])
            i += 2
        else:
            tokens.append(seq[i])
            i += 1
    return tokens


def score_english(text: str) -> float:
    s = 0.0
    n = len(text)
    for i in range(n - 1):
        s += COMMON_BIGRAMS.get(text[i : i + 2], -0.4)
    for i in range(n - 2):
        s += COMMON_TRIGRAMS.get(text[i : i + 3], 0.0)
    return s / max(1, n)


def solve_mono_sa(tokens, steps=8000, seed=42):
    rng = random.Random(seed)
    uniq = [tok for tok, _ in Counter(tokens).most_common()]
    # Asignar los tokens mas frecuentes a ETAOIN...
    letters = list(ENG_FREQ)
    mapping = {}
    for idx, tok in enumerate(uniq):
        mapping[tok] = letters[idx] if idx < len(letters) else rng.choice(letters)

    cur_text = "".join(mapping[t] for t in tokens)
    cur_score = score_english(cur_text)
    best_text, best_score = cur_text, cur_score

    for step in range(steps):
        temp = max(0.01, 1.5 * (1.0 - step / steps))
        if len(uniq) < 2:
            break
        t1 = rng.choice(uniq)
        if len(uniq) >= 26 or rng.random() < 0.7:
            t2 = rng.choice(uniq)
            if t1 == t2:
                continue
            mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
            new_text = "".join(mapping[t] for t in tokens)
            new_score = score_english(new_text)
            if new_score > cur_score or rng.random() < math.exp((new_score - cur_score) / temp):
                cur_score, cur_text = new_score, new_text
                if cur_score > best_score:
                    best_score, best_text = cur_score, cur_text
            else:
                mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
        else:
            old_c = mapping[t1]
            new_c = rng.choice(letters)
            mapping[t1] = new_c
            new_text = "".join(mapping[t] for t in tokens)
            new_score = score_english(new_text)
            if new_score > cur_score or rng.random() < math.exp((new_score - cur_score) / temp):
                cur_score, cur_text = new_score, new_text
                if cur_score > best_score:
                    best_score, best_text = cur_score, new_text
            else:
                mapping[t1] = old_c
    return best_score, best_text


def run_positive_control():
    # Cifrar texto ingles real con Straddling Checkerboard sintetico sobre {a..i} (prefijos h, i)
    plain = (
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFAND"
        "BETTERHALFANDTHEYALSONEEDFUNDSTOLIVEWELCOMEANDCONGRATULATIONS"
        "THISISTHEWAYTOFINDTHEHIDDENKEYINTHEMATRIXOFNUMBERSANDPRIMES"
    )
    # 7 letras frecuentes -> 1 digito (a..g), resto -> ha..hi, ia..ii
    sc_map = {
        "E": "a", "T": "b", "A": "c", "O": "d", "I": "e", "N": "f", "S": "g",
        "H": "ha", "R": "hb", "D": "hc", "L": "hd", "C": "he", "U": "hf", "M": "hg", "W": "hh", "F": "hi",
        "G": "ia", "Y": "ib", "P": "ic", "B": "id", "V": "ie", "K": "if", "J": "ig", "X": "ih", "Q": "ii", "Z": "ii",
    }
    cipher = "".join(sc_map[c] for c in plain)
    toks = parse_straddling(cipher, {"h", "i"})
    ic_tok = index_of_coincidence(toks)
    sc, rec = solve_mono_sa(toks, steps=6000, seed=7)
    assert ic_tok > 0.055 and sc > 0.45, f"Control positivo SA fallo: ic={ic_tok:.4f}, score={sc:.3f}"
    print(f"[OK] Control positivo SA (Straddling): IC={ic_tok:.4f}, score={sc:.3f}, muestra='{rec[:55]}'")


def main():
    t0 = time.time()
    run_positive_control()
    dbbi, faed = load_dbbi_faed()

    for name, seq in [("dbbi (91)", dbbi), ("faed (570)", faed)]:
        cnt = Counter(seq)
        ic1 = index_of_coincidence(seq)
        pairs = [seq[i : i + 2] for i in range(0, len(seq) - 1, 2)]
        triples = [seq[i : i + 3] for i in range(0, len(seq) - 2, 3)]
        best_p = max(((p, periodic_ioc(seq, p)) for p in range(2, 26)), key=lambda x: x[1])
        print(f"\n=== PERFIL ESTADISTICO: {name} ===")
        print("  Frecuencias:", dict(sorted(cnt.items())))
        print(f"  IC(1)={ic1:.5f} | Mejor periodo 2..25: p={best_p[0]} (IC={best_p[1]:.5f})")
        print(f"  IC_pares={index_of_coincidence(pairs):.5f} ({len(pairs)} pares, {len(set(pairs))} unicos)")
        print(f"  IC_triplas={index_of_coincidence(triples):.5f} ({len(triples)} triplas, {len(set(triples))} unicos)")

    # Detector exhaustivo de Straddling Checkerboard sobre faed (2 y 3 prefijos)
    alpha = "abcdefghi"
    best_sc = []
    for direction, s in [("fwd", faed), ("rev", faed[::-1])]:
        # 2 prefijos (36)
        for i in range(9):
            for j in range(i + 1, 9):
                prefs = {alpha[i], alpha[j]}
                toks = parse_straddling(s, prefs)
                ic_t = index_of_coincidence(toks)
                best_sc.append((ic_t, direction, "".join(sorted(prefs)), len(toks), len(set(toks)), toks))
        # 3 prefijos (84)
        for i in range(9):
            for j in range(i + 1, 9):
                for k in range(j + 1, 9):
                    prefs = {alpha[i], alpha[j], alpha[k]}
                    toks = parse_straddling(s, prefs)
                    ic_t = index_of_coincidence(toks)
                    best_sc.append((ic_t, direction, "".join(sorted(prefs)), len(toks), len(set(toks)), toks))

    best_sc.sort(reverse=True, key=lambda x: x[0])
    print("\n=== TOP 5 STRADDLING CHECKERBOARD POR IC EN FAED (240 configs) ===")
    for ic_t, d, prefs, nt, nu, _ in best_sc[:5]:
        print(f"  dir={d} prefs='{prefs}' -> tokens={nt}, unicos={nu}, IC={ic_t:.5f}")

    # Ejecutar Simulated Annealing sobre el Top 3 Straddling + pares de faed
    print("\n=== SIMULATED ANNEALING (SIN DICCIONARIO) SOBRE FAED ===")
    for idx, (ic_t, d, prefs, nt, nu, toks) in enumerate(best_sc[:3]):
        sc, rec = solve_mono_sa(toks, steps=8000, seed=100 + idx)
        print(f"  Straddling #{idx+1} ({d}, prefs='{prefs}', IC={ic_t:.4f}): score={sc:.3f} | '{rec[:75]}'")

    faed_pairs_0 = [faed[i : i + 2] for i in range(0, len(faed), 2)]
    sc_p0, rec_p0 = solve_mono_sa(faed_pairs_0, steps=10000, seed=201)
    print(f"  Pares 9x9 faed (285 pares): score={sc_p0:.3f} | '{rec_p0[:75]}'")

    print(f"\nTiempo total Exp 521: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
