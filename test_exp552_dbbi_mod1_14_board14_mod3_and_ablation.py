"""
EXP 552: dbbi (91 chars) comprehensive mod 2..14, Base 9..14, -1, reverse,
BOARD_14 (14x14) operators, dbbi x 4 GSMG keys under mod 2..14 against
ct_salphaseion / ct_p32_trailing / ct_cosmic via gsmg_oracle.py, and
C04/C06/C10 ablation (rem7x10, 70 chars) + ('b','e') Straddling Checkerboard
tokenization & 'eichia' exception-mask/key tests.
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

GSMG_KEYS = [
    "matrixsumlist",
    "6108766549978798108108736759668",
    "lastwordsbeforearchichoice",
    "thispassword",
]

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


def ioc(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    counts = Counter(seq)
    return sum(v * (v - 1) for v in counts.values()) / (n * (n - 1))


def lag_ic(seq, lag: int) -> float:
    n = len(seq)
    if n <= lag:
        return 0.0
    matches = sum(1 for i in range(n - lag) if seq[i] == seq[i + lag])
    return matches / (n - lag)


def score_english(text: str) -> float:
    s = 0.0
    for i in range(len(text) - 1):
        s += COMMON_BIGRAMS.get(text[i : i + 2], -0.4)
    for i in range(len(text) - 2):
        s += COMMON_TRIGRAMS.get(text[i : i + 3], 0.0)
    return s


def solve_mono_sa(tokens: list, seed: int = 42, steps: int = 8000) -> tuple:
    rng = random.Random(seed)
    counts = Counter(tokens)
    uniq = [t for t, _ in counts.most_common()]
    if len(uniq) > len(ENGLISH_FREQ):
        return "", -999.0
    mapping = {t: ENGLISH_FREQ[i] for i, t in enumerate(uniq)}
    used = set(mapping.values())
    unused = [c for c in ENGLISH_FREQ if c not in used]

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
    return best_text, best_score


def tokenize_straddling_checkerboard(s: str, prefixes=("b", "e")) -> list:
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


def spiral_indices(R: int, C: int, cw: bool = True) -> list:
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


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        return base64.b64decode(b"".join(f.read().split()))


def digits_to_int(digits: list, base: int) -> int:
    val = 0
    for d in digits:
        val = val * base + d
    return val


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


def run_positive_controls(cts: dict):
    # Control 1: Real GSMG Oracle check on ct_phase2.txt
    ct_p2 = load_ct("ct_phase2.txt")
    pw_p2 = hashlib.sha256(b"causality").hexdigest().encode()
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, pw_p2)
    assert res_p2 is not None and res_p2["tipo"] == "ASCII_TEXT", f"Oracle ctrl failed: {res_p2}"

    # Control 2: Base-11 + (-1) + reverse recovery check
    ctrl_msg = b"dbbi_base11_minus1_rev_ctrl_ok!"
    val = int.from_bytes(ctrl_msg, "big")
    digs = []
    tmp = val
    while tmp:
        digs.append(tmp % 11)
        tmp //= 11
    digs_fwd = digs[::-1]
    shifted_rev = [(d + 1) for d in digs_fwd][::-1]  # simulate +1 and reverse
    rec_digs = [(d - 1) for d in shifted_rev[::-1]]
    rec_val = digits_to_int(rec_digs, 11)
    rec_bytes = rec_val.to_bytes((rec_val.bit_length() + 7) // 8, "big")
    assert rec_bytes == ctrl_msg, "Base-11 / -1 / reverse control failed"

    # Control 3: Straddling checkerboard tokenization + SA English recovery
    eng_sample = "thesecretkeyisinsidethematrixandprimenumbersarerequiredtofindtheprize"
    sc_tokens = []
    # Encode a 55-char English sample with ('b','e') checkerboard
    # e,t,a,o,i,n,s -> 1-char {a,c,d,f,g,h,i}; others -> 'b'+x or 'e'+x
    enc_map = {
        "e": "a", "t": "c", "a": "d", "o": "f", "i": "g", "n": "h", "s": "i",
        "r": "ba", "h": "bc", "l": "bd", "d": "bf", "c": "bg", "u": "bh", "m": "bi",
        "p": "ea", "f": "ec", "y": "ed", "w": "ef", "k": "eg", "x": "eh", "z": "ei",
    }
    plain_ctrl = "thesecretisinsidethematrixandtheprimesareneededtofind"
    encoded = "".join(enc_map[ch] for ch in plain_ctrl)
    toks = tokenize_straddling_checkerboard(encoded, ("b", "e"))
    assert len(toks) == len(plain_ctrl), f"SC token len mismatch: {len(toks)} != {len(plain_ctrl)}"
    best_txt, best_sc = solve_mono_sa(toks, seed=7, steps=8000)
    assert best_sc > 30.0, f"SC SA control score too low: {best_sc}"

    print(
        f"[CTRL PASS] Oracle(Phase2)={res_p2['tipo']}(racha={res_p2['racha']}), "
        f"Base11(-1/rev)=OK, SC_SA_English(score={best_sc:.2f}, IoC={ioc(toks):.4f})=OK"
    )


def main():
    t0 = time.time()
    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi = raw[:91]
    assert len(dbbi) == 91

    cts = {
        "salphaseion": load_ct("ct_salphaseion.txt"),
        "p32_trailing": load_ct("ct_p32_trailing.txt"),
        "cosmic": load_ct("ct_cosmic.txt"),
    }

    run_positive_controls(cts)

    # 1. Structural verification of dbbi
    rows_7x13 = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    cols_13x7 = ["".join(rows_7x13[r][c] for r in range(7)) for c in range(13)]
    col_iocs = [ioc(col) for col in cols_13x7]
    c_sel = "".join(cols_13x7[c] for c in (4, 6, 10))
    rem_cols = [c for c in range(13) if c not in (4, 6, 10)]
    rem7x10_rows = ["".join(rows_7x13[r][c] for c in rem_cols) for r in range(7)]
    rem7x10 = "".join(rem7x10_rows)
    rem_col_iocs = [ioc(cols_13x7[c]) for c in rem_cols]
    mod3_2 = sum(1 for ch in dbbi if (ord(ch) - 96) % 3 == 2)  # b(2), e(5), h(8)

    print(
        f"[STRUCT] len={len(dbbi)}, IoC={ioc(dbbi):.5f}, lag13_IC={lag_ic(dbbi, 13):.5f}, "
        f"7x13_col_IoC_mean={sum(col_iocs)/13:.5f}"
    )
    print(
        f"[STRUCT] C04/C06/C10='{c_sel}' (IoC={ioc(c_sel):.5f}, b={c_sel.count('b')}/21, "
        f"exc='{''.join(ch for ch in c_sel if ch != 'b')}') | "
        f"rem7x10 len={len(rem7x10)}, IoC={ioc(rem7x10):.5f}, col_IoC_mean={sum(rem_col_iocs)/10:.5f}"
    )
    print(
        f"[STRUCT] {{b,e,h}}==2(mod3): {mod3_2}/91 ({100*mod3_2/91:.2f}%) "
        f"[b={dbbi.count('b')}, e={dbbi.count('e')}, h={dbbi.count('h')}]"
    )

    # 2. mod 2..14 + Base 9..14 + -1 + reverse + BOARD_14 checks
    byte_hits = []
    d_08 = [ord(c) - 97 for c in dbbi]       # a..i -> 0..8
    d_19 = [ord(c) - 96 for c in dbbi]       # a..i -> 1..9

    gen_row = [bit for row in GENESIS_14X14 for bit in row][:91]
    gen_col = [GENESIS_14X14[r][c] for c in range(14) for r in range(14)][:91]
    gen_cw = [GENESIS_14X14[r][c] for r, c in spiral_indices(14, 14, True)][:91]
    gen_ccw = [GENESIS_14X14[r][c] for r, c in spiral_indices(14, 14, False)][:91]
    board_masks = {
        "row": gen_row,
        "col": gen_col,
        "cw": gen_cw,
        "ccw": gen_ccw,
    }

    mod_base_evals = 0
    for rev_name, seq08, seq19 in [("fwd", d_08, d_19), ("rev", d_08[::-1], d_19[::-1])]:
        for base in range(9, 15):
            for map_name, seq in [
                ("0..8", seq08),
                ("1..9", seq19),
                ("0..8_m1", [(x - 1) % base for x in seq08]),
            ]:
                val = digits_to_int(seq, base)
                if val > 0:
                    bs = val.to_bytes((val.bit_length() + 7) // 8, "big")
                    check_bytes_hit(bs, f"base{base}_{rev_name}_{map_name}_be", byte_hits)
                    check_bytes_hit(bs[::-1], f"base{base}_{rev_name}_{map_name}_le", byte_hits)
                    mod_base_evals += 2

        for m in range(2, 15):
            for map_name, seq in [("0..8", seq08), ("1..9", seq19)]:
                for delta in (0, -1):
                    s_mod = [(x + delta) % m for x in seq]
                    val = digits_to_int(s_mod, m)
                    mod_base_evals += 2
                    if val > 0:
                        bs = val.to_bytes((val.bit_length() + 7) // 8, "big")
                        check_bytes_hit(bs, f"mod{m}_{rev_name}_{map_name}_d{delta}_be", byte_hits)
                        check_bytes_hit(bs[::-1], f"mod{m}_{rev_name}_{map_name}_d{delta}_le", byte_hits)

                    for bname, bmask in board_masks.items():
                        for op_name, op_seq in [
                            ("xor", [s_mod[i] ^ bmask[i] for i in range(91)]),
                            ("add", [(s_mod[i] + bmask[i]) % m for i in range(91)]),
                            ("sub", [(s_mod[i] - bmask[i]) % m for i in range(91)]),
                        ]:
                            val = digits_to_int(op_seq, m)
                            mod_base_evals += 2
                            if val > 0:
                                bs = val.to_bytes((val.bit_length() + 7) // 8, "big")
                                check_bytes_hit(bs, f"b14_{bname}_{op_name}_m{m}_{rev_name}_{map_name}_d{delta}_be", byte_hits)
                                check_bytes_hit(bs[::-1], f"b14_{bname}_{op_name}_m{m}_{rev_name}_{map_name}_d{delta}_le", byte_hits)

    print(f"[MOD/BASE/BOARD14] evals={mod_base_evals}, byte/secp256k1_hits={len(byte_hits)}")

    # 3. dbbi x 4 GSMG keys under mod 2..14 against 3 ciphertexts via gsmg_oracle
    aes_evals = 0
    aes_hits = []
    seen_pws = set()
    cand_pws = []

    for rev_flag, seq08, seq19 in [("fwd", d_08, d_19), ("rev", d_08[::-1], d_19[::-1])]:
        for key in GSMG_KEYS:
            k_ord = [ord(c) for c in key]
            k_dig = [int(c) if c.isdigit() else (ord(c) - 96) for c in key]
            k_sha = list(hashlib.sha256(key.encode()).digest())
            for m in range(2, 15):
                for d_seq in (seq08, seq19):
                    for k_seq in (k_ord, k_dig, k_sha):
                        kl = len(k_seq)
                        add_s = [(d_seq[i] + k_seq[i % kl]) % m for i in range(91)]
                        sub_s = [(d_seq[i] - k_seq[i % kl]) % m for i in range(91)]
                        xor_s = [(d_seq[i] ^ (k_seq[i % kl] % m)) % m for i in range(91)]
                        for comb in (add_s, sub_s, xor_s):
                            # Represent as compact digit string or alpha string (mod 26)
                            if m <= 10:
                                pw_str = "".join(str(x) for x in comb)
                            else:
                                pw_str = "".join(chr(97 + (x % 26)) for x in comb)
                            if pw_str not in seen_pws:
                                seen_pws.add(pw_str)
                                cand_pws.append(pw_str.encode())
                                cand_pws.append(hashlib.sha256(pw_str.encode()).hexdigest().encode())

    # Evaluate all unique passphrases across the 3 ciphertexts (sha256 & md5)
    for pw in cand_pws:
        for ct_name, ct_raw in cts.items():
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                aes_evals += 1
                if res is not None:
                    aes_hits.append((ct_name, md, pw[:40], res))

    print(f"[AES MOD 2..14] unique_pws={len(cand_pws)}, aes_evals={aes_evals}, hits={len(aes_hits)}")

    # 4. C04/C06/C10 ablation (rem7x10) + ('b','e') Straddling Checkerboard & 'eichia' tests
    rem_col_major = "".join(rows_7x13[r][c] for c in rem_cols for r in range(7))
    rem_bous = "".join(rem7x10_rows[r] if r % 2 == 0 else rem7x10_rows[r][::-1] for r in range(7))
    sc_variants = {
        "rem7x10_row_be": tokenize_straddling_checkerboard(rem7x10, ("b", "e")),
        "rem7x10_rev_be": tokenize_straddling_checkerboard(rem7x10[::-1], ("b", "e")),
        "rem7x10_col_be": tokenize_straddling_checkerboard(rem_col_major, ("b", "e")),
        "rem7x10_col_rev_be": tokenize_straddling_checkerboard(rem_col_major[::-1], ("b", "e")),
        "rem7x10_bous_be": tokenize_straddling_checkerboard(rem_bous, ("b", "e")),
    }
    best_sc_summary = []
    for sname, toks in sc_variants.items():
        t_ioc = ioc(toks)
        uniq = len(set(toks))
        best_txt, best_sc = solve_mono_sa(toks, seed=42, steps=6000)
        best_sc_summary.append((sname, len(toks), uniq, t_ioc, best_sc, best_txt[:36]))
        print(f"[SC {sname}] tokens={len(toks)}, uniq={uniq}, IoC={t_ioc:.5f}, SA_score={best_sc:.2f}, sample='{best_txt[:36]}'")

    # 'eichia' exception-mask / key tests on rem7x10 (row, rev, col)
    eichia = "eichia"
    e_08 = [ord(c) - 97 for c in eichia]
    e_19 = [ord(c) - 96 for c in eichia]
    eichia_evals = 0
    eichia_hits = []
    eichia_pws = set()
    for base_str in (eichia, c_sel, rem7x10, rem7x10[::-1], rem_col_major, dbbi):
        eichia_pws.add(base_str.encode())
        eichia_pws.add(hashlib.sha256(base_str.encode()).hexdigest().encode())
    for rem_str in (rem7x10, rem7x10[::-1], rem_col_major):
        r_08 = [ord(c) - 97 for c in rem_str]
        r_19 = [ord(c) - 96 for c in rem_str]
        for m in range(2, 15):
            for r_seq, e_seq in [(r_08, e_08), (r_19, e_19)]:
                for delta in (0, -1):
                    for op in ("add", "sub", "xor"):
                        if op == "add":
                            out = [(r_seq[i] + e_seq[i % 6] + delta) % m for i in range(70)]
                        elif op == "sub":
                            out = [(r_seq[i] - e_seq[i % 6] + delta) % m for i in range(70)]
                        else:
                            out = [(r_seq[i] ^ (e_seq[i % 6] % m)) % m for i in range(70)]
                        s_out = "".join(chr(97 + (x % 26)) for x in out)
                        eichia_pws.add(s_out.encode())
                        eichia_pws.add(hashlib.sha256(s_out.encode()).hexdigest().encode())
                        if m <= 10:
                            d_out = "".join(str(x) for x in out)
                            eichia_pws.add(d_out.encode())

    for pw in sorted(eichia_pws):
        for ct_name, ct_raw in cts.items():
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                eichia_evals += 1
                if res is not None:
                    eichia_hits.append((ct_name, md, pw[:40], res))

    print(f"[EICHIA/REM7x10] unique_pws={len(eichia_pws)}, aes_evals={eichia_evals}, hits={len(eichia_hits)}")
    print(f"[DONE] Total elapsed: {time.time() - t0:.2f}s | Total AES evals: {aes_evals + eichia_evals}")


if __name__ == "__main__":
    main()
