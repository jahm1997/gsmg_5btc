"""
EXP 553: dbbi (91 chars) — 7x9 (b,e) Straddling Checkerboard with 'be' as space,
5,000-shuffle Monte Carlo control, 7x13 'b'-position ablation, Quadgram SA
(quadgrams_generated.tsv) across 6 readings of 7x9, and 7x13 fixed-format
4|3|3|3 / C04-C06-C10 delimiter/mask hypotheses via gsmg_oracle.py.
100% dbbi only.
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
SHORT_WORDS = {
    "A", "I", "IS", "IN", "IT", "OF", "TO", "ON", "AT", "BY", "OR", "AS", "AN",
    "BE", "NO", "SO", "UP", "DO", "GO", "HE", "WE", "ME", "MY",
    "THE", "AND", "FOR", "ARE", "BUT", "NOT", "YOU", "ALL", "CAN", "WAS", "ONE",
    "OUR", "OUT", "KEY", "NOW", "USE", "WAY", "WHO", "HEX", "BIT", "SUM",
}


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        return base64.b64decode(b"".join(f.read().split()))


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


def tokenize_be(s: str, prefixes=("b", "e")) -> list[str]:
    tokens = []
    i = 0
    n = len(s)
    pset = set(prefixes)
    while i < n:
        if s[i] in pset and i + 1 < n:
            tokens.append(s[i : i + 2])
            i += 2
        else:
            tokens.append(s[i])
            i += 1
    return tokens


def ioc(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    counts = Counter(seq)
    return sum(v * (v - 1) for v in counts.values()) / (n * (n - 1))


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


def solve_quadgram_sa_fixed_space(
    tokens: list[str],
    qg: dict[str, float],
    floor: float,
    space_token: str = "be",
    seed: int = 42,
    steps: int = 12000,
) -> tuple[str, float, dict[str, str]]:
    rng = random.Random(seed)
    counts = Counter(t for t in tokens if t != space_token)
    uniq = [t for t, _ in counts.most_common()]
    if len(uniq) > len(ENGLISH_ALPHA):
        return "", -9999.0, {}

    mapping = {space_token: " "}
    for i, t in enumerate(uniq):
        mapping[t] = ENGLISH_ALPHA[i]
    used = {mapping[t] for t in uniq}
    unused = [c for c in ENGLISH_ALPHA if c not in used]

    cur_text = "".join(mapping[t] for t in tokens)
    cur_score = score_quadgrams_with_spaces(cur_text, qg, floor)
    best_text, best_score = cur_text, cur_score
    best_map = dict(mapping)

    for step in range(steps):
        temp = max(0.05, 4.0 * (1.0 - step / steps))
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
        nxt_score = score_quadgrams_with_spaces(nxt_text, qg, floor)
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


def check_bytes_hit(bs: bytes, label: str, hits: list):
    if not bs:
        return
    r = gsmg_oracle.racha_imprimible(bs)
    if r >= 24:
        hits.append(("ASCII", label, r, bs[:60]))
    if len(bs) >= 32:
        for off in range(len(bs) - 31):
            is_p, w = gsmg_oracle.check_secp256k1_privkey(bs[off : off + 32])
            if is_p:
                hits.append(("SECP256K1", label, w, off))


def test_passphrase_candidates(candidates: list[tuple[str, bytes]], cts: dict, aes_hits: list) -> int:
    evals = 0
    seen = set()
    for label, raw_pw in candidates:
        variants = [
            (f"{label}|raw", raw_pw),
            (f"{label}|sha256hex", hashlib.sha256(raw_pw).hexdigest().encode()),
        ]
        for vlabel, pw_bytes in variants:
            if pw_bytes in seen:
                continue
            seen.add(pw_bytes)
            for ct_name, ct_raw in cts.items():
                for md in ("sha256", "md5"):
                    evals += 1
                    res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw_bytes, md=md)
                    if res is not None:
                        aes_hits.append((vlabel, ct_name, md, res["tipo"], res.get("racha")))
    return evals


def run_positive_controls(qg: dict[str, float], floor: float):
    # Control 1: Real GSMG Oracle check on ct_phase2.txt
    ct_p2 = load_ct("ct_phase2.txt")
    pw_p2 = hashlib.sha256(b"causality").hexdigest().encode()
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, pw_p2)
    assert res_p2 is not None and res_p2["tipo"] == "ASCII_TEXT", f"Oracle ctrl failed: {res_p2}"

    # Control 2: Synthetic 7x9 = 63-token English message with 'be' as space,
    # written in col_major and recovered by Quadgram SA
    plain_63 = "THE SECRET KEY IS INSIDE THE MATRIX AND THE PRIMES ARE REQUIRED"
    assert len(plain_63) == 63

    # Map space -> 'be', and 18 frequent letters -> 18 distinct (b,e) tokens
    alpha_used = sorted(set(plain_63.replace(" ", "")))
    assert len(alpha_used) <= 18, f"Too many unique letters: {len(alpha_used)}"
    synth_pool = [
        "a", "c", "d", "f", "g", "h", "i",
        "ba", "bb", "bc", "bd", "bf", "bg", "bh", "bi",
        "ea", "ec", "ed", "ef", "eg", "eh", "ei",
    ]
    enc_map = {" ": "be"}
    for idx, ch in enumerate(alpha_used):
        enc_map[ch] = synth_pool[idx]

    synth_tokens_plain = [enc_map[ch] for ch in plain_63]
    # Write into 7x9 in col_major order, then read back in col_major to verify SA
    mat = [[""] * 9 for _ in range(7)]
    k = 0
    for c in range(9):
        for r in range(7):
            mat[r][c] = synth_tokens_plain[k]
            k += 1
    col_read = [mat[r][c] for c in range(9) for r in range(7)]

    best_txt, best_sc = "", -1e9
    for seed in (1, 2, 3, 4, 5):
        txt, sc, _ = solve_quadgram_sa_fixed_space(
            col_read, qg, floor, space_token="be", seed=seed, steps=15000
        )
        if sc > best_sc:
            best_sc = sc
            best_txt = txt
    matches = sum(a == b for a, b in zip(best_txt, plain_63))
    assert matches >= 45, f"Quadgram SA control failed recovery: {matches}/63, txt='{best_txt}'"
    assert best_txt.count(" ") == plain_63.count(" "), "Space count mismatch in SA control"

    print(
        f"[CTRL PASS] Oracle(Phase2)={res_p2['tipo']}(racha={res_p2['racha']}), "
        f"Quadgram_SA_7x9_be_space(matched={matches}/63, score={best_sc:.2f}, text='{best_txt[:35]}...')=OK"
    )


def main():
    t0 = time.time()
    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi = raw[:91]
    assert len(dbbi) == 91

    qg, floor = load_quadgrams(os.path.join(BASE_DIR, "quadgrams_generated.tsv"))
    cts = {
        "salphaseion": load_ct("ct_salphaseion.txt"),
        "p32_trailing": load_ct("ct_p32_trailing.txt"),
        "cosmic": load_ct("ct_cosmic.txt"),
    }

    run_positive_controls(qg, floor)

    # =========================================================================
    # PART A: 7x9 (b,e) Tokenization, 5,000-Shuffle Monte Carlo, 7x13 'b' Ablation
    # =========================================================================
    toks = tokenize_be(dbbi, ("b", "e"))
    obs_len = len(toks)
    obs_uniq = len(set(toks))
    obs_ioc = ioc(toks)
    assert obs_len == 63 and obs_uniq == 19

    row_char_lens = [sum(len(t) for t in toks[r * 9 : (r + 1) * 9]) for r in range(7)]
    print(
        f"\n[PART A - 7x9 TOKENS] len={obs_len}, unique={obs_uniq}, IoC={obs_ioc:.5f}, "
        f"be_count={toks.count('be')}, row_char_lens={row_char_lens}"
    )

    # Row-by-row 7x13 tokenization counts
    rows_7x13 = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    r7x13_counts = []
    for r_idx, r_str in enumerate(rows_7x13):
        r_toks = tokenize_be(r_str, ("b", "e"))
        hanging = r_str[-1] in ("b", "e") and len(r_toks[-1]) == 1
        r7x13_counts.append((r_idx, len(r_toks), hanging))
    print(f"[PART A - 7x13 ROW TOKEN COUNTS] {r7x13_counts}")

    # 5,000-shuffle Monte Carlo control
    rng_mc = random.Random(20261115)
    n_shuf = 5000
    chars_list = list(dbbi)
    cnt_len63 = 0
    cnt_ioc_ge = 0
    for _ in range(n_shuf):
        rng_mc.shuffle(chars_list)
        stoks = tokenize_be("".join(chars_list), ("b", "e"))
        if len(stoks) == 63:
            cnt_len63 += 1
        if ioc(stoks) >= obs_ioc:
            cnt_ioc_ge += 1
    p_len63 = cnt_len63 / n_shuf
    p_ioc_ge = cnt_ioc_ge / n_shuf
    print(
        f"[PART A - MONTE CARLO ({n_shuf} shuffles)] "
        f"P(len==63)={p_len63:.4f} ({cnt_len63}/{n_shuf}), "
        f"P(IoC>={obs_ioc:.5f})={p_ioc_ge:.4f} ({cnt_ioc_ge}/{n_shuf})"
    )

    # 7x13 'b'-position ablation (R0..R6)
    print("[PART A - 7x13 'b'-POSITION ABLATION (R0..R6)]")
    b_col_counts = [0] * 13
    for r_idx, r_str in enumerate(rows_7x13):
        b_pos = [c for c, ch in enumerate(r_str) if ch == "b"]
        for c in b_pos:
            b_col_counts[c] += 1
        print(f"  R{r_idx}: {r_str} -> 'b' at cols {b_pos} (C06={'b' if r_str[6] == 'b' else r_str[6]})")
    print(f"  Col 'b' counts (C00..C12): {b_col_counts} (C04={b_col_counts[4]}/7, C06={b_col_counts[6]}/7, C10={b_col_counts[10]}/7)")

    # =========================================================================
    # PART B: Quadgram SA on 6 readings of 7x9 with 'be' fixed as ' '
    # =========================================================================
    mat7x9 = [toks[r * 9 : (r + 1) * 9] for r in range(7)]
    row_major = [mat7x9[r][c] for r in range(7) for c in range(9)]
    col_major = [mat7x9[r][c] for c in range(9) for r in range(7)]
    boustro_col = [
        mat7x9[r][c]
        for c in range(9)
        for r in (range(7) if c % 2 == 0 else range(6, -1, -1))
    ]
    readings = [
        ("row_major", row_major),
        ("row_major_rev", row_major[::-1]),
        ("col_major", col_major),
        ("col_major_rev", col_major[::-1]),
        ("boustro_col", boustro_col),
        ("boustro_col_rev", boustro_col[::-1]),
    ]

    print("\n[PART B - QUADGRAM SA ON 7x9 ('be' = SPACE)]")
    sa_candidates = []
    for rname, rtoks in readings:
        best_txt, best_sc = "", -1e9
        for seed in (11, 22, 33, 44, 55):
            txt, sc, _ = solve_quadgram_sa_fixed_space(
                rtoks, qg, floor, space_token="be", seed=seed, steps=12000
            )
            if sc > best_sc:
                best_sc = sc
                best_txt = txt
        n_clean = max(1, len(best_txt.replace(" ", "")) - 3)
        avg_qg = best_sc / n_clean
        print(f"  {rname:16s} | score={best_sc:8.2f} (avg={avg_qg:.3f}) | '{best_txt}'")
        sa_candidates.append((f"sa_{rname}_space", best_txt.encode()))
        sa_candidates.append((f"sa_{rname}_lower", best_txt.lower().encode()))
        sa_candidates.append((f"sa_{rname}_nospace", best_txt.replace(" ", "").lower().encode()))

    # =========================================================================
    # PART C: 7x13 Fixed-Format Record Hypotheses (4|3|3|3 zones, C04/C06/C10)
    # =========================================================================
    z1_rows = [r[0:4] for r in rows_7x13]
    z2_rows = [r[4:7] for r in rows_7x13]
    z3_rows = [r[7:10] for r in rows_7x13]
    z4_rows = [r[10:13] for r in rows_7x13]

    z1_all = "".join(z1_rows)
    z2_all = "".join(z2_rows)
    z3_all = "".join(z3_rows)
    z4_all = "".join(z4_rows)
    z2_mid = "".join(r[5] for r in rows_7x13)          # center of b[X]b
    z4_tail = "".join(r[11:13] for r in rows_7x13)      # after C10

    rem_cols = [c for c in range(13) if c not in (4, 6, 10)]
    rem_row = "".join(rows_7x13[r][c] for r in range(7) for c in rem_cols)
    rem_col = "".join(rows_7x13[r][c] for c in rem_cols for r in range(7))
    delim_cols = "".join(rows_7x13[r][c] for c in (4, 6, 10) for r in range(7))
    delim_row = "".join(rows_7x13[r][c] for r in range(7) for c in (4, 6, 10))
    exc_eichia = "".join(ch for ch in delim_row if ch != "b")

    # Zone payloads & delimiter-masked strings
    masked_space = "".join(
        " " if (c in (4, 6, 10) and rows_7x13[r][c] == "b") else rows_7x13[r][c]
        for r in range(7)
        for c in range(13)
    )
    masked_pipe = "|".join(f"{r[0:4]}:{r[4:7]}:{r[7:10]}:{r[10:13]}" for r in rows_7x13)

    c_candidates = [
        ("z1_all", z1_all.encode()),
        ("z2_all", z2_all.encode()),
        ("z3_all", z3_all.encode()),
        ("z4_all", z4_all.encode()),
        ("z1_z3", (z1_all + z3_all).encode()),
        ("z1_z3_z4", (z1_all + z3_all + z4_all).encode()),
        ("z2_mid", z2_mid.encode()),
        ("z4_tail", z4_tail.encode()),
        ("z1_z2mid_z3_z4tail", (z1_all + z2_mid + z3_all + z4_tail).encode()),
        ("rem_row_7x10", rem_row.encode()),
        ("rem_col_7x10", rem_col.encode()),
        ("delim_cols", delim_cols.encode()),
        ("delim_row", delim_row.encode()),
        ("exc_eichia", exc_eichia.encode()),
        ("masked_space", masked_space.encode()),
        ("masked_pipe", masked_pipe.encode()),
        ("z1_z3_rev", (z1_all + z3_all)[::-1].encode()),
        ("rem_row_rev", rem_row[::-1].encode()),
    ]

    # Numeric base-9 / base-10 / base-11 checks on zones & rem7x10
    byte_hits = []

    # 13x7 column-wise 7-bit binary projections (13 columns of 7 chars -> 13 bytes)
    cols_13x7 = ["".join(rows_7x13[r][c] for r in range(7)) for c in range(13)]
    bin_preds = [
        ("eq_b", lambda ch: 1 if ch == "b" else 0),
        ("eq_e", lambda ch: 1 if ch == "e" else 0),
        ("in_be", lambda ch: 1 if ch in ("b", "e") else 0),
        ("in_beh", lambda ch: 1 if ch in ("b", "e", "h") else 0),
        ("ge_e", lambda ch: 1 if ch >= "e" else 0),
    ]
    for pname, pred in bin_preds:
        for order in ("msb", "lsb"):
            vals = []
            for col_s in cols_13x7:
                bits = [pred(ch) for ch in col_s]
                if order == "lsb":
                    bits = bits[::-1]
                v = 0
                for b in bits:
                    v = (v << 1) | b
                vals.append(v)
            bs = bytes(vals)
            check_bytes_hit(bs, f"13x7_{pname}_{order}", byte_hits)
            if all(32 <= b <= 126 for b in bs):
                c_candidates.append((f"13x7_{pname}_{order}_ascii", bs))
            c_candidates.append((f"13x7_{pname}_{order}_raw", bs))

    num_seqs = [
        ("z1_all", z1_all),
        ("z3_all", z3_all),
        ("z4_all", z4_all),
        ("z1_z3_z4", z1_all + z3_all + z4_all),
        ("z2_mid", z2_mid),
        ("z4_tail", z4_tail),
        ("rem_row", rem_row),
        ("rem_col", rem_col),
    ]
    for sname, s in num_seqs:
        for base in (9, 10, 11):
            for off_name, digs in [("0..8", [ord(c) - 97 for c in s]), ("1..9", [ord(c) - 96 for c in s])]:
                val = 0
                for d in digs:
                    val = val * base + d
                if val > 0:
                    bs = val.to_bytes((val.bit_length() + 7) // 8, "big")
                    check_bytes_hit(bs, f"{sname}_b{base}_{off_name}_be", byte_hits)
                    check_bytes_hit(bs[::-1], f"{sname}_b{base}_{off_name}_le", byte_hits)
                c_candidates.append((f"{sname}_b{base}_{off_name}_dec", str(val).encode()))

    aes_hits = []
    all_pw_cands = sa_candidates + c_candidates
    aes_evals = test_passphrase_candidates(all_pw_cands, cts, aes_hits)

    print(
        f"\n[PART C - 7x13 RECORD & ORACLE SUMMARY] "
        f"z2_mid='{z2_mid}', exc='{exc_eichia}', "
        f"aes_evals={aes_evals}, aes_hits={len(aes_hits)}, byte_hits={len(byte_hits)} "
        f"({time.time() - t0:.2f}s)"
    )
    if aes_hits:
        print("[AES HITS]", aes_hits)
    if byte_hits:
        print("[BYTE HITS]", byte_hits)


if __name__ == "__main__":
    main()
