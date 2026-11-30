"""
EXP 558: dbbi (91 chars) + abba1 (104 bits = matrixsumlist) — 100% dbbi+abba1, ZERO faed.
(A) Exhaustive 2^9 = 512 homophonic binary partitions x 7-bit (18 readings x MSB/LSB)
    on raw dbbi and after undoing column shifts mod 9 (sub/add/beau, 0-based & 1-based)
    using msl_a0, msl_a1, msl_asc, and GENESIS_14X14 (rsums/csums).
(B) Reverse engineering matrixsumlist[c] <-> dbbi[:, c]: combinatorial p-values,
    (C06-C11)%9 & (C04-C10)%9, A1Z26, 512 partitions x msl ops (xor/sub/add),
    and cell-by-cell abba1 coupling (ascii7 & trans7 XOR/signed mod-9 prior to 512).
(C) Full gsmg_oracle.py sweep (salph_inner, p32_trailing, cosmic) + secp256k1 check.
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

ALPHA9 = "abcdefghi"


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


def score_qg(text: str, qg: dict[str, float], floor: float) -> float:
    u = text.upper()
    if len(u) < 4:
        return -999.0
    return sum(qg.get(u[i : i + 4], floor) for i in range(len(u) - 3))


def spiral_indices(rows: int, cols: int, cw: bool = True) -> list[tuple[int, int]]:
    top, bot, left, right = 0, rows - 1, 0, cols - 1
    out: list[tuple[int, int]] = []
    if cw:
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
    else:
        while top <= bot and left <= right:
            for r in range(top, bot + 1):
                out.append((r, left))
            left += 1
            if left <= right:
                for c in range(left, right + 1):
                    out.append((bot, c))
                bot -= 1
            if top <= bot and left <= right:
                for r in range(bot, top - 1, -1):
                    out.append((r, right))
                right -= 1
            if top <= bot and left <= right:
                for c in range(right, left - 1, -1):
                    out.append((top, c))
                top += 1
    return out


# Precompute 18 reading index-paths on a 7x13 grid
_SP_CW_7x13 = spiral_indices(7, 13, cw=True)
_SP_CCW_7x13 = spiral_indices(7, 13, cw=False)
_SP_CW_13x7 = [(c, r) for r, c in spiral_indices(13, 7, cw=True)]
_SP_CCW_13x7 = [(c, r) for r, c in spiral_indices(13, 7, cw=False)]

READINGS_9: list[tuple[str, list[tuple[int, int]]]] = [
    ("row_blk7", [(r, c) for r in range(7) for c in range(13)]),
    ("boustro_row_blk7", [(r, c) for r in range(7) for c in (range(13) if r % 2 == 0 else range(12, -1, -1))]),
    ("col_7x13", [(r, c) for c in range(13) for r in range(7)]),
    ("col_7x13_flip", [(r, c) for c in range(12, -1, -1) for r in range(7)]),
    ("boustro_col_7x13", [(r, c) for c in range(13) for r in (range(7) if c % 2 == 0 else range(6, -1, -1))]),
    ("spiral_cw_7x13", _SP_CW_7x13),
    ("spiral_ccw_7x13", _SP_CCW_7x13),
    ("spiral_cw_13x7", _SP_CW_13x7),
    ("spiral_ccw_13x7", _SP_CCW_13x7),
]
READINGS_18: list[tuple[str, list[tuple[int, int]]]] = []
for _rn, _coords in READINGS_9:
    READINGS_18.append((_rn, _coords))
    READINGS_18.append((f"{_rn}_rev", _coords[::-1]))

# Precompute 512 bit-lookup tables
LUT_512 = [tuple((m >> v) & 1 for v in range(9)) for m in range(512)]


def decode_7bit_13(chunks: list[tuple[int, ...]], lut: tuple[int, ...], lsb: bool = False) -> tuple[int, ...]:
    if not lsb:
        return tuple(
            (lut[c[0]] << 6) | (lut[c[1]] << 5) | (lut[c[2]] << 4)
            | (lut[c[3]] << 3) | (lut[c[4]] << 2) | (lut[c[5]] << 1) | lut[c[6]]
            for c in chunks
        )
    return tuple(
        lut[c[0]] | (lut[c[1]] << 1) | (lut[c[2]] << 2)
        | (lut[c[3]] << 3) | (lut[c[4]] << 4) | (lut[c[5]] << 5) | (lut[c[6]] << 6)
        for c in chunks
    )


def sweep_512_on_grid(
    grid: list[list[int]], qg: dict[str, float], floor: float, tag: str
) -> tuple[list[tuple[float, str, str]], list[str], list[str]]:
    """Sweep 512 partitions x 18 readings x MSB/LSB on a 7x13 grid of 0..8 ints."""
    printables: list[tuple[float, str, str]] = []
    alphas: list[str] = []
    alnums: list[str] = []
    for rname, coords in READINGS_18:
        seq = [grid[r][c] for r, c in coords]
        chunks = [tuple(seq[i * 7 : (i + 1) * 7]) for i in range(13)]
        c0 = chunks[0]
        for m in range(512):
            lut = LUT_512[m]
            # Fast pre-check on first chunk for MSB and LSB
            v0_msb = (
                (lut[c0[0]] << 6) | (lut[c0[1]] << 5) | (lut[c0[2]] << 4)
                | (lut[c0[3]] << 3) | (lut[c0[4]] << 2) | (lut[c0[5]] << 1) | lut[c0[6]]
            )
            if 32 <= v0_msb <= 126:
                vals = decode_7bit_13(chunks, lut, lsb=False)
                if all(32 <= v <= 126 for v in vals):
                    s = "".join(chr(v) for v in vals)
                    sc = score_qg(s, qg, floor)
                    printables.append((sc, f"{tag}/{rname}/m{m}/MSB", s))
                    if s.isalpha() and s.islower():
                        alphas.append(s)
                    if s.isalnum():
                        alnums.append(s)
            v0_lsb = (
                lut[c0[0]] | (lut[c0[1]] << 1) | (lut[c0[2]] << 2)
                | (lut[c0[3]] << 3) | (lut[c0[4]] << 4) | (lut[c0[5]] << 5) | (lut[c0[6]] << 6)
            )
            if 32 <= v0_lsb <= 126:
                vals = decode_7bit_13(chunks, lut, lsb=True)
                if all(32 <= v <= 126 for v in vals):
                    s = "".join(chr(v) for v in vals)
                    sc = score_qg(s, qg, floor)
                    printables.append((sc, f"{tag}/{rname}/m{m}/LSB", s))
                    if s.isalpha() and s.islower():
                        alphas.append(s)
                    if s.isalnum():
                        alnums.append(s)
    return printables, alphas, alnums


def binom_tail_ge(n: int, k: int, p: float) -> float:
    return sum(math.comb(n, i) * (p ** i) * ((1.0 - p) ** (n - i)) for i in range(k, n + 1))


def run_positive_controls(qg: dict[str, float], floor: float, msl: str):
    print("[0a] Verificando controles positivos...")
    ct_p2 = load_ct("ct_phase2.txt")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        ct_p2, hashlib.sha256(b"causality").hexdigest().encode(), md="sha256"
    )
    assert res_p2 is not None and res_p2["racha"] == 648, f"Ctrl 1a failed: {res_p2}"
    print(f"  [CTRL 1a PASS] gsmg_oracle ct_phase2 -> racha={res_p2['racha']}")

    ct_p32 = load_ct("ct_phase32.txt")
    pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        ct_p32, hashlib.sha256(pw_p32).hexdigest().encode(), md="sha256"
    )
    assert res_p32 is not None and res_p32["racha"] == 447, f"Ctrl 1b failed: {res_p32}"
    print(f"  [CTRL 1b PASS] gsmg_oracle ct_phase32 -> racha={res_p32['racha']}")

    # Ctrl 2 (Subtask A): "salphaseionxy" -> 91b MSB -> {b,e}->1, rest->0 -> +msl_a1 mod 9 -> col_7x13
    pt_a = "salphaseionxy"
    rng = random.Random(2026)
    ones_pool, zeros_pool = [1, 4], [0, 2, 3, 5, 6, 7, 8]
    msl_a1 = [ord(c) - 96 for c in msl]
    syn_grid = [[0] * 13 for _ in range(7)]
    for c, ch in enumerate(pt_a):
        bits = f"{ord(ch):07b}"
        for r in range(7):
            v = rng.choice(ones_pool) if bits[r] == "1" else rng.choice(zeros_pool)
            syn_grid[r][c] = (v + msl_a1[c]) % 9
    # Undo shift via sub mod 9 and sweep 512 on col_7x13
    unshifted = [[(syn_grid[r][c] - msl_a1[c]) % 9 for c in range(13)] for r in range(7)]
    pr_list, al_list, _ = sweep_512_on_grid(unshifted, qg, floor, "ctrl2")
    pr_list.sort(key=lambda x: -x[0])
    assert pt_a in al_list, f"Ctrl 2 failed: {pt_a} not recovered"
    assert pr_list[0][2] == pt_a, f"Ctrl 2 rank-1 failed: got {pr_list[0]}"
    print(f"  [CTRL 2 PASS] Subtask A roundtrip & top-1 quadgram rank: '{pr_list[0][2]}' (sc={pr_list[0][0]:.2f})")

    # Ctrl 3 (Subtask B): "salphaseionxy" XOR ord(msl[c]) -> {b,e}->1, rest->0 -> exact recovery
    syn_b = [[0] * 13 for _ in range(7)]
    for c, ch in enumerate(pt_a):
        x = ord(ch) ^ ord(msl[c])
        bits = f"{x:07b}"
        for r in range(7):
            syn_b[r][c] = rng.choice(ones_pool) if bits[r] == "1" else rng.choice(zeros_pool)
    # Recover via {b,e}->1 (mask = (1<<1)|(1<<4) = 18) and XOR ord(msl[c])
    lut_be = LUT_512[(1 << 1) | (1 << 4)]
    rec_b = "".join(
        chr(
            sum(lut_be[syn_b[r][c]] << (6 - r) for r in range(7)) ^ ord(msl[c])
        )
        for c in range(13)
    )
    assert rec_b == pt_a, f"Ctrl 3 failed: {rec_b!r}"
    print(f"  [CTRL 3 PASS] Subtask B XOR ord(msl[c]) roundtrip -> '{rec_b}'")


def run_ablation_controls(grid_dbbi: list[list[int]], abba1: str, msl: str):
    print("[0b] Verificando controles de ablación...")
    # Abl 1: Permute the 13 columns of dbbi (fixed seed)
    rng = random.Random(42)
    cols = [[grid_dbbi[r][c] for r in range(7)] for c in range(13)]
    real_b04_10 = sum(1 for r in range(7) if cols[4][r] == 1 and cols[10][r] == 1)
    real_diff6 = sum(1 for r in range(7) if (cols[6][r] - cols[11][r]) % 9 == 6)
    assert real_b04_10 == 4 and real_diff6 == 4

    perm_cols = cols[:]
    rng.shuffle(perm_cols)
    abl_b04_10 = sum(1 for r in range(7) if perm_cols[4][r] == 1 and perm_cols[10][r] == 1)
    abl_diff6 = sum(1 for r in range(7) if (perm_cols[6][r] - perm_cols[11][r]) % 9 == 6)
    assert not (abl_b04_10 >= 4 and abl_diff6 >= 4), "Abl 1 failed: alignment survived shuffle"
    print(
        f"  [ABL 1 PASS] Col-shuffle (seed=42): (C04=C10='b') {real_b04_10}/7 -> {abl_b04_10}/7 | "
        f"(C06-C11)%9==6 {real_diff6}/7 -> {abl_diff6}/7"
    )

    # Abl 2: Replace abba1 with 104 balanced random bits (fixed seed)
    bits_list = ["0"] * 52 + ["1"] * 52
    rng.shuffle(bits_list)
    rand_bits = "".join(bits_list)
    rand_bytes = [int(rand_bits[i : i + 8], 2) for i in range(0, 104, 8)]
    rand_str = "".join(chr(b) for b in rand_bytes)
    assert rand_str != msl and not rand_str.isalpha(), "Abl 2 failed: random bits yielded msl"
    # Verify ascii7 coupling on dbbi disappears
    real_ascii7_str = "".join(
        chr(int("".join(str(b) for b in [((grid_dbbi[r][c] in (1, 4)) ^ ((ord(msl[c]) >> (6 - r)) & 1)) for r in range(7)]), 2))
        for c in range(13)
    )
    abl_ascii7_str = "".join(
        chr(int("".join(str(b) for b in [((grid_dbbi[r][c] in (1, 4)) ^ ((rand_bytes[c] >> (6 - r)) & 1)) for r in range(7)]), 2))
        for c in range(13)
    )
    assert abl_ascii7_str != real_ascii7_str
    print(f"  [ABL 2 PASS] Balanced 104-bit shuffle (seed=42): 'matrixsumlist' -> non-alpha bytes, ascii7 coupling broken")


def main():
    t0 = time.time()
    print("=" * 80)
    print("EXP 558: dbbi (91) + abba1 (104) — 512 Homophonic 7-bit & matrixsumlist Col Alignment")
    print("=" * 80)

    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi = raw[:91]
    abba1 = raw[91:195]
    assert len(dbbi) == 91 and len(abba1) == 104
    abba1_bits = "".join("1" if c == "b" else "0" for c in abba1)
    msl = "".join(chr(int(abba1_bits[i : i + 8], 2)) for i in range(0, 104, 8))
    assert msl == "matrixsumlist"

    grid_dbbi = [[ord(dbbi[r * 13 + c]) - 97 for c in range(13)] for r in range(7)]
    qg, floor = load_quadgrams(os.path.join(BASE_DIR, "quadgrams_generated.tsv"))

    run_positive_controls(qg, floor, msl)
    run_ablation_controls(grid_dbbi, abba1, msl)

    cands: set[str] = set()
    byte_hits: list = []

    # -------------------------------------------------------------------------
    # SUBTASK (A): Exhaustive 2^9 = 512 Binary Partitions x 7-bit
    # -------------------------------------------------------------------------
    print("\n[A] Barrido exhaustivo 512 particiones x 7-bit (18 lecturas x MSB/LSB)...")
    rsums = [sum(row) for row in GENESIS_14X14]
    csums = [sum(GENESIS_14X14[r][c] for r in range(14)) for c in range(14)]
    key_vecs_a: list[tuple[str, list[int]]] = [
        ("msl_a0", [ord(c) - 97 for c in msl]),
        ("msl_a1", [ord(c) - 96 for c in msl]),
        ("msl_asc", [ord(c) for c in msl]),
        ("gen_r0_12", rsums[:13]),
        ("gen_r1_13", rsums[1:14]),
        ("gen_c0_12", csums[:13]),
        ("gen_c1_13", csums[1:14]),
    ]

    grids_a: dict[tuple[tuple[int, ...], ...], str] = {}
    grids_a[tuple(tuple(r) for r in grid_dbbi)] = "raw"
    for kname, kv in key_vecs_a:
        for base_lbl, offset in [("0b", 0), ("1b", 1)]:
            for op_name in ("sub", "add", "beau"):
                g = []
                for r in range(7):
                    row_v = []
                    for c in range(13):
                        v = grid_dbbi[r][c] + offset
                        k = kv[c]
                        if op_name == "sub":
                            nv = (v - k) % 9
                        elif op_name == "add":
                            nv = (v + k) % 9
                        else:
                            nv = (k - v) % 9
                        row_v.append(nv)
                    g.append(tuple(row_v))
                gt = tuple(g)
                if gt not in grids_a:
                    grids_a[gt] = f"{kname}_{base_lbl}_{op_name}"

    all_pr_a: list[tuple[float, str, str]] = []
    all_al_a: list[str] = []
    all_an_a: list[str] = []
    for gt, gtag in grids_a.items():
        pr, al, an = sweep_512_on_grid([list(r) for r in gt], qg, floor, gtag)
        all_pr_a.extend(pr)
        all_al_a.extend(al)
        all_an_a.extend(an)

    all_pr_a.sort(key=lambda x: -x[0])
    uniq_al_a = sorted(set(all_al_a))
    uniq_an_a = sorted(set(all_an_a))
    cands.update(uniq_al_a)
    cands.update(uniq_an_a)
    for _, _, s in all_pr_a[:60]:
        cands.add(s)

    print(f"  Grids únicos evaluados: {len(grids_a)} (raw + shifts mod 9)")
    print(f"  Printable (32..126)   : {len(all_pr_a)} | alnum={len(uniq_an_a)} | a..z={len(uniq_al_a)}")
    if uniq_al_a:
        print(f"  Top a..z              : {uniq_al_a[:10]}")
    if uniq_an_a:
        print(f"  Top alnum             : {uniq_an_a[:10]}")
    for sc, meta, s in all_pr_a[:8]:
        print(f"    [A top qg={sc:6.2f}] {meta}: {s!r}")

    # -------------------------------------------------------------------------
    # SUBTASK (B): Reverse Engineering matrixsumlist[c] <-> dbbi[:, c]
    # -------------------------------------------------------------------------
    print("\n[B] Ingeniería inversa matrixsumlist[c] <-> dbbi[:, c] & acoplamiento abba1...")
    cols_dbbi = [[grid_dbbi[r][c] for r in range(7)] for c in range(13)]
    diff_06_11 = [(cols_dbbi[6][r] - cols_dbbi[11][r]) % 9 for r in range(7)]
    diff_04_10 = [(cols_dbbi[4][r] - cols_dbbi[10][r]) % 9 for r in range(7)]
    cnt_06_11_eq6 = sum(1 for d in diff_06_11 if d == 6)
    cnt_06_11_m3 = sum(1 for d in diff_06_11 if d % 3 == 0)
    cnt_04_10_eq0 = sum(1 for d in diff_04_10 if d == 0)
    cnt_04_10_m3 = sum(1 for d in diff_04_10 if d % 3 == 0)
    p_eq6 = binom_tail_ge(7, cnt_06_11_eq6, 1.0 / 9.0)
    p_m3 = binom_tail_ge(7, cnt_06_11_m3, 1.0 / 3.0)
    p_eq0 = binom_tail_ge(7, cnt_04_10_eq0, 1.0 / 9.0)
    # Exact combinatorial probability of matching 2 pairs ({4,10}='i', {6,11}='s') among top-4 b-count cols
    b_counts = [sum(1 for v in cols_dbbi[c] if v == 1) for c in range(13)]
    p_pair_align = 1.0 / (math.comb(13, 2) * math.comb(11, 2))
    print(f"  b-counts por col      : {b_counts}")
    print(f"  A1Z26(i,s vs m,t)     : i={ord('i')-96}, s={ord('s')-96} | m={ord('m')-96}, t={ord('t')-96}")
    print(f"  (C06-C11)%9           : {diff_06_11} | eq6={cnt_06_11_eq6}/7 (p={p_eq6:.5f}), mod3==0: {cnt_06_11_m3}/7 (p={p_m3:.5f})")
    print(f"  (C04-C10)%9           : {diff_04_10} | eq0={cnt_04_10_eq0}/7 (p={p_eq0:.5f}), mod3==0: {cnt_04_10_m3}/7")
    print(f"  P_comb({{4,10}}=i,{{6,11}}=s): 1/{math.comb(13,2)*math.comb(11,2)} = {p_pair_align:.6f}")

    # B1: 512 partitions x column operators with msl (xor, sub, add x ord, a0, a1 x MSB/LSB)
    msl_modes = {
        "ord": [ord(c) for c in msl],
        "a0": [ord(c) - 97 for c in msl],
        "a1": [ord(c) - 96 for c in msl],
    }
    pr_b1: list[tuple[float, str, str]] = []
    al_b1: list[str] = []
    an_b1: list[str] = []
    col_chunks = [tuple(cols_dbbi[c]) for c in range(13)]
    for m in range(512):
        lut = LUT_512[m]
        for lsb_flag, bo_lbl in [(False, "MSB"), (True, "LSB")]:
            base_vals = decode_7bit_13(col_chunks, lut, lsb=lsb_flag)
            for kname, kvec in msl_modes.items():
                for op_lbl in ("xor", "sub", "add"):
                    if op_lbl == "xor":
                        out_v = [base_vals[c] ^ kvec[c] for c in range(13)]
                    elif op_lbl == "sub":
                        out_v = [(base_vals[c] - kvec[c]) & 0x7F for c in range(13)]
                    else:
                        out_v = [(base_vals[c] + kvec[c]) & 0x7F for c in range(13)]
                    if all(32 <= v <= 126 for v in out_v):
                        s = "".join(chr(v) for v in out_v)
                        sc = score_qg(s, qg, floor)
                        pr_b1.append((sc, f"col_{kname}_{op_lbl}/m{m}/{bo_lbl}", s))
                        if s.isalpha() and s.islower():
                            al_b1.append(s)
                        if s.isalnum():
                            an_b1.append(s)

    pr_b1.sort(key=lambda x: -x[0])
    cands.update(al_b1)
    cands.update(an_b1)
    for _, _, s in pr_b1[:40]:
        cands.add(s)
    print(f"  [B1 col_msl_ops] printable={len(pr_b1)}, alnum={len(set(an_b1))}, a..z={len(set(al_b1))}")
    for sc, meta, s in pr_b1[:5]:
        print(f"    [B1 top qg={sc:6.2f}] {meta}: {s!r}")

    # B2: Cell-by-cell coupling with abba1: ascii7[c][r] and trans7[c][r]
    bytes_abba1 = [[int(abba1_bits[c * 8 + b]) for b in range(8)] for c in range(13)]
    ascii7 = [[bytes_abba1[c][r + 1] for r in range(7)] for c in range(13)]  # 7-bit ASCII of msl[c]
    trans7_xor = [[bytes_abba1[c][r] ^ bytes_abba1[c][r + 1] for r in range(7)] for c in range(13)]
    trans7_sgn = [[bytes_abba1[c][r + 1] - bytes_abba1[c][r] for r in range(7)] for c in range(13)]

    pr_b2_xor: list[tuple[float, str, str]] = []
    al_b2_xor: list[str] = []
    # Binary XOR on 512-partitioned bits (col_7x13 & all 18 readings)
    for mname, mask_cr in [("ascii7", ascii7), ("trans7_xor", trans7_xor)]:
        for m in range(512):
            lut = LUT_512[m]
            bgrid = [[lut[grid_dbbi[r][c]] ^ mask_cr[c][r] for c in range(13)] for r in range(7)]
            for rname, coords in READINGS_18:
                seq = [bgrid[r][c] for r, c in coords]
                for lsb_flag, bo_lbl in [(False, "MSB"), (True, "LSB")]:
                    if not lsb_flag:
                        vals = [
                            (seq[i] << 6) | (seq[i + 1] << 5) | (seq[i + 2] << 4)
                            | (seq[i + 3] << 3) | (seq[i + 4] << 2) | (seq[i + 5] << 1) | seq[i + 6]
                            for i in range(0, 91, 7)
                        ]
                    else:
                        vals = [
                            seq[i] | (seq[i + 1] << 1) | (seq[i + 2] << 2)
                            | (seq[i + 3] << 3) | (seq[i + 4] << 4) | (seq[i + 5] << 5) | (seq[i + 6] << 6)
                            for i in range(0, 91, 7)
                        ]
                    if all(32 <= v <= 126 for v in vals):
                        s = "".join(chr(v) for v in vals)
                        sc = score_qg(s, qg, floor)
                        pr_b2_xor.append((sc, f"binXOR_{mname}/{rname}/m{m}/{bo_lbl}", s))
                        if s.isalpha() and s.islower():
                            al_b2_xor.append(s)
                        if s.isalnum():
                            cands.add(s)

    pr_b2_xor.sort(key=lambda x: -x[0])
    cands.update(al_b2_xor)
    for _, _, s in pr_b2_xor[:40]:
        cands.add(s)
    print(f"  [B2 binXOR abba1] printable={len(pr_b2_xor)}, a..z={len(set(al_b2_xor))}")
    for sc, meta, s in pr_b2_xor[:5]:
        print(f"    [B2_xor top qg={sc:6.2f}] {meta}: {s!r}")

    # Mod-9 cell-by-cell shifts prior to 512 partitions
    pr_b2_m9: list[tuple[float, str, str]] = []
    al_b2_m9: list[str] = []
    for mname, mask_cr in [("ascii7", ascii7), ("trans7_xor", trans7_xor), ("trans7_sgn", trans7_sgn)]:
        for sgn, op_lbl in [(1, "add"), (-1, "sub")]:
            g_mod9 = [[(grid_dbbi[r][c] + sgn * mask_cr[c][r]) % 9 for c in range(13)] for r in range(7)]
            pr, al, an = sweep_512_on_grid(g_mod9, qg, floor, f"mod9_{mname}_{op_lbl}")
            pr_b2_m9.extend(pr)
            al_b2_m9.extend(al)
            cands.update(al)
            cands.update(an)

    pr_b2_m9.sort(key=lambda x: -x[0])
    for _, _, s in pr_b2_m9[:40]:
        cands.add(s)
    print(f"  [B2 mod9 abba1] printable={len(pr_b2_m9)}, a..z={len(set(al_b2_m9))}")
    for sc, meta, s in pr_b2_m9[:5]:
        print(f"    [B2_m9 top qg={sc:6.2f}] {meta}: {s!r}")

    # -------------------------------------------------------------------------
    # SUBTASK (C): gsmg_oracle.py & SECP256K1 SWEEP
    # -------------------------------------------------------------------------
    base_list = sorted(c for c in cands if c)
    all_base = set(base_list) | {c[::-1] for c in base_list}
    passphrases: set[bytes] = set()
    for c in all_base:
        for v in {c, c.lower(), c.upper()}:
            b_raw = v.encode("utf-8", errors="ignore")
            h1_dig = hashlib.sha256(b_raw).digest()
            is_pk, wallet = gsmg_oracle.check_secp256k1_privkey(h1_dig)
            if is_pk:
                byte_hits.append((v, wallet))
            h1 = h1_dig.hex().encode("ascii")
            h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
            passphrases.update([b_raw, h1, h2])

    print(f"\n[C] Evaluando en gsmg_oracle.py (base={len(all_base)}, passphrases={len(passphrases)})...")
    cts = {
        "salph_inner": load_ct("ct_salphaseion.txt"),
        "p32_trailing": load_ct("ct_p32_trailing.txt"),
        "cosmic": load_ct("ct_cosmic.txt"),
    }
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
    print(f"RESUMEN EXP 558 ({dt:.2f}s):")
    print(f"  Base cands (+rev)  : {len(all_base)}")
    print(f"  Passphrases únicas : {len(passphrases)}")
    print(f"  Evaluaciones AES   : {aes_evals}")
    print(f"  SECP256K1 hits     : {len(byte_hits)}")
    print(f"  AES Oracle hits    : {len(aes_hits)}")
    if byte_hits:
        print("  Detalle byte_hits  :", byte_hits[:5])
    if aes_hits:
        print("  Detalle aes_hits   :", aes_hits[:5])
    print("=" * 80)


if __name__ == "__main__":
    main()
