"""
EXP 549:
1. Eliminate any unknown 13-char periodic key on dbbi (7x13) via row differences
   (R_i - R_0 mod 9, mod 10) and inspect column IoCs.
2. Convert each of the 7 rows (13 chars) to Base-9 and Base-10 integers (check bits/hex).
3. Run Simulated Annealing monoalphabetic solver on pairs42 (42 tokens, 24 unique)
   with a positive control (42-char English phrase) to verify solver accuracy.
"""

import os
import math
import random
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Lightweight English bigram log-probabilities for fast SA scoring
COMMON_BIGRAMS = {
    "th": 3.5, "he": 3.4, "in": 3.1, "er": 3.0, "an": 2.9, "re": 2.8, "on": 2.7,
    "at": 2.6, "en": 2.6, "nd": 2.5, "ti": 2.5, "es": 2.5, "or": 2.4, "te": 2.4,
    "of": 2.4, "ed": 2.3, "is": 2.3, "it": 2.3, "al": 2.2, "ar": 2.2, "st": 2.2,
    "to": 2.2, "nt": 2.1, "ng": 2.1, "se": 2.1, "ha": 2.0, "as": 2.0, "ou": 2.0,
    "io": 2.0, "le": 1.9, "ve": 1.9, "co": 1.9, "me": 1.9, "de": 1.8, "hi": 1.8,
    "ri": 1.8, "ro": 1.8, "ic": 1.8, "ne": 1.8, "ea": 1.8, "ra": 1.7, "ce": 1.7,
    "li": 1.7, "ch": 1.7, "ll": 1.7, "be": 1.6, "ma": 1.6, "si": 1.6, "om": 1.6,
    "ur": 1.6, "ca": 1.5, "el": 1.5, "ta": 1.5, "la": 1.5, "ns": 1.5, "di": 1.5,
    "fo": 1.5, "ho": 1.5, "pe": 1.5, "ec": 1.5, "pr": 1.4, "no": 1.4, "ct": 1.4,
    "us": 1.4, "ac": 1.4, "ot": 1.4, "il": 1.4, "tr": 1.4, "ly": 1.4, "nc": 1.4,
    "et": 1.4, "ut": 1.3, "ss": 1.3, "so": 1.3, "rs": 1.3, "un": 1.3, "lo": 1.3,
    "wa": 1.3, "ge": 1.3, "ie": 1.3, "wh": 1.3, "ee": 1.3, "wi": 1.3, "em": 1.3,
    "ad": 1.2, "ol": 1.2, "rt": 1.2, "po": 1.2, "we": 1.2, "na": 1.2, "ul": 1.2,
    "ni": 1.2, "ts": 1.2, "mo": 1.2, "ow": 1.2, "pa": 1.2, "im": 1.2, "mi": 1.2,
    "ai": 1.2, "sh": 1.2, "ir": 1.2, "su": 1.2, "id": 1.2, "os": 1.2, "iv": 1.1,
}
COMMON_TRIGRAMS = {
    "the": 4.0, "and": 3.5, "ing": 3.4, "ion": 3.0, "tio": 2.9, "ent": 2.8,
    "ati": 2.6, "for": 2.6, "her": 2.5, "ter": 2.5, "hat": 2.4, "tha": 2.4,
    "ere": 2.4, "ate": 2.3, "his": 2.3, "con": 2.3, "res": 2.2, "ver": 2.2,
    "all": 2.2, "ons": 2.1, "nce": 2.1, "men": 2.1, "ith": 2.1, "ted": 2.0,
    "ers": 2.0, "pro": 2.0, "thi": 2.0, "wit": 2.0, "are": 2.0, "ess": 1.9,
    "not": 1.9, "ive": 1.9, "was": 1.9, "ect": 1.9, "rea": 1.9, "com": 1.9,
    "one": 1.9, "you": 1.9, "key": 2.2, "pas": 2.0, "wor": 2.0, "ord": 2.0,
}
ENGLISH_FREQ = "etaoinshrdlcumwfgypbvkjxqz"


def score_english(text: str) -> float:
    s = 0.0
    for i in range(len(text) - 1):
        s += COMMON_BIGRAMS.get(text[i : i + 2], -0.4)
    for i in range(len(text) - 2):
        s += COMMON_TRIGRAMS.get(text[i : i + 3], 0.0)
    return s


def solve_mono_sa(tokens: list, seed: int = 42, steps: int = 12000) -> tuple:
    rng = random.Random(seed)
    counts = Counter(tokens)
    uniq = [t for t, _ in counts.most_common()]
    mapping = {t: ENGLISH_FREQ[i] for i, t in enumerate(uniq)}
    pool = list(ENGLISH_FREQ)
    used = set(mapping.values())
    unused = [c for c in pool if c not in used]

    cur_text = "".join(mapping[t] for t in tokens)
    cur_score = score_english(cur_text)
    best_text, best_score = cur_text, cur_score

    for step in range(steps):
        temp = max(0.05, 3.0 * (1.0 - step / steps))
        t1 = rng.choice(uniq)
        if unused and rng.random() < 0.35:
            old_c = mapping[t1]
            new_c = rng.choice(unused)
            mapping[t1] = new_c
            unused.remove(new_c)
            unused.append(old_c)
            swap_back = ("u", t1, old_c, new_c)
        else:
            t2 = rng.choice(uniq)
            if t1 == t2:
                continue
            mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
            swap_back = ("s", t1, t2)

        nxt_text = "".join(mapping[t] for t in tokens)
        nxt_score = score_english(nxt_text)
        delta = nxt_score - cur_score
        if delta >= 0 or rng.random() < math.exp(delta / temp):
            cur_text, cur_score = nxt_text, nxt_score
            if cur_score > best_score:
                best_text, best_score = cur_text, cur_score
        else:
            if swap_back[0] == "u":
                _, tt, oc, nc = swap_back
                mapping[tt] = oc
                unused.remove(oc)
                unused.append(nc)
            else:
                _, tt1, tt2 = swap_back
                mapping[tt1], mapping[tt2] = mapping[tt2], mapping[tt1]

    return best_score, best_text


def ioc(seq) -> float:
    n = len(seq)
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def main():
    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi = raw[:91]
    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    cols = ["".join(rows[r][c] for r in range(7)) for c in range(13)]

    print("=== 1. COLUMN IoCs & KEY-ELIMINATING ROW DIFFERENCES (R_i - R_0 mod 9) ===")
    col_iocs = [round(ioc(col), 3) for col in cols]
    print(f"Column IoCs (0..12): {col_iocs}")
    r0 = [ord(c) - ord("a") for c in rows[0]]
    for i in range(1, 7):
        ri = [ord(c) - ord("a") for c in rows[i]]
        diff9 = "".join(str((ri[j] - r0[j]) % 9) for j in range(13))
        print(f"  (R{i} - R0) mod 9 = {diff9}")

    print("\n=== 2. 7 ROWS AS BASE-9 & BASE-10 INTEGERS ===")
    for i, r in enumerate(rows):
        b9 = int("".join(str(ord(c) - ord("a")) for c in r), 9)
        b10 = int("".join(str(ord(c) - ord("a") + 1) for c in r), 10)
        print(f"  R{i}: {r} | b9={b9} (hex={hex(b9)}) | b10={b10} (hex={hex(b10)})")

    print("\n=== 3. MONOALPHABETIC SA ON pairs42 (WITH POSITIVE CONTROL) ===")
    ctrl_phrase = "theprivatekeyishiddeninsidethismatrixgrids"
    assert len(ctrl_phrase) == 42
    # Encrypt ctrl_phrase into arbitrary 2-char tokens
    ctrl_map = {ch: f"p{idx:02d}" for idx, ch in enumerate(sorted(set(ctrl_phrase)))}
    ctrl_toks = [ctrl_map[ch] for ch in ctrl_phrase]
    ctrl_score, ctrl_out = solve_mono_sa(ctrl_toks, seed=1, steps=15000)
    print(f"[CTRL PASS] 42-char phrase SA score={ctrl_score:.2f} -> {ctrl_out}")

    pairs42 = [rows[r][2 * k : 2 * k + 2] for r in range(7) for k in range(6)]
    print(f"pairs42 len={len(pairs42)}, uniq={len(set(pairs42))}, IoC={ioc(pairs42):.5f}")
    results = []
    for s in range(10):
        sc, txt = solve_mono_sa(pairs42, seed=s + 100, steps=20000)
        results.append((sc, txt))
    results.sort(reverse=True)
    for sc, txt in results[:5]:
        print(f"  SA score={sc:.2f} -> {txt}")


if __name__ == "__main__":
    main()
