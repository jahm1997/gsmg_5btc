"""
EXP 585: Acoplamiento 2-Bit/4-Bit Nibble (G_offdiag 14x13 -> 7x13 dbbi) y Solver Exacto S7 x S13:
  [0] Controles Positivos y Ablacion Contrafactual (/strict-compliance + Monte Carlo S7 x S13).
  [1] Particion exacta de 4 estados (00:25, 11:28, 10:19, 01:19 = 91) y Nibble 4-bit (0..15).
  [2] Solver exacto S7 x S13 (Hungarian / linear_sum_assignment), extracciones y combinaciones 2-bit/4-bit.
  [3] Verificacion Criptografica en Oraculo AES (gsmg_oracle.py) y SECP256K1 (~2,000 passphrases).
"""

from __future__ import annotations

import hashlib
import itertools
import sys
import time
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import GENESIS_14X14
from test_exp583_deterministic_dbbi_matrixsumlist_agda_genesis import (
    COSMIC_PREFIX,
    LASTWORDS,
    M91,
    MSL_STR,
    TRANS_DEC,
    add_bytes_and_str,
    ascii_stats,
    decode_abba_bytes,
    decode_bigint_ascii,
    emit_int_array,
    load_ct,
    load_soup,
    tokenize_dbbi,
)
from test_exp584_gauss_folding_triu_tril_14x14_to_7x13_dbbi import (
    compute_dbbi_masks,
    pearson_corr,
    spiral_coords_rect,
)

B36_DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def int_to_be_bytes(val: int) -> bytes:
    """Convierte entero no negativo a bytes big-endian (sin descartar cero)."""
    if val <= 0:
        return b"\x00"
    return val.to_bytes((val.bit_length() + 7) // 8, "big")


def build_token_position_masks(dbbi: str) -> tuple[list[str], np.ndarray, np.ndarray]:
    """Genera los 63 tokens de dbbi y mascaras 7x13 de cabezas (28) y colas (28) de {b*, e*}."""
    tok63 = tokenize_dbbi(dbbi)
    heads = np.zeros((7, 13), dtype=np.int64)
    tails = np.zeros((7, 13), dtype=np.int64)
    i = 0
    while i < len(dbbi):
        if dbbi[i] in ("b", "e") and i + 1 < len(dbbi):
            heads[i // 13, i % 13] = 1
            tails[(i + 1) // 13, (i + 1) % 13] = 1
            i += 2
        else:
            i += 1
    assert len(tok63) == 63 and len(set(tok63)) == 19
    assert int(heads.sum()) == 28 and int(tails.sum()) == 28
    return tok63, heads, tails


def build_genesis_views() -> dict[str, np.ndarray]:
    """Construye G14, G_offdiag (14x13), particiones 7x13, estados 2-bit y nibbles 4-bit."""
    G14 = np.array(GENESIS_14X14, dtype=np.int64)
    G_off = np.array([np.delete(G14[r, :], r) for r in range(14)], dtype=np.int64)
    G_off_col = np.array([np.delete(G14[:, c], c) for c in range(14)], dtype=np.int64)
    diag1_idx = [r for r in range(14) if G14[r, r] == 1]
    diag0_idx = [r for r in range(14) if G14[r, r] == 0]
    assert diag1_idx == [1, 8, 9, 10, 11, 12, 13] and diag0_idx == [0, 2, 3, 4, 5, 6, 7]

    G_top7, G_bot7 = G_off[:7, :], G_off[7:, :]
    G_diag1, G_diag0 = G_off[diag1_idx, :], G_off[diag0_idx, :]
    G_col_top7, G_col_bot7 = G_off_col[:7, :], G_off_col[7:, :]

    return {
        "G14": G14,
        "G_off": G_off,
        "G_top7": G_top7,
        "G_bot7": G_bot7,
        "G_diag1": G_diag1,
        "G_diag0": G_diag0,
        "G_col_top7": G_col_top7,
        "G_col_bot7": G_col_bot7,
        "state2": 2 * G_top7 + G_bot7,
        "diag2": 2 * G_diag1 + G_diag0,
        "nibble4": 8 * G_top7 + 4 * G_bot7 + 2 * G_diag1 + G_diag0,
        "nibble4_col": 8 * G_top7 + 4 * G_bot7 + 2 * G_col_top7 + G_col_bot7,
        "g_00": ((G_top7 == 0) & (G_bot7 == 0)).astype(np.int64),
        "g_11": ((G_top7 == 1) & (G_bot7 == 1)).astype(np.int64),
        "g_10": ((G_top7 == 1) & (G_bot7 == 0)).astype(np.int64),
        "g_01": ((G_top7 == 0) & (G_bot7 == 1)).astype(np.int64),
        "g_xor": (G_top7 ^ G_bot7).astype(np.int64),
        "g_d0": ((G_diag1 ^ G_diag0) == 0).astype(np.int64),
        "g_d1": (G_diag1 ^ G_diag0).astype(np.int64),
    }


def solve_exact_s7_s13(A: np.ndarray, B: np.ndarray) -> dict[str, object]:
    """
    Encuentra la permutacion globalmente optima (P_r in S_7, P_c in S_13) que maximiza
    sum_{r,c,k} I(A[P_r(r), P_c(c), k] == B[r, c, k]) recorriendo todos los 7!=5040 P_r
    y resolviendo exactamente P_c via algoritmo hungaro (scipy.optimize.linear_sum_assignment).
    """
    A3 = A[:, :, None] if A.ndim == 2 else A
    B3 = B[:, :, None] if B.ndim == 2 else B
    n_ch = A3.shape[2]
    eq_tensor = np.zeros((7, 7, 13, 13), dtype=np.int32)
    for k in range(n_ch):
        eq_tensor += (A3[:, None, :, None, k] == B3[None, :, None, :, k]).astype(np.int32)

    rows_b = np.arange(7)
    best_score = -1
    best_pr: tuple[int, ...] = tuple(range(7))
    best_pc: list[int] = list(range(13))

    for pr in itertools.permutations(range(7)):
        score_mat = eq_tensor[pr, rows_b].sum(axis=0)
        row_ind, col_ind = linear_sum_assignment(-score_mat)
        sc = int(score_mat[row_ind, col_ind].sum())
        if sc > best_score:
            best_score = sc
            best_pr = pr
            pc = [0] * 13
            for ca, cb in zip(row_ind, col_ind):
                pc[int(cb)] = int(ca)
            best_pc = pc

    inv_pr = [0] * 7
    for r_new, r_old in enumerate(best_pr):
        inv_pr[r_old] = r_new
    inv_pc = [0] * 13
    for c_new, c_old in enumerate(best_pc):
        inv_pc[c_old] = c_new

    A_aligned = A3[np.ix_(best_pr, best_pc)]
    B_in_A = B3[np.ix_(inv_pr, inv_pc)]
    assert int((A_aligned == B3).sum()) == best_score
    assert int((A3 == B_in_A).sum()) == best_score

    ch_scores = [int((A_aligned[:, :, k] == B3[:, :, k]).sum()) for k in range(n_ch)]
    return {
        "score": best_score,
        "max_score": 91 * n_ch,
        "pr": list(best_pr),
        "pc": best_pc,
        "inv_pr": inv_pr,
        "inv_pc": inv_pc,
        "ch_scores": ch_scores,
    }


def section0_controls(
    soup: dict[str, str],
    gviews: dict[str, np.ndarray],
    dbbi_masks: dict[str, np.ndarray],
    tok63: list[str],
    heads: np.ndarray,
) -> dict[str, float]:
    """[0] Controles positivos reales, invariantes y ablacion Monte Carlo S7 x S13."""
    print("=" * 90)
    print("=== [0] CONTROLES POSITIVOS Y ABLACION CONTRAFACTUAL (/strict-compliance) ===")
    print("=" * 90)

    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256"
    )
    assert res_p2 is not None and res_p2.get("racha") == 648, f"Fallo CTRL 1a: {res_p2}"
    print(f"  [CTRL 1a PASS] ct_phase2.txt ('causality') -> racha == {res_p2['racha']}")

    pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"), hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256"
    )
    assert res_p32 is not None and res_p32.get("racha") == 447, f"Fallo CTRL 1b: {res_p32}"
    print(f"  [CTRL 1b PASS] ct_phase32.txt (jacquefresco...) -> racha == {res_p32['racha']}")

    dec_agda = decode_bigint_ascii(soup["agda"].translate(TRANS_DEC))
    dec_cfob = decode_bigint_ascii(soup["cfob"].translate(TRANS_DEC))
    dec_abba1 = decode_abba_bytes(soup["abba1"])
    dec_abba2 = decode_abba_bytes(soup["abba2"])
    assert dec_agda == LASTWORDS.encode("ascii") and dec_cfob == b"thispassword"
    assert dec_abba1 == MSL_STR.encode("ascii") and dec_abba2 == b"enter"
    print(
        f"  [CTRL 2 PASS] Nativos: agda->{dec_agda}, cfob->{dec_cfob}, "
        f"abba1->{dec_abba1}, abba2->{dec_abba2}"
    )

    assert int(gviews["g_00"].sum()) == 25 and int(dbbi_masks["mask_b"].sum()) == 25
    assert int(gviews["g_11"].sum()) == 28 and int(heads.sum()) == 28
    assert int(gviews["g_10"].sum()) == 19 and int(gviews["g_01"].sum()) == 19
    assert int(gviews["g_xor"].sum()) == 38 and int((1 - dbbi_masks["mask_Rcol_nonzero"]).sum()) == 38
    assert int(gviews["g_d1"].sum()) == 50 and int(gviews["g_d0"].sum()) == 41 and int(dbbi_masks["mask_orph"].sum()) == 41
    assert len(tok63) == 63 and len(set(tok63)) == 19
    print("  [CTRL 3 PASS] Invariantes exactos: 00=25(b), 11=28(tok2), 10=19, 01=19 (xor=38=Rcol0, 19 uniq), d1/d0=50/41(orph)")

    # [ABL 1a] Mutacion 1 digito en agda[10]
    agda_digs = soup["agda"].translate(TRANS_DEC)
    mut_char = "9" if agda_digs[10] != "9" else "1"
    pr_mut, lo_mut, n_mut, _ = ascii_stats(decode_bigint_ascii(agda_digs[:10] + mut_char + agda_digs[11:]))
    assert pr_mut < 15

    # [ABL 1b] Monte Carlo S7 x S13 sobre 40 matrices binarias aleatorias de densidad 25/91 vs mask_b
    rng = np.random.default_rng(42)
    base_25 = np.array([1] * 25 + [0] * 66, dtype=np.int64)
    mc_scores: list[int] = []
    n_mc = 40
    for _ in range(n_mc):
        R = rng.permutation(base_25).reshape(7, 13)
        mc_scores.append(int(solve_exact_s7_s13(R, dbbi_masks["mask_b"])["score"]))
    mc_mean = float(np.mean(mc_scores))
    mc_std = float(np.std(mc_scores))
    mc_max = int(np.max(mc_scores))
    print(
        f"  [ABL 1 PASS] agda[10] mut-> {pr_mut}/{n_mut} ASCII (a..z:{lo_mut}); "
        f"Monte Carlo S7xS13 ({n_mc} matrices 25/91 vs mask_b): "
        f"mean={mc_mean:.2f}, std={mc_std:.2f}, min={min(mc_scores)}, max={mc_max}/91"
    )
    return {"mc_mean": mc_mean, "mc_std": mc_std, "mc_max": mc_max, "n_mc": n_mc}


def section1_2bit_4bit_partition(
    soup: dict[str, str],
    gviews: dict[str, np.ndarray],
    dbbi_masks: dict[str, np.ndarray],
    heads: np.ndarray,
) -> None:
    """[1] Particion exacta de 4 estados (00:25, 11:28, 10:19, 01:19) y Nibble 4-bit (0..15)."""
    print("\n" + "=" * 90)
    print("=== [1] PARTICION 4 ESTADOS (00:25, 11:28, 10:19, 01:19) Y NIBBLE 4-BIT (0..15) ===")
    print("=" * 90)

    dbbi = soup["dbbi"]
    d_grid = np.array(list(dbbi)).reshape(7, 13)
    d19 = np.array([ord(c) - 96 for c in dbbi], dtype=np.int64).reshape(7, 13)
    m025 = np.array([ord(c) - 97 for c in M91], dtype=np.int64).reshape(7, 13)
    s0_025 = (d19 - 1 - m025) % 26

    state2 = gviews["state2"]
    diag2 = gviews["diag2"]
    nibble4 = gviews["nibble4"]
    nibble4_col = gviews["nibble4_col"]
    d_rz = 1 - dbbi_masks["mask_Rcol_nonzero"]

    print("  [1.A] Particion 2-bit (G_top7, G_bot7) y (G_diag1, G_diag0) en 7x13:")
    for st in range(4):
        msk = state2 == st
        chars = "".join(d_grid[msk])
        b_cnt = int((msk & (dbbi_masks["mask_b"] == 1)).sum())
        h_cnt = int((msk & (heads == 1)).sum())
        rz_cnt = int((msk & (d_rz == 1)).sum())
        o_cnt = int((msk & (dbbi_masks["mask_orph"] == 1)).sum())
        print(
            f"    state2={st:02b} ({st}): n={int(msk.sum()):2d} | b={b_cnt:2d}, tok2_head={h_cnt:2d}, "
            f"Rcol0={rz_cnt:2d}, orph={o_cnt:2d} | top3={Counter(chars).most_common(3)} | '{chars}'"
        )

    print("\n  [1.B] Particion 2-bit diagonal (G_diag1, G_diag0):")
    for st in range(4):
        cnt = int((diag2 == st).sum())
        print(f"    diag2={st:02b} ({st}): n={cnt:2d}")
    print(f"    diag_xor==1 (paired): {int(gviews['g_d1'].sum())} | diag_xor==0 (orph): {int(gviews['g_d0'].sum())}")

    # Cuantas permutaciones de filas de G_bot7 preservan (25, 28, 19, 19)
    G_top7, G_bot7 = gviews["G_top7"], gviews["G_bot7"]
    exact_bot_perms = 0
    for p in itertools.permutations(range(7)):
        B = G_bot7[list(p)]
        if (
            int(((G_top7 == 0) & (B == 0)).sum()) == 25
            and int(((G_top7 == 1) & (B == 1)).sum()) == 28
            and int(((G_top7 == 1) & (B == 0)).sum()) == 19
        ):
            exact_bot_perms += 1
    print(
        f"  [1.C] Permutaciones de filas de G_bot7 que conservan (25,28,19,19): {exact_bot_perms}/5040 "
        "(invariante por sum(top7)=sum(bot7)=47 => AND=28 fuerza 10=19, 01=19, 00=25)"
    )

    # Histogramas 4-bit nibbles
    v4, c4 = np.unique(nibble4, return_counts=True)
    v4c, c4c = np.unique(nibble4_col, return_counts=True)
    print("\n  [1.D] Distribucion Nibble 4-bit (0..15):")
    print(f"    nibble4 (top7,bot7,diag1,diag0) [{len(v4)} activos]: {dict(zip(v4.tolist(), c4.tolist()))}")
    print(f"    nibble4_col (top7,bot7,col_t,col_b) [{len(v4c)} activos]: {dict(zip(v4c.tolist(), c4c.tolist()))}")

    print("\n  [1.E] Sumas de filas/columnas y correlaciones con d19, s0, M91:")
    for nm, M in [("state2", state2), ("diag2", diag2), ("nibble4", nibble4), ("nibble4_col", nibble4_col)]:
        rs, cs = M.sum(axis=1), M.sum(axis=0)
        for tn, T in [("d19", d19), ("s0", s0_025), ("M91", m025)]:
            rr = pearson_corr(rs, T.sum(axis=1))
            rc = pearson_corr(cs, T.sum(axis=0))
            if abs(rr) >= 0.45 or abs(rc) >= 0.45 or (nm in ("state2", "nibble4") and tn == "d19"):
                print(f"    {nm:11s} vs {tn:3s}: r_row={rr:+.3f} | r_col={rc:+.3f} | rsum={rs.tolist()}")


def register_text_and_bytes(
    label: str,
    bs: bytes,
    ranked_list: list[tuple[float, int, int, str, bytes]],
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    keep_bytes: bool = False,
    is_primary: bool = False,
) -> None:
    """Evalua metricas ASCII sobre bytes y registra candidatos sin sobreajuste."""
    if not bs:
        return
    pr, lo, n, run = ascii_stats(bs)
    ratio = pr / max(1, n)
    ranked_list.append((ratio, run, lo, label, bs))
    add_bytes_and_str(
        bs,
        label,
        str_cands,
        byte_cands,
        [],
        primary_cands if is_primary else None,
        keep_bytes=keep_bytes,
    )


def section2_permutations_and_combinations(
    soup: dict[str, str],
    gviews: dict[str, np.ndarray],
    dbbi_masks: dict[str, np.ndarray],
    heads: np.ndarray,
    tails: np.ndarray,
    mc_stats: dict[str, float],
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
) -> None:
    """[2] Solver S7 x S13, extracciones por estado y combinaciones 2-bit / 4-bit."""
    print("\n" + "=" * 90)
    print("=== [2] SOLVER EXACTO S7 x S13 (HUNGARIAN), EXTRACCION POR ESTADO Y 2-BIT/4-BIT ===")
    print("=" * 90)

    dbbi = soup["dbbi"]
    abba1 = soup["abba1"]
    d_grid = np.array(list(dbbi)).reshape(7, 13)
    d19 = np.array([ord(c) - 96 for c in dbbi], dtype=np.int64).reshape(7, 13)
    d08 = np.array([ord(c) - 97 for c in dbbi], dtype=np.int64).reshape(7, 13)
    m025 = np.array([ord(c) - 97 for c in M91], dtype=np.int64).reshape(7, 13)
    s0_025 = (d19 - 1 - m025) % 26
    s0_grid = np.array([chr(97 + int(x)) for x in s0_025.flatten()]).reshape(7, 13)
    m91_grid = np.array(list(M91)).reshape(7, 13)

    d_b = dbbi_masks["mask_b"]
    d_rz = 1 - dbbi_masks["mask_Rcol_nonzero"]
    d_o = dbbi_masks["mask_orph"]
    g_00, g_11, g_xor, g_d0 = gviews["g_00"], gviews["g_11"], gviews["g_xor"], gviews["g_d0"]

    # [2.1] Exact S7 x S13 alignments
    print("  [2.1] Optimizacion global exacta S7 x S13 (5040 Pr x Hungarian Pc 13x13):")
    sol_specs = [
        ("00<->b(25)", g_00, d_b),
        ("xor<->Rcol0(38)", g_xor, d_rz),
        ("11<->tok2_heads(28)", g_11, heads),
        ("11<->tok2_tails(28)", g_11, tails),
        ("d0<->orph(41)", g_d0, d_o),
        ("joint3(00,11,xor)", np.stack([g_00, g_11, g_xor], -1), np.stack([d_b, heads, d_rz], -1)),
        ("joint4(00,11,xor,d0)", np.stack([g_00, g_11, g_xor, g_d0], -1), np.stack([d_b, heads, d_rz, d_o], -1)),
    ]
    solutions: dict[str, dict[str, object]] = {}
    for sname, A, B in sol_specs:
        sol = solve_exact_s7_s13(A, B)
        solutions[sname] = sol
        z_txt = ""
        if sname == "00<->b(25)":
            z = (sol["score"] - mc_stats["mc_mean"]) / max(1e-9, mc_stats["mc_std"])
            z_txt = f" | z_vs_MC={z:+.2f} (MC mean={mc_stats['mc_mean']:.2f})"
        print(
            f"    {sname:22s}: {sol['score']:3d}/{sol['max_score']:3d} "
            f"({sol['score']/sol['max_score']*100:5.2f}%) ch={sol['ch_scores']} | "
            f"pr={sol['pr']} pc={sol['pc']}{z_txt}"
        )

    # [2.2] Extraccion de dbbi, s0, M91 a lo largo de los 4 estados y uniones
    sp_coords = spiral_coords_rect(7, 13)
    row_coords = [(r, c) for r in range(7) for c in range(13)]
    col_coords = [(r, c) for c in range(13) for r in range(7)]

    state2 = gviews["state2"]
    nibble4 = gviews["nibble4"]
    nibble4_col = gviews["nibble4_col"]

    frames: list[tuple[str, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = [
        ("id", state2, nibble4, nibble4_col, d_grid, s0_grid, m91_grid)
    ]
    for fkey in ("00<->b(25)", "xor<->Rcol0(38)", "11<->tok2_heads(28)", "d0<->orph(41)", "joint4(00,11,xor,d0)"):
        sol = solutions[fkey]
        pr, pc = sol["pr"], sol["pc"]
        ipr, ipc = sol["inv_pr"], sol["inv_pc"]
        short_k = fkey.split("<")[0].split("(")[0]
        frames.append((
            f"G2D_{short_k}",
            state2[np.ix_(pr, pc)],
            nibble4[np.ix_(pr, pc)],
            nibble4_col[np.ix_(pr, pc)],
            d_grid,
            s0_grid,
            m91_grid,
        ))
        frames.append((
            f"D2G_{short_k}",
            state2,
            nibble4,
            nibble4_col,
            d_grid[np.ix_(ipr, ipc)],
            s0_grid[np.ix_(ipr, ipc)],
            m91_grid[np.ix_(ipr, ipc)],
        ))

    ranked_sub_bigint: list[tuple[float, int, int, str, bytes]] = []
    ranked_full_bigint: list[tuple[float, int, int, str, bytes]] = []
    ranked_byte_ops: list[tuple[float, int, int, str, bytes]] = []

    print("\n  [2.2] Extracciones por estado (00:25, 11:28, 10:19, 01:19, xor:38, ~11:63) en marco identidad:")
    for fname, st_g, n4_g, n4c_g, dg, sg, mg in frames:
        is_id = fname == "id"
        is_main = fname in ("id", "G2D_00", "G2D_joint4", "D2G_joint4")
        d19_f = np.vectorize(lambda ch: ord(ch) - 96)(dg)
        d08_f = d19_f - 1

        # Subcadenas por estado
        for ord_lbl, coords in [("row", row_coords), ("col", col_coords)] + ([("spiral", sp_coords)] if is_id else []):
            for st_lbl, pred in [
                ("st00(25)", lambda v: v == 0),
                ("st11(28)", lambda v: v == 3),
                ("st10(19)", lambda v: v == 2),
                ("st01(19)", lambda v: v == 1),
                ("xor(38)", lambda v: v in (1, 2)),
                ("non11(63)", lambda v: v != 3),
                ("non00(66)", lambda v: v != 0),
            ]:
                sel = [(r, c) for r, c in coords if pred(int(st_g[r, c]))]
                s_dbbi = "".join(dg[r, c] for r, c in sel)
                s_s0 = "".join(sg[r, c] for r, c in sel)
                s_m91 = "".join(mg[r, c] for r, c in sel)
                str_cands.update([s_dbbi, s_s0, s_m91])
                if is_main and ord_lbl == "row":
                    primary_cands.update([s_s0, s_m91])
                    if st_lbl == "non11(63)":
                        primary_cands.add(s_dbbi)

                ds_19 = "".join(str(int(d19_f[r, c])) for r, c in sel)
                str_cands.add(ds_19)
                bs_19 = decode_bigint_ascii(ds_19)
                register_text_and_bytes(
                    f"{fname}:{ord_lbl}:{st_lbl}:d19",
                    bs_19,
                    ranked_sub_bigint,
                    str_cands,
                    byte_cands,
                    primary_cands,
                    keep_bytes=(is_id and ord_lbl == "row"),
                    is_primary=is_id,
                )
                if is_id:
                    ds_08 = "".join(str(int(d08_f[r, c])) for r, c in sel)
                    register_text_and_bytes(
                        f"{fname}:{ord_lbl}:{st_lbl}:d08",
                        decode_bigint_ascii(ds_08),
                        ranked_sub_bigint,
                        str_cands,
                        byte_cands,
                        primary_cands,
                        keep_bytes=False,
                    )
                if is_id and ord_lbl == "row" and st_lbl in ("st00(25)", "st11(28)", "st10(19)", "st01(19)", "non11(63)"):
                    print(f"    {st_lbl:10s} | dbbi='{s_dbbi}' | s0='{s_s0}' | M91='{s_m91}'")

            # Permutaciones de 91 chars ordenadas por estado
            if ord_lbl == "row" and is_main:
                for order_lbl, st_seq in [
                    ("00-11-10-01", (0, 3, 2, 1)),
                    ("00-10-01-11", (0, 2, 1, 3)),
                    ("11-10-01-00", (3, 2, 1, 0)),
                    ("10-01-00-11", (2, 1, 0, 3)),
                ]:
                    coords_ord = [rc for stv in st_seq for rc in coords if int(st_g[rc]) == stv]
                    for sn, gr in [("dbbi", dg), ("s0", sg), ("M91", mg)]:
                        s91 = "".join(gr[rc] for rc in coords_ord)
                        str_cands.add(s91)
                        if is_id and sn == "s0":
                            primary_cands.add(s91)
                    ds91 = "".join(str(int(d19_f[rc])) for rc in coords_ord)
                    register_text_and_bytes(
                        f"{fname}:ord({order_lbl}):d19",
                        decode_bigint_ascii(ds91),
                        ranked_full_bigint,
                        str_cands,
                        byte_cands,
                        primary_cands,
                        keep_bytes=is_id,
                    )

        # [2.3] Inyeccion de cero ('0') en estados y combinaciones aritmeticas 2-bit / 4-bit
        if is_main:
            zero_specs = [
                ("z00", np.where(st_g == 0, 0, d19_f)),
                ("z11", np.where(st_g == 3, 0, d19_f)),
                ("z10", np.where(st_g == 2, 0, d19_f)),
                ("z01", np.where(st_g == 1, 0, d19_f)),
                ("z00_d08", np.where(st_g == 0, 0, d08_f)),
                ("z11_d08", np.where(st_g == 3, 0, d08_f)),
                ("z00_sub1", np.where(st_g == 0, 0, np.maximum(0, d19_f - 1))),
                ("z_b", np.where(d_b == 1, 0, d19_f)),
            ]
            for zname, arr in zero_specs:
                for ord_l, flat in [("row", arr.flatten()), ("col", arr.T.flatten())]:
                    ds = "".join(str(int(x)) for x in flat)
                    str_cands.add(ds)
                    if is_id and ord_l == "row" and zname in ("z00", "z11"):
                        primary_cands.add(ds)
                    register_text_and_bytes(
                        f"{fname}:{zname}:{ord_l}",
                        decode_bigint_ascii(ds),
                        ranked_full_bigint,
                        str_cands,
                        byte_cands,
                        primary_cands,
                        keep_bytes=(is_id and ord_l == "row"),
                        is_primary=is_id,
                    )

            # Combinaciones 2-bit (st_g in 0..3) y 4-bit (n4_g, n4c_g in 0..15)
            nibble_srcs = [("n2", st_g), ("n4", n4_g)] + ([("n4c", n4c_g)] if is_id else [])
            for nname, N in nibble_srcs:
                # 1) BigInt -> Hex -> ASCII (digitos 0..9)
                dec_ops = [
                    ("d19+N", d19_f + N),
                    ("d19-N", d19_f - N),
                    ("d19^N", d19_f ^ N),
                    ("(d19+N)%10", (d19_f + N) % 10),
                    ("(d19-N)%10", (d19_f - N) % 10),
                    ("(N-d19)%10", (N - d19_f) % 10),
                    ("(d19^N)%10", (d19_f ^ N) % 10),
                    ("(d08+N)%10", (d08_f + N) % 10),
                    ("(d08-N)%10", (d08_f - N) % 10),
                    ("(d08^N)%10", (d08_f ^ N) % 10),
                ]
                for op_lbl, arr in dec_ops:
                    if np.any(arr < 0) or np.any(arr > 9):
                        continue
                    for ord_l, flat in [("row", arr.flatten()), ("col", arr.T.flatten())]:
                        if not is_id and ord_l == "col":
                            continue
                        ds = "".join(str(int(x)) for x in flat)
                        str_cands.add(ds)
                        register_text_and_bytes(
                            f"{fname}:{nname}:{op_lbl}:{ord_l}",
                            decode_bigint_ascii(ds),
                            ranked_full_bigint,
                            str_cands,
                            byte_cands,
                            primary_cands,
                            keep_bytes=(is_id and ord_l == "row"),
                        )

                # 2) Shifts alfabeticos a..z (dbbi, s0, M91)
                s0_f = np.vectorize(lambda ch: ord(ch) - 97)(sg)
                m_f = np.vectorize(lambda ch: ord(ch) - 97)(mg)
                for aname, A025 in [("dbbi", d08_f), ("s0", s0_f), ("M91", m_f)]:
                    for op_l, res_arr in [
                        ("+", (A025 + N) % 26),
                        ("-", (A025 - N) % 26),
                        ("^%26", (A025 ^ N) % 26),
                    ]:
                        txt = "".join(chr(97 + int(x)) for x in res_arr.flatten())
                        str_cands.add(txt)
                        if is_id and aname in ("dbbi", "s0"):
                            primary_cands.add(txt)

                # 3) XOR / suma / resta directo en ASCII bytes de dbbi / s0 / M91
                if is_id or fname == "D2G_joint4":
                    for aname, A_ord in [
                        ("dbbi", d19_f + 96),
                        ("s0", np.vectorize(ord)(sg)),
                        ("M91", np.vectorize(ord)(mg)),
                    ]:
                        for op_l, b_arr in [
                            ("+N", A_ord + N),
                            ("-N", A_ord - N),
                            ("^N", A_ord ^ N),
                        ]:
                            bs = bytes(int(x) % 256 for x in b_arr.flatten())
                            register_text_and_bytes(
                                f"{fname}:{aname}{op_l}({nname})",
                                bs,
                                ranked_byte_ops,
                                str_cands,
                                byte_cands,
                                primary_cands,
                                keep_bytes=is_id,
                                is_primary=(is_id and aname == "s0"),
                            )

                # 4) Base-16 / Hex nibbles y empaquetado de bytes + Base-36
                if nname in ("n4", "n4c"):
                    hex_srcs = [
                        ("N", N),
                        ("d19^N", d19_f ^ N),
                        ("d08^N", d08_f ^ N),
                        ("(d19+N)%16", (d19_f + N) % 16),
                        ("(d08+N)%16", (d08_f + N) % 16),
                        ("(d19-N)%16", (d19_f - N) % 16),
                    ]
                    for hname, H in hex_srcs:
                        for ord_l, flat in [("row", H.flatten()), ("col", H.T.flatten())]:
                            if not is_id and ord_l == "col":
                                continue
                            h_str = "".join(f"{int(x):x}" for x in flat)
                            str_cands.add(h_str)
                            # 91 nibbles -> 45 bytes (high|low y low|high) y BigInt hex->bytes
                            b_hi = bytes((int(flat[2 * k]) << 4) | int(flat[2 * k + 1]) for k in range(45))
                            b_lo = bytes((int(flat[2 * k + 1]) << 4) | int(flat[2 * k]) for k in range(45))
                            b_int = bytes.fromhex("0" + h_str)
                            for plbl, pbs in [("hi", b_hi), ("lo", b_lo), ("hex0", b_int)]:
                                register_text_and_bytes(
                                    f"{fname}:{nname}:{hname}:{ord_l}:{plbl}",
                                    pbs,
                                    ranked_byte_ops,
                                    str_cands,
                                    byte_cands,
                                    primary_cands,
                                    keep_bytes=(is_id and ord_l == "row" and plbl == "hi"),
                                )
                    if is_id:
                        for dn, D in [("d19", d19_f), ("d08", d08_f)]:
                            b_dn = bytes((int(D.flat[k]) << 4) | int(N.flat[k]) for k in range(91))
                            b_nd = bytes((int(N.flat[k]) << 4) | int(D.flat[k]) for k in range(91))
                            register_text_and_bytes(f"id:({dn}<<4)|{nname}", b_dn, ranked_byte_ops, str_cands, byte_cands, primary_cands, keep_bytes=True)
                            register_text_and_bytes(f"id:({nname}<<4)|{dn}", b_nd, ranked_byte_ops, str_cands, byte_cands, primary_cands, keep_bytes=False)

                # Base-36 (d19+N, d08+N, d19+2*N)
                if is_id:
                    for bname, B_arr in [("d19+N", d19_f + N), ("d08+N", d08_f + N), ("d19+N+10", d19_f + N + 10)]:
                        if np.all((B_arr >= 0) & (B_arr < 36)):
                            s36 = "".join(B36_DIGITS[int(x)] for x in B_arr.flatten())
                            str_cands.add(s36)
                            register_text_and_bytes(
                                f"id:{nname}:{bname}:b36",
                                int_to_be_bytes(int(s36, 36)),
                                ranked_byte_ops,
                                str_cands,
                                byte_cands,
                                primary_cands,
                                keep_bytes=False,
                            )

    # Base-4 de state2 y diag2 + matrixsumlist sobre state2 y nibble4
    for b4n, M4 in [("state2", state2), ("diag2", gviews["diag2"])]:
        for ord_l, flat in [("row", M4.flatten()), ("col", M4.T.flatten())]:
            s4 = "".join(str(int(x)) for x in flat)
            str_cands.add(s4)
            bs4 = int_to_be_bytes(int(s4, 4))
            register_text_and_bytes(f"{b4n}:b4:{ord_l}", bs4, ranked_byte_ops, str_cands, byte_cands, primary_cands, keep_bytes=True)

    a_bits = np.array([0 if c == "a" else 1 for c in abba1], dtype=np.int64)
    a_bp = a_bits.reshape(13, 8).T
    msl_bytes = np.array([ord(c) for c in MSL_STR], dtype=np.int64)
    msl_025 = np.array([ord(c) - 97 for c in MSL_STR], dtype=np.int64)
    for mname, M in [("state2", state2), ("nibble4", nibble4), ("nibble4_col", nibble4_col)]:
        cs = M.sum(axis=0)
        rs = M.sum(axis=1)
        emit_int_array(cs.tolist(), f"{mname}_csum", str_cands, byte_cands, [], primary_cands, is_primary=True)
        emit_int_array(rs.tolist(), f"{mname}_rsum", str_cands, byte_cands, [], primary_cands, is_primary=False)
        for oname, arr_o in [("msl-cs", msl_bytes - cs), ("msl+cs", msl_bytes + cs), ("msl^cs", msl_bytes ^ cs)]:
            bs = bytes(int(x) % 256 for x in arr_o)
            register_text_and_bytes(f"{mname}:{oname}", bs, ranked_byte_ops, str_cands, byte_cands, primary_cands, keep_bytes=True, is_primary=True)
        str_cands.add("".join(chr(97 + int((msl_025[c] - cs[c]) % 26)) for c in range(13)))
        str_cands.add("".join(chr(97 + int((msl_025[c] + cs[c]) % 26)) for c in range(13)))
        P2 = (M @ a_bp.T) % 2
        bs7 = bytes(int("".join(str(int(b)) for b in P2[r]), 2) for r in range(7))
        register_text_and_bytes(f"{mname}@abp%2:7x8B", bs7, ranked_byte_ops, str_cands, byte_cands, primary_cands, keep_bytes=False)

    ranked_sub_bigint.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
    ranked_full_bigint.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
    ranked_byte_ops.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)

    print("\n  [2.4] Top 10 BigInt->Hex->ASCII sobre subcadenas de estado (25/28/19/38/63/66):")
    for ratio, run, lo, lbl, bs in ranked_sub_bigint[:10]:
        print(f"    {ratio*100:5.1f}% run={run:2d} lo={lo:2d} len={len(bs):2d} [{lbl:34s}] -> {bs!r}")

    print("\n  [2.5] Top 10 BigInt->Hex->ASCII sobre 91 digitos (cero inyectado / aritmetica 2b/4b):")
    for ratio, run, lo, lbl, bs in ranked_full_bigint[:10]:
        print(f"    {ratio*100:5.1f}% run={run:2d} lo={lo:2d} len={len(bs):2d} [{lbl:34s}] -> {bs!r}")

    print("\n  [2.6] Top 12 combinaciones directas de bytes / nibbles / matrixsumlist:")
    for ratio, run, lo, lbl, bs in ranked_byte_ops[:12]:
        print(f"    {ratio*100:5.1f}% run={run:2d} lo={lo:2d} len={len(bs):2d} [{lbl:34s}] -> {bs[:64]!r}")


def section3_oracle(
    str_cands: set[str], byte_cands: set[bytes], primary_cands: set[str]
) -> tuple[int, int, int, int, float]:
    """[3] Evaluacion criptografica determinista en Oraculo AES (gsmg_oracle.py) y SECP256K1."""
    print("\n" + "=" * 90)
    print("=== [3] VERIFICACION CRIPTOGRAFICA EN ORACULO AES (gsmg_oracle.py) Y SECP256K1 ===")
    print("=" * 90)

    pws: set[bytes] = set()
    secp_hits = 0

    for b in sorted(byte_cands):
        if len(b) == 32:
            ok, wname = gsmg_oracle.check_secp256k1_privkey(b)
            if ok:
                secp_hits += 1
                print(f"  [SECP256K1 HIT!] {wname} raw={b.hex()}")
        if 1 <= len(b) <= 200:
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    for s in sorted(str_cands):
        if 1 <= len(s) <= 200:
            b = s.encode("utf-8", errors="ignore")
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    for s in sorted(primary_cands):
        if not s or len(s) > 150:
            continue
        b = s.encode("utf-8", errors="ignore")
        pws.add(hashlib.md5(b).hexdigest().encode("ascii"))
        for comb in (COSMIC_PREFIX + s, s + COSMIC_PREFIX, LASTWORDS + s, s + LASTWORDS):
            cb = comb.encode("utf-8", errors="ignore")
            pws.add(cb)
            pws.add(hashlib.sha256(cb).hexdigest().encode("ascii"))

    pw_list = sorted(pws)
    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]
    print(f"  Strings unicos: {len(str_cands)} | Bytes unicos: {len(byte_cands)} | Primary: {len(primary_cands)}")
    print(f"  Passphrases unicas en oraculo: {len(pw_list)}")
    print(f"  Evaluaciones AES totales: {len(pw_list) * len(cts) * 2} (3 CTs x 2 KDFs sha256/md5)")

    hits = 0
    t_eval0 = time.time()
    for pw in pw_list:
        for cname, ct_raw in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    hits += 1
                    print(f"  [ORACLE HIT!] {cname} | KDF={md} | pw={pw[:64]} -> {res}")
    dt_eval = time.time() - t_eval0
    print(f"  Oraculo completado en {dt_eval:.2f}s | AES Hits={hits} | SECP256K1 Hits={secp_hits}")
    return len(pw_list), len(pw_list) * len(cts) * 2, hits, secp_hits, dt_eval


def main() -> None:
    t0 = time.time()
    soup = load_soup()
    dbbi_masks = compute_dbbi_masks(soup["dbbi"])
    tok63, heads, tails = build_token_position_masks(soup["dbbi"])
    gviews = build_genesis_views()

    mc_stats = section0_controls(soup, gviews, dbbi_masks, tok63, heads)
    section1_2bit_4bit_partition(soup, gviews, dbbi_masks, heads)

    str_cands: set[str] = set()
    byte_cands: set[bytes] = set()
    primary_cands: set[str] = set()
    section2_permutations_and_combinations(
        soup, gviews, dbbi_masks, heads, tails, mc_stats, str_cands, byte_cands, primary_cands
    )
    n_pws, n_evals, hits, secp_hits, dt_eval = section3_oracle(str_cands, byte_cands, primary_cands)

    print("\n" + "=" * 90)
    print(
        f"EXP 585 FINALIZADO en {time.time() - t0:.2f}s | Passphrases={n_pws} "
        f"| Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={hits} | SECP_Hits={secp_hits}"
    )
    print("=" * 90)


if __name__ == "__main__":
    main()
