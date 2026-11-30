"""
Exp 543 (Idea 1 en profundidad total):
Transposicion VIC simple y DOBLE sobre faed_436 (tokens) y faed_570 (crudo)
usando las llaves NUMERICAS reales del puzzle (matrixsumlist, yellowblueprimes,
longitudes del hint 2023), con microscopio de hill-climbing + ablacion (SIN fuerza bruta AES).
"""

import math
import random
import time
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def tokenize_2esc(s: str, e1: str, e2: str) -> list:
    t, i = [], 0
    while i < len(s):
        if s[i] in (e1, e2) and i + 1 < len(s):
            t.append(s[i : i + 2])
            i += 2
        else:
            t.append(s[i])
            i += 1
    return t


def num_key_order(key: list) -> list:
    return [idx for _, idx in sorted((v, i) for i, v in enumerate(key))]


def col_enc(seq: list, key: list) -> list:
    cols = len(key)
    order = num_key_order(key)
    out = []
    rows = (len(seq) + cols - 1) // cols
    for c in order:
        for r in range(rows):
            idx = r * cols + c
            if idx < len(seq):
                out.append(seq[idx])
    return out


def col_dec(seq: list, key: list) -> list:
    n = len(seq)
    cols = len(key)
    rows = (n + cols - 1) // cols
    rem = n % cols
    order = num_key_order(key)
    col_lens = [rows if (rem == 0 or c < rem) else rows - 1 for c in range(cols)]
    grid_cols = [[] for _ in range(cols)]
    pos = 0
    for c in order:
        ln = col_lens[c]
        grid_cols[c] = seq[pos : pos + ln]
        pos += ln
    out = []
    for r in range(rows):
        for c in range(cols):
            if r < len(grid_cols[c]):
                out.append(grid_cols[c][r])
    return out


def bigram_repeat_score(seq: list) -> float:
    bg = Counter(zip(seq, seq[1:]))
    n = len(seq) - 1
    return sum(c * (c - 1) for c in bg.values()) / max(1, n * (n - 1)) * 1000.0


ENG_FREQ = "ETAOINSHRDLCUMWFGYPBVKJXQZ"
COMMON_BI = {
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
COMMON_TRI = {
    "THE", "AND", "ING", "HER", "HAT", "HIS", "THA", "ERE", "FOR", "ENT",
    "ION", "TER", "WAS", "YOU", "ITH", "VER", "ALL", "WIT", "THI", "TIO",
    "OFT", "STH", "OTH", "RES", "ONT", "KEY", "PAS", "WOR", "BIT", "ONE",
}
BAD_BI = {"QZ", "ZQ", "QJ", "JQ", "QX", "XQ", "ZX", "XZ", "JV", "VJ", "QK", "KQ", "WX", "XW", "ZZ", "JJ", "QQ", "KK"}


def hill_climb(toks: list, restarts: int = 10, steps: int = 1600, seed: int = 42) -> tuple:
    rng = random.Random(seed)
    uniq = [t for t, _ in Counter(toks).most_common()]
    t2i = {t: i for i, t in enumerate(uniq)}
    seq = [t2i[t] for t in toks]
    k = len(uniq)
    bi_counts = Counter(zip(seq, seq[1:]))
    tri_counts = Counter(zip(seq, seq[1:], seq[2:]))

    def eval_map(mp: list) -> float:
        sc = 0.0
        for (a, b), cnt in bi_counts.items():
            bg = mp[a] + mp[b]
            w = COMMON_BI.get(bg, 0.0)
            if bg in BAD_BI:
                w -= 2.5
            sc += cnt * w
        for (a, b, c), cnt in tri_counts.items():
            if mp[a] + mp[b] + mp[c] in COMMON_TRI:
                sc += cnt * 4.5
        return sc

    best_sc = -1e9
    best_mp = None
    for r in range(restarts):
        mp = list(ENG_FREQ[:k])
        if r > 0:
            for _ in range(15):
                i, j = rng.sample(range(k), 2)
                mp[i], mp[j] = mp[j], mp[i]
        cur_sc = eval_map(mp)
        for st in range(steps):
            i, j = rng.sample(range(k), 2)
            mp[i], mp[j] = mp[j], mp[i]
            new_sc = eval_map(mp)
            if new_sc >= cur_sc:
                cur_sc = new_sc
            else:
                temp = 1.5 * (1.0 - st / steps)
                if temp > 0.05 and rng.random() < math.exp((new_sc - cur_sc) / temp):
                    cur_sc = new_sc
                else:
                    mp[i], mp[j] = mp[j], mp[i]
        if cur_sc > best_sc:
            best_sc = cur_sc
            best_mp = list(mp)
    return best_sc, "".join(best_mp[idx] for idx in seq)


def main():
    t0 = time.time()
    print("Hola jahm1997!")

    MSL_ROWS_14 = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
    MSL_COLS_14 = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]

    # 1) Controles positivos: simple y doble transposicion con matrixsumlist
    pt_436 = (
        "THEMATRIXHASYOUFOLLOWTHEWHITERABBITKNOCKKNOCKNEOTHESECRETPASSWORDIS"
        "HIDDENSOMEWHEREINSIDETHECRYPTICNUMBERSOFTHISPUZZLEANDONLYTHOSEWHO"
        "UNDERSTANDTHECAUSALITYPRINCIPLEWILLFINALLYUNLOCKTHEFIVEBITCOINS"
        "INTHECOSMICDUALITYBOOKTHEARCHITECTSAIDTORETURNTOTHESOURCECODESAND"
        "REINSERTTHEPRIMEBASICSBEFORECHOOSINGONEOFTWODOORSIFYOUKNOWHOWTHE"
        "ARRAYISINDEXEDYOUTHENKNOWTHATTHEFIRSTHINTISYOURLASTCOMMANDANDTHE"
        "VERYLASTSTEPISATRUEGIVEAWAYPROMISEDTOALLWHOSEEKTHETRUTH"
    )[:436].replace("Z", "S")
    rng = random.Random(7)
    alpha25 = list("ABCDEFGHIJKLMNOPQRSTUVWXY")
    rng.shuffle(alpha25)
    toks_pool = ["a", "b", "c", "d", "e", "f", "h"] + ["g" + c for c in "abcdefghi"] + ["i" + c for c in "abcdefghi"]
    enc_map = dict(zip(alpha25, toks_pool))
    ctrl_toks = [enc_map[c] for c in pt_436]

    c_single = col_enc(ctrl_toks, MSL_ROWS_14)
    c_double = col_enc(c_single, MSL_COLS_14)
    sc_bad, _ = hill_climb(c_double, restarts=6, steps=1000)
    rec_double = col_dec(col_dec(c_double, MSL_COLS_14), MSL_ROWS_14)
    sc_good, dec_good = hill_climb(rec_double, restarts=10, steps=1600)
    assert rec_double == ctrl_toks and sc_good > sc_bad + 150
    print(f"[OK] Control positivo DOBLE transposicion MSL: cifrado={sc_bad:.1f}, descifrado={sc_good:.1f} -> '{dec_good[:50]}'")

    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, _, _, _, _ = raw.split("z")
    faed = p0[195:]
    toks_faed = tokenize_2esc(faed, "g", "i")

    # Baseline bigram-repeat
    rng_sh = random.Random(42)
    sh_bg = []
    for _ in range(30):
        tmp = list(toks_faed)
        rng_sh.shuffle(tmp)
        sh_bg.append(bigram_repeat_score(tmp))
    mu_bg = sum(sh_bg) / len(sh_bg)
    sd_bg = math.sqrt(sum((x - mu_bg) ** 2 for x in sh_bg) / len(sh_bg))

    NUM_KEYS = {
        "MSL_R14": MSL_ROWS_14,
        "MSL_C14": MSL_COLS_14,
        "MSL_R15d": [int(c) for c in "610876654997879"],
        "MSL_C16d": [int(c) for c in "8108108736759668"],
        "MSL_B28": MSL_ROWS_14 + MSL_COLS_14,
        "MSL_B31d": [int(c) for c in "6108766549978798108108736759668"],
        "MSL_R14_mod10": [x % 10 for x in MSL_ROWS_14],
        "MSL_C14_mod10": [x % 10 for x in MSL_COLS_14],
        "YBP_7_13": [7, 13],
        "YBP_479484": [4, 7, 9, 4, 8, 4],
        "YBP_primes8": [5, 19, 23, 7, 11, 13, 17, 23],
        "HINT_8": [16, 13, 26, 7, 25, 39, 27, 8],
        "HINT_4": [25, 39, 27, 8],
    }

    # Paso A: Transposiciones simples
    all_seqs = []
    for kname, klist in NUM_KEYS.items():
        all_seqs.append((f"DEC({kname})", col_dec(toks_faed, klist)))
        all_seqs.append((f"ENC({kname})", col_enc(toks_faed, klist)))
        all_seqs.append((f"DEC_REV({kname})", col_dec(toks_faed[::-1], klist)))

    # Paso B: Doble transposicion con llaves principales
    MAIN_KEYS = ["MSL_R14", "MSL_C14", "MSL_R15d", "MSL_C16d", "YBP_primes8", "HINT_8"]
    for k1 in MAIN_KEYS:
        for k2 in MAIN_KEYS:
            all_seqs.append((f"2DEC({k1},{k2})", col_dec(col_dec(toks_faed, NUM_KEYS[k1]), NUM_KEYS[k2])))
            all_seqs.append((f"2ENC({k1},{k2})", col_enc(col_enc(toks_faed, NUM_KEYS[k1]), NUM_KEYS[k2])))

    scored_bg = []
    for lbl, seq in all_seqs:
        bg = bigram_repeat_score(seq)
        z = (bg - mu_bg) / max(1e-9, sd_bg)
        scored_bg.append((z, bg, lbl, seq))
    scored_bg.sort(key=lambda x: x[0], reverse=True)

    print(f"\nEvaluadas {len(all_seqs)} transposiciones numericas (simple + doble). Top 10 por bigram-repeat Z-score:")
    for z, bg, lbl, _ in scored_bg[:10]:
        print(f"  z={z:+5.2f} (bg={bg:.3f}) | {lbl}")

    # Correr Hill-Climbing en Top-12 por Z-score + IDENTITY + 4 shuffles de ablacion
    hc_targets = [(lbl, seq) for _, _, lbl, seq in scored_bg[:12]]
    hc_targets.append(("IDENTITY", toks_faed))
    for si in range(4):
        tmp = list(toks_faed)
        random.Random(200 + si).shuffle(tmp)
        hc_targets.append((f"SHUFFLE_{si}", tmp))

    hc_res = []
    for lbl, seq in hc_targets:
        sc, dec = hill_climb(seq, restarts=10, steps=1600, seed=42)
        hc_res.append((sc, lbl, dec[:65]))
    hc_res.sort(reverse=True)

    print("\nResultados Hill-Climbing sobre Top-12 transposiciones numericas vs ablacion:")
    for sc, lbl, prev in hc_res:
        print(f"  score={sc:6.1f} | {lbl:28s} -> '{prev}'")

    # Paso C: Transposicion numerica sobre crudo faed_570 -> re-tokenizar (g,i)
    raw_chars = list(faed)
    raw_ics = []
    for kname, klist in NUM_KEYS.items():
        for mode, fn in [("DEC", col_dec), ("ENC", col_enc)]:
            s_new = "".join(fn(raw_chars, klist))
            tk = tokenize_2esc(s_new, "g", "i")
            cnt = Counter(tk)
            n_tk = len(tk)
            ic_tk = sum(v * (v - 1) for v in cnt.values()) / max(1, n_tk * (n_tk - 1))
            raw_ics.append((ic_tk, len(cnt), n_tk, f"{mode}({kname})"))
    raw_ics.sort(reverse=True)
    print("\nPaso C (crudo faed_570 transpuesto numericamente -> re-tokenizado g,i) Top 5 IC:")
    for ic_tk, uniq, n_tk, lbl in raw_ics[:5]:
        print(f"  IC={ic_tk:.5f} | uniq={uniq:2d} | n_tok={n_tk:3d} | {lbl}")

    print(f"\nTiempo total: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
