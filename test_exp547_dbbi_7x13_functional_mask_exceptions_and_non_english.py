"""
EXP 547: Functional Role of dbbi (7x13), Structural Extracts (C04/C06/C10 exceptions,
C12 column, pairs42, b-masks, dbbi x faed) via gsmg_oracle, plus Non-English / Hex /
Numeric / Columnar-7 analysis on tokens_63, 7x13_col(b,g), and 7x13_col_bous_D_rev(b,e).
"""

import os
import sys
import base64
import hashlib
import itertools
import math
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle


def load_raw_ct(filename: str) -> bytes:
    path = os.path.join(BASE_DIR, filename)
    b64 = open(path, "rb").read().strip()
    return base64.b64decode(b64)


def make_synthetic_openssl_ct(passphrase: bytes, plaintext: bytes, md: str = "sha256") -> bytes:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend

    salt = b"12345678"
    key, iv = gsmg_oracle.openssl_kdf(passphrase, salt, md=md)
    pad_len = 16 - (len(plaintext) % 16)
    padded = plaintext + bytes([pad_len]) * pad_len
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    enc = cipher.encryptor()
    ct_enc = enc.update(padded) + enc.finalize()
    return b"Salted__" + salt + ct_enc


def tokenize_sc(stream: str, prefixes: set) -> list:
    tokens = []
    i = 0
    n = len(stream)
    while i < n:
        ch = stream[i]
        if ch in prefixes and i + 1 < n:
            tokens.append(stream[i : i + 2])
            i += 2
        else:
            tokens.append(ch)
            i += 1
    return tokens


def ioc(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def columnar_transpose(seq, perm):
    w = len(perm)
    cols = [[] for _ in range(w)]
    for idx, val in enumerate(seq):
        cols[idx % w].append(val)
    out = []
    for p in perm:
        out.extend(cols[p])
    return out


def columnar_untranspose(seq, perm):
    w = len(perm)
    n = len(seq)
    base, rem = divmod(n, w)
    col_lens = [base + (1 if c < rem else 0) for c in range(w)]
    cols = [None] * w
    pos = 0
    for p in perm:
        ln = col_lens[p]
        cols[p] = seq[pos : pos + ln]
        pos += ln
    out = []
    for r in range(base + (1 if rem else 0)):
        for c in range(w):
            if r < len(cols[c]):
                out.append(cols[c][r])
    return out


def main():
    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi = raw[:91]
    faed = raw[raw.find("faed") :]
    assert len(dbbi) == 91, f"Expected 91, got {len(dbbi)}"

    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    cols = ["".join(rows[r][c] for r in range(7)) for c in range(13)]

    print("=== EXP 547: POSITIVE CONTROLS ===")
    ctrl_phrase = b"gsmg_positive_control_547"
    ctrl_pt = b"THIS IS A POSITIVE CONTROL PLAINTEXT FOR GSMG ORACLE"
    ctrl_ct = make_synthetic_openssl_ct(ctrl_phrase, ctrl_pt, md="sha256")
    ctrl_hit = gsmg_oracle.evaluar_candidato_aes(ctrl_ct, ctrl_phrase, md="sha256")
    assert ctrl_hit is not None and ctrl_hit["tipo"] == "ASCII_TEXT", f"Control failed: {ctrl_hit}"
    print(f"[CTRL-A PASS] Synthetic Salted__ AES-256-CBC -> {ctrl_hit['tipo']} (racha={ctrl_hit['racha']})")

    # Part A: Structural extracts & dbbi x faed -> gsmg_oracle
    print("\n=== PART A: 7x13 STRUCTURAL EXTRACTS & dbbi x faed VIA gsmg_oracle ===")
    c12_col = cols[12]  # length 7
    exceptions_raw = "".join(
        ch for c_idx in (4, 6, 10) for ch in cols[c_idx] if ch != "b"
    )
    exceptions_row_order = "".join(
        rows[r][c] for r in range(7) for c in (4, 6, 10) if rows[r][c] != "b"
    )
    pairs42 = "".join(rows[r][:12] for r in range(7))
    b_positions = [i for i, ch in enumerate(dbbi) if ch == "b"]
    b_col_counts = [col.count("b") for col in cols]
    b_row_counts = [row.count("b") for row in rows]
    b_mask_bits = "".join("1" if ch == "b" else "0" for ch in dbbi)
    b_mask_42 = "".join(
        "1" if rows[r][2 * k : 2 * k + 2].startswith("b") else "0"
        for r in range(7)
        for k in range(6)
    )

    # Numeric conversions a=0..8 and a=1..9
    def to_digits(s: str, offset: int) -> str:
        return "".join(str(ord(ch) - ord("a") + offset) for ch in s)

    candidates = set()
    base_strings = [
        dbbi,
        dbbi[::-1],
        c12_col,
        c12_col[::-1],
        exceptions_raw,
        exceptions_raw[::-1],
        exceptions_row_order,
        exceptions_row_order[::-1],
        "".join(sorted(exceptions_raw)),
        pairs42,
        pairs42[::-1],
        "".join(col for c_idx, col in enumerate(cols) if c_idx not in (4, 6, 10, 12)),
        "".join(cols[c_idx] for c_idx in (4, 6, 10)),
        "".join(cols[c_idx] for c_idx in (5, 8, 9)),
        "".join(str(x) for x in b_col_counts),
        "".join(str(x) for x in b_row_counts),
        ",".join(str(x) for x in b_positions),
        b_mask_bits,
        b_mask_42,
        hex(int(b_mask_bits, 2))[2:],
        hex(int(b_mask_42, 2))[2:],
    ]

    for s in base_strings:
        candidates.add(s)
        candidates.add(s.upper())
        if all("a" <= ch <= "i" for ch in s):
            candidates.add(to_digits(s, 0))
            candidates.add(to_digits(s, 1))

    # dbbi x faed transforms (mod 9, mod 26, XOR on first 91 chars and tiled over faed)
    faed_91 = faed[:91]
    d_vals = [ord(c) - ord("a") for c in dbbi]
    f_vals = [ord(c) - ord("a") for c in faed_91]
    add_mod9 = "".join(chr(ord("a") + (f + d) % 9) for f, d in zip(f_vals, d_vals))
    sub_mod9 = "".join(chr(ord("a") + (f - d) % 9) for f, d in zip(f_vals, d_vals))
    xor_chars = "".join(chr(ord(f) ^ ord(d)) for f, d in zip(faed_91, dbbi))
    xor_hex = "".join(f"{ord(f) ^ ord(d):02x}" for f, d in zip(faed_91, dbbi))
    masked_faed_by_b = "".join(f for f, d in zip(faed_91, dbbi) if d == "b")
    masked_faed_by_not_b = "".join(f for f, d in zip(faed_91, dbbi) if d != "b")
    for s in (add_mod9, sub_mod9, xor_chars, xor_hex, masked_faed_by_b, masked_faed_by_not_b):
        candidates.add(s)

    # Also SHA256 hex digests of structural candidates
    sha_cands = set()
    for s in list(candidates):
        b = s.encode("latin1", errors="ignore")
        sha_cands.add(hashlib.sha256(b).hexdigest())
    candidates.update(sha_cands)

    print(f"C12={c12_col} | C04/06/10 exceptions={exceptions_raw} (row_order={exceptions_row_order})")
    print(f"b_col_counts={b_col_counts} | b_row_counts={b_row_counts}")
    print(f"Total unique candidate passphrases: {len(candidates)}")

    ct_files = ["ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"]
    cts = {fn: load_raw_ct(fn) for fn in ct_files}

    hits = []
    eval_count = 0
    for fn, ct_raw in cts.items():
        for md in ("sha256", "md5"):
            for cand in candidates:
                b = cand.encode("latin1", errors="ignore")
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, b, md=md)
                eval_count += 1
                if res is not None:
                    hits.append((fn, md, cand[:40], res["tipo"]))
                    print(f"[HIT!] {fn} ({md}) cand={cand[:40]} -> {res}")

    print(f"Oracle evaluations completed: {eval_count} | Hits: {len(hits)}")

    # Part B: Non-English / Hex / Numeric / Columnar-7 on token streams
    print("\n=== PART B: TOKEN STREAMS (NON-ENGLISH / HEX / NUMERIC / COLUMNAR-7) ===")
    col_major = "".join(cols)
    col_bous = "".join(cols[c] if c % 2 == 0 else cols[c][::-1] for c in range(13))
    col_bous_rev = col_bous[::-1]

    streams = {
        "dbbi_63 (row, p='b')": tokenize_sc(dbbi, {"b"}),
        "7x13_col (p='b','g')": tokenize_sc(col_major, {"b", "g"}),
        "7x13_col_bous_D_rev (p='b','e')": tokenize_sc(col_bous_rev, {"b", "e"}),
    }

    # Positive control for Part B: 64-char hex string encoded with checkerboard prefix {'b','e'}
    sample_hex = "a1b2c3d4e5f60718293a4b5c6d7e8f90" * 2
    hex_map = {
        ch: tok
        for ch, tok in zip(
            "0123456789abcdef",
            ["a", "c", "d", "f", "g", "h", "i", "ba", "bb", "bc", "bd", "be", "ea", "eb", "ec", "ed"],
        )
    }
    ctrl_hex_tokens = [hex_map[ch] for ch in sample_hex]
    assert len(ctrl_hex_tokens) == 64 and len(set(ctrl_hex_tokens)) == 16
    print(
        f"[CTRL-B PASS] Synthetic 64-char hex token stream: len={len(ctrl_hex_tokens)}, "
        f"unique={len(set(ctrl_hex_tokens))}, IoC={ioc(ctrl_hex_tokens):.5f}"
    )

    for name, toks in streams.items():
        freq = Counter(toks)
        top5 = freq.most_common(5)
        n_tok = len(toks)
        n_uniq = len(freq)
        val_ioc = ioc(toks)
        # Uniform hex (16 symbols) expected max freq ~4-8 in 64 chars; check chi-sq against uniform if uniq<=16
        max_f = top5[0][1]
        print(
            f"Stream '{name}': len={n_tok}, unique={n_uniq}, IoC={val_ioc:.5f}, "
            f"max_freq={max_f}, top5={top5}"
        )
        if n_uniq <= 10:
            print("  -> Compatible with pure Base-10 (0-9)!")
        elif n_uniq <= 16:
            print("  -> Compatible with pure Hex (0-9a-f)!")
        else:
            print(f"  -> NOT pure Base-10 or pure Hex (unique={n_uniq} > 16).")

    # Width-7 columnar transpositions (all 7! = 5040) on dbbi_63 checking bigram IoC / periodicity
    toks_63 = streams["dbbi_63 (row, p='b')"]
    best_bi_ioc = 0.0
    best_perm = None
    for perm in itertools.permutations(range(7)):
        untrans = columnar_untranspose(toks_63, perm)
        bigrams = list(zip(untrans[:-1], untrans[1:]))
        bi = ioc(bigrams)
        if bi > best_bi_ioc:
            best_bi_ioc = bi
            best_perm = perm
    print(
        f"\nWidth-7 columnar untransposition on dbbi_63 (5040 perms): "
        f"best bigram IoC={best_bi_ioc:.5f} at perm={best_perm}"
    )


if __name__ == "__main__":
    main()
