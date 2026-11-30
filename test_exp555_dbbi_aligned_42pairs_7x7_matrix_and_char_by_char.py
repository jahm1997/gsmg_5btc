"""
EXP 555: dbbi (91 chars, 100% dbbi only) — Corrected 42 Pairs (R5/R6 C10 alignment fix),
7x7 Matrix (49 elements: in_row_natural & canonical), Genesis 14x14 (r-c)%4==3 comparison,
Quadgram SA, Polybius/Nihilist/Bifid with 'ggefbia', Base 8/9/10 char-by-char, and gsmg_oracle.py.
"""

import os
import sys
import math
import time
import base64
import hashlib
import random
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle

ENGLISH_ALPHA = "ETAOINSHRDLCUMWFGYPBVKJXQZ"
VOWELS = ["E", "A", "O", "I", "U"]
SHORT_WORDS = {
    "A", "I", "IS", "IN", "IT", "OF", "TO", "ON", "AT", "BY", "OR", "AS", "AN",
    "BE", "NO", "SO", "UP", "DO", "GO", "HE", "WE", "ME", "MY",
    "THE", "AND", "FOR", "ARE", "BUT", "NOT", "YOU", "ALL", "CAN", "WAS", "ONE",
    "OUR", "OUT", "KEY", "NOW", "USE", "WAY", "WHO", "HEX", "BIT", "SUM",
}

GENESIS_14X14 = [
    [0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 0],
    [1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1],
    [1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1],
    [0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1],
    [0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0],
    [1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1],
    [1, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0],
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1],
    [1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1],
    [1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1],
    [1, 1, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0],
    [0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1],
]


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        raw = f.read().strip()
        return raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))


def load_quadgrams(path: str) -> tuple[dict[str, float], float]:
    qg = {}
    min_val = 0.0
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) == 2:
                val = float(parts[1])
                qg[parts[0].upper()] = val
                if val < min_val:
                    min_val = val
    return qg, min_val - 1.5


def ioc(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    counts = Counter(seq)
    return sum(v * (v - 1) for v in counts.values()) / (n * (n - 1))


def score_quadgrams_plain(text: str, qg: dict[str, float], floor: float) -> float:
    clean = text.replace(" ", "")
    if len(clean) < 4:
        return -999.0
    return sum(qg.get(clean[i : i + 4], floor) for i in range(len(clean) - 3))


def score_quadgrams_with_spaces(text: str, qg: dict[str, float], floor: float) -> float:
    words = [w for w in text.split(" ") if w]
    if not words:
        return -999.0
    s = 0.0
    for w in words:
        if len(w) <= 3:
            s += 2.0 * len(w) if w in SHORT_WORDS else -2.5
        else:
            for i in range(len(w) - 3):
                s += qg.get(w[i : i + 4], floor)
    clean = text.replace(" ", "")
    for i in range(len(clean) - 3):
        s += 0.25 * qg.get(clean[i : i + 4], floor)
    return s


def solve_quadgram_sa(
    tokens: list[str],
    qg: dict[str, float],
    floor: float,
    space_token: str | None = None,
    vowel_token: str | None = None,
    seed: int = 42,
    steps: int = 12000,
) -> tuple[str, float, dict[str, str]]:
    rng = random.Random(seed)
    counts = Counter(t for t in tokens if t != space_token)
    uniq = [t for t, _ in counts.most_common()]
    if len(uniq) > len(ENGLISH_ALPHA):
        return "", -9999.0, {}

    mapping: dict[str, str] = {}
    if space_token is not None and space_token in tokens:
        mapping[space_token] = " "

    if vowel_token is not None and vowel_token in uniq:
        mapping[vowel_token] = "E"
        other_uniq = [t for t in uniq if t != vowel_token]
        avail_alpha = [c for c in ENGLISH_ALPHA if c != "E"]
        for i, t in enumerate(other_uniq):
            mapping[t] = avail_alpha[i]
    else:
        for i, t in enumerate(uniq):
            mapping[t] = ENGLISH_ALPHA[i]

    used = {mapping[t] for t in uniq}
    unused = [c for c in ENGLISH_ALPHA if c not in used]

    scorer = score_quadgrams_with_spaces if space_token else score_quadgrams_plain
    cur_text = "".join(mapping[t] for t in tokens)
    cur_score = scorer(cur_text, qg, floor)
    best_text, best_score = cur_text, cur_score
    best_map = dict(mapping)

    for step in range(steps):
        temp = max(0.05, 4.0 * (1.0 - step / steps))
        t1 = rng.choice(uniq)

        if t1 == vowel_token:
            # Keep vowel_token constrained to VOWELS
            cand_v = rng.choice(VOWELS)
            if cand_v == mapping[t1]:
                continue
            if cand_v in unused:
                old_c = mapping[t1]
                mapping[t1] = cand_v
                unused.remove(cand_v)
                unused.append(old_c)
                swap_back = ("u", t1, old_c, cand_v)
            else:
                t2 = next(k for k in uniq if mapping[k] == cand_v)
                mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
                swap_back = ("s", t1, t2)
        elif unused and rng.random() < 0.35:
            old_c = mapping[t1]
            new_c = rng.choice(unused)
            mapping[t1] = new_c
            unused.remove(new_c)
            unused.append(old_c)
            swap_back = ("u", t1, old_c, new_c)
        else:
            t2 = rng.choice(uniq)
            if t1 == t2 or t2 == vowel_token:
                continue
            mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
            swap_back = ("s", t1, t2)

        nxt_text = "".join(mapping[t] for t in tokens)
        nxt_score = scorer(nxt_text, qg, floor)
        delta = nxt_score - cur_score
        if delta >= 0 or rng.random() < math.exp(delta / temp):
            cur_text, cur_score = nxt_text, nxt_score
            if cur_score > best_score:
                best_text, best_score = cur_text, cur_score
                best_map = dict(mapping)
        else:
            if swap_back[0] == "u":
                _, tt, oc, nc = swap_back
                mapping[tt] = oc
                unused.remove(oc)
                unused.append(nc)
            else:
                _, tt1, tt2 = swap_back
                mapping[tt1], mapping[tt2] = mapping[tt2], mapping[tt1]

    return best_text, best_score, best_map


def spiral_indices(R: int, C: int, cw: bool = True) -> list[tuple[int, int]]:
    grid = [[False] * C for _ in range(R)]
    res = []
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)] if cw else [(1, 0), (0, 1), (-1, 0), (0, -1)]
    r = c = d = 0
    for _ in range(R * C):
        res.append((r, c))
        grid[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if 0 <= nr < R and 0 <= nc < C and not grid[nr][nc]:
            r, c = nr, nc
        else:
            d = (d + 1) % 4
            r, c = r + dirs[d][0], c + dirs[d][1]
    return res


def matrix_readings(mat: list[list]) -> dict[str, list]:
    R, C = len(mat), len(mat[0])
    base = {
        "row": [mat[r][c] for r in range(R) for c in range(C)],
        "col": [mat[r][c] for c in range(C) for r in range(R)],
        "bous_row": [mat[r][c] for r in range(R) for c in (range(C) if r % 2 == 0 else range(C - 1, -1, -1))],
        "bous_col": [mat[r][c] for c in range(C) for r in (range(R) if c % 2 == 0 else range(R - 1, -1, -1))],
        "spiral_cw": [mat[r][c] for r, c in spiral_indices(R, C, True)],
        "spiral_ccw": [mat[r][c] for r, c in spiral_indices(R, C, False)],
    }
    diag = []
    for k in range(R + C - 1):
        for r in range(R):
            c = k - r
            if 0 <= c < C:
                diag.append(mat[r][c])
    base["diag"] = diag
    out = {}
    for k, v in base.items():
        out[k] = v
        out[k + "_rev"] = v[::-1]
    return out


def make_keyed_alpha(kw: str, size: int = 27) -> str:
    seen = []
    for c in kw.lower() + "abcdefghijklmnopqrstuvwxyz.":
        if c not in seen:
            seen.append(c)
        if len(seen) == size:
            break
    return "".join(seen)


def encode_base_n_3digits(data: bytes, base: int) -> str:
    if base == 8:
        return "".join(f"{b:03o}" for b in data)
    out = []
    for b in data:
        d2 = b // (base * base)
        rem = b % (base * base)
        d1 = rem // base
        d0 = rem % base
        out.append(f"{d2}{d1}{d0}")
    return "".join(out)


def decode_base_n_3digits(digits: list[int], base: int) -> bytes:
    if any(d < 0 or d >= base for d in digits):
        return b""
    n = (len(digits) // 3) * 3
    res = bytearray()
    for i in range(0, n, 3):
        val = digits[i] * (base * base) + digits[i + 1] * base + digits[i + 2]
        if 0 <= val <= 255:
            res.append(val)
    return bytes(res)


def check_bytes_signal(bs: bytes, label: str, byte_hits: list, cands: set[str], check_ascii_racha: bool = True):
    if not bs:
        return
    if check_ascii_racha:
        r = gsmg_oracle.racha_imprimible(bs)
        if r >= 24:
            byte_hits.append(("ASCII_RACHA>=24", label, r, bs[:64]))
            try:
                cands.add(bs.decode("ascii", errors="ignore").strip())
            except Exception:
                pass
    else:
        # For +32 shifted projections (printable by construction), only flag strong alphanumeric runs
        alnum_run = 0
        max_alnum = 0
        for b in bs:
            if 48 <= b <= 57 or 65 <= b <= 90 or 97 <= b <= 122:
                alnum_run += 1
                if alnum_run > max_alnum:
                    max_alnum = alnum_run
            else:
                alnum_run = 0
        if max_alnum >= 12:
            byte_hits.append(("ALNUM_RUN>=12", label, max_alnum, bs[:64]))
            try:
                cands.add(bs.decode("ascii", errors="ignore").strip())
            except Exception:
                pass
    if len(bs) >= 32:
        for off in range(len(bs) - 31):
            ok, w = gsmg_oracle.check_secp256k1_privkey(bs[off : off + 32])
            if ok:
                byte_hits.append(("SECP256K1", label, off, w))


def run_positive_controls(qg: dict[str, float], floor: float):
    print("[0] Verificando controles positivos...")
    # Control 1: gsmg_oracle on ct_phase32.txt
    ct_p32 = load_ct("ct_phase32.txt")
    pw_p32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        ct_p32, hashlib.sha256(pw_p32.encode()).hexdigest().encode(), md="sha256"
    )
    assert res_p32 is not None and res_p32["tipo"] == "ASCII_TEXT" and res_p32["racha"] == 447, f"Ctrl 1 failed: {res_p32}"
    print(f"  [CTRL 1 PASS] gsmg_oracle ct_phase32 -> tipo={res_p32['tipo']}, racha={res_p32['racha']}")

    # Control 2: Quadgram SA on 42-char English phrase (with spaces encoded as 'be')
    ctrl_phrase = "THE PRIVATE KEYS BELONG TO HALF AND BETTER"
    assert len(ctrl_phrase) == 42
    rng = random.Random(123)
    letters = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    shuffled = list(letters)
    rng.shuffle(shuffled)
    enc_map = dict(zip(letters, shuffled))
    enc_map[" "] = "be"
    ctrl_tokens = [enc_map[ch] for ch in ctrl_phrase]
    best_txt, best_sc, _ = solve_quadgram_sa(
        ctrl_tokens, qg, floor, space_token="be", seed=7, steps=12000
    )
    exact_matches = sum(1 for a, b in zip(best_txt, ctrl_phrase) if a == b)
    assert best_sc > -110.0 and exact_matches >= 28, f"Ctrl 2 failed: sc={best_sc}, matches={exact_matches}, txt={best_txt}"
    print(f"  [CTRL 2 PASS] Quadgram SA 42-char phrase -> score={best_sc:.2f}, exact={exact_matches}/42: {best_txt}")

    # Control 3: Base 8 / 9 / 10 3-digit char-by-char roundtrip
    ctrl_bytes = b"GSMG_EXP555_BASE8_9_10_OK"
    for base in (8, 9, 10):
        s_enc = encode_base_n_3digits(ctrl_bytes, base)
        dec = decode_base_n_3digits([int(ch) for ch in s_enc], base)
        assert dec == ctrl_bytes, f"Ctrl 3 failed for base {base}: {dec!r}"
    print("  [CTRL 3 PASS] Base 8/9/10 char-by-char roundtrip 100% exact")


def main():
    t0 = time.time()
    print("=" * 80)
    print("EXP 555: dbbi (91) — 42 PARES ALINEADOS (FIX R5/R6 C10) + MATRIZ 7x7 + ORACLE")
    print("=" * 80)

    qg_path = os.path.join(BASE_DIR, "quadgrams_generated.tsv")
    qg, floor = load_quadgrams(qg_path)
    run_positive_controls(qg, floor)

    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi = raw[:91]
    assert len(dbbi) == 91
    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]

    # Buggy baseline (for comparison)
    buggy_pairs = [r[c : c + 2] for r in rows for c in range(0, 12, 2)]
    buggy_ioc = ioc(buggy_pairs)

    # Corrected extraction: R0..R4 lose C12; R5..R6 lose C10 (6th pair at C11..C12)
    pairs_42 = []
    pairs_grid_7x6 = []
    loose_7 = []
    mat_natural = []
    mat_canonical = []

    for r_idx, r in enumerate(rows):
        if r_idx < 5:
            rp = [r[0:2], r[2:4], r[4:6], r[6:8], r[8:10], r[10:12]]
            loose = r[12]
            nat_row = rp + [loose]
            can_row = rp + [loose]
        else:
            rp = [r[0:2], r[2:4], r[4:6], r[6:8], r[8:10], r[11:13]]
            loose = r[10]
            nat_row = [r[0:2], r[2:4], r[4:6], r[6:8], r[8:10], loose, r[11:13]]
            can_row = rp + [loose]
        pairs_42.extend(rp)
        pairs_grid_7x6.append(rp)
        loose_7.append(loose)
        mat_natural.append(nat_row)
        mat_canonical.append(can_row)

    uniq_counts = Counter(pairs_42)
    corr_ioc = ioc(pairs_42)
    loose_1based = [ord(ch) - 96 for ch in loose_7]
    loose_0based = [ord(ch) - 97 for ch in loose_7]

    assert len(pairs_42) == 42
    assert len(uniq_counts) == 22
    assert loose_7 == ["g", "g", "e", "f", "b", "i", "a"]
    assert loose_1based == [7, 7, 5, 6, 2, 9, 1]
    assert uniq_counts["be"] == 9 and uniq_counts["bf"] == 6

    print("\n[1] Extracción corregida de 42 pares + 7 letras sueltas:")
    print(f"  Buggy pairs42     : 42 tokens, {len(set(buggy_pairs))} únicos, IoC = {buggy_ioc:.6f}")
    print(f"  Corregido pairs42 : 42 tokens, {len(uniq_counts)} únicos, IoC = {corr_ioc:.6f}")
    print(f"  Top pares         : {uniq_counts.most_common(10)}")
    print(f"  7 letras sueltas  : {''.join(loose_7)} -> 1-based={loose_1based}, 0-based={loose_0based}")

    cands: set[str] = set()
    byte_hits: list = []

    # =========================================================================
    # PARTE (A): CRIPTOANÁLISIS COMPLETO DE LOS 42 PARES CORREGIDOS (22 ÚNICOS)
    # =========================================================================
    print("\n[A] Criptoanálisis de los 42 pares corregidos (22 únicos):")
    row_iocs = [round(ioc(r), 4) for r in pairs_grid_7x6]
    col_iocs = [round(ioc([pairs_grid_7x6[r][c] for r in range(7)]), 4) for c in range(6)]
    print(f"  IoC por fila (7x6): {row_iocs}")
    print(f"  IoC por col  (7x6): {col_iocs}")

    # Readings of 7x6
    readings_7x6 = {
        "row": [pairs_grid_7x6[r][c] for r in range(7) for c in range(6)],
        "col": [pairs_grid_7x6[r][c] for c in range(6) for r in range(7)],
        "bous_row": [pairs_grid_7x6[r][c] for r in range(7) for c in (range(6) if r % 2 == 0 else range(5, -1, -1))],
        "bous_col": [pairs_grid_7x6[r][c] for c in range(6) for r in (range(7) if c % 2 == 0 else range(6, -1, -1))],
    }
    readings_7x6["row_rev"] = readings_7x6["row"][::-1]
    readings_7x6["col_rev"] = readings_7x6["col"][::-1]

    sa_modes = [
        ("mono", None, None),
        ("be_space", "be", None),
        ("bf_space", "bf", None),
        ("be_space_bf_vowel", "be", "bf"),
    ]

    print("  Ejecutando Quadgram SA (6 lecturas x 4 modos x 4 seeds x 12.000 pasos)...")
    best_sa_results = []
    for rname, toks in readings_7x6.items():
        for mname, sp_tok, vw_tok in sa_modes:
            best_sc = -9999.0
            best_txt = ""
            for seed in (11, 22, 33, 44):
                txt, sc, _ = solve_quadgram_sa(
                    toks, qg, floor, space_token=sp_tok, vowel_token=vw_tok, seed=seed, steps=12000
                )
                if sc > best_sc:
                    best_sc = sc
                    best_txt = txt
            best_sa_results.append((best_sc, rname, mname, best_txt))
            cands.add(best_txt)
            cands.add(best_txt.lower())
            cands.add(best_txt.replace(" ", ""))
            cands.add(best_txt.replace(" ", "").lower())

    best_sa_results.sort(reverse=True)
    for sc, rname, mname, txt in best_sa_results[:6]:
        print(f"    SA top: score={sc:7.2f} [{rname:8s} | {mname:17s}] -> {txt}")

    # Polybius / Nihilist / Bifid with 7 loose letters 'ggefbia'
    print("  Ejecutando Polybius / Nihilist / Bifid con clave de fila 'ggefbia'...")
    keywords = [
        "abcdefghijklmnopqrstuvwxyz.",
        "fubcdoralethingkymvpsjqzxw.",
        "thematrixhasyou",
        "causality",
        "thispassword",
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    ]

    # Polybius 3x9 / 9x9 & Nihilist with ggefbia as row key
    for kw in keywords:
        alpha27 = make_keyed_alpha(kw, 27)
        alpha36 = make_keyed_alpha(kw + "0123456789", 36)
        for r_shift_sign in (0, 1, -1):
            out_9x3 = []
            out_9x3_yx = []
            out_nih36 = []
            for r_idx in range(7):
                k1 = loose_1based[r_idx]
                k0 = loose_0based[r_idx]
                for p in pairs_grid_7x6[r_idx]:
                    x0, y0 = ord(p[0]) - 97, ord(p[1]) - 97
                    xr = (x0 + r_shift_sign * k0) % 9
                    yr = (y0 + r_shift_sign * k0) % 9
                    out_9x3.append(alpha27[(xr * 9 + yr) % 27])
                    out_9x3_yx.append(alpha27[(yr * 9 + xr) % 27])
                    # Also Nihilist subtraction mod 36 (kept in its own 42-char list)
                    val = (x0 + 1) * 10 + (y0 + 1)
                    if r_shift_sign != 0:
                        val_sub = (val - r_shift_sign * (10 * k1 + k1)) % 36
                        out_nih36.append(alpha36[val_sub])
            s1 = "".join(out_9x3)
            s2 = "".join(out_9x3_yx)
            cands.update([s1, s1[::-1], s2, s2[::-1]])
            if out_nih36:
                s3 = "".join(out_nih36)
                cands.update([s3, s3[::-1]])

    # Nihilist direct: (10*x + y) - row_key -> 5x5 / 6x6 / ASCII
    for r_mode in ("1based", "0based", "11x"):
        vals = []
        for r_idx in range(7):
            k = loose_1based[r_idx] if r_mode == "1based" else (loose_0based[r_idx] if r_mode == "0based" else 11 * loose_1based[r_idx])
            for p in pairs_grid_7x6[r_idx]:
                x1, y1 = ord(p[0]) - 96, ord(p[1]) - 96
                vals.append(10 * x1 + y1 - k)
        s_a1 = "".join(chr((v % 26) + 97) for v in vals)
        s_asc = "".join(chr(v) for v in vals if 32 <= v <= 126)
        cands.update([s_a1, s_a1[::-1], s_asc])

    # Bifid on 84 digits (row-by-row 12 digits -> 6+6, and full 84 -> 42+42, and period-7)
    digits_1 = [ord(ch) - 96 for p in pairs_42 for ch in p]
    digits_0 = [d - 1 for d in digits_1]
    for d_arr, base_d in [(digits_1, 1), (digits_0, 0)]:
        # Full 84 split 42+42
        half1, half2 = d_arr[:42], d_arr[42:]
        bif_pairs = [(a, b) for a, b in zip(half1, half2)]
        # Per-row 12 split 6+6, shifted by loose_0based[r]
        bif_row_pairs = []
        for r_idx in range(7):
            rd = [ord(ch) - 97 for p in pairs_grid_7x6[r_idx] for ch in p]
            k = loose_0based[r_idx]
            for a, b in zip(rd[:6], rd[6:]):
                bif_row_pairs.append(((a - k) % 9, (b - k) % 9))
        for kw in keywords[:4]:
            alpha27 = make_keyed_alpha(kw, 27)
            s_full = "".join(alpha27[((a - base_d) * 9 + (b - base_d)) % 27] for a, b in bif_pairs)
            s_row = "".join(alpha27[(a * 9 + b) % 27] for a, b in bif_row_pairs)
            cands.update([s_full, s_full[::-1], s_row, s_row[::-1]])

    # =========================================================================
    # PARTE (B): MATRIZ 7x7 = 49 ELEMENTOS, GÉNESIS (r-c)%4==3 Y BASE 8/9/10
    # =========================================================================
    print("\n[B] Evaluación de la Matriz 7x7 = 49 elementos (in_row_natural & canonical):")

    def tok_b9_0(t: str) -> int:
        return (ord(t[0]) - 97) * 9 + (ord(t[1]) - 97) if len(t) == 2 else (ord(t) - 97)

    def tok_b10_0(t: str) -> int:
        return (ord(t[0]) - 97) * 10 + (ord(t[1]) - 97) if len(t) == 2 else (ord(t) - 97)

    def tok_b10_1(t: str) -> int:
        return (ord(t[0]) - 96) * 10 + (ord(t[1]) - 96) if len(t) == 2 else (ord(t) - 96)

    mats_num = {}
    for layout_name, mat_tok in [("in_row_natural", mat_natural), ("canonical", mat_canonical)]:
        for mname, fn in [("b9_0", tok_b9_0), ("b10_0", tok_b10_0), ("b10_1", tok_b10_1)]:
            num_m = [[fn(t) for t in row] for row in mat_tok]
            rsums = [sum(row) for row in num_m]
            csums = [sum(num_m[r][c] for r in range(7)) for c in range(7)]
            diag = (sum(num_m[i][i] for i in range(7)), sum(num_m[i][6 - i] for i in range(7)))
            mats_num[(layout_name, mname)] = (num_m, rsums, csums, diag)
            if mname == "b9_0":
                print(f"  [{layout_name:14s} | b9_0] rsums={rsums} csums={csums} diag={diag}")

    # Assert exact DeepInvestigator metrics
    assert mats_num[("in_row_natural", "b9_0")][2] == [220, 345, 179, 99, 284, 131, 49]
    assert mats_num[("in_row_natural", "b9_0")][3] == (163, 179)
    assert mats_num[("canonical", "b9_0")][2] == [220, 345, 179, 99, 284, 150, 30]
    assert mats_num[("canonical", "b9_0")][3] == (156, 179)

    # Genesis 14x14 (r - c) % 4 == 3 -> 49 cells
    gen_49_cells = [(r, c, GENESIS_14X14[r][c]) for r in range(14) for c in range(14) if (r - c) % 4 == 3]
    gen_49_bits = [b for _, _, b in gen_49_cells]
    assert len(gen_49_bits) == 49
    assert sum(gen_49_bits) == 21 and (49 - sum(gen_49_bits)) == 28

    # Compare 7x7 with Genesis 49 bits
    for layout_name in ("in_row_natural", "canonical"):
        num_m, _, _, _ = mats_num[(layout_name, "b9_0")]
        flat = [v for row in num_m for v in row]
        ones_vals = [v for v, b in zip(flat, gen_49_bits) if b == 1]
        zeros_vals = [v for v, b in zip(flat, gen_49_bits) if b == 0]
        parity_match = sum(1 for v, b in zip(flat, gen_49_bits) if (v % 2) == b)
        print(
            f"  [Genesis 49 vs {layout_name:14s}] ones_sum={sum(ones_vals)} (n=21), "
            f"zeros_sum={sum(zeros_vals)} (n=28), parity_match={parity_match}/49"
        )
        # Candidate strings from masked selections & bit-ops
        for arr in (ones_vals, zeros_vals, [v ^ b for v, b in zip(flat, gen_49_bits)], [v + b for v, b in zip(flat, gen_49_bits)]):
            cands.add("".join(str(v) for v in arr))
            cands.add("".join(chr((v % 26) + 97) for v in arr))
            check_bytes_signal(bytes(v % 256 for v in arr), f"genesis_{layout_name}", byte_hits, cands)

    # Char-by-char ASCII decoding in Base 8 / 9 / 10
    print("  Ejecutando decodificación ASCII char-by-char en Base 8 / 9 / 10...")
    # 1) On 7x7 matrix readings (b9_0, b10_0, b10_1)
    for layout_name in ("in_row_natural", "canonical"):
        for mname in ("b9_0", "b10_0", "b10_1"):
            num_m, _, _, _ = mats_num[(layout_name, mname)]
            for rname, seq in matrix_readings(num_m).items():
                # Direct bytes (0..255), +32 shift, and mod 256
                bs_raw = bytes(v % 256 for v in seq)
                bs_sh32 = bytes((v + 32) % 256 for v in seq)
                check_bytes_signal(bs_raw, f"7x7_{layout_name}_{mname}_{rname}_raw", byte_hits, cands)
                check_bytes_signal(bs_sh32, f"7x7_{layout_name}_{mname}_{rname}_sh32", byte_hits, cands, check_ascii_racha=False)
                try:
                    cands.add(bs_sh32.decode("ascii", errors="ignore").strip())
                except Exception:
                    pass
                # Printable ASCII projection
                s_pr = "".join(chr(v) for v in seq if 32 <= v <= 126)
                if len(s_pr) >= 8:
                    cands.add(s_pr)

    # 2) On dbbi (91 chars) 7x13 & 13x7 readings in Base 8 / 9 / 10 char-by-char (3-digit & 2-digit)
    dbbi_7x13 = [list(r) for r in rows]
    dbbi_13x7 = [[dbbi[r * 7 + c] for c in range(7)] for r in range(13)]
    digit_maps = {
        "a0": {chr(97 + i): i for i in range(9)},
        "a1": {chr(97 + i): i + 1 for i in range(9)},
        "i0": {chr(97 + i): 8 - i for i in range(9)},
        "i1": {chr(97 + i): 9 - i for i in range(9)},
    }
    for gname, gmat in [("7x13", dbbi_7x13), ("13x7", dbbi_13x7)]:
        for rname, seq in matrix_readings(gmat).items():
            for dname, dmap in digit_maps.items():
                digs = [dmap[ch] for ch in seq]
                for base in (8, 9, 10):
                    # 3-digit char-by-char
                    bs3 = decode_base_n_3digits(digs, base)
                    check_bytes_signal(bs3, f"dbbi_{gname}_{rname}_{dname}_b{base}_3d", byte_hits, cands)
                    # 2-digit char-by-char (pairs of digits)
                    if all(d < base for d in digs):
                        bs2 = bytes((digs[i] * base + digs[i + 1]) % 256 for i in range(0, len(digs) - 1, 2))
                        check_bytes_signal(bs2, f"dbbi_{gname}_{rname}_{dname}_b{base}_2d", byte_hits, cands)

    # 3) On 84-char pair stream (7x12 without the 7 loose letters -> 84 = 28*3 = 42*2)
    pairs_7x12 = [list("".join(row)) for row in pairs_grid_7x6]
    for rname, seq in matrix_readings(pairs_7x12).items():
        for dname, dmap in digit_maps.items():
            digs = [dmap[ch] for ch in seq]
            for base in (8, 9, 10):
                bs3 = decode_base_n_3digits(digs, base)
                check_bytes_signal(bs3, f"pairs84_{rname}_{dname}_b{base}_3d", byte_hits, cands)
                if all(d < base for d in digs):
                    bs2 = bytes((digs[i] * base + digs[i + 1]) % 256 for i in range(0, len(digs) - 1, 2))
                    check_bytes_signal(bs2, f"pairs84_{rname}_{dname}_b{base}_2d", byte_hits, cands)

    # =========================================================================
    # PARTE (C): EVALUACIÓN EN gsmg_oracle.py
    # =========================================================================
    print(f"\n[C] Evaluando candidatos en gsmg_oracle.py (byte_hits={len(byte_hits)}, cands_base={len(cands)})...")
    cts = {
        "salph_inner": load_ct("ct_salphaseion.txt"),
        "p32_trailing": load_ct("ct_p32_trailing.txt"),
        "cosmic": load_ct("ct_cosmic.txt"),
    }

    # Add structural candidates from corrected 42 pairs & 7x7
    cands.add("".join(loose_7))
    cands.add("".join(loose_7)[::-1])
    cands.add("".join(str(x) for x in loose_1based))
    cands.add("".join(str(x) for x in loose_0based))
    cands.add("".join(pairs_42))
    cands.add("".join(p[0] for p in pairs_42))
    cands.add("".join(p[1] for p in pairs_42))

    passphrases: set[bytes] = set()
    for c in cands:
        if not c:
            continue
        b_raw = c.encode("utf-8", errors="ignore")
        h1 = hashlib.sha256(b_raw).hexdigest().encode("ascii")
        h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
        passphrases.update([b_raw, h1, h2])

    aes_evals = 0
    aes_hits = []
    for ct_name, ct_bytes in cts.items():
        for pw in passphrases:
            for md in ("sha256", "md5"):
                aes_evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, pw, md=md)
                if res is not None:
                    aes_hits.append((ct_name, md, pw[:48], res))

    dt = time.time() - t0
    print("\n" + "=" * 80)
    print(f"RESUMEN EXP 555 ({dt:.2f}s):")
    print(f"  Passphrases únicas : {len(passphrases)}")
    print(f"  Evaluaciones AES   : {aes_evals}")
    print(f"  Byte/SECP256K1 hits: {len(byte_hits)}")
    print(f"  AES Oracle hits    : {len(aes_hits)}")
    if byte_hits:
        print("  Detalle byte_hits:", byte_hits[:5])
    if aes_hits:
        print("  Detalle aes_hits:", aes_hits[:5])
    print("=" * 80)


if __name__ == "__main__":
    main()
