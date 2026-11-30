"""
Exp 538 (Linea 3 - Microscopio puro, SIN fuerza bruta AES):
1) Control positivo sintetico: 436 letras de ingles real -> Straddling Checkerboard
   aleatorio (escapes g, i) -> Transposicion columnar (CAUSALITY). Verificar que
   tras invertir la transposicion, nuestro hill-climber de bigramas/trigramas/palabras
   recupera texto ingles legible (y falla antes de invertirla).
2) Auditar las top transposiciones de Exp 537 en faed_436:
   - COL_ENC(CAUSALITY) (z=+3.63)
   - COL_ENC(ARCHITECT) (z=+3.45)
   - COL_DEC_REV(MATRIXSUMLIST) (z=+3.31)
   - COL_DEC_REV(RABBIT), COL_DEC_REV(CHOICE), COL_DEC(ENTER), COL_DEC_REV(SHABEFANSTOO)
   - IDENTITY (control negativo conocido de Exp 309)
   - Rejillas 4x109, 109x4, 2x218, 218x2 + boustrofedon
   - 5 shuffles aleatorios de control de ablacion
"""

import math
import random
import time
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def tokenize_2esc(s: str, esc1: str, esc2: str) -> list:
    toks = []
    i = 0
    while i < len(s):
        if s[i] in (esc1, esc2) and i + 1 < len(s):
            toks.append(s[i : i + 2])
            i += 2
        else:
            toks.append(s[i])
            i += 1
    return toks


def key_order(key: str) -> list:
    return [idx for _, idx in sorted((ch, i) for i, ch in enumerate(key))]


def columnar_encrypt(seq: list, key: str) -> list:
    cols = len(key)
    order = key_order(key)
    out = []
    for c in order:
        for r in range((len(seq) + cols - 1) // cols):
            idx = r * cols + c
            if idx < len(seq):
                out.append(seq[idx])
    return out


def columnar_decrypt(seq: list, key: str) -> list:
    n = len(seq)
    cols = len(key)
    rows = (n + cols - 1) // cols
    rem = n % cols
    order = key_order(key)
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


# Fast English bigram + trigram log-score table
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


def score_text(s: str) -> float:
    sc = 0.0
    n = len(s)
    for i in range(n - 1):
        bg = s[i : i + 2]
        sc += COMMON_BI.get(bg, 0.0)
        if bg in BAD_BI:
            sc -= 2.5
    for i in range(n - 2):
        if s[i : i + 3] in COMMON_TRI:
            sc += 4.5
    return sc


def hill_climb(toks: list, restarts: int = 12, steps: int = 1800, seed: int = 123) -> tuple:
    rng = random.Random(seed)
    uniq = [t for t, _ in Counter(toks).most_common()]
    # Map tokens to integer indices 0..k-1 for speed
    t2i = {t: i for i, t in enumerate(uniq)}
    seq = [t2i[t] for t in toks]
    k = len(uniq)
    letters = list(ENG_FREQ[: max(26, k)])

    # Precompute bigram counts of token indices (makes scoring O(k^2) instead of O(N)!)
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
        if r == 0:
            mp = list(ENG_FREQ[:k])
        else:
            # Frequency-biased shuffle
            mp = list(ENG_FREQ[:k])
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
                # Simulated annealing tiny acceptance early
                temp = 1.5 * (1.0 - st / steps)
                if temp > 0.05 and rng.random() < math.exp((new_sc - cur_sc) / temp):
                    cur_sc = new_sc
                else:
                    mp[i], mp[j] = mp[j], mp[i]
        if cur_sc > best_sc:
            best_sc = cur_sc
            best_mp = list(mp)

    decoded = "".join(best_mp[idx] for idx in seq)
    return best_sc, decoded


def main():
    t0 = time.time()
    print("Hola jahm1997!")

    # 1) Control positivo sintetico (436 chars de ingles real)
    pt_436 = (
        "THEMATRIXHASYOUFOLLOWTHEWHITERABBITKNOCKKNOCKNEOTHESECRETPASSWORDIS"
        "HIDDENSOMEWHEREINSIDETHECRYPTICNUMBERSOFTHISPUZZLEANDONLYTHOSEWHO"
        "UNDERSTANDTHECAUSALITYPRINCIPLEWILLFINALLYUNLOCKTHEFIVEBITCOINS"
        "INTHECOSMICDUALITYBOOKTHEARCHITECTSAIDTORETURNTOTHESOURCECODESAND"
        "REINSERTTHEPRIMEBASICSBEFORECHOOSINGONEOFTWODOORSIFYOUKNOWHOWTHE"
        "ARRAYISINDEXEDYOUTHENKNOWTHATTHEFIRSTHINTISYOURLASTCOMMANDANDTHE"
        "VERYLASTSTEPISATRUEGIVEAWAYPROMISEDTOALLWHOSEEKTHETRUTH"
    )[:436]
    # Build random 25-char checkerboard (singles a,b,c,d,e,f,h; escapes g,i)
    pt_25 = pt_436.replace("Z", "S")
    rng = random.Random(7)
    alpha25 = list("ABCDEFGHIJKLMNOPQRSTUVWXY")
    rng.shuffle(alpha25)
    singles = ["a", "b", "c", "d", "e", "f", "h"]
    toks_pool = singles + ["g" + c for c in "abcdefghi"] + ["i" + c for c in "abcdefghi"]
    enc_map = dict(zip(alpha25, toks_pool))
    ctrl_toks = [enc_map[ch] for ch in pt_25]
    ctrl_cipher = columnar_encrypt(ctrl_toks, "CAUSALITY")

    sc_wrong, dec_wrong = hill_climb(ctrl_cipher, restarts=8, steps=1200)
    ctrl_untrans = columnar_decrypt(ctrl_cipher, "CAUSALITY")
    sc_right, dec_right = hill_climb(ctrl_untrans, restarts=12, steps=1800)
    print(f"[CONTROL POSITIVO] Sin destransponer: score={sc_wrong:.1f} -> '{dec_wrong[:55]}'")
    print(f"[CONTROL POSITIVO] Destranspuesto   : score={sc_right:.1f} -> '{dec_right[:55]}'")
    assert sc_right > sc_wrong + 150

    # 2) Cargar faed_436 real
    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, _, _, _, _ = raw.split("z")
    faed = p0[195:]
    toks_faed = tokenize_2esc(faed, "g", "i")

    candidates = [
        ("IDENTITY", toks_faed),
        ("COL_ENC(CAUSALITY)", columnar_encrypt(toks_faed, "CAUSALITY")),
        ("COL_ENC(ARCHITECT)", columnar_encrypt(toks_faed, "ARCHITECT")),
        ("COL_DEC_REV(MATRIXSUMLIST)", columnar_decrypt(toks_faed[::-1], "MATRIXSUMLIST")),
        ("COL_DEC_REV(RABBIT)", columnar_decrypt(toks_faed[::-1], "RABBIT")),
        ("COL_DEC_REV(CHOICE)", columnar_decrypt(toks_faed[::-1], "CHOICE")),
        ("COL_DEC(ENTER)", columnar_decrypt(toks_faed, "ENTER")),
        ("COL_DEC_REV(SHABEFANSTOO)", columnar_decrypt(toks_faed[::-1], "SHABEFANSTOO")),
        ("COL_DEC(CAUSALITY)", columnar_decrypt(toks_faed, "CAUSALITY")),
        ("COL_DEC(ARCHITECT)", columnar_decrypt(toks_faed, "ARCHITECT")),
        ("GRID_4x109", [toks_faed[r * 109 + c] for c in range(109) for r in range(4)]),
        ("GRID_109x4", [toks_faed[r * 4 + c] for c in range(4) for r in range(109)]),
        ("GRID_2x218", [toks_faed[r * 218 + c] for c in range(218) for r in range(2)]),
    ]
    # 5 shuffles de ablacion
    for s_i in range(5):
        tmp = list(toks_faed)
        random.Random(100 + s_i).shuffle(tmp)
        candidates.append((f"SHUFFLE_{s_i}", tmp))

    print("\nResultados Hill-Climbing sobre faed_436 (vs shuffles de ablacion):")
    results = []
    for label, seq in candidates:
        sc, dec = hill_climb(seq, restarts=12, steps=1800, seed=42)
        results.append((sc, label, dec[:70]))

    results.sort(reverse=True)
    for sc, label, prev in results:
        print(f"  score={sc:6.1f} | {label:28s} -> '{prev}'")

    print(f"\nTiempo total: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
