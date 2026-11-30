"""
EXP 559: dbbi (91 chars) + abba1 (104 bits = matrixsumlist) — 100% dbbi+abba1, ZERO faed.
Covers Options 1, 2, 5, and 6:
(0) Mandatory Positive Controls (gsmg_oracle Phase 2/3.2, Base-3 Q/R roundtrip,
    Affine Z_9 roundtrip, Polyalphabetic pairs42 roundtrip) & Ablation Control
    (column shuffle seed=42 breaks (C06-C11)%9 mod-3 congruence 7/7 -> <7/7).
(A) Option 1: Double-Channel Base-3 Decomposition (x-1 = 3q + r, plus x%3, x//3),
    R & Q separately/interleaved across row/col/boustro/spiral, Base-3 BigInt -> bytes,
    3-trit (27-symbol) & 3x3 trigram Quadgram SA, and Base-3 shifts vs matrixsumlist.
(B) Option 2 & 6: Column-Dependent Affine Z_9 Inversion P_{r,c} = a_c^{-1}(C_{r,c} - b_c) mod 9
    (global 6x9=54 + column-coupled matrixsumlist & GENESIS_14X14), Base-9 & Base-10 BigInt
    (37/38B ASCII, printable ratio, 2-adic tail), row/col readings.
(C) Option 5: Polyalphabetic pairs42 (IoC=0.068525) column-shift inversion mod 9 / mod 10
    using matrixsumlist, ggefbia, and GENESIS_14X14; IoC, unique pairs, Quadgram SA, 9x9/3x3.
(D) Full gsmg_oracle.py sweep (ct_salphaseion, ct_p32_trailing, ct_cosmic) + secp256k1 check.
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
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import GENESIS_14X14

ENGLISH_ALPHA = "ETAOINSHRDLCUMWFGYPBVKJXQZ"
COPRIME_9 = (1, 2, 4, 5, 7, 8)
INV_9 = {1: 1, 2: 5, 4: 7, 5: 2, 7: 4, 8: 8}
SHORT_WORDS = {
    "A", "I", "IS", "IN", "IT", "OF", "TO", "ON", "AT", "BY", "OR", "AS", "AN",
    "BE", "NO", "SO", "UP", "DO", "GO", "HE", "WE", "ME", "MY", "THE", "AND",
    "FOR", "ARE", "BUT", "NOT", "YOU", "ALL", "CAN", "WAS", "ONE", "OUR", "OUT",
    "KEY", "NOW", "USE", "WAY", "WHO", "HEX", "BIT", "SUM",
}


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        raw = f.read().strip()
        return raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))


def load_quadgrams(path: str) -> tuple[dict[str, float], float]:
    qg, min_val = {}, 0.0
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


def score_qg(text: str, qg: dict[str, float], floor: float, with_spaces: bool = False) -> float:
    if not with_spaces:
        clean = text.replace(" ", "").upper()
        if len(clean) < 4:
            return -999.0
        return sum(qg.get(clean[i : i + 4], floor) for i in range(len(clean) - 3))
    words = [w for w in text.upper().split(" ") if w]
    if not words:
        return -999.0
    s = 0.0
    for w in words:
        if len(w) <= 3:
            s += 2.0 * len(w) if w in SHORT_WORDS else -2.5
        else:
            for i in range(len(w) - 3):
                s += qg.get(w[i : i + 4], floor)
    clean = text.replace(" ", "").upper()
    for i in range(len(clean) - 3):
        s += 0.25 * qg.get(clean[i : i + 4], floor)
    return s


def solve_quadgram_sa(
    tokens: list[str],
    qg: dict[str, float],
    floor: float,
    space_token: str | None = None,
    seed: int = 42,
    steps: int = 6000,
) -> tuple[str, float]:
    rng = random.Random(seed)
    counts = Counter(t for t in tokens if t != space_token)
    uniq = [t for t, _ in counts.most_common()]
    if len(uniq) > len(ENGLISH_ALPHA) or len(uniq) == 0:
        return "", -9999.0

    mapping: dict[str, str] = {}
    if space_token is not None and space_token in tokens:
        mapping[space_token] = " "
    for t, ch in zip(uniq, ENGLISH_ALPHA):
        mapping[t] = ch

    def render() -> str:
        return "".join(mapping[t] for t in tokens)

    cur_txt = render()
    cur_sc = score_qg(cur_txt, qg, floor, space_token is not None)
    best_txt, best_sc = cur_txt, cur_sc
    pool = list(ENGLISH_ALPHA)

    for step in range(steps):
        temp = max(0.05, 4.0 * (1.0 - step / steps))
        if len(uniq) < 2:
            break
        t1 = rng.choice(uniq)
        if rng.random() < 0.65:
            t2 = rng.choice(uniq)
            if t1 == t2:
                continue
            mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
            cand_txt = render()
            cand_sc = score_qg(cand_txt, qg, floor, space_token is not None)
            if cand_sc >= cur_sc or rng.random() < math.exp((cand_sc - cur_sc) / temp):
                cur_sc = cand_sc
                if cand_sc > best_sc:
                    best_sc, best_txt = cand_sc, cand_txt
            else:
                mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
        else:
            old_ch = mapping[t1]
            new_ch = rng.choice(pool)
            if new_ch == old_ch:
                continue
            inv = {v: k for k, v in mapping.items() if k != space_token}
            other = inv.get(new_ch)
            mapping[t1] = new_ch
            if other is not None:
                mapping[other] = old_ch
            cand_txt = render()
            cand_sc = score_qg(cand_txt, qg, floor, space_token is not None)
            if cand_sc >= cur_sc or rng.random() < math.exp((cand_sc - cur_sc) / temp):
                cur_sc = cand_sc
                if cand_sc > best_sc:
                    best_sc, best_txt = cand_sc, cand_txt
            else:
                mapping[t1] = old_ch
                if other is not None:
                    mapping[other] = new_ch
    return best_txt, best_sc


def int_to_min_bytes(val: int, byteorder: str = "big") -> bytes:
    if val == 0:
        return b"\x00"
    return val.to_bytes((val.bit_length() + 7) // 8, byteorder)


def digits_to_int(digs: list[int], base: int) -> int:
    v = 0
    for d in digs:
        v = v * base + d
    return v


def check_bytes_signal(bs: bytes, label: str, byte_hits: list, cands: set[str]):
    if not bs:
        return
    r = gsmg_oracle.racha_imprimible(bs)
    if r >= 24:
        byte_hits.append(("ASCII_RACHA>=24", label, r, bs[:64]))
        cands.add(bs.decode("ascii", errors="ignore").strip())
    if len(bs) >= 32:
        for off in range(len(bs) - 31):
            ok, w = gsmg_oracle.check_secp256k1_privkey(bs[off : off + 32])
            if ok:
                byte_hits.append(("SECP256K1", label, off, w))
    if all(32 <= b <= 126 for b in bs) and len(bs) >= 5:
        cands.add(bs.decode("ascii"))


def spiral_coords(rows: int, cols: int) -> list[tuple[int, int]]:
    top, bot, left, right = 0, rows - 1, 0, cols - 1
    out = []
    while top <= bot and left <= right:
        for c in range(left, right + 1):
            out.append((top, c))
        top += 1
        for r in range(top, bot + 1):
            out.append((r, right))
        right -= 1
        if top <= bot:
            for c in range(right, left - 1, -1):
                out.append((bot, c))
            bot -= 1
        if left <= right:
            for r in range(bot, top - 1, -1):
                out.append((r, left))
            left += 1
    return out


READINGS = [
    ("row", [(r, c) for r in range(7) for c in range(13)]),
    ("col", [(r, c) for c in range(13) for r in range(7)]),
    ("boustro", [(r, c) for r in range(7) for c in (range(13) if r % 2 == 0 else range(12, -1, -1))]),
    ("spiral", spiral_coords(7, 13)),
]


def run_controls(grid_1_9: list[list[int]], msl: str, qg: dict[str, float], floor: float):
    print("[0] Verificando controles positivos y ablación...")
    # Ctrl 1a / 1b
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode(), md="sha256"
    )
    assert res_p2 is not None and res_p2["racha"] == 648, f"Ctrl 1a failed: {res_p2}"
    pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"), hashlib.sha256(pw_p32).hexdigest().encode(), md="sha256"
    )
    assert res_p32 is not None and res_p32["racha"] == 447, f"Ctrl 1b failed: {res_p32}"
    print(f"  [CTRL 1a/1b PASS] ct_phase2 racha={res_p2['racha']} | ct_phase32 racha={res_p32['racha']}")

    # Ctrl 2: Option 1 - Base-3 Q/R roundtrip with column key
    rng = random.Random(559)
    q_orig = [rng.randint(0, 2) for _ in range(91)]
    r_orig = [rng.randint(0, 2) for _ in range(91)]
    col_key = [ord(ch) % 9 for ch in msl]
    enc_x = [((3 * q_orig[i] + r_orig[i] + col_key[i % 13]) % 9) + 1 for i in range(91)]
    dec_x = [((enc_x[i] - 1 - col_key[i % 13]) % 9) + 1 for i in range(91)]
    q_rec = [(x - 1) // 3 for x in dec_x]
    r_rec = [(x - 1) % 3 for x in dec_x]
    assert q_rec == q_orig and r_rec == r_orig, "Ctrl 2 Base-3 Q/R failed"
    print("  [CTRL 2 PASS] Option 1 Base-3 Q/R roundtrip (91 trits + col key) 100% exact")

    # Ctrl 3: Option 2 - Affine Z_9 roundtrip on full 37-byte ASCII (128^37 < 9^91)
    msg37 = b"GSMG_EXP559_AFFINE_Z9_37BYTE_CTRL_OK!"
    assert len(msg37) == 37
    val37 = digits_to_int(list(msg37), 128)
    p_digs, tmp = [], val37
    for _ in range(91):
        p_digs.append(tmp % 9)
        tmp //= 9
    assert tmp == 0
    p_digs.reverse()
    a_cols = [COPRIME_9[ord(ch) % 6] for ch in msl]
    b_cols = [ord(ch) % 9 for ch in msl]
    c_digs = [(a_cols[i % 13] * p_digs[i] + b_cols[i % 13]) % 9 for i in range(91)]
    rec_digs = [(INV_9[a_cols[i % 13]] * (c_digs[i] - b_cols[i % 13])) % 9 for i in range(91)]
    rec_val = digits_to_int(rec_digs, 9)
    rec_37 = []
    for _ in range(37):
        rec_37.append(rec_val % 128)
        rec_val //= 128
    rec_bytes = bytes(reversed(rec_37))
    assert rec_digs == p_digs and rec_bytes == msg37, "Ctrl 3 Affine Z_9 failed"
    print(f"  [CTRL 3 PASS] Option 2 Affine Z_9 roundtrip ({rec_bytes.decode()}) 100% exact")

    # Ctrl 4: Option 5 - Polyalphabetic pairs42 roundtrip
    phrase42 = "THE PRIVATE KEYS BELONG TO HALF AND BETTER"
    assert len(phrase42) == 42
    alpha27 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
    pair_lut = {ch: (i // 9, i % 9) for i, ch in enumerate(alpha27)}
    inv_lut = {v: k for k, v in pair_lut.items()}
    shifts = [(ord(msl[i % 13]) % 9, (ord(msl[i % 13]) // 3) % 9) for i in range(6)]
    enc_pairs = [
        ((pair_lut[ch][0] + shifts[idx % 6][0]) % 9, (pair_lut[ch][1] + shifts[idx % 6][1]) % 9)
        for idx, ch in enumerate(phrase42)
    ]
    dec_pairs = [
        ((p[0] - shifts[idx % 6][0]) % 9, (p[1] - shifts[idx % 6][1]) % 9)
        for idx, p in enumerate(enc_pairs)
    ]
    rec_phrase = "".join(inv_lut[p] for p in dec_pairs)
    assert rec_phrase == phrase42, "Ctrl 4 pairs42 failed"
    sa_txt, sa_sc = solve_quadgram_sa(
        [f"{p[0]}{p[1]}" for p in dec_pairs], qg, floor, space_token="28", seed=7, steps=8000
    )
    assert sa_sc > -110.0, f"Ctrl 4 SA failed: {sa_sc}"
    print(f"  [CTRL 4 PASS] Option 5 pairs42 roundtrip -> '{rec_phrase}' | SA={sa_sc:.2f}")

    # Abl 1: Column shuffle (seed=42) breaks (C06-C11)%9 mod-3 congruence (7/7 -> <7/7)
    beh_cnt = sum(1 for r in range(7) for c in range(13) if grid_1_9[r][c] % 3 == 2)
    assert beh_cnt == 51
    cols = [[grid_1_9[r][c] for r in range(7)] for c in range(13)]
    real_mod3 = sum(1 for r in range(7) if (cols[6][r] - cols[11][r]) % 3 == 0)
    assert real_mod3 == 7
    perm_cols = cols[:]
    random.Random(42).shuffle(perm_cols)
    abl_mod3 = sum(1 for r in range(7) if (perm_cols[6][r] - perm_cols[11][r]) % 3 == 0)
    assert abl_mod3 < 7, f"Abl 1 failed: {abl_mod3}/7"
    print(f"  [ABL 1 PASS] {{b,e,h}}==2(mod 3)={beh_cnt}/91 (56.04%) | (C06-C11)%3==0: {real_mod3}/7 -> {abl_mod3}/7 (shuffle seed=42)")


def part_a_base3_qr(
    grid: list[list[int]], msl: str, qg: dict[str, float], floor: float, cands: set[str], byte_hits: list
):
    print("\n[A] Option 1: Double-Channel Base-3 Decomposition (x-1 = 3q + r, x%3, x//3)...")
    R = [[(grid[r][c] - 1) % 3 for c in range(13)] for r in range(7)]
    Q = [[(grid[r][c] - 1) // 3 for c in range(13)] for r in range(7)]
    Xm3 = [[grid[r][c] % 3 for c in range(13)] for r in range(7)]
    Xd3 = [[grid[r][c] // 3 for c in range(13)] for r in range(7)]

    msl_vecs = {
        "msl_a0": [ord(c) - 97 for c in msl],
        "msl_a1": [ord(c) - 96 for c in msl],
        "msl_ord": [ord(c) for c in msl],
    }

    best_sa = (-9999.0, "", "")
    trit_27_hits = 0

    def eval_trit_stream(trits: list[int], tag: str, base: int = 3):
        nonlocal best_sa, trit_27_hits
        val = digits_to_int(trits, base)
        for bo in ("big", "little"):
            check_bytes_signal(int_to_min_bytes(val, bo), f"{tag}_b{base}_{bo}", byte_hits, cands)
        if base != 3:
            return
        # 3-trit (27 symbols) + 3x3 trigram groupings (drop 1st or last trit -> 30 trigrams for 91, 60 for 182)
        for drop_tag, sub in ([("dlast", trits[:-1]), ("dfirst", trits[1:])] if len(trits) == 91 else [("d2", trits[:-2]), ("df2", trits[2:])]):
            syms = [sub[i] * 9 + sub[i + 1] * 3 + sub[i + 2] for i in range(0, len(sub) - 2, 3)]
            s_a0_sp = "".join(" " if s == 26 else chr(65 + s) for s in syms)
            s_sp_a0 = "".join(" " if s == 0 else chr(64 + s) for s in syms)
            for mtag, txt, sp_tok in [("a0sp", s_a0_sp, "26"), ("spa0", s_sp_a0, "0")]:
                sc = score_qg(txt, qg, floor, True)
                if sc > -130.0:
                    trit_27_hits += 1
                    cands.add(txt.strip())
                if len(set(syms)) <= 27:
                    toks = [str(s) for s in syms]
                    sa_txt, sa_sc = solve_quadgram_sa(toks, qg, floor, space_token=sp_tok, seed=42, steps=3000)
                    if sa_sc > best_sa[0]:
                        best_sa = (sa_sc, f"{tag}_{drop_tag}_{mtag}", sa_txt)
                    if sa_sc > -110.0:
                        cands.add(sa_txt)

    for rname, coords in READINGS:
        r_seq = [R[r][c] for r, c in coords]
        q_seq = [Q[r][c] for r, c in coords]
        xm_seq = [Xm3[r][c] for r, c in coords]
        xd_seq = [Xd3[r][c] for r, c in coords]

        eval_trit_stream(r_seq, f"R_{rname}", 3)
        eval_trit_stream(q_seq, f"Q_{rname}", 3)
        eval_trit_stream(xm_seq, f"Xm3_{rname}", 3)
        eval_trit_stream(xd_seq, f"Xd3_{rname}", 4)
        eval_trit_stream(r_seq + q_seq, f"R+Q_{rname}", 3)
        eval_trit_stream(q_seq + r_seq, f"Q+R_{rname}", 3)
        eval_trit_stream([x for p in zip(r_seq, q_seq) for x in p], f"RiQ_{rname}", 3)
        eval_trit_stream([x for p in zip(q_seq, r_seq) for x in p], f"QiR_{rname}", 3)
        eval_trit_stream([(r_seq[i] + q_seq[i]) % 3 for i in range(91)], f"RpQ_{rname}", 3)
        eval_trit_stream([(r_seq[i] - q_seq[i]) % 3 for i in range(91)], f"RmQ_{rname}", 3)
        eval_trit_stream([r_seq[i] ^ q_seq[i] for i in range(91)], f"RxQ_{rname}", 4)
        eval_trit_stream([3 * q_seq[i] + r_seq[i] for i in range(91)], f"3QpR_{rname}", 9)
        eval_trit_stream([3 * r_seq[i] + q_seq[i] for i in range(91)], f"3RpQ_{rname}", 9)

    # Base-3 shifts against matrixsumlist % 3
    for mtag, mvec in msl_vecs.items():
        for cname, cgrid in [("R", R), ("Q", Q), ("Xm3", Xm3)]:
            for op in ("sub", "add"):
                sgrid = [
                    [(cgrid[r][c] - mvec[c]) % 3 if op == "sub" else (cgrid[r][c] + mvec[c]) % 3 for c in range(13)]
                    for r in range(7)
                ]
                for rname, coords in READINGS[:2]:
                    eval_trit_stream([sgrid[r][c] for r, c in coords], f"{cname}_{mtag}_{op}_{rname}", 3)

    print(f"  Best Base-3 3-trit SA: {best_sa[0]:.2f} [{best_sa[1]}] -> {best_sa[2][:60]}")
    print(f"  Direct 27-sym hits (>-130): {trit_27_hits}")


def part_b_affine_z9(
    grid_1_9: list[list[int]], msl: str, cands: set[str], byte_hits: list
):
    print("\n[B] Option 2 & 6: Column-Dependent Affine Z_9 Inversion & Base-9/Base-10 BigInt...")
    grid_0_8 = [[x - 1 for x in row] for row in grid_1_9]
    grid_mod9 = [[x % 9 for x in row] for row in grid_1_9]  # 9 -> 0

    rsums = [sum(row) for row in GENESIS_14X14][:13]
    csums = [sum(GENESIS_14X14[r][c] for r in range(14)) for c in range(14)][:13]
    msl_vecs = {
        "msl_a0": [ord(c) - 97 for c in msl],
        "msl_a1": [ord(c) - 96 for c in msl],
        "msl_ord": [ord(c) for c in msl],
        "gen_r": rsums,
        "gen_c": csums,
    }

    transforms: list[tuple[str, list[int], list[int]]] = []
    # Global (a, b): 6 x 9 = 54
    for a in COPRIME_9:
        for b in range(9):
            transforms.append((f"glob_a{a}_b{b}", [a] * 13, [b] * 13))

    # Column-coupled (a_c, b_c)
    for kname, kv in msl_vecs.items():
        a_cop = [COPRIME_9[v % 6] for v in kv]
        a_gcd = [v % 9 if math.gcd(v % 9, 9) == 1 else COPRIME_9[v % 6] for v in kv]
        b_mod = [v % 9 for v in kv]
        transforms.append((f"{kname}_cop_bmod", a_cop, b_mod))
        transforms.append((f"{kname}_gcd_bmod", a_gcd, b_mod))
        transforms.append((f"{kname}_cop_b0", a_cop, [0] * 13))

    ascii37_38 = 0
    best_print_ratio = (0.0, "", b"")
    two_adic_hits = 0

    for gname, gsrc in [("0_8", grid_0_8), ("9to0", grid_mod9)]:
        for tname, a_vec, b_vec in transforms:
            inv_grid = [
                [(INV_9[a_vec[c]] * (gsrc[r][c] - b_vec[c])) % 9 for c in range(13)]
                for r in range(7)
            ]
            for rname, coords in READINGS[:2]:  # row, col
                digs0 = [inv_grid[r][c] for r, c in coords]
                digs1 = [9 if d == 0 else d for d in digs0]
                for dtag, digs, bases in [("d0", digs0, (9, 10)), ("d1", digs1, (10,))]:
                    for base in bases:
                        val = digits_to_int(digs, base)
                        if (val & 0xFFFF) == 0:
                            two_adic_hits += 1
                        for bo in ("big", "little"):
                            bs = int_to_min_bytes(val, bo)
                            pr = sum(1 for x in bs if 32 <= x <= 126) / max(1, len(bs))
                            if pr > best_print_ratio[0]:
                                best_print_ratio = (pr, f"{gname}_{tname}_{rname}_{dtag}_b{base}_{bo}", bs)
                            if len(bs) in (37, 38) and pr >= 0.85:
                                ascii37_38 += 1
                                cands.add(bs.decode("ascii", errors="ignore"))
                            check_bytes_signal(bs, f"{gname}_{tname}_{rname}_{dtag}_b{base}_{bo}", byte_hits, cands)

    print(
        f"  Transforms tested: {len(transforms)}x2 grids | Best printable ratio: "
        f"{best_print_ratio[0]:.2%} ({len(best_print_ratio[2])}B) [{best_print_ratio[1]}] "
        f"head={best_print_ratio[2][:16].hex()}"
    )
    print(f"  37/38B ASCII (>=85%): {ascii37_38} | 16-bit 2-adic zero-tail hits: {two_adic_hits}")


def part_c_pairs42_poly(
    raw_dbbi: str, msl: str, qg: dict[str, float], floor: float, cands: set[str]
):
    print("\n[C] Option 5: Polyalphabetic pairs42 (IoC=0.068525) Column-Shift Inversion...")
    rows = [raw_dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    pairs_42: list[tuple[int, int, int]] = []  # (p1, p2, pair_col_0_5)
    singletons = []
    for r_idx, r in enumerate(rows):
        if r_idx < 5:
            pts = [r[0:2], r[2:4], r[4:6], r[6:8], r[8:10], r[10:12]]
            singletons.append(r[12])
        else:
            pts = [r[0:2], r[2:4], r[4:6], r[6:8], r[8:10], r[11:13]]
            singletons.append(r[10])
        for c_idx, p in enumerate(pts):
            pairs_42.append((ord(p[0]) - 97, ord(p[1]) - 97, c_idx))

    base_tokens = [f"{p[0]}{p[1]}" for p in pairs_42]
    print(f"  Baseline pairs42: IoC={ioc(base_tokens):.6f}, uniq={len(set(base_tokens))}, singletons={''.join(singletons)}")

    g_vals = [ord(c) - 97 for c in singletons]
    gen_r = [sum(row) for row in GENESIS_14X14]
    msl_a0 = [ord(c) - 97 for c in msl]
    msl_a1 = [ord(c) - 96 for c in msl]
    msl_ord = [ord(c) for c in msl]

    shift_specs = [
        ("msl_a0_even_odd", [(msl_a0[2 * c], msl_a0[2 * c + 1]) for c in range(6)]),
        ("msl_a1_even_odd", [(msl_a1[2 * c], msl_a1[2 * c + 1]) for c in range(6)]),
        ("msl_ord_even_odd", [(msl_ord[2 * c], msl_ord[2 * c + 1]) for c in range(6)]),
        ("msl_a0_first6", [(msl_a0[c], msl_a0[c]) for c in range(6)]),
        ("msl_a0_6_11", [(msl_a0[c + 6], msl_a0[c + 6]) for c in range(6)]),
        ("ggefbia_pair", [(g_vals[c], g_vals[(c + 1) % 7]) for c in range(6)]),
        ("gen_r0_11", [(gen_r[2 * c], gen_r[2 * c + 1]) for c in range(6)]),
    ]

    best_ioc = (0.0, "", 0)
    best_sa = (-9999.0, "", "")

    for sname, svec in shift_specs:
        for mod_n in (9, 10):
            for sign in (-1, 1):
                unshifted = [
                    ((p1 + sign * svec[col][0]) % mod_n, (p2 + sign * svec[col][1]) % mod_n)
                    for p1, p2, col in pairs_42
                ]
                toks = [f"{a}{b}" for a, b in unshifted]
                cur_ioc = ioc(toks)
                uniq_n = len(set(toks))
                if cur_ioc > best_ioc[0]:
                    best_ioc = (cur_ioc, f"{sname}_m{mod_n}_s{sign}", uniq_n)
                if uniq_n <= 26:
                    sa_txt, sa_sc = solve_quadgram_sa(toks, qg, floor, seed=42, steps=4000)
                    if sa_sc > best_sa[0]:
                        best_sa = (sa_sc, f"{sname}_m{mod_n}_s{sign}_sa", sa_txt)
                    if sa_sc > -120.0:
                        cands.add(sa_txt)
                # 9x9 Polybius / 3x3 mod-26 direct mapping
                poly_txt = "".join(chr(65 + ((a * 9 + b) % 26)) for a, b in unshifted)
                p_sc = score_qg(poly_txt, qg, floor)
                if p_sc > best_sa[0]:
                    best_sa = (p_sc, f"{sname}_m{mod_n}_s{sign}_poly26", poly_txt)
                if p_sc > -120.0:
                    cands.add(poly_txt)
                # 3x3 subgrid projection
                sub3_txt = "".join(chr(65 + ((a % 3) * 3 + (b % 3))) for a, b in unshifted)
                cands.add(sub3_txt)

    if best_sa[2]:
        cands.add(best_sa[2])
    print(f"  Best unshifted IoC: {best_ioc[0]:.6f} (uniq={best_ioc[2]}) [{best_ioc[1]}]")
    print(f"  Best pairs42 SA/Poly: {best_sa[0]:.2f} [{best_sa[1]}] -> {best_sa[2]}")


def main():
    t0 = time.time()
    print("=" * 80)
    print("EXP 559: dbbi (91) + abba1 (104) — Base-3 Q/R, Affine Z_9 & Polyalphabetic pairs42")
    print("=" * 80)

    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi, abba1 = raw[:91], raw[91:195]
    assert len(dbbi) == 91 and len(abba1) == 104
    abba1_bits = "".join("1" if c == "b" else "0" for c in abba1)
    msl = "".join(chr(int(abba1_bits[i : i + 8], 2)) for i in range(0, 104, 8))
    assert msl == "matrixsumlist"

    grid_1_9 = [[ord(dbbi[r * 13 + c]) - 96 for c in range(13)] for r in range(7)]
    qg, floor = load_quadgrams(os.path.join(BASE_DIR, "quadgrams_generated.tsv"))

    run_controls(grid_1_9, msl, qg, floor)

    cands: set[str] = set()
    byte_hits: list = []

    part_a_base3_qr(grid_1_9, msl, qg, floor, cands, byte_hits)
    part_b_affine_z9(grid_1_9, msl, cands, byte_hits)
    part_c_pairs42_poly(dbbi, msl, qg, floor, cands)

    # Part (D): gsmg_oracle.py sweep
    print(f"\n[D] Evaluando en gsmg_oracle.py (byte_hits={len(byte_hits)}, cands_base={len(cands)})...")
    cts = {
        "salph_inner": load_ct("ct_salphaseion.txt"),
        "p32_trailing": load_ct("ct_p32_trailing.txt"),
        "cosmic": load_ct("ct_cosmic.txt"),
    }

    passphrases: set[bytes] = set()
    for c in cands:
        if not c:
            continue
        for variant in (c, c.lower(), c[::-1]):
            b_raw = variant.encode("utf-8", errors="ignore")
            h1 = hashlib.sha256(b_raw).hexdigest().encode("ascii")
            h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
            passphrases.update([b_raw, h1, h2])

    aes_evals, aes_hits = 0, []
    for ct_name, ct_bytes in cts.items():
        for pw in passphrases:
            for md in ("sha256", "md5"):
                aes_evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, pw, md=md)
                if res is not None:
                    aes_hits.append((ct_name, md, pw[:48], res))

    dt = time.time() - t0
    print("\n" + "=" * 80)
    print(f"RESUMEN EXP 559 ({dt:.2f}s):")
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
