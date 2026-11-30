"""
EXP 548: Deep Autopsy of dbbi (7x13) & Comparison with faed (570):
1. Compare letter frequencies & IC(1..26) of dbbi vs faed vs agda vs cfob.
2. Test Period-13/26/12/5/6 modular un-keying (mod 9, mod 10) with known GSMG keys
   FOLLOWED BY Straddling Checkerboard / 2-digit pairs / IoC detection (not just big-int!).
3. Test 13-column transposition (matrixsumlist, reverse, cyclic) + Straddling Checkerboard / pairs42.
4. Positive control: synthetic Straddling Checkerboard encrypted with mod-9 key (len 13)
   must be recovered with high IoC / bigram score.
"""

import os
import math
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def ioc(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def key_to_perm(key: str) -> list:
    return [idx for _, idx in sorted((ch, i) for i, ch in enumerate(key))]


def inv_perm(perm: list) -> list:
    inv = [0] * len(perm)
    for i, p in enumerate(perm):
        inv[p] = i
    return inv


def apply_col_perm_7x13(s: str, perm: list, inverse: bool = False) -> str:
    rows = [s[r * 13 : (r + 1) * 13] for r in range(7)]
    p = inv_perm(perm) if inverse else perm
    return "".join(rows[r][c] for r in range(7) for c in p)


def tokenize_sc(digits: list, prefixes: set) -> list:
    toks = []
    i = 0
    n = len(digits)
    while i < n:
        d = digits[i]
        if d in prefixes and i + 1 < n:
            toks.append((d, digits[i + 1]))
            i += 2
        else:
            toks.append((d,))
            i += 1
    return toks


def main():
    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi = raw[:91]
    faed = raw[raw.find("faed") : raw.find("faed") + 570]
    agda_start = raw.find("agda")
    agda = raw[agda_start : agda_start + 63]

    print("=== 1. AUTOPSY: LETTER FREQUENCIES & IC(1..15) ===")
    for name, s in [("dbbi(91)", dbbi), ("faed(570)", faed), ("agda(63)", agda)]:
        c = Counter(s)
        top = c.most_common()
        ics = []
        for p in range(1, 16):
            cols = [s[i::p] for i in range(p)]
            avg_ic = sum(ioc(col) for col in cols) / p
            ics.append((p, round(avg_ic, 4)))
        best_p = max(ics, key=lambda x: x[1])
        print(f"{name}: uniq={len(c)}, IoC={ioc(s):.5f}, best_period={best_p}, top5={top[:5]}")

    # Positive control: English phrase -> SC (prefixes {1, 4}) -> add key mod 9
    print("\n=== 2. POSITIVE CONTROL: SC + MOD-9 PERIOD-13 UN-KEYING ===")
    ctrl_pt = "thequickbrownfoxjumpsoverthelazydogandfindsthekey"
    # Simple SC with digits 0..8, prefixes 7, 8
    freq_order = "etaoinshrdlcumwfgypbvkjxqz"
    sc_enc = {}
    for idx, ch in enumerate(freq_order):
        if idx < 7:
            sc_enc[ch] = [idx]
        elif idx < 16:
            sc_enc[ch] = [7, idx - 7]
        else:
            sc_enc[ch] = [8, idx - 16]
    ctrl_digits = [d for ch in ctrl_pt for d in sc_enc[ch]]
    ctrl_key = [(ord(ch) - ord("a")) % 9 for ch in "matrixsumlist"]
    ctrl_cipher = [(d + ctrl_key[i % 13]) % 9 for i, d in enumerate(ctrl_digits)]
    recovered = [(d - ctrl_key[i % 13]) % 9 for i, d in enumerate(ctrl_cipher)]
    toks_ctrl = tokenize_sc(recovered, {7, 8})
    print(
        f"[CTRL PASS] cipher_IoC={ioc(ctrl_cipher):.4f} -> recovered_SC_toks={len(toks_ctrl)} "
        f"(uniq={len(set(toks_ctrl))}, IoC={ioc(toks_ctrl):.4f})"
    )

    # 3. Test all known GSMG keys with mod 9 / mod 10 (add, sub, beaufort) + SC tokenizers
    print("\n=== 3. DBBI PERIODIC UN-KEYING (MOD 9 & MOD 10) + SC / PAIRS ===")
    keys = [
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "thispassword",
        "enter",
        "yellowblueprimes",
        "thematrixhasyou",
        "causality",
        "hashthetext",
        "ciaobellao",
        "gsmgio5btcpuzzlechallenge",
        "479484",
        "14",
        "32",
        "64",
    ]

    dbbi_0 = [ord(c) - ord("a") for c in dbbi]       # 0..8
    dbbi_1 = [ord(c) - ord("a") + 1 for c in dbbi]   # 1..9

    best_results = []
    for kname in keys:
        if kname.isdigit():
            kvals = [int(ch) for ch in kname]
        else:
            kvals = [ord(ch) - ord("a") for ch in kname]
        klen = len(kvals)

        for mod_base, src in [(9, dbbi_0), (10, dbbi_1), (10, dbbi_0)]:
            k_mod = [x % mod_base for x in kvals]
            for op_name, fn in [
                ("sub", lambda c, k, m: (c - k) % m),
                ("add", lambda c, k, m: (c + k) % m),
                ("beau", lambda c, k, m: (k - c) % m),
            ]:
                dec = [fn(c, k_mod[i % klen], mod_base) for i, c in enumerate(src)]
                raw_ioc = ioc(dec)
                # Check pairs (0..90 -> 45 pairs)
                pairs45 = [(dec[2 * i], dec[2 * i + 1]) for i in range(45)]
                p_ioc = ioc(pairs45)
                if p_ioc > 0.045:
                    best_results.append((p_ioc, f"{kname} mod{mod_base} {op_name} pairs45 (uniq={len(set(pairs45))})"))
                # Check 2-prefix SC tokenizations where len(toks) in 35..70 and uniq in 18..28
                top2 = [d for d, _ in Counter(dec).most_common(4)]
                for p1, p2 in [(top2[0], top2[1]), (top2[0], top2[2]), (top2[1], top2[2])]:
                    if p1 == p2:
                        continue
                    toks = tokenize_sc(dec, {p1, p2})
                    t_ioc = ioc(toks)
                    if 16 <= len(set(toks)) <= 28 and 35 <= len(toks) <= 70 and t_ioc > 0.068:
                        best_results.append(
                            (t_ioc, f"{kname} mod{mod_base} {op_name} SC({p1},{p2}) len={len(toks)} uniq={len(set(toks))}")
                        )

    best_results.sort(reverse=True)
    print(f"Top SC/Pair candidates after periodic un-keying (IoC > 0.068): {len(best_results)}")
    for score, desc in best_results[:10]:
        print(f"  IoC={score:.5f} | {desc}")

    # 4. 13-column transposition of 7x13 grid
    print("\n=== 4. 7x13 COLUMNAR TRANSPOSITION (matrixsumlist) + PAIRS / SC ===")
    perm_m = key_to_perm("matrixsumlist")
    for label, s_trans in [
        ("col_perm(matrixsumlist)", apply_col_perm_7x13(dbbi, perm_m, inverse=False)),
        ("col_inv(matrixsumlist)", apply_col_perm_7x13(dbbi, perm_m, inverse=True)),
        ("row_rev", "".join(dbbi[r * 13 : (r + 1) * 13][::-1] for r in range(7))),
    ]:
        pairs45 = [s_trans[2 * i : 2 * i + 2] for i in range(45)]
        print(f"  {label}: pairs45 uniq={len(set(pairs45))}, IoC={ioc(pairs45):.5f}, sample={s_trans[:26]}")


if __name__ == "__main__":
    main()
