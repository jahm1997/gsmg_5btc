"""
EXP 584: Plegado Gaussiano Exacto (14x14 triu/tril/sym/offdiag -> 7x13 dbbi):
  [0] Controles Positivos y Ablacion Contrafactual (/strict-compliance).
  [1] Bijecciones de Plegado Gaussiano (C(14,2)=91 -> 7x13) y Particion Diagonal (14x13 -> 7x13).
  [2] Acoplamiento Biyectivo celula-a-celula: (41/50), (53/38), sym_11(26)<->lastwords, asym_10(15)<->muros 'b'(15).
  [3] Restitucion Determinista de Ceros en dbbi (91 -> BigInt -> Hex -> ASCII) y matrixsumlist (7x13 @ 13x8).
  [4] Evaluacion Criptografica en Oraculo AES (gsmg_oracle.py) y SECP256K1.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sys
import time
from collections import Counter
from pathlib import Path
import numpy as np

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
    PRIME_SET,
    TRANS_DEC,
    add_bytes_and_str,
    ascii_stats,
    decode_abba_bytes,
    decode_bigint_ascii,
    emit_int_array,
    load_ct,
    load_soup,
)


def compute_dbbi_masks(dbbi: str) -> dict[str, np.ndarray]:
    """Construye las 5 mascaras binarias intrinsecas (7x13) de dbbi."""
    d_grid = np.array([list(dbbi[r * 13 : (r + 1) * 13]) for r in range(7)])
    d19 = np.array([ord(c) - 96 for c in dbbi], dtype=np.int64).reshape(7, 13)

    mask_orph = np.zeros((7, 13), dtype=np.int64)
    for c in range(13):
        col = d_grid[:, c]
        for ch, cnt in Counter(col).items():
            r_indices = [r for r in range(7) if col[r] == ch]
            if cnt % 2 == 1:
                orph_r = 4 if 4 in r_indices else r_indices[-1]
                mask_orph[orph_r, c] = 1

    col_modes = np.array([Counter(d19[:, c]).most_common(1)[0][0] for c in range(13)], dtype=np.int64)
    mask_rcol_nz = (d19 - col_modes[np.newaxis, :] != 0).astype(np.int64)
    mask_primes = np.array(
        [[1 if d_grid[r, c] in PRIME_SET else 0 for c in range(13)] for r in range(7)],
        dtype=np.int64,
    )
    mask_b = (d_grid == "b").astype(np.int64)
    mask_walls = np.array(
        [[1 if c in (4, 6, 10) else 0 for c in range(13)] for r in range(7)],
        dtype=np.int64,
    )
    return {
        "mask_orph": mask_orph,
        "mask_Rcol_nonzero": mask_rcol_nz,
        "mask_primes": mask_primes,
        "mask_b": mask_b,
        "mask_walls": mask_walls,
    }


def spiral_coords_rect(nrows: int, ncols: int) -> list[tuple[int, int]]:
    """Recorrido en espiral antihoraria desde (0,0) hacia abajo, analogia de Genesis."""
    top, bot, left, right = 0, nrows - 1, 0, ncols - 1
    out: list[tuple[int, int]] = []
    while top <= bot and left <= right:
        for r in range(top, bot + 1):
            out.append((r, left))
        left += 1
        if left > right:
            break
        for c in range(left, right + 1):
            out.append((bot, c))
        bot -= 1
        if top > bot:
            break
        for r in range(bot, top - 1, -1):
            out.append((r, right))
        right -= 1
        if left > right:
            break
        for c in range(right, left - 1, -1):
            out.append((top, c))
        top += 1
    return out


def pearson_corr(a: np.ndarray, b: np.ndarray) -> float:
    """Correlacion de Pearson segura para vectores constantes."""
    fa, fb = a.astype(float), b.astype(float)
    if fa.std() == 0.0 or fb.std() == 0.0:
        return 0.0
    return float(np.corrcoef(fa, fb)[0, 1])


def section0_controls(soup: dict[str, str], masks: dict[str, np.ndarray]) -> tuple[np.ndarray, list[tuple[int, int]]]:
    """[0] Controles positivos reales, invariantes exactos y ablacion Monte Carlo."""
    print("=" * 88)
    print("=== [0] CONTROLES POSITIVOS Y ABLACION CONTRAFACTUAL (/strict-compliance) ===")
    print("=" * 88)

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
    dec_abba1 = decode_abba_bytes(soup["abba1"])
    assert dec_agda == LASTWORDS.encode("ascii") and dec_abba1 == MSL_STR.encode("ascii")

    G14 = np.array(GENESIS_14X14, dtype=np.int64)
    iu, il = np.triu_indices(14, k=1), np.tril_indices(14, k=-1)
    tu, tl, tlt = G14[iu], G14[il], G14.T[iu]
    sym11 = int(((tu == 1) & (tlt == 1)).sum())
    sym00 = int(((tu == 0) & (tlt == 0)).sum())
    asym10 = int(((tu == 1) & (tlt == 0)).sum())
    asym01 = int(((tu == 0) & (tlt == 1)).sum())

    G_offdiag = np.array([np.delete(G14[r, :], r) for r in range(14)], dtype=np.int64)
    assert int(tu.sum()) == 41 and int(tl.sum()) == 53
    assert sym11 == 26 and sym00 == 23 and asym10 == 15 and asym01 == 27
    assert int(masks["mask_orph"].sum()) == 41 and int(masks["mask_Rcol_nonzero"].sum()) == 53
    assert int(masks["mask_primes"].sum()) == 61 and int(masks["mask_b"].sum()) == 25 and int(masks["mask_walls"].sum()) == 21
    assert G_offdiag.shape == (14, 13) and int(np.trace(G14)) == 7

    dbbi = soup["dbbi"]
    wall_b15 = sum(1 for r in range(7) for c in (4, 6, 10) if dbbi[r * 13 + c] == "b")
    assert wall_b15 == 15

    print(
        f"  [CTRL 2 PASS] Cardinalidades exactas: triu=41/50, tril=53/38, "
        f"sym/asym=49/42 (26+23 / 15+27), dbbi orph/pair=41/50, R_col(nz/z)=53/38, "
        f"muros_b=15/21, G_offdiag.shape={G_offdiag.shape}, trace={int(np.trace(G14))}"
    )

    # [ABL 1] Simulacion Monte Carlo: 10,000 matrices 14x14 con 101 unos y trace=7
    rng = np.random.default_rng(42)
    n_sims = 10_000
    hits_triu_tril = 0
    hits_all = 0
    diag_idx = np.diag_indices(14)
    off_mask = ~np.eye(14, dtype=bool)
    off_rows, off_cols = np.where(off_mask)
    base_diag = np.array([1] * 7 + [0] * 7, dtype=np.int8)
    base_off = np.array([1] * 94 + [0] * 88, dtype=np.int8)

    M_sim = np.zeros((14, 14), dtype=np.int8)
    for _ in range(n_sims):
        M_sim[diag_idx] = rng.permutation(base_diag)
        M_sim[off_rows, off_cols] = rng.permutation(base_off)
        s_tu = M_sim[iu]
        s_tl = M_sim[il]
        if int(s_tu.sum()) == 41 and int(s_tl.sum()) == 53:
            hits_triu_tril += 1
            s_tlt = M_sim.T[iu]
            if int(((s_tu == 1) & (s_tlt == 1)).sum()) == 26 and int(((s_tu == 1) & (s_tlt == 0)).sum()) == 15:
                hits_all += 1

    p_emp_triu = hits_triu_tril / n_sims
    p_emp_all = hits_all / n_sims
    p_theo = (
        math.comb(91, 41) * math.comb(91, 53) / math.comb(182, 94)
    ) * (math.comb(41, 26) * math.comb(50, 27) / math.comb(91, 53))
    assert p_emp_all < 0.01

    # Ablacion estructural de plegado Gaussiano: solo r + (13-r) preserva ancho constante 13
    triu_lens = [len(G14[r, r + 1 :]) for r in range(14)]
    bad_widths = [triu_lens[r] + triu_lens[(13 - r + 1) % 14] for r in range(7)]
    assert all(triu_lens[r] + triu_lens[13 - r] == 13 for r in range(7)) and len(set(bad_widths)) > 1

    print(
        f"  [ABL 1 PASS] Monte Carlo ({n_sims} matrices 14x14, 101 unos, tr=7): "
        f"P(triu=41 & tril=53)={hits_triu_tril}/{n_sims} ({p_emp_triu:.4f}), "
        f"P(triu=41 & tril=53 & sym11=26 & asym10=15)={hits_all}/{n_sims} "
        f"(p_emp={p_emp_all:.4f}, p_theo={p_theo:.6f}); desv. plegado rompe ancho 13 -> {bad_widths}"
    )

    hj_txt = (BASE_DIR / "hj_content_matrix.js").read_text(encoding="utf-8")
    hj_data = json.loads(re.search(r"export const MATRIX = (\{.*\});", hj_txt).group(1))
    sp196 = [tuple(rc) for rc in hj_data["spiral"]]
    assert len(sp196) == 196
    return G14, sp196


def build_gauss_variants(rows14: list[list[int]], prefix: str) -> dict[str, np.ndarray]:
    """Construye las 5 variantes de plegado Gaussiano/reshape (91 -> 7x13)."""
    assert all(len(rows14[r]) + len(rows14[13 - r]) == 13 for r in range(7))
    vec91 = np.array([x for row in rows14 for x in row], dtype=np.int64)
    return {
        f"{prefix}_gauss_dir": np.array([rows14[r] + rows14[13 - r] for r in range(7)], dtype=np.int64),
        f"{prefix}_gauss_revtail": np.array([rows14[r] + rows14[13 - r][::-1] for r in range(7)], dtype=np.int64),
        f"{prefix}_gauss_tailfirst": np.array([rows14[13 - r] + rows14[r] for r in range(7)], dtype=np.int64),
        f"{prefix}_reshapeC": vec91.reshape(7, 13),
        f"{prefix}_reshapeF": vec91.reshape((7, 13), order="F"),
    }


def section1_gauss_and_offdiag(
    G14: np.ndarray,
    dbbi_masks: dict[str, np.ndarray],
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
) -> dict[str, np.ndarray]:
    """[1] Plegado Gaussiano (91 -> 7x13) y particion diagonal de G_offdiag (14x13 -> 7x13)."""
    print("\n" + "=" * 88)
    print("=== [1] PLEGADO GAUSSIANO (C(14,2)=91 -> 7x13) Y PARTICION DIAGONAL (14x13 -> 7x13) ===")
    print("=" * 88)

    iu = np.triu_indices(14, k=1)
    sym_mat = np.zeros((14, 14), dtype=np.int64)
    sym_mat[iu] = (G14[iu] == G14.T[iu]).astype(np.int64)

    mats: dict[str, np.ndarray] = {}
    mats.update(build_gauss_variants([G14[r, r + 1 :].tolist() for r in range(14)], "triu"))
    mats.update(build_gauss_variants([G14[r, :r].tolist() for r in range(14)], "tril"))
    mats.update(build_gauss_variants([G14.T[r, r + 1 :].tolist() for r in range(14)], "trilT"))
    mats.update(build_gauss_variants([sym_mat[r, r + 1 :].tolist() for r in range(14)], "sym"))

    G_offdiag = np.array([np.delete(G14[r, :], r) for r in range(14)], dtype=np.int64)
    G_offdiag_col = np.array([np.delete(G14[:, c], c) for c in range(14)], dtype=np.int64)
    assert G_offdiag.shape == (14, 13) and G_offdiag_col.shape == (14, 13)

    diag1_idx = [r for r in range(14) if G14[r, r] == 1]
    diag0_idx = [r for r in range(14) if G14[r, r] == 0]
    assert diag1_idx == [1, 8, 9, 10, 11, 12, 13] and diag0_idx == [0, 2, 3, 4, 5, 6, 7]

    G_diag1_rows, G_diag0_rows = G_offdiag[diag1_idx], G_offdiag[diag0_idx]
    G_top7, G_bot7 = G_offdiag[:7, :], G_offdiag[7:, :]
    G_even7, G_odd7 = G_offdiag[0::2, :], G_offdiag[1::2, :]

    mats.update({
        "G_diag1_rows": G_diag1_rows,
        "G_diag0_rows": G_diag0_rows,
        "G_top7": G_top7,
        "G_bot7": G_bot7,
        "G_even7": G_even7,
        "G_odd7": G_odd7,
        "G_diag1^diag0": G_diag1_rows ^ G_diag0_rows,
        "G_diag1&diag0": G_diag1_rows & G_diag0_rows,
        "G_diag1|diag0": G_diag1_rows | G_diag0_rows,
        "G_top7^bot7": G_top7 ^ G_bot7,
        "G_top7&bot7": G_top7 & G_bot7,
        "G_top7|bot7": G_top7 | G_bot7,
        "G_top7^bot7rev": G_top7 ^ G_bot7[::-1],
        "G_top7&bot7rev": G_top7 & G_bot7[::-1],
        "G_top7|bot7rev": G_top7 | G_bot7[::-1],
        "G_even7^odd7": G_even7 ^ G_odd7,
        "G_even7&odd7": G_even7 & G_odd7,
        "G_even7|odd7": G_even7 | G_odd7,
        "G_col_diag1": G_offdiag_col[diag1_idx],
        "G_col_diag0": G_offdiag_col[diag0_idx],
        "G_col_top7": G_offdiag_col[:7, :],
        "G_col_bot7": G_offdiag_col[7:, :],
        "G_col_even7": G_offdiag_col[0::2, :],
        "G_col_odd7": G_offdiag_col[1::2, :],
        "G_col_diag1^diag0": G_offdiag_col[diag1_idx] ^ G_offdiag_col[diag0_idx],
        "G_col_top7^bot7": G_offdiag_col[:7, :] ^ G_offdiag_col[7:, :],
        "G_col_top7^bot7rev": G_offdiag_col[:7, :] ^ G_offdiag_col[7:, :][::-1],
        "G_col_even7^odd7": G_offdiag_col[0::2, :] ^ G_offdiag_col[1::2, :],
    })

    print(f"  diag1_rows={diag1_idx} | diag0_rows={diag0_idx}")
    print("\n  [1.A] Mascaras intrinsecas de dbbi (7x13):")
    for dname, D in dbbi_masks.items():
        ones = int(D.sum())
        print(f"    {dname:18s}: {ones:2d}/{91-ones:2d} | rsum={D.sum(axis=1).tolist()} | csum={D.sum(axis=0).tolist()}")

    print(f"\n  [1.B] Matrices binarias 7x13 construidas ({len(mats)}):")
    notable_tmp: list[tuple[float, int, str, bytes]] = []
    primary_names = {
        "triu_gauss_dir", "tril_gauss_dir", "trilT_gauss_dir", "sym_gauss_dir",
        "G_col_top7", "G_col_bot7", "G_diag1^diag0", "G_top7^bot7", "G_diag0_rows",
    }
    for mname, M in mats.items():
        ones = int(M.sum())
        rsum = M.sum(axis=1).tolist()
        csum = M.sum(axis=0).tolist()
        tag_card = ""
        if ones in (41, 50, 53, 38, 49, 42):
            tag_card = f" <-- CARD={ones}/{91-ones}"
        print(f"    {mname:20s}: {ones:2d}/{91-ones:2d} | rsum={rsum} | csum={csum}{tag_card}")
        bit_s = "".join(str(int(x)) for x in M.flatten())
        str_cands.add(bit_s)
        is_p = mname in primary_names
        if is_p:
            primary_cands.add(bit_s)
        emit_int_array(rsum, f"S1:{mname}_rsum", str_cands, byte_cands, notable_tmp, primary_cands, is_primary=is_p)
        emit_int_array(csum, f"S1:{mname}_csum", str_cands, byte_cands, notable_tmp, primary_cands, is_primary=is_p)

    # Sumas enteras (0, 1, 2) por par de mitades
    print("\n  [1.C] Sumas enteras por par de mitades (valores en {0,1,2}):")
    for sname, S_mat in [
        ("G_diag1+diag0", G_diag1_rows + G_diag0_rows),
        ("G_top7+bot7", G_top7 + G_bot7),
        ("G_top7+bot7rev", G_top7 + G_bot7[::-1]),
        ("G_even7+odd7", G_even7 + G_odd7),
    ]:
        rsum = S_mat.sum(axis=1).tolist()
        csum = S_mat.sum(axis=0).tolist()
        print(f"    {sname:20s}: sum={int(S_mat.sum()):2d} | rsum={rsum} | csum={csum}")
        str_cands.add("".join(str(int(x)) for x in S_mat.flatten()))
        emit_int_array(rsum, f"S1:{sname}_rsum", str_cands, byte_cands, notable_tmp, primary_cands, is_primary=False)
        emit_int_array(csum, f"S1:{sname}_csum", str_cands, byte_cands, notable_tmp, primary_cands, is_primary=False)

    # Comparaciones contra las 5 mascaras intrinsecas de dbbi
    comp_rows: list[tuple[float, int, int, str, str, float, float]] = []
    for mname, M in mats.items():
        mr, mc = M.sum(axis=1), M.sum(axis=0)
        for dname, D in dbbi_masks.items():
            eq = int((M == D).sum())
            rr = pearson_corr(mr, D.sum(axis=1))
            rc = pearson_corr(mc, D.sum(axis=0))
            comp_rows.append((max(abs(rr), abs(rc)), abs(eq - 45), eq, mname, dname, rr, rc))

    comp_rows.sort(reverse=True)
    print("\n  [1.D] Top 12 correlaciones (row_sums / col_sums) y solapamientos exactos vs dbbi:")
    for _, _, eq, mname, dname, rr, rc in comp_rows[:12]:
        print(f"    {mname:20s} vs {dname:18s}: eq={eq:2d}/91 (inv={91-eq:2d}) | r_row={rr:+.3f} | r_col={rc:+.3f}")

    return mats


def map_bijection_pair(
    coords_a: list[tuple[int, int]],
    mask_a: np.ndarray,
    coords_b: list[tuple[int, int]],
    mask_b: np.ndarray,
    src_b_grid: np.ndarray,
    src_a_grid: np.ndarray,
    readouts_a: dict[str, list[tuple[int, int]]],
    readouts_b: dict[str, list[tuple[int, int]]],
) -> tuple[dict[str, str], dict[str, str]]:
    """
    Construye la biyeccion preservadora de orden entre mask_a (en coords_a) y mask_b (en coords_b):
      - B->A: inserta valores de src_b_grid[D_1/0] en posiciones U_1/0 y lee segun readouts_a.
      - A->B: inserta valores de src_a_grid[U_1/0] en posiciones D_1/0 y lee segun readouts_b.
    """
    u1 = [rc for rc in coords_a if mask_a[rc] == 1]
    u0 = [rc for rc in coords_a if mask_a[rc] == 0]
    d1 = [rc for rc in coords_b if mask_b[rc] == 1]
    d0 = [rc for rc in coords_b if mask_b[rc] == 0]
    assert len(u1) == len(d1) and len(u0) == len(d0)

    grid_a: dict[tuple[int, int], str] = {}
    for rc_u, rc_d in zip(u1, d1):
        grid_a[rc_u] = str(src_b_grid[rc_d])
    for rc_u, rc_d in zip(u0, d0):
        grid_a[rc_u] = str(src_b_grid[rc_d])

    grid_b: dict[tuple[int, int], str] = {}
    for rc_d, rc_u in zip(d1, u1):
        grid_b[rc_d] = str(src_a_grid[rc_u])
    for rc_d, rc_u in zip(d0, u0):
        grid_b[rc_d] = str(src_a_grid[rc_u])

    out_a = {rname: "".join(grid_a[rc] for rc in rcoords) for rname, rcoords in readouts_a.items()}
    out_b = {rname: "".join(grid_b[rc] for rc in rcoords) for rname, rcoords in readouts_b.items()}
    return out_a, out_b


def section2_bijective_coupling(
    soup: dict[str, str],
    G14: np.ndarray,
    sp196: list[tuple[int, int]],
    dbbi_masks: dict[str, np.ndarray],
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
) -> None:
    """[2] Acoplamiento biyectivo celula-a-celula (41/50), (53/38), sym_11(26) y asym_10(15)."""
    print("\n" + "=" * 88)
    print("=== [2] ACOPLAMIENTO BIYECTIVO CELULA-A-CELULA: (41/50), (53/38), sym11(26), asym10(15) ===")
    print("=" * 88)

    dbbi = soup["dbbi"]
    d08 = [ord(c) - 97 for c in dbbi]
    m025 = [ord(c) - 97 for c in M91]
    s0 = "".join(chr(97 + (d08[i] - m025[i]) % 26) for i in range(91))

    srcs_91 = {"dbbi": dbbi, "s0": s0, "M91": M91}
    dbbi_row_coords = [(r, c) for r in range(7) for c in range(13)]
    dbbi_col_coords = [(r, c) for c in range(13) for r in range(7)]
    dbbi_sp_coords = spiral_coords_rect(7, 13)
    dbbi_orders = {"row": dbbi_row_coords, "col": dbbi_col_coords, "spiral": dbbi_sp_coords}

    # Ordenamientos de triu (91 celdas r < c)
    triu_row_rows = [[(r, c) for c in range(r + 1, 14)] for r in range(14)]
    triu_orders = {
        "row": [rc for row in triu_row_rows for rc in row],
        "col": [(r, c) for c in range(14) for r in range(c)],
        "gauss_dir": [rc for r in range(7) for rc in (triu_row_rows[r] + triu_row_rows[13 - r])],
        "spiral": [rc for rc in sp196 if rc[0] < rc[1]],
    }
    # Ordenamientos de tril (91 celdas r > c)
    tril_row_rows = [[(r, c) for c in range(r)] for r in range(14)]
    tril_orders = {
        "row": [rc for row in tril_row_rows for rc in row],
        "col": [(r, c) for c in range(14) for r in range(c + 1, 14)],
        "gauss_dir": [rc for r in range(7) for rc in (tril_row_rows[r] + tril_row_rows[13 - r])],
        "spiral": [rc for rc in sp196 if rc[0] > rc[1]],
    }

    def str_to_grid7x13(s: str) -> np.ndarray:
        return np.array([list(s[r * 13 : (r + 1) * 13]) for r in range(7)])

    def str_to_tri_dict(s: str, coords91: list[tuple[int, int]]) -> dict[tuple[int, int], str]:
        return {rc: ch for rc, ch in zip(coords91, s)}

    # [2.1] triu (41/50) <-> dbbi mask_orph (41/50)
    print("\n  [2.1] Biyeccion triu(41/50) <-> dbbi_orphs(41/50):")
    for t_ord_name in ("row", "col", "gauss_dir", "spiral"):
        for d_ord_name in ("row", "col", "spiral"):
            for sname, s_val in srcs_91.items():
                src_b = str_to_grid7x13(s_val)
                src_a = str_to_tri_dict(s_val, triu_orders["row"])
                out_a, out_b = map_bijection_pair(
                    triu_orders[t_ord_name], G14,
                    dbbi_orders[d_ord_name], dbbi_masks["mask_orph"],
                    src_b, src_a, triu_orders, dbbi_orders,
                )
                is_core = (t_ord_name == d_ord_name) or (t_ord_name == "gauss_dir" and d_ord_name == "row")
                for rname, res_s in out_a.items():
                    str_cands.add(res_s)
                    if is_core and rname in (t_ord_name, "row", "gauss_dir") and sname in ("dbbi", "s0"):
                        primary_cands.add(res_s)
                for rname, res_s in out_b.items():
                    str_cands.add(res_s)
                    if is_core and rname in (d_ord_name, "row") and sname in ("M91", "s0"):
                        primary_cands.add(res_s)
                if t_ord_name == d_ord_name or (t_ord_name == "gauss_dir" and d_ord_name == "row"):
                    print(
                        f"    ({t_ord_name:9s}<->{d_ord_name:6s}) {sname:4s}: "
                        f"->G[{t_ord_name}]='{out_a[t_ord_name]}' | ->D[{d_ord_name}]='{out_b[d_ord_name]}'"
                    )

    # [2.2] tril (53/38) <-> dbbi mask_Rcol_nonzero (53/38)
    print("\n  [2.2] Biyeccion tril(53/38) <-> dbbi_Rcol_nonzero(53/38):")
    for t_ord_name in ("row", "col", "gauss_dir", "spiral"):
        for d_ord_name in ("row", "col", "spiral"):
            for sname, s_val in srcs_91.items():
                src_b = str_to_grid7x13(s_val)
                src_a = str_to_tri_dict(s_val, tril_orders["row"])
                out_a, out_b = map_bijection_pair(
                    tril_orders[t_ord_name], G14,
                    dbbi_orders[d_ord_name], dbbi_masks["mask_Rcol_nonzero"],
                    src_b, src_a, tril_orders, dbbi_orders,
                )
                is_core = (t_ord_name == d_ord_name) or (t_ord_name == "gauss_dir" and d_ord_name == "row")
                for rname, res_s in out_a.items():
                    str_cands.add(res_s)
                    if is_core and rname in (t_ord_name, "row", "gauss_dir") and sname in ("dbbi", "s0"):
                        primary_cands.add(res_s)
                for rname, res_s in out_b.items():
                    str_cands.add(res_s)
                    if is_core and rname in (d_ord_name, "row") and sname in ("M91", "s0"):
                        primary_cands.add(res_s)
                if t_ord_name == d_ord_name or (t_ord_name == "gauss_dir" and d_ord_name == "row"):
                    print(
                        f"    ({t_ord_name:9s}<->{d_ord_name:6s}) {sname:4s}: "
                        f"->G[{t_ord_name}]='{out_a[t_ord_name]}' | ->D[{d_ord_name}]='{out_b[d_ord_name]}'"
                    )

    # [2.3] sym_11 (26) <-> LASTWORDS (26B) & asym_10 (15) <-> muros 'b' en C04,C06,C10 (15)
    print("\n  [2.3] Acoplamiento sym_11(26) <-> lastwords(26) y asym_10(15) <-> muros 'b' C04,C06,C10(15):")
    is_sym11 = lambda rc: G14[rc[0], rc[1]] == 1 and G14[rc[1], rc[0]] == 1
    is_asym10 = lambda rc: G14[rc[0], rc[1]] == 1 and G14[rc[1], rc[0]] == 0

    sym11_coords = {oname: [rc for rc in coords if is_sym11(rc)] for oname, coords in triu_orders.items()}
    asym10_coords = {oname: [rc for rc in coords if is_asym10(rc)] for oname, coords in triu_orders.items()}
    assert all(len(v) == 26 for v in sym11_coords.values())
    assert all(len(v) == 15 for v in asym10_coords.values())

    # Permutaciones de LASTWORDS (26) entre ordenamientos de sym11
    lw_26_orders: dict[str, str] = {}
    for o_src, c_src in sym11_coords.items():
        pos_map = {rc: LASTWORDS[i] for i, rc in enumerate(c_src)}
        for o_dst, c_dst in sym11_coords.items():
            if o_src != o_dst:
                perm_s = "".join(pos_map[rc] for rc in c_dst)
                lw_26_orders[f"{o_src}->{o_dst}"] = perm_s
                str_cands.add(perm_s)
                if o_src == "row" or o_dst == "row":
                    primary_cands.add(perm_s)
    print(f"    Permutaciones LASTWORDS(26) via sym11:")
    for pname in ("row->col", "row->gauss_dir", "row->spiral", "spiral->row", "gauss_dir->row"):
        print(f"      {pname:14s}: '{lw_26_orders[pname]}'")

    # Extraccion en sym11 (coordenadas triu directas y acopladas via mask_orph) + cruce con LASTWORDS
    lw_bytes = LASTWORDS.encode("ascii")
    lw_025 = [ord(c) - 97 for c in LASTWORDS]
    triu_row_to_idx = {rc: i for i, rc in enumerate(triu_orders["row"])}
    triu_1_row = [rc for rc in triu_orders["row"] if G14[rc] == 1]
    orph_1_row = [rc for rc in dbbi_row_coords if dbbi_masks["mask_orph"][rc] == 1]
    coupled_triu_to_dbbi = {u: d for u, d in zip(triu_1_row, orph_1_row)}

    notable_26: list[tuple[int, int, str, bytes]] = []
    for oname in ("row", "col", "gauss_dir", "spiral"):
        c_sym = sym11_coords[oname]
        for sname, s_val in srcs_91.items():
            ext_triu = "".join(s_val[triu_row_to_idx[rc]] for rc in c_sym)
            ext_cpl = "".join(s_val[coupled_triu_to_dbbi[rc][0] * 13 + coupled_triu_to_dbbi[rc][1]] for rc in c_sym)
            for tag_ex, ex in [(f"sym11_{oname}:{sname}", ext_triu), (f"sym11_cpl_{oname}:{sname}", ext_cpl)]:
                str_cands.add(ex)
                ex_025 = [ord(c) - 97 for c in ex]
                s_sub = "".join(chr(97 + (ex_025[i] - lw_025[i]) % 26) for i in range(26))
                s_add = "".join(chr(97 + (ex_025[i] + lw_025[i]) % 26) for i in range(26))
                s_rev = "".join(chr(97 + (lw_025[i] - ex_025[i]) % 26) for i in range(26))
                str_cands.update([s_sub, s_add, s_rev])
                if oname in ("row", "gauss_dir", "spiral") and sname in ("dbbi", "s0"):
                    primary_cands.update([ex, s_sub, s_add, s_rev])
                ex_b = ex.encode("ascii")
                add_bytes_and_str(bytes(ex_b[i] ^ lw_bytes[i] for i in range(26)), f"{tag_ex}^lw", str_cands, byte_cands, notable_26, keep_bytes=False)
                if oname == "row" and tag_ex.startswith("sym11_row"):
                    print(f"    [{tag_ex:18s}] '{ex}' | -lw='{s_sub}' | +lw='{s_add}' | lw-x='{s_rev}'")

    # Muros 'b' (15) en C04,C06,C10 <-> asym_10 (15)
    wall_b15_row = [(r, c) for r in range(7) for c in (4, 6, 10) if dbbi[r * 13 + c] == "b"]
    wall_b15_col = [(r, c) for c in (4, 6, 10) for r in range(7) if dbbi[r * 13 + c] == "b"]
    assert len(wall_b15_row) == 15 and len(wall_b15_col) == 15

    for wname, wcoords in [("wallb15_row", wall_b15_row), ("wallb15_col", wall_b15_col)]:
        for sname in ("s0", "M91"):
            s_val = srcs_91[sname]
            w_str = "".join(s_val[r * 13 + c] for r, c in wcoords)
            str_cands.add(w_str)
            primary_cands.add(w_str)
            for oname in ("row", "col", "gauss_dir", "spiral"):
                a_str = "".join(s_val[triu_row_to_idx[rc]] for rc in asym10_coords[oname])
                str_cands.add(a_str)
                # Reordenar w_str por asym10 y cruzar
                a_map = {rc: w_str[i] for i, rc in enumerate(asym10_coords["row"])}
                w_perm = "".join(a_map[rc] for rc in asym10_coords[oname])
                w_025 = [ord(ch) - 97 for ch in w_str]
                a_025 = [ord(ch) - 97 for ch in a_str]
                c_sub = "".join(chr(97 + (w_025[i] - a_025[i]) % 26) for i in range(15))
                c_add = "".join(chr(97 + (w_025[i] + a_025[i]) % 26) for i in range(15))
                str_cands.update([w_perm, c_sub, c_add])
                if oname in ("row", "gauss_dir"):
                    primary_cands.update([w_perm, c_sub])
            print(f"    [{wname:11s}] {sname:3s}='{w_str}' | asym10_row='{''.join(s_val[triu_row_to_idx[rc]] for rc in asym10_coords['row'])}'")

    # Union 41 = sym11(26 -> LASTWORDS) + asym10(15 -> s0/M91/dbbi muros 'b') en coordenadas triu
    for sname in ("dbbi", "s0", "M91"):
        s_val = srcs_91[sname]
        w_str = "".join(s_val[r * 13 + c] for r, c in wall_b15_row)
        for oname in ("row", "gauss_dir", "spiral"):
            buf_41: dict[tuple[int, int], str] = {}
            for i, rc in enumerate(sym11_coords[oname]):
                buf_41[rc] = LASTWORDS[i]
            for i, rc in enumerate(asym10_coords[oname]):
                buf_41[rc] = w_str[i]
            merged_41 = "".join(buf_41[rc] for rc in triu_1_row)
            full_91_s0 = list(s0)
            for rc, ch in buf_41.items():
                full_91_s0[triu_row_to_idx[rc]] = ch
            full_91_str = "".join(full_91_s0)
            str_cands.update([merged_41, full_91_str])
            if oname in ("row", "gauss_dir") and sname in ("s0", "M91"):
                primary_cands.add(merged_41)
                primary_cands.add(full_91_str)
    print(f"    Union 41 (sym11=LASTWORDS + asym10=s0[wall_b15], row): '{''.join((LASTWORDS[sym11_coords['row'].index(rc)] if is_sym11(rc) else s0[wall_b15_row[asym10_coords['row'].index(rc)][0]*13 + wall_b15_row[asym10_coords['row'].index(rc)][1]]) for rc in triu_1_row)}'")


def section3_zero_restitution_and_msl(
    soup: dict[str, str],
    mats: dict[str, np.ndarray],
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
) -> None:
    """[3] Restitucion determinista de ceros (BigInt->Hex->ASCII) y productos matrixsumlist."""
    print("\n" + "=" * 88)
    print("=== [3] RESTITUCION DETERMINISTA DE CEROS (91->BigInt->Hex->ASCII) Y matrixsumlist ===")
    print("=" * 88)

    dbbi, abba1 = soup["dbbi"], soup["abba1"]
    d19 = np.array([ord(c) - 96 for c in dbbi], dtype=np.int64).reshape(7, 13)
    d08 = np.array([ord(c) - 97 for c in dbbi], dtype=np.int64).reshape(7, 13)
    d_chr = np.array(list(dbbi)).reshape(7, 13)
    m025 = [ord(c) - 97 for c in M91]
    s0_grid = np.array(list("".join(chr(97 + (ord(dbbi[i]) - 97 - m025[i]) % 26) for i in range(91)))).reshape(7, 13)

    a_bits = np.array([0 if c == "a" else 1 for c in abba1], dtype=np.int64)
    a_bp = a_bits.reshape(13, 8).T  # (8, 13) bitplanes de 'matrixsumlist'
    a_rm = a_bits.reshape(8, 13)
    msl_bytes = np.array([ord(c) for c in MSL_STR], dtype=np.int64)
    msl_025 = np.array([ord(c) - 97 for c in MSL_STR], dtype=np.int64)

    ranked_bigint_91: list[tuple[float, int, str, bytes]] = []
    ranked_bigint_sub: list[tuple[float, int, str, bytes]] = []
    ranked_msl_ops: list[tuple[float, int, int, str, bytes]] = []
    ranked_mat_prod: list[tuple[float, int, str, bytes]] = []
    notable_tmp: list[tuple[float, int, str, bytes]] = []

    target_sub_lens = {41, 50, 53, 38, 49, 42}

    for mname, M in mats.items():
        # [3.A] Sustitucion de ceros y resta 1..9 sobre las 91 celdas
        for op_lbl, arr in [
            ("zero_at_0", d19 * M),
            ("zero_at_1", d19 * (1 - M)),
            ("sub_M", d19 - M),
            ("sub_1mM", d19 - (1 - M)),
        ]:
            for ord_lbl, flat in [("row", arr.flatten()), ("col", arr.T.flatten())]:
                ds = "".join(str(int(x)) for x in flat)
                bs = decode_bigint_ascii(ds)
                pr, _, n, run = ascii_stats(bs)
                lbl = f"{mname}:{op_lbl}:{ord_lbl}"
                ranked_bigint_91.append((pr / max(1, n), run, lbl, bs))
                str_cands.add(ds)
                add_bytes_and_str(bs, lbl, str_cands, byte_cands, notable_tmp, keep_bytes=(ord_lbl == "row"))

        # Tambien variante 0..8 en row-major
        for op_lbl, arr in [("d08_zero0", d08 * M), ("d08_zero1", d08 * (1 - M))]:
            ds = "".join(str(int(x)) for x in arr.flatten())
            bs = decode_bigint_ascii(ds)
            pr, _, n, run = ascii_stats(bs)
            ranked_bigint_91.append((pr / max(1, n), run, f"{mname}:{op_lbl}:row", bs))
            add_bytes_and_str(bs, f"{mname}:{op_lbl}:row", str_cands, byte_cands, notable_tmp, keep_bytes=False)

        # [3.B] Subcadenas exactas (41, 50, 53, 38, 49, 42...) via BigInt y texto
        for bit in (1, 0):
            cnt_bit = int((M == bit).sum())
            if cnt_bit == 0:
                continue
            for ord_lbl, f_d, f_c, f_s0, f_m in [
                ("row", d19.flatten(), d_chr.flatten(), s0_grid.flatten(), M.flatten()),
                ("col", d19.T.flatten(), d_chr.T.flatten(), s0_grid.T.flatten(), M.T.flatten()),
            ]:
                ds = "".join(str(int(x)) for x, mv in zip(f_d, f_m) if mv == bit)
                bs = decode_bigint_ascii(ds)
                pr, _, n, run = ascii_stats(bs)
                lbl = f"{mname}:M=={bit}({cnt_bit}):{ord_lbl}"
                ranked_bigint_sub.append((pr / max(1, n), run, lbl, bs))
                keep = cnt_bit in target_sub_lens and ord_lbl == "row"
                add_bytes_and_str(bs, lbl, str_cands, byte_cands, notable_tmp, keep_bytes=keep)
                if cnt_bit in target_sub_lens:
                    str_cands.add(ds)
                    str_cands.add("".join(ch for ch, mv in zip(f_c, f_m) if mv == bit))
                    str_cands.add("".join(ch for ch, mv in zip(f_s0, f_m) if mv == bit))

        # [3.C] matrixsumlist: M_7x13 @ ABBA1_8x13.T y col_sums(D * M) vs msl_bytes
        for wlbl, W in [("M", M), ("D*M", d19 * M), ("D*(1-M)", d19 * (1 - M))]:
            cs = W.sum(axis=0)
            for oname, arr_o in [
                ("msl-cs", msl_bytes - cs),
                ("msl+cs", msl_bytes + cs),
                ("cs-msl", cs - msl_bytes),
                ("msl^cs", msl_bytes ^ cs),
            ]:
                bs = bytes(int(x) % 256 for x in arr_o)
                pr, lo, n, run = ascii_stats(bs)
                lbl = f"{mname}:{wlbl}:{oname}"
                ranked_msl_ops.append((pr / max(1, n), lo, run, lbl, bs))
                add_bytes_and_str(bs, lbl, str_cands, byte_cands, notable_tmp, keep_bytes=(wlbl != "D*(1-M)"))
            s_m26_sub = "".join(chr(97 + int((msl_025[c] - cs[c]) % 26)) for c in range(13))
            s_m26_add = "".join(chr(97 + int((msl_025[c] + cs[c]) % 26)) for c in range(13))
            str_cands.update([s_m26_sub, s_m26_add])

            if wlbl in ("M", "D*M"):
                for albl, A in [("abp", a_bp), ("arm", a_rm)]:
                    P = W @ A.T  # (7, 8)
                    P2 = P % 2
                    bs7 = bytes(int("".join(str(int(b)) for b in P2[r]), 2) for r in range(7))
                    bs8 = bytes(int("".join(str(int(b)) for b in P2[:, c]), 2) for c in range(8))
                    for blbl, bs_p in [("7x8B", bs7), ("8x7b", bs8)]:
                        pr, lo, n, run = ascii_stats(bs_p)
                        lbl_p = f"{mname}:{wlbl}@{albl}%2:{blbl}"
                        ranked_mat_prod.append((pr / max(1, n), run, lbl_p, bs_p))
                        add_bytes_and_str(bs_p, lbl_p, str_cands, byte_cands, notable_tmp, keep_bytes=False)
                    if wlbl == "M" and albl == "abp":
                        emit_int_array(P.sum(axis=1).tolist(), f"{mname}@abp_rsum", str_cands, byte_cands, notable_tmp, primary_cands)
                        emit_int_array(P.sum(axis=0).tolist(), f"{mname}@abp_csum", str_cands, byte_cands, notable_tmp, primary_cands)

    ranked_bigint_91.sort(key=lambda t: (t[0], t[1], len(t[3])), reverse=True)
    ranked_bigint_sub.sort(key=lambda t: (t[0], t[1], len(t[3])), reverse=True)
    ranked_msl_ops.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
    ranked_mat_prod.sort(key=lambda t: (t[0], t[1], len(t[3])), reverse=True)

    print("\n  [3.1] Top 12 BigInt->Hex->ASCII sobre 91 digitos (restitucion de ceros / resta):")
    for ratio, run, lbl, bs in ranked_bigint_91[:12]:
        print(f"    {ratio*100:5.1f}% run={run:2d} len={len(bs):2d} [{lbl:38s}] -> {bs!r}")

    print("\n  [3.2] Top 12 BigInt->Hex->ASCII sobre subcadenas de mascara (41/50/53/38/49/42):")
    for ratio, run, lbl, bs in ranked_bigint_sub[:12]:
        print(f"    {ratio*100:5.1f}% run={run:2d} len={len(bs):2d} [{lbl:38s}] -> {bs!r}")

    print("\n  [3.3] Top 6 (M) y Top 6 (D*M) col_sums vs msl_bytes ('matrixsumlist', 13B):")
    for ratio, lo, run, lbl, bs in [t for t in ranked_msl_ops if ":M:" in t[3]][:6]:
        print(f"    {ratio*100:5.1f}% lo={lo:2d} run={run:2d} [{lbl:38s}] -> {bs!r}")
    for ratio, lo, run, lbl, bs in [t for t in ranked_msl_ops if ":D*M:" in t[3]][:6]:
        print(f"    {ratio*100:5.1f}% lo={lo:2d} run={run:2d} [{lbl:38s}] -> {bs!r}")

    print("\n  [3.4] Top 10 productos matriciales (M @ ABBA1.T) mod 2:")
    for ratio, run, lbl, bs in ranked_mat_prod[:10]:
        print(f"    {ratio*100:5.1f}% run={run:2d} len={len(bs):2d} [{lbl:38s}] -> {bs!r}")


def section4_oracle(
    str_cands: set[str], byte_cands: set[bytes], primary_cands: set[str]
) -> tuple[int, int, int, int, float]:
    """[4] Construye pool determinista acotado y evalua en Oraculo AES y SECP256K1."""
    print("\n" + "=" * 88)
    print("=== [4] VERIFICACION CRIPTOGRAFICA EN ORACULO AES (gsmg_oracle.py) ===")
    print("=" * 88)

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
    print("Hola jahm1997!")
    soup = load_soup()
    dbbi_masks = compute_dbbi_masks(soup["dbbi"])
    G14, sp196 = section0_controls(soup, dbbi_masks)

    str_cands: set[str] = set()
    byte_cands: set[bytes] = set()
    primary_cands: set[str] = set()

    mats = section1_gauss_and_offdiag(G14, dbbi_masks, str_cands, byte_cands, primary_cands)
    section2_bijective_coupling(soup, G14, sp196, dbbi_masks, str_cands, byte_cands, primary_cands)
    section3_zero_restitution_and_msl(soup, mats, str_cands, byte_cands, primary_cands)
    n_pws, n_evals, hits, secp_hits, dt_eval = section4_oracle(str_cands, byte_cands, primary_cands)

    print("\n" + "=" * 88)
    print(
        f"EXP 584 FINALIZADO en {time.time() - t0:.2f}s | Passphrases={n_pws} "
        f"| Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={hits} | SECP_Hits={secp_hits}"
    )
    print("=" * 88)


if __name__ == "__main__":
    main()
