"""
EXP 560: dbbi (91) + abba1 (matrixsumlist) + GENESIS_14X14 — 100% dbbi+GENESIS, ZERO faed.
(0) Mandatory Positive Controls (gsmg_oracle Phase 2/3.2, GENESIS_14X14 inverse 37B,
    Hill GL_7(Z_9) inverse, Algebraic target solver) & Ablation Control (col shuffle seed=42).
(A) Option 4: GENESIS_14X14 & matrixsumlist inverse layer (mod 10 / mod 9, 0/1-based)
    for restoring missing '0', BigInt Base-10/Base-9 ASCII, 2-adic tail & secp256k1.
(B) Option 3: Matrix Hill M in GL_7(Z_9)/GL_7(Z_3) on 13 column vectors, rank/nullspace
    analysis including (C06-C11)%3==0, structured invertible 7x7 matrices & msl solver.
(C) Direct Algebraic Linear Solver: dbbi -> yellowblueprimes / 479484 / 479/484 / 963
    over Z_9, Z_10, Z_26 (exact rank / consistency / inconsistency proof).
(D) Full gsmg_oracle.py sweep (ct_salphaseion, ct_p32_trailing, ct_cosmic) + secp256k1.
"""

import os
import sys
import math
import time
import hashlib
import random
from math import gcd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import GENESIS_14X14
from test_exp559_dbbi_mod3_qr_affine_z9_and_polyalphabetic_pairs42 import (
    load_ct,
    int_to_min_bytes,
    digits_to_int,
    check_bytes_signal,
    spiral_coords,
)


def inv_mod(a: int, m: int) -> int | None:
    a %= m
    if gcd(a, m) != 1:
        return None
    return pow(a, -1, m)


def mat_mul_mod(A: list[list[int]], B: list[list[int]], m: int) -> list[list[int]]:
    rows, inner, cols = len(A), len(B), len(B[0])
    return [[sum(A[i][k] * B[k][j] for k in range(inner)) % m for j in range(cols)] for i in range(rows)]


def mat_inv_mod(M: list[list[int]], m: int) -> list[list[int]] | None:
    """Modular Gaussian elimination over Z_m (works for prime or prime-power m like 9, or any Z_m with unit pivots)."""
    n = len(M)
    aug = [[M[r][c] % m for c in range(n)] + [1 if r == c else 0 for c in range(n)] for r in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if gcd(aug[r][col], m) == 1:
                piv = r
                break
        if piv is None:
            return None
        aug[col], aug[piv] = aug[piv], aug[col]
        inv_p = pow(aug[col][col], -1, m)
        aug[col] = [(x * inv_p) % m for x in aug[col]]
        for r in range(n):
            if r != col and aug[r][col] != 0:
                factor = aug[r][col]
                aug[r] = [(aug[r][c] - factor * aug[col][c]) % m for c in range(2 * n)]
    return [row[n:] for row in aug]


def solve_linear_mod_prime(A: list[list[int]], B: list[list[int]], p: int) -> tuple[int, int, list[list[int]] | None]:
    """Solve A * X = B (mod p) for prime p. Returns (rank_A, rank_aug, X_or_None)."""
    m_rows, n_cols = len(A), len(A[0])
    k_rhs = len(B[0])
    aug = [[A[r][c] % p for c in range(n_cols)] + [B[r][j] % p for j in range(k_rhs)] for r in range(m_rows)]
    piv_cols = []
    r_idx = 0
    for c in range(n_cols):
        piv = next((r for r in range(r_idx, m_rows) if aug[r][c] % p != 0), None)
        if piv is None:
            continue
        aug[r_idx], aug[piv] = aug[piv], aug[r_idx]
        inv_p = pow(aug[r_idx][c], -1, p)
        aug[r_idx] = [(x * inv_p) % p for x in aug[r_idx]]
        for r in range(m_rows):
            if r != r_idx and aug[r][c] != 0:
                f = aug[r][c]
                aug[r] = [(aug[r][j] - f * aug[r_idx][j]) % p for j in range(n_cols + k_rhs)]
        piv_cols.append(c)
        r_idx += 1
        if r_idx == m_rows:
            break
    rank_a = len(piv_cols)
    consistent = all(aug[r][n_cols + j] == 0 for r in range(rank_a, m_rows) for j in range(k_rhs))
    if not consistent:
        return rank_a, rank_a + 1, None
    X = [[0] * k_rhs for _ in range(n_cols)]
    for i, pc in enumerate(piv_cols):
        for j in range(k_rhs):
            X[pc][j] = aug[i][n_cols + j]
    return rank_a, rank_a, X


def solve_linear_mod_composite(A: list[list[int]], B: list[list[int]], m: int) -> tuple[bool, list[list[int]] | None, str]:
    """Solve A * X = B (mod m) for m in {9, 10, 26} via CRT / prime-power lifting."""
    if m == 9:
        ra, raug, X3 = solve_linear_mod_prime(A, B, 3)
        if X3 is None:
            return False, None, f"inconsistent mod 3 (rankA={ra} < rankAug={raug})"
        # Check if any solution lifts mod 9 via Hensel: A*(X3 + 3*Y) = B (mod 9) => A*Y = (B - A*X3)/3 (mod 3)
        AX3 = mat_mul_mod(A, X3, 9)
        rem = [[((B[r][c] - AX3[r][c]) % 9) // 3 for c in range(len(B[0]))] for r in range(len(B))]
        _, _, Y3 = solve_linear_mod_prime(A, rem, 3)
        if Y3 is None:
            return False, None, f"consistent mod 3 (rank={ra}) but inconsistent mod 9"
        X9 = [[(X3[r][c] + 3 * Y3[r][c]) % 9 for c in range(len(B[0]))] for r in range(len(X3))]
        return True, X9, f"consistent mod 9 (rank3={ra})"
    if m in (10, 26):
        p2 = m // 2
        r2, raug2, X2 = solve_linear_mod_prime(A, B, 2)
        rp, raugp, Xp = solve_linear_mod_prime(A, B, p2)
        if X2 is None or Xp is None:
            why = []
            if X2 is None:
                why.append(f"inconsistent mod 2 (r={r2})")
            if Xp is None:
                why.append(f"inconsistent mod {p2} (r={rp})")
            return False, None, "; ".join(why)
        Xm = [[(X2[r][c] * p2 * pow(p2, -1, 2) + Xp[r][c] * 2 * pow(2, -1, p2)) % m for c in range(len(B[0]))] for r in range(len(X2))]
        return True, Xm, f"consistent mod {m} (r2={r2}, r{p2}={rp})"
    return False, None, "unsupported modulus"


def encode_ascii_digits(msg: bytes, base: int, width: int) -> list[int]:
    val = int.from_bytes(msg, "big")
    digs = []
    for _ in range(width):
        digs.append(val % base)
        val //= base
    assert val == 0, f"Overflow encoding {len(msg)}B into {width} base-{base} digits"
    return list(reversed(digs))


def decode_digits_ascii(digs: list[int], base: int, byteorder: str = "big") -> tuple[bytes, float, int]:
    val = digits_to_int(digs, base)
    bs = int_to_min_bytes(val, byteorder)
    pr = sum(32 <= b <= 126 for b in bs) / max(1, len(bs))
    return bs, pr, val


def run_controls(grid_1_9: list[list[int]]):
    print("[0] Verificando controles positivos y ablación...")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode(), md="sha256"
    )
    assert res_p2 is not None and res_p2["racha"] == 648
    pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"), hashlib.sha256(pw_p32).hexdigest().encode(), md="sha256"
    )
    assert res_p32 is not None and res_p32["racha"] == 447
    print(f"  [CTRL 1a/1b PASS] ct_phase2 racha={res_p2['racha']} | ct_phase32 racha={res_p32['racha']}")

    # Ctrl 2: Option 4 - GENESIS_14X14 Inverse Layer (37-byte ASCII -> 91 Base-10 digits with zeros)
    msg37 = b"GSMG_EXP560_GENESIS_INV_37B_CTRL_OK!!"
    assert len(msg37) == 37
    p_digs = encode_ascii_digits(msg37, 10, 91)
    assert p_digs.count(0) > 0
    g_flat = [GENESIS_14X14[r][c] for r in range(7) for c in range(13)]
    c_digs = [(p_digs[i] + g_flat[i]) % 10 for i in range(91)]
    rec_digs = [(c_digs[i] - g_flat[i]) % 10 for i in range(91)]
    rec_bytes = int_to_min_bytes(digits_to_int(rec_digs, 10), "big")
    assert rec_digs == p_digs and rec_bytes == msg37
    print(f"  [CTRL 2 PASS] Option 4 GENESIS_14X14 inverse (zeros={p_digs.count(0)}/91 -> {rec_bytes.decode()})")

    # Ctrl 3: Option 3 - Hill Z_9 Matrix Inversion (7x13)
    rng = random.Random(560)
    M = [[rng.randint(0, 8) for _ in range(7)] for _ in range(7)]
    while mat_inv_mod(M, 9) is None:
        M[0][0] = (M[0][0] + 1) % 9
    M_inv = mat_inv_mod(M, 9)
    assert M_inv is not None
    P_mat = [[rng.randint(0, 8) for _ in range(13)] for _ in range(7)]
    K_vec = [rng.randint(0, 8) for _ in range(7)]
    MP = mat_mul_mod(M, P_mat, 9)
    C_mat = [[(MP[r][c] + K_vec[r]) % 9 for c in range(13)] for r in range(7)]
    C_minus_K = [[(C_mat[r][c] - K_vec[r]) % 9 for c in range(13)] for r in range(7)]
    P_rec = mat_mul_mod(M_inv, C_minus_K, 9)
    assert P_rec == P_mat
    print("  [CTRL 3 PASS] Option 3 Hill GL_7(Z_9) + K exact matrix inversion (7x13) 100% exact")

    # Ctrl 4: Algebraic Target Solver on "yellowblueprimes" (actual encryption + recovery)
    tgt16 = b"yellowblueprimes"
    assert len(tgt16) == 16
    yb_d10 = encode_ascii_digits(tgt16, 10, 39)
    # Test 1: 3x3 Hill + K (mod 10) encrypting yb_d10 (13 blocks of 3)
    M3_true = [[1, 3, 7], [2, 5, 1], [4, 1, 9]]
    K3_true = [4, 7, 2]
    X3_blocks = [yb_d10[i * 3 : (i + 1) * 3] for i in range(13)]
    Y3_blocks = [[(sum(M3_true[r][c] * blk[c] for c in range(3)) + K3_true[r]) % 10 for r in range(3)] for blk in X3_blocks]
    A3_aug = [blk + [1] for blk in X3_blocks]
    ok_m10, X_m10, info_m10 = solve_linear_mod_composite(A3_aug, Y3_blocks, 10)
    assert ok_m10 and X_m10 is not None
    M3_rec = [[X_m10[c][r] for c in range(3)] for r in range(3)]
    K3_rec = [X_m10[3][r] for r in range(3)]
    assert M3_rec == M3_true and K3_rec == K3_true, (M3_rec, K3_rec)
    # Test 2: 2x2 Hill + K (mod 26) encrypting tgt16 a0 (8 blocks of 2)
    yb_a0 = [b - 97 for b in tgt16]
    M2_true = [[3, 5], [1, 4]]
    K2_true = [11, 19]
    X2_blocks = [yb_a0[i * 2 : (i + 1) * 2] for i in range(8)]
    Y2_blocks = [[(sum(M2_true[r][c] * blk[c] for c in range(2)) + K2_true[r]) % 26 for r in range(2)] for blk in X2_blocks]
    ok_m26, X_m26, info_m26 = solve_linear_mod_composite([b + [1] for b in X2_blocks], Y2_blocks, 26)
    assert ok_m26 and X_m26 is not None
    assert mat_mul_mod([b + [1] for b in X2_blocks], X_m26, 26) == Y2_blocks, info_m26
    # Test 3: 3x3 Hill + K (mod 9) encrypting yb_d9 (13 blocks of 3)
    yb_d9 = encode_ascii_digits(tgt16, 9, 41)
    X9_blocks = [yb_d9[i * 3 : (i + 1) * 3] for i in range(13)]
    M9_true = [[1, 2, 4], [0, 5, 7], [3, 1, 2]]
    K9_true = [5, 2, 8]
    Y9_blocks = [[(sum(M9_true[r][c] * blk[c] for c in range(3)) + K9_true[r]) % 9 for r in range(3)] for blk in X9_blocks]
    ok_m9, X_m9, info_m9 = solve_linear_mod_composite([b + [1] for b in X9_blocks], Y9_blocks, 9)
    assert ok_m9 and X_m9 is not None
    assert [[X_m9[c][r] for c in range(3)] for r in range(3)] == M9_true and [X_m9[3][r] for r in range(3)] == K9_true
    print(f"  [CTRL 4 PASS] Algebraic Target Solver recovered M,K on yellowblueprimes (mod 9/10/26 exact)")

    # Abl 1: Column shuffle (seed=42) breaks (C06-C11)%3==0
    cols = [[grid_1_9[r][c] for r in range(7)] for c in range(13)]
    real_m3 = sum(1 for r in range(7) if (cols[6][r] - cols[11][r]) % 3 == 0)
    assert real_m3 == 7
    perm_cols = cols[:]
    random.Random(42).shuffle(perm_cols)
    abl_m3 = sum(1 for r in range(7) if (perm_cols[6][r] - perm_cols[11][r]) % 3 == 0)
    assert abl_m3 < 7
    print(f"  [ABL 1 PASS] (C06-C11)%3==0: {real_m3}/7 -> {abl_m3}/7 (col shuffle seed=42)")


def genesis_projections() -> dict[str, list[list[int]]]:
    projs: dict[str, list[list[int]]] = {
        "r0_6_c0_12": [[GENESIS_14X14[r][c] for c in range(13)] for r in range(7)],
        "r7_13_c0_12": [[GENESIS_14X14[r + 7][c] for c in range(13)] for r in range(7)],
        "r0_6_c1_13": [[GENESIS_14X14[r][c + 1] for c in range(13)] for r in range(7)],
        "r7_13_c1_13": [[GENESIS_14X14[r + 7][c + 1] for c in range(13)] for r in range(7)],
    }
    sp_cw = spiral_coords(14, 14)[:91]
    projs["spiral_cw_91"] = [[GENESIS_14X14[r][c] for r, c in sp_cw[i * 13 : (i + 1) * 13]] for i in range(7)]
    sp_ccw = [(c, r) for r, c in spiral_coords(14, 14)][:91]
    projs["spiral_ccw_91"] = [[GENESIS_14X14[r][c] for r, c in sp_ccw[i * 13 : (i + 1) * 13]] for i in range(7)]
    diag_cells = [(r, c) for d in range(-13, 14) for r in range(14) for c in range(14) if r - c == d][:91]
    projs["diag_r_minus_c_91"] = [[GENESIS_14X14[r][c] for r, c in diag_cells[i * 13 : (i + 1) * 13]] for i in range(7)]
    projs["r_minus_c_parity"] = [[((r - c) % 2) ^ GENESIS_14X14[r][c] for c in range(13)] for r in range(7)]
    rsums = [sum(row) for row in GENESIS_14X14]
    csums = [sum(GENESIS_14X14[r][c] for r in range(14)) for c in range(14)]
    projs["rsum_plus_csum_top"] = [[(rsums[r] + csums[c]) for c in range(13)] for r in range(7)]
    projs["rsum_plus_csum_bot"] = [[(rsums[r + 7] + csums[c + 1]) for c in range(13)] for r in range(7)]
    return projs


def part_a_genesis_inverse(grid_1_9: list[list[int]], abba1: str, msl: str, cands: set[str], byte_hits: list):
    print("\n[A] Option 4: GENESIS_14X14 & matrixsumlist Inverse Layer (Restoring Missing '0')...")
    projs = genesis_projections()
    msl_a0 = [ord(ch) - 97 for ch in msl]
    msl_a1 = [ord(ch) - 96 for ch in msl]
    msl_ord = [ord(ch) for ch in msl]
    projs["msl_a0_const"] = [msl_a0[:] for _ in range(7)]
    projs["msl_a1_const"] = [msl_a1[:] for _ in range(7)]
    projs["msl_ord_const"] = [msl_ord[:] for _ in range(7)]
    projs["abba1_bits7"] = [[1 if abba1[c * 8 + 1 + r] == "b" else 0 for c in range(13)] for r in range(7)]

    best_zero = (0, "")
    best_pr = (0.0, "", b"", 0)
    total_tested = 0

    for base_mode, g_src in [("1b", grid_1_9), ("0b", [[v - 1 for v in row] for row in grid_1_9])]:
        for pname, pmat in projs.items():
            for mod_n in (10, 9):
                for op_name, fn in [
                    ("d-G", lambda d, g, m: (d - g) % m),
                    ("d+G", lambda d, g, m: (d + g) % m),
                    ("G-d", lambda d, g, m: (g - d) % m),
                ]:
                    total_tested += 1
                    res_mat = [[fn(g_src[r][c], pmat[r][c], mod_n) for c in range(13)] for r in range(7)]
                    flat_row = [res_mat[r][c] for r in range(7) for c in range(13)]
                    flat_col = [res_mat[r][c] for c in range(13) for r in range(7)]
                    for order_name, flat in [("row", flat_row), ("col", flat_col)]:
                        z_cnt = flat.count(0)
                        if z_cnt > best_zero[0]:
                            best_zero = (z_cnt, f"{base_mode}_{pname}_m{mod_n}_{op_name}_{order_name}")
                        for enc_base in ((10,) if mod_n == 10 else (9, 10)):
                            for endian in ("big", "little"):
                                bs, pr, val = decode_digits_ascii(flat, enc_base, endian)
                                lbl = f"opt4_{base_mode}_{pname}_m{mod_n}_{op_name}_{order_name}_b{enc_base}_{endian}"
                                check_bytes_signal(bs, lbl, byte_hits, cands)
                                if pr > best_pr[0]:
                                    best_pr = (pr, lbl, bs, val & 0xFFFF)
                                if pr >= 0.75:
                                    cands.add(bs.decode("ascii", errors="ignore"))
                        if z_cnt in range(7, 13):
                            cands.add("".join(str(d) for d in flat))

    print(f"  Variants tested: {total_tested} | Max zero-count: {best_zero[0]}/91 [{best_zero[1]}]")
    print(
        f"  Best ASCII printable ratio: {best_pr[0]*100:.2f}% ({len(best_pr[2])}B, tail16=0x{best_pr[3]:04x}) [{best_pr[1]}]"
    )


def part_b_hill_z9(grid_1_9: list[list[int]], abba1: str, msl: str, cands: set[str], byte_hits: list):
    print("\n[B] Option 3: Matrix Hill GL_7(Z_9) / GL_7(Z_3) & Rank/Nullspace Analysis...")
    # 1. Rank & nullspace of dbbi (7x13) over Z_3
    G1_m3 = [[v % 3 for v in row] for row in grid_1_9]
    G0_m3 = [[(v - 1) % 3 for v in row] for row in grid_1_9]
    rk1, _, _ = solve_linear_mod_prime(G1_m3, [[0] for _ in range(7)], 3)
    rk0, _, _ = solve_linear_mod_prime(G0_m3, [[0] for _ in range(7)], 3)
    c6_c11_diff = [(grid_1_9[r][6] - grid_1_9[r][11]) % 3 for r in range(7)]
    print(f"  Rank over Z_3: 1-based={rk1}/7 (nullity={13-rk1}) | 0-based={rk0}/7 | (C06-C11)%3={c6_c11_diff}")

    # 2. Structured 7x7 matrices M with det(M)%3 != 0 (GENESIS, EXP 555 7x7, circulant, diagonal, permutation)
    gen_quads = {
        "G_TL": [[GENESIS_14X14[r][c] for c in range(7)] for r in range(7)],
        "G_TR": [[GENESIS_14X14[r][c + 7] for c in range(7)] for r in range(7)],
        "G_BL": [[GENESIS_14X14[r + 7][c] for c in range(7)] for r in range(7)],
        "G_BR": [[GENESIS_14X14[r + 7][c + 7] for c in range(7)] for r in range(7)],
    }
    g49 = [GENESIS_14X14[r][c] for r in range(14) for c in range(14) if (r - c) % 4 == 3]
    gen_quads["G_49_rc3"] = [g49[i * 7 : (i + 1) * 7] for i in range(7)]
    msl7 = [ord(ch) % 9 for ch in msl[:7]]
    gen_quads["circ_msl7"] = [[msl7[(c - r) % 7] for c in range(7)] for r in range(7)]
    dbbi7 = grid_1_9[0][:7]
    gen_quads["circ_dbbi_r0"] = [[dbbi7[(c - r) % 7] for c in range(7)] for r in range(7)]

    # EXP 555 7x7 matrices (in_row_natural & canonical, b9_0 / b10_0 / b10_1 mod 9)
    exp555_nat, exp555_can = [], []
    for r_idx in range(7):
        row_v = grid_1_9[r_idx]  # 1-based 1..9
        if r_idx < 5:
            pairs_0 = [(row_v[2 * k] - 1, row_v[2 * k + 1] - 1) for k in range(6)]
            pairs_1 = [(row_v[2 * k], row_v[2 * k + 1]) for k in range(6)]
            l0, l1 = row_v[12] - 1, row_v[12]
            exp555_nat.append((pairs_0 + [(l0,)], pairs_1 + [(l1,)]))
            exp555_can.append((pairs_0 + [(l0,)], pairs_1 + [(l1,)]))
        else:
            pairs_0 = [(row_v[2 * k] - 1, row_v[2 * k + 1] - 1) for k in range(5)] + [(row_v[11] - 1, row_v[12] - 1)]
            pairs_1 = [(row_v[2 * k], row_v[2 * k + 1]) for k in range(5)] + [(row_v[11], row_v[12])]
            l0, l1 = row_v[10] - 1, row_v[10]
            exp555_nat.append((pairs_0[:5] + [(l0,)] + pairs_0[5:], pairs_1[:5] + [(l1,)] + pairs_1[5:]))
            exp555_can.append((pairs_0 + [(l0,)], pairs_1 + [(l1,)]))
    for lname, ldata in [("exp555_nat", exp555_nat), ("exp555_can", exp555_can)]:
        gen_quads[f"{lname}_b9_0"] = [[(t[0] * 9 + t[1] if len(t) == 2 else t[0]) % 9 for t in row0] for row0, _ in ldata]
        gen_quads[f"{lname}_b10_0"] = [[(t[0] * 10 + t[1] if len(t) == 2 else t[0]) % 9 for t in row0] for row0, _ in ldata]
        gen_quads[f"{lname}_b10_1"] = [[(t[0] * 10 + t[1] if len(t) == 2 else t[0]) % 9 for t in row1] for _, row1 in ldata]

    # Diagonal & Permutation matrices over GL_7(Z_9)
    loose_units = [v if gcd(v, 9) == 1 else 1 for v in [7, 7, 5, 6, 2, 9, 1]]
    msl_units = [v if gcd(v, 9) == 1 else 1 for v in msl7]
    gen_quads["diag_loose7"] = [[loose_units[r] if r == c else 0 for c in range(7)] for r in range(7)]
    gen_quads["diag_msl7"] = [[msl_units[r] if r == c else 0 for c in range(7)] for r in range(7)]
    gen_quads["perm_rot1"] = [[1 if c == (r + 1) % 7 else 0 for c in range(7)] for r in range(7)]
    gen_quads["perm_rev"] = [[1 if c == 6 - r else 0 for c in range(7)] for r in range(7)]
    # Add invertible identity-perturbed variants (+I mod 9) if singular
    inv_mats: dict[str, list[list[int]]] = {}
    for mname, mat in gen_quads.items():
        if mat_inv_mod(mat, 9) is not None:
            inv_mats[mname] = mat
        else:
            for sh in (1, 2):
                m_p = [[(mat[r][c] + (sh if r == c else 0)) % 9 for c in range(7)] for r in range(7)]
                if mat_inv_mod(m_p, 9) is not None:
                    inv_mats[f"{mname}_p{sh}I"] = m_p
                    break

    k_vecs = {
        "K0": [0] * 7,
        "KC04": [grid_1_9[r][4] for r in range(7)],
        "KC06": [grid_1_9[r][6] for r in range(7)],
        "KC10": [grid_1_9[r][10] for r in range(7)],
        "Kmsl": msl7,
    }

    best_pr = (0.0, "", b"")
    eval_mats = 0
    for mname, mat in inv_mats.items():
        minv = mat_inv_mod(mat, 9)
        assert minv is not None
        for bname, src in [("1b", grid_1_9), ("0b", [[v - 1 for v in row] for row in grid_1_9])]:
            for kname, kv in k_vecs.items():
                eval_mats += 1
                shifted = [[(src[r][c] - kv[r]) % 9 for c in range(13)] for r in range(7)]
                pmat = mat_mul_mod(minv, shifted, 9)
                for oname, flat in [
                    ("row", [pmat[r][c] for r in range(7) for c in range(13)]),
                    ("col", [pmat[r][c] for c in range(13) for r in range(7)]),
                ]:
                    for base in (9, 10):
                        for endian in ("big", "little"):
                            bs, pr, _ = decode_digits_ascii(flat, base, endian)
                            lbl = f"hill_{mname}_{bname}_{kname}_{oname}_b{base}_{endian}"
                            check_bytes_signal(bs, lbl, byte_hits, cands)
                            if pr > best_pr[0]:
                                best_pr = (pr, lbl, bs)

    # 3. Direct algebraic solve: M * dbbi^T = msl (mod 2 on 7-bit ASCII of abba1, and mod 9 on ord(msl)%9)
    abba_bits7 = [[1 if abba1[c * 8 + 1 + r] == "b" else 0 for r in range(7)] for c in range(13)]
    dbbi_T_m2 = [[grid_1_9[r][c] % 2 for r in range(7)] for c in range(13)]
    ra2, raug2, _ = solve_linear_mod_prime(dbbi_T_m2, abba_bits7, 2)
    dbbi_T_m9 = [[grid_1_9[r][c] % 9 for r in range(7)] for c in range(13)]
    msl_rhs = [[ord(msl[c]) % 9] for c in range(13)]
    ok_m9, _, info_m9 = solve_linear_mod_composite([row + [1] for row in dbbi_T_m9], msl_rhs, 9)
    print(f"  Invertible 7x7 tested: {len(inv_mats)} ({eval_mats} combos) | Best ASCII: {best_pr[0]*100:.2f}% [{best_pr[1]}]")
    print(f"  Direct dbbi->msl linear solve: Z_2 (rankA={ra2}, rankAug={raug2}) | Z_9 affine: {ok_m9} ({info_m9})")


def part_c_algebraic_targets(dbbi: str, grid_1_9: list[list[int]]):
    print("\n[C] Direct Algebraic Linear Solver: dbbi -> yellowblueprimes / 479484 / 479/484 / 963...")
    targets = {
        "yellowblueprimes": (b"yellowblueprimes", [b - 97 for b in b"yellowblueprimes"]),
        "479484": (b"479484", [b - 48 for b in b"479484"]),
        "479/484": (b"479/484", [b - 48 if 48 <= b <= 57 else b for b in b"479/484"]),
        "963": (b"963", [b - 48 for b in b"963"]),
    }
    dbbi_0 = [ord(c) - 97 for c in dbbi]
    dbbi_1 = [ord(c) - 96 for c in dbbi]

    for tname, (tbytes, t_a0) in targets.items():
        tlen = len(tbytes)
        for m in (9, 10, 26):
            # 1) 1D Affine (0-based & 1-based dbbi -> ASCII & a0/digit)
            ok_any = False
            infos = []
            for d_arr in (dbbi_0, dbbi_1):
                for y_arr in (list(tbytes), t_a0):
                    ok, _, info = solve_linear_mod_composite([[d_arr[i] % m, 1] for i in range(tlen)], [[y_arr[i] % m] for i in range(tlen)], m)
                    if ok:
                        ok_any = True
                    infos.append(info)
            # 2) Overdetermined multi-block Hill (2x2+K for len>=6, 3x3+K for len>=12)
            hill_res = []
            for blk_sz in (2, 3):
                n_blk = tlen // blk_sz
                if n_blk > blk_sz + 1:  # strictly overdetermined
                    A_h = [[dbbi_0[i * blk_sz + j] % m for j in range(blk_sz)] + [1] for i in range(n_blk)]
                    B_h = [[t_a0[i * blk_sz + j] % m for j in range(blk_sz)] for i in range(n_blk)]
                    ok_h, _, info_h = solve_linear_mod_composite(A_h, B_h, m)
                    hill_res.append(f"Hill{blk_sz}x{blk_sz}({n_blk}blk)={ok_h}[{info_h}]")
            h_str = (" | " + " | ".join(hill_res)) if hill_res else ""
            print(f"  {tname:16s} (len={tlen:2d}) mod {m:2d}: 1D_any={str(ok_any):5s} ({infos[0]}){h_str}")

        # 3) BigInt Base-10 (39d) & Base-9 (41d) for yellowblueprimes (1D & overdetermined 3x3/4x4 Hill)
        if tname == "yellowblueprimes":
            for base, width, mod_n in [(10, 39, 10), (9, 41, 9)]:
                y_digs = encode_ascii_digits(tbytes, base, width)
                ok_1d, _, info_1d = solve_linear_mod_composite([[dbbi_1[i] % mod_n, 1] for i in range(width)], [[y_digs[i]] for i in range(width)], mod_n)
                res_blk = []
                for blk_sz in (3, 4):
                    n_blk = width // blk_sz  # 13 or 10/9 blocks (> blk_sz+1 => overdetermined)
                    A_b = [[dbbi_0[i * blk_sz + j] % mod_n for j in range(blk_sz)] + [1] for i in range(n_blk)]
                    B_b = [[y_digs[i * blk_sz + j] for j in range(blk_sz)] for i in range(n_blk)]
                    ok_b, _, info_b = solve_linear_mod_composite(A_b, B_b, mod_n)
                    res_blk.append(f"Hill{blk_sz}x{blk_sz}({n_blk}blk)={ok_b}[{info_b}]")
                print(f"  BigInt b{base} ({width}d) yellowblueprimes mod {mod_n}: 1D={ok_1d} ({info_1d}) | {' | '.join(res_blk)}")


def main():
    t0 = time.time()
    print("=" * 80)
    print("EXP 560: dbbi (91) + abba1 (104) + GENESIS_14X14 — Inverse Layer, Hill Z_9 & Algebraic Target")
    print("=" * 80)

    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi, abba1 = raw[:91], raw[91:195]
    assert len(dbbi) == 91 and len(abba1) == 104
    abba1_bits = "".join("1" if c == "b" else "0" for c in abba1)
    msl = "".join(chr(int(abba1_bits[i : i + 8], 2)) for i in range(0, 104, 8))
    assert msl == "matrixsumlist"

    grid_1_9 = [[ord(dbbi[r * 13 + c]) - 96 for c in range(13)] for r in range(7)]
    run_controls(grid_1_9)

    cands: set[str] = set()
    byte_hits: list = []

    part_a_genesis_inverse(grid_1_9, abba1, msl, cands, byte_hits)
    part_b_hill_z9(grid_1_9, abba1, msl, cands, byte_hits)
    part_c_algebraic_targets(dbbi, grid_1_9)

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
    print(f"RESUMEN EXP 560 ({dt:.2f}s):")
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
