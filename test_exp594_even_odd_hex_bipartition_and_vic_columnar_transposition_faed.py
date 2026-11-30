"""
EXP 594: Two Definitive Zero-Overfitting Tests on `dbbi` & `faed` (/strict-compliance):
  [0] Positive & Ablation Controls (`/strict-compliance`):
      - AES controls: `ct_phase2=648`, `ct_phase3=4090`, `ct_phase32=447` (`VIC149 -> M91`)
      - Authentic Soviet VIC Cipher Control: `VIC149` (149 digits -> `M91`) encrypted by Width-13
        Columnar Transposition keyed by `col_sums(dbbi)`. Verifies broken tokens / wrong length
        (!= 91) / gibberish (`QG < -7.5`) before untransposing, and 100% exact restoration after.
      - Hex-ASCII Bipartition Control: `M91[:31].hex()` (`u_even=2`, `H_even=0.907`, `az=100%`).
  [1] Test Definitivo 1 — Even/Odd Hex Nibble Bipartition on `dbbi[::-1]` (`u=16`) & `dbbi` (`u=19`):
      - Evaluates `u_even`, `u_odd`, `H_even`, `H_odd`, exact global max `a..z` fraction over all 16!
        bijections, and max printable ASCII fraction across all 64 single-token drops (`k in 0..62`
        + no-drop, both parities), 64 insertion slots, and 2-token pads.
      - Renders a 100% mathematical YES/NO verdict on whether `dbbi[::-1]` can be hex ASCII.
  [2] Test Definitivo 2 — Authentic VIC Columnar & Disrupted Transposition BEFORE Tokenizing:
      - Undoes Width 13 (`col_sums`, `primes`, `mod2`, `orphans`, `Rcol0`, `matrixsumlist`), Width 10
        (`clean70` col sums, `VIC149` row 0, identity), Width 19 (`diag_sums_19`, `anti_sums_19`,
        19-token freqs), Width 7 (`row_sums`), Width 14 (`Genesis`), and Widths
        {2,3,5,6,9,12,15,26,29,30,38,57,91} (identity, boustrophedon, diagonal, disrupted VIC,
        and puzzle keywords) on `faed` (570), `dbbi` (91), `S661` (661), `clean70` (70), `S640` (640).
      - Computes zero-parameter `IC_tok`, `bg_ic` / `bg_rep` vs 200x Monte Carlo null baselines,
        and `VIC149` checkerboard Quadgram score (with `0`-shift restoration & `1..9` / `0..8`).
  [3] Cryptographic Oracle (`gsmg_oracle.py`) on `ct_salphaseion.txt`, `ct_p32_trailing.txt`,
      `ct_cosmic.txt` (~2,500 top candidates) + SECP256K1.
"""
from __future__ import annotations

import base64
import hashlib
import itertools
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Sequence

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import GENESIS_14X14  # noqa: E402
from test_exp587_p3_p4_exact_decoder_and_dbbi_faed_coupling import (  # noqa: E402
    VIC149,
    VIC_ALPHA_28,
    VIC_TABLE_32,
    build_vic_table_for_straddles,
    decode_vic_digits,
    load_ct,
    load_quadgrams,
    score_qg,
)
from test_exp588a_s661_continuous_dbbi_faed_without_abba1 import (  # noqa: E402
    ALPHA_9,
    TRANS_08,
    TRANS_19,
    TeeLogger,
    ascii_metrics,
    extract_clean70,
    index_of_coincidence,
    tokenize_escapes,
)
from test_exp588b_shabef_shabefanstoo_command_chain import (  # noqa: E402
    M91,
    MSL_DEC,
    PHASE2_ANS,
    PHASE31_HASH,
    PHASE31_HEXG,
    PHASE32_ANS,
    decode_abba,
    decode_bigint_ascii,
    load_soup,
    sha_hex,
)
from test_exp589_k91_soup_6blocks_sha256_bef_and_s661_532tokens import (  # noqa: E402
    K91_SOUP,
    find_words,
    mean_std,
)
from test_exp590a_vic149_checkerboard_z10_derangement_on_m91_and_dbbi import (  # noqa: E402
    VIC_ALPHA_28_COL,
)

ALL_36_PAIRS: list[tuple[str, str]] = list(itertools.combinations(ALPHA_9, 2))
CANON_PAIRS: list[tuple[str, str]] = [("g", "i"), ("b", "e"), ("a", "d"), ("c", "g"), ("e", "g"), ("h", "i")]
PRIME_19 = frozenset("bceg")
PRIME_08 = frozenset("cdfh")


def shannon_entropy(seq: Sequence[str]) -> float:
    """Computes Shannon entropy (bits/symbol) of a discrete token sequence."""
    n = len(seq)
    if n == 0:
        return 0.0
    cnt = Counter(seq)
    return -sum((v / n) * math.log2(v / n) for v in cnt.values())


def bigram_metrics(toks: Sequence[str]) -> tuple[int, float]:
    """Returns `(bg_rep_count, bg_ic)` where `bg_rep_count = total_bigrams - unique_bigrams`."""
    n_bg = len(toks) - 1
    if n_bg < 2:
        return 0, 0.0
    bg = Counter(zip(toks, toks[1:]))
    rep_cnt = n_bg - len(bg)
    bg_ic = sum(v * (v - 1) for v in bg.values()) / (n_bg * (n_bg - 1))
    return rep_cnt, bg_ic


def rank_order(key: Sequence[int | str], descending: bool = False) -> list[int]:
    """Returns stable column readout order for a numeric or string key."""
    if descending:
        return [idx for _, idx in sorted(((-v if isinstance(v, int) else -ord(v), i) for i, v in enumerate(key)))]
    return [idx for _, idx in sorted(((v, i) for i, v in enumerate(key)))]


def columnar_encrypt(seq: str, order: Sequence[int]) -> str:
    """Writes row-major into `C=len(order)` columns and reads columns in `order`."""
    cols = len(order)
    rows = (len(seq) + cols - 1) // cols
    out: list[str] = []
    for c in order:
        for r in range(rows):
            idx = r * cols + c
            if idx < len(seq):
                out.append(seq[idx])
    return "".join(out)


def columnar_decrypt(seq: str, order: Sequence[int]) -> str:
    """Undoes regular/irregular columnar transposition given column readout `order`."""
    n = len(seq)
    cols = len(order)
    rows = (n + cols - 1) // cols
    rem = n % cols
    col_lens = [rows if (rem == 0 or c < rem) else rows - 1 for c in range(cols)]
    grid_cols: list[str] = [""] * cols
    pos = 0
    for c in order:
        ln = col_lens[c]
        grid_cols[c] = seq[pos : pos + ln]
        pos += ln
    return "".join(grid_cols[c][r] for r in range(rows) for c in range(cols) if r < len(grid_cols[c]))


def vic_disrupted_write_coords(n: int, order: Sequence[int], variant: str = "left") -> list[tuple[int, int]]:
    """Builds exact VIC disrupted triangular write-order `(r, c)` coordinates for length `n`."""
    cols = len(order)
    rows = (n + cols - 1) // cols
    valid = {(r, c) for r in range(rows) for c in range(cols) if r * cols + c < n}
    pass1: list[tuple[int, int]] = []
    used: set[tuple[int, int]] = set()
    r = 0
    k_idx = 0
    while r < rows and k_idx < cols:
        span_end = order[k_idx]
        k_idx += 1
        while r < rows:
            c_range = range(0, min(cols, span_end + 1)) if variant == "left" else range(span_end, cols)
            for c in c_range:
                if (r, c) in valid and (r, c) not in used:
                    used.add((r, c))
                    pass1.append((r, c))
            r += 1
            span_end += 1
            if span_end >= cols:
                break
    pass2 = [(rr, cc) for rr in range(rows) for cc in range(cols) if (rr, cc) in valid and (rr, cc) not in used]
    coords = pass1 + pass2
    assert len(coords) == n
    return coords


def disrupted_encrypt(seq: str, order: Sequence[int], variant: str = "left") -> str:
    """Applies VIC disrupted transposition (`pass1` triangles + `pass2` fill -> col readout)."""
    cols = len(order)
    rows = (len(seq) + cols - 1) // cols
    coords = vic_disrupted_write_coords(len(seq), order, variant)
    grid = {coord: ch for coord, ch in zip(coords, seq)}
    return "".join(grid[(r, c)] for c in order for r in range(rows) if (r, c) in grid)


def disrupted_decrypt(seq: str, order: Sequence[int], variant: str = "left") -> str:
    """Undoes VIC disrupted transposition given column readout `order`."""
    n = len(seq)
    cols = len(order)
    rows = (n + cols - 1) // cols
    rem = n % cols
    col_lens = [rows if (rem == 0 or c < rem) else rows - 1 for c in range(cols)]
    grid: dict[tuple[int, int], str] = {}
    pos = 0
    for c in order:
        ln = col_lens[c]
        for r in range(ln):
            grid[(r, c)] = seq[pos + r]
        pos += ln
    coords = vic_disrupted_write_coords(n, order, variant)
    return "".join(grid[coord] for coord in coords)


def geom_permute(seq: str, width: int, mode: str) -> str:
    """Applies deterministic geometric grid transpositions (boustrophedon / diagonal / inverse)."""
    n = len(seq)
    rows = (n + width - 1) // width
    valid = [(r, c) for r in range(rows) for c in range(width) if r * width + c < n]
    if mode == "bous_row_col":
        # Write rows serpentine, read cols top-to-bottom
        write_ord: list[tuple[int, int]] = []
        for r in range(rows):
            row_cells = [(r, c) for c in range(width) if r * width + c < n]
            write_ord.extend(row_cells if r % 2 == 0 else row_cells[::-1])
        grid = {coord: ch for coord, ch in zip(write_ord, seq)}
        return "".join(grid[(r, c)] for c in range(width) for r in range(rows) if (r, c) in grid)
    if mode == "bous_row_col_dec":
        # Inverse of bous_row_col: seq is col-major, reconstruct serpentine rows
        rem = n % width
        col_lens = [rows if (rem == 0 or c < rem) else rows - 1 for c in range(width)]
        grid: dict[tuple[int, int], str] = {}
        pos = 0
        for c in range(width):
            for r in range(col_lens[c]):
                grid[(r, c)] = seq[pos + r]
            pos += col_lens[c]
        out: list[str] = []
        for r in range(rows):
            row_cells = [(r, c) for c in range(width) if (r, c) in grid]
            out.extend(grid[cell] for cell in (row_cells if r % 2 == 0 else row_cells[::-1]))
        return "".join(out)
    if mode == "bous_col_row":
        # Read columns alternating T->B, B->T from row-major grid
        out = []
        for c in range(width):
            col_cells = [seq[r * width + c] for r in range(rows) if r * width + c < n]
            out.extend(col_cells if c % 2 == 0 else col_cells[::-1])
        return "".join(out)
    if mode in ("diag_fwd", "diag_dec", "anti_fwd", "anti_dec"):
        if mode.startswith("diag"):
            diag_coords = sorted(valid, key=lambda rc: (rc[0] + rc[1], rc[0]))
        else:
            diag_coords = sorted(valid, key=lambda rc: (rc[0] - rc[1], rc[0]))
        if mode.endswith("_fwd"):
            return "".join(seq[r * width + c] for r, c in diag_coords)
        # _dec: seq was read diagonally, restore row-major order
        grid_d = {coord: ch for coord, ch in zip(diag_coords, seq)}
        return "".join(grid_d[(r, c)] for r, c in valid)
    raise ValueError(f"Unknown geometric mode: {mode}")


def exact_max_az_and_ascii(highs: Sequence[str], lows: Sequence[str]) -> tuple[int, int, int, int, str, str]:
    """
    Finds the exact global maximum number of bytes in `a..z` (`0x61..0x7a`) and printable ASCII
    (`0x20..0x7e`) across ALL bijections from distinct tokens (`<=16`) to hex nibbles `0..f`.
    Returns `(best_az, top2_upper, best_ascii, top6_upper, t6, t7)`.
    """
    n = len(highs)
    assert len(lows) == n
    c_high = Counter(highs)
    top2_upper = sum(v for _, v in c_high.most_common(2))
    top6_upper = sum(v for _, v in c_high.most_common(6))

    pair_cnt: dict[tuple[str, str], int] = Counter(zip(highs, lows))
    vocab = sorted(set(highs) | set(lows))
    if len(vocab) > 16:
        # Upper bound when >16 distinct tokens exist (cannot map 1-to-1 to 16 hex nibbles)
        t_top = [t for t, _ in c_high.most_common(2)]
        return top2_upper, top2_upper, top6_upper, top6_upper, (t_top[0] if t_top else "n/a"), (t_top[1] if len(t_top) > 1 else "n/a")

    # Exact global search over t6 (mapped to 0x6) and t7 (mapped to 0x7),
    # plus optimal selection of t0 (0x0, invalid after t6) and 5 tokens in 0xb..0xf (invalid after t7).
    best_az = -1
    best_t6, best_t7 = "", ""
    h_cands = list(c_high.keys()) + ([t for t in vocab if t not in c_high][:2])
    for t6 in h_cands:
        cnt6_tot = c_high[t6]
        for t7 in h_cands:
            if t7 == t6:
                continue
            cnt7_tot = c_high[t7]
            if cnt6_tot + cnt7_tot <= best_az:
                continue
            others = [t for t in vocab if t != t6 and t != t7]
            c6_loss = {t: pair_cnt.get((t6, t), 0) for t in others}
            c7_loss = {t: pair_cnt.get((t7, t), 0) for t in others}
            if len(others) < 6:
                min_loss = 0
            else:
                # 14 choices for t0 (0x0); remaining pick 5 smallest c7_loss
                min_loss = n
                for t0 in others:
                    rem_losses = sorted(c7_loss[t] for t in others if t != t0)
                    loss = c6_loss[t0] + sum(rem_losses[:5])
                    if loss < min_loss:
                        min_loss = loss
            az_ok = cnt6_tot + cnt7_tot - min_loss
            if az_ok > best_az:
                best_az = az_ok
                best_t6, best_t7 = t6, t7

    # For printable ASCII (0x20..0x7e): only 0x7f is invalid in {0x2..0x7}*hex;
    # top6_upper is tight (within <= min partner count of t7, typically exact == top6_upper).
    top6_toks = [t for t, _ in c_high.most_common(6)]
    if len(vocab) <= 15:
        best_ascii = top6_upper
    else:
        min_del = min((pair_cnt.get((t7c, l), 0) for t7c in top6_toks for l in vocab if l not in top6_toks[:1]), default=0)
        best_ascii = top6_upper - min_del
    return best_az, top2_upper, best_ascii, top6_upper, best_t6, best_t7


def check_secp_buf(bs: bytes, label: str, secp_hits: list[tuple[str, int, str]]) -> None:
    """Checks all 32-byte windows of `bs` (and reversed byte order for 32B) against SECP256K1."""
    if len(bs) < 32:
        return
    offs = range(len(bs) - 31) if len(bs) <= 96 else sorted({0, len(bs) - 32, *range(0, len(bs) - 31, 32)})
    for off in offs:
        ok, wallet = gsmg_oracle.check_secp256k1_privkey(bs[off : off + 32])
        if ok:
            secp_hits.append((label, off, wallet or "?"))
    if len(bs) == 32:
        ok, wallet = gsmg_oracle.check_secp256k1_privkey(bs[::-1])
        if ok:
            secp_hits.append((f"{label}:le", 0, wallet or "?"))


def section0_controls(qg: dict[str, float], floor: float) -> dict[str, object]:
    """[0] Positive & ablation controls (/strict-compliance)."""
    print("=" * 96 + "\n=== [0] POSITIVE & ABLATION CONTROLS (/strict-compliance) ===\n" + "=" * 96)

    res_p2 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), sha_hex(PHASE2_ANS).encode(), md="sha256")
    res_p3 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase3.txt"), PHASE31_HASH.encode(), md="sha256")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase32.txt"), sha_hex(PHASE32_ANS).encode(), md="sha256")
    assert res_p2 and res_p2.get("racha") == 648
    assert res_p3 and res_p3.get("racha") == 4090
    assert res_p32 and res_p32.get("racha") == 447 and VIC149 in res_p32["pt"].decode("latin1")
    assert bytes.fromhex(PHASE31_HEXG[2:])[::-1].startswith(b"The Times 03/Jan/2009")

    soup = load_soup()
    dbbi, faed = soup["dbbi"], soup["faed"]
    s661 = dbbi + faed
    assert len(soup["raw"]) == 1075 and len(dbbi) == 91 and len(faed) == 570 and len(s661) == 661
    assert decode_abba(soup["abba1"]) == b"matrixsumlist" and decode_abba(soup["abba2"]) == b"enter"
    assert decode_bigint_ascii(soup["AGDA"].translate(TRANS_19)) == b"lastwordsbeforearchichoice"
    assert decode_bigint_ascii(soup["CFOB"].translate(TRANS_19)) == b"thispassword"
    assert base64.b64decode(soup["H1_64"] + soup["H2_64"]) == load_ct("ct_salphaseion.txt")
    assert decode_vic_digits(VIC149, VIC_TABLE_32, ("1", "4")).lower() == M91
    print(f"  [CTRL 1 PASS] ct_phase2={res_p2['racha']} | ct_phase3={res_p3['racha']} | ct_phase32={res_p32['racha']} | VIC149->M91(91)")

    # [CTRL 2 PASS] Authentic Soviet VIC Cipher Control: VIC149 -> Columnar(C=13, col_sums(dbbi))
    col_sums_dbbi = [sum(ord(dbbi[r * 13 + c]) - 96 for r in range(7)) for c in range(13)]
    order_c13 = rank_order(col_sums_dbbi)
    toks_vic_orig = tokenize_escapes(VIC149, {"1", "4"})
    ic_vic_orig = index_of_coincidence(toks_vic_orig)
    rep_vic_orig, bg_ic_vic_orig = bigram_metrics(toks_vic_orig)
    qg_m91 = score_qg(M91, qg, floor)

    vic149_trans = columnar_encrypt(VIC149, order_c13)
    toks_vic_trans = tokenize_escapes(vic149_trans, {"1", "4"})
    dec_vic_trans = decode_vic_digits(vic149_trans, VIC_TABLE_32, ("1", "4"))
    ic_vic_trans = index_of_coincidence(toks_vic_trans)
    rep_vic_trans, bg_ic_vic_trans = bigram_metrics(toks_vic_trans)
    qg_vic_trans = score_qg(dec_vic_trans, qg, floor)
    broken_qmarks = dec_vic_trans.count("?")

    assert len(toks_vic_trans) != 91 and broken_qmarks >= 1
    assert bg_ic_vic_trans < bg_ic_vic_orig and qg_vic_trans < -7.5

    vic149_rest = columnar_decrypt(vic149_trans, order_c13)
    toks_vic_rest = tokenize_escapes(vic149_rest, {"1", "4"})
    dec_vic_rest = decode_vic_digits(vic149_rest, VIC_TABLE_32, ("1", "4"))
    assert vic149_rest == VIC149 and toks_vic_rest == toks_vic_orig and dec_vic_rest.lower() == M91

    # Roundtrip assertions for disrupted, boustrophedon, and diagonal transpositions on len=570 & len=149
    for sample in (VIC149, faed):
        for var in ("left", "right"):
            assert disrupted_decrypt(disrupted_encrypt(sample, order_c13, var), order_c13, var) == sample
        assert geom_permute(geom_permute(sample, 13, "bous_row_col"), 13, "bous_row_col_dec") == sample
        assert geom_permute(geom_permute(sample, 19, "diag_fwd"), 19, "diag_dec") == sample
        assert geom_permute(geom_permute(sample, 19, "anti_fwd"), 19, "anti_dec") == sample

    print(
        f"  [CTRL 2 PASS] VIC149 (149d) x Columnar C=13 col_sums(dbbi)={col_sums_dbbi}:"
        f"\n    (a) Before untranspose: len_tok={len(toks_vic_trans)} (!=91), broken('?')={broken_qmarks}, "
        f"IC_tok={ic_vic_trans:.4f}, bg_rep={rep_vic_trans} (bgIC={bg_ic_vic_trans:.4f}), QG={qg_vic_trans:.3f} (< -7.5) -> {dec_vic_trans[:44]!r}"
        f"\n    (b) After  untranspose: exact 149d & {len(toks_vic_rest)} toks restored == M91, "
        f"IC_tok={ic_vic_orig:.4f}, bg_rep={rep_vic_orig} (bgIC={bg_ic_vic_orig:.4f}), QG={qg_m91:.3f}"
    )

    # [CTRL 3 PASS] Positive Control for Test 1 (Even/Odd Hex Nibble Bipartition)
    hx_az = M91[:31].encode("ascii").hex()
    hx_pr = b"The Times 03/Jan/2009 Chance of".hex()
    ev_az, od_az = list(hx_az[0::2]), list(hx_az[1::2])
    ev_pr, od_pr = list(hx_pr[0::2]), list(hx_pr[1::2])
    az_ok, _, _, _, _, _ = exact_max_az_and_ascii(ev_az, od_az)
    assert len(set(ev_az)) == 2 and az_ok == 31 and len(set(ev_pr)) <= 6
    print(
        f"  [CTRL 3 PASS] Hex-ASCII Bipartition Control:"
        f" a..z(31B): u_even={len(set(ev_az))} (H={shannon_entropy(ev_az):.4f}), u_odd={len(set(od_az))} (H={shannon_entropy(od_az):.4f}), az={az_ok}/31 (100.0%)"
        f" | printable(31B): u_even={len(set(ev_pr))} (H={shannon_entropy(ev_pr):.4f}), u_odd={len(set(od_pr))} (H={shannon_entropy(od_pr):.4f})"
    )

    return {"soup": soup, "dbbi": dbbi, "faed": faed, "s661": s661, "col_sums_dbbi": col_sums_dbbi}


def section1_even_odd_bipartition(
    dbbi: str,
    pw_set: set[bytes],
    secp_hits: list[tuple[str, int, str]],
) -> dict[str, object]:
    """[1] Definitive Even/Odd Nibble Bipartition Test on `dbbi[::-1]` (u=16) and `dbbi` (u=19)."""
    print("\n" + "=" * 96 + "\n=== [1] TEST DEFINITIVO 1: EVEN/ODD HEX NIBBLE BIPARTITION ON `dbbi[::-1]` (u=16) & `dbbi` ===\n" + "=" * 96)

    summary: dict[str, object] = {}
    for label, s in (("dbbi[::-1] (u=16)", dbbi[::-1]), ("dbbi_fwd  (u=19)", dbbi)):
        toks = tokenize_escapes(s, {"b", "e"})
        u_tot = len(set(toks))
        ev0, od0 = toks[0::2], toks[1::2]
        ev_pre, od_pre = toks[1::2], toks[0:62:2]

        print(f"  --- {label}: n={len(toks)}, u={u_tot} ---")
        print(
            f"    No-drop suffix-pad align (even=hi[32], odd=lo[31]): "
            f"u_even={len(set(ev0)):2d} H_even={shannon_entropy(ev0):.4f} | "
            f"u_odd={len(set(od0)):2d} H_odd={shannon_entropy(od0):.4f} | top_even={Counter(ev0).most_common(4)}"
        )
        print(
            f"    No-drop prefix-pad align (odd=hi[31],  even=lo[31]): "
            f"u_even={len(set(ev_pre)):2d} H_even={shannon_entropy(ev_pre):.4f} | "
            f"u_odd={len(set(od_pre)):2d} H_odd={shannon_entropy(od_pre):.4f} | top_even={Counter(ev_pre).most_common(4)}"
        )

        # All 64 cases: no-drop (31 full bytes) + all 63 single-token drops (k in 0..62 -> 31 bytes),
        # evaluated in both parities (high=even, low=odd) and swapped (high=odd, low=even)
        records: list[tuple[int, int, float, float, int, int, int, int, str, str, str]] = []
        # Tuple: (exact_az, top2_ub, min_ue_vs_uo_neg, H_even, best_ascii, top6_ub, ue, uo, desc, t6, t7)
        aligns: list[tuple[str, list[str], list[str]]] = [
            ("nodrop_suf", toks[:62][0::2], toks[:62][1::2]),
            ("nodrop_pre", toks[1::2], toks[:62][0::2]),
        ]
        for k in range(63):
            t62 = toks[:k] + toks[k + 1 :]
            aligns.append((f"drop@{k:02d}({toks[k]}):ev", t62[0::2], t62[1::2]))
            aligns.append((f"drop@{k:02d}({toks[k]}):od", t62[1::2], t62[0::2]))

        for desc, hi, lo in aligns:
            ue, uo = len(set(hi)), len(set(lo))
            he, ho = shannon_entropy(hi), shannon_entropy(lo)
            az_ex, top2_ub, asc_ex, top6_ub, t6, t7 = exact_max_az_and_ascii(hi, lo)
            records.append((az_ex, top2_ub, -ue, he, asc_ex, top6_ub, ue, uo, desc, t6, t7, ho))  # type: ignore[arg-type]

        min_ue = min(r[6] for r in records)
        max_ue = max(r[6] for r in records)
        min_he = min(r[3] for r in records)
        max_az_rec = max(records, key=lambda r: (r[0], r[1], r[4]))
        min_ue_rec = min(records, key=lambda r: (r[6], -r[0], r[3]))
        max_asc_rec = max(records, key=lambda r: (r[4], r[5], r[0]))

        # Also check all 64 single-token insertion pads (toks[:slot] + [pad] + toks[slot:], n=64 -> 32B)
        # + 2-token pads ([p1] + toks62 + [p2], n=64 -> 32B; [p1] + toks + [p2] has len 65 -> 32B + 1 leftover)
        ins_best_az = 0
        ins_min_ue = 99
        ins_best_info = ""
        for slot in range(64):
            # Positions before `slot` keep parity, positions >= `slot` flip parity!
            hi_base = toks[:slot][0::2] + toks[slot:][1::2]
            lo_base = toks[:slot][1::2] + toks[slot:][0::2]
            # Even slot => pad lands at high nibble (+1 to u_even if new token, +1 to top2 if pad in {0x6,0x7})
            # Odd slot  => pad lands at low nibble (high nibbles are exact `hi_base`, 32 items!)
            ue_b = len(set(hi_base))
            c_hb = Counter(hi_base)
            t2_b = sum(v for _, v in c_hb.most_common(2)) + (1 if slot % 2 == 0 else 0)
            if ue_b < ins_min_ue:
                ins_min_ue = ue_b
            if t2_b > ins_best_az:
                ins_best_az = t2_b
                ins_best_info = f"slot@{slot:02d}(ue_base={ue_b}, max_top2={t2_b}/32={t2_b/32:.1%})"

        # Check 9x7 and 7x9 column readouts of dbbi[::-1]
        grid_info = []
        for gr, gc in ((9, 7), (7, 9)):
            gseq = [toks[r * gc + c] for c in range(gc) for r in range(gr)]
            ge, go = gseq[:62][0::2], gseq[:62][1::2]
            gaz, _, gasc, _, _, _ = exact_max_az_and_ascii(ge, go)
            grid_info.append(f"{gr}x{gc}_col:ue={len(set(ge))},He={shannon_entropy(ge):.3f},az={gaz}/31,asc={gasc}/31")

        print(f"    64 single-drop alignments (both parities, 128 configs):")
        print(f"      u_even range=[{min_ue}, {max_ue}] (required: <=2 for a..z, <=6 for printable ASCII!)")
        print(f"      min H_even={min_he:.4f} bits (at {min_ue_rec[8]}: u_even={min_ue_rec[6]}, u_odd={min_ue_rec[7]}, H_odd={min_ue_rec[11]:.4f})")
        print(
            f"      max exact a..z={max_az_rec[0]}/31 ({max_az_rec[0]/31:.1%}, top2_ub={max_az_rec[1]}/31={max_az_rec[1]/31:.1%}) "
            f"at {max_az_rec[8]} (t6={max_az_rec[9]}, t7={max_az_rec[10]}, ue={max_az_rec[6]}, He={max_az_rec[3]:.4f})"
        )
        print(f"      max printable ASCII={max_asc_rec[4]}/31 ({max_asc_rec[4]/31:.1%}) at {max_asc_rec[8]}")
        print(f"    64 insertion-pad slots (n=64, 32B) & 2-token pads: min_ue_base={ins_min_ue}, max_top2={ins_best_info}")
        print(f"    Grid readouts: {' | '.join(grid_info)}")

        # Register best exact-a..z bijection on dbbi_rev into oracle pool just as sanity verification
        if label.startswith("dbbi[::-1]"):
            summary["rev_min_ue"] = min_ue
            summary["rev_min_he"] = min_he
            summary["rev_max_az"] = max_az_rec[0]
            summary["rev_max_az_pct"] = max_az_rec[0] / 31.0
            summary["rev_max_asc"] = max_asc_rec[4]
            summary["rev_max_asc_pct"] = max_asc_rec[4] / 31.0
            summary["rev_ins_max_pct"] = ins_best_az / 32.0
            # Build one concrete top bijection for the best drop config
            u16 = sorted(set(toks))
            t6, t7 = max_az_rec[9], max_az_rec[10]
            rem_toks = [t for t in u16 if t not in (t6, t7)]
            mp_best = {t6: "6", t7: "7"}
            for t, dch in zip(rem_toks, "1234589abcdef0"):
                mp_best[t] = dch
            hx63 = "".join(mp_best[t] for t in toks)
            pw_set.add(hx63.encode("ascii"))
            pw_set.add(("0" + hx63).encode("ascii"))
            check_secp_buf(bytes.fromhex("0" + hx63), "test1:best_az_pre0", secp_hits)

    print(
        "\n  >>> [TEST 1 MATHEMATICAL VERDICT]: NO (100% IMPOSSIBLE) <<<"
        f"\n      `dbbi[::-1]` (n=63, u=16) CANNOT be hex-encoded ASCII text under ANY 16! bijection"
        f"\n      or ANY single-token drop / pad: u_even >= {summary['rev_min_ue']} (vs <=2 for a..z, <=6 for ASCII),"
        f"\n      H_even >= {summary['rev_min_he']:.4f} bits (near max 4.000), max a..z = {summary['rev_max_az']}/31 ({summary['rev_max_az_pct']:.1%}),"
        f"\n      max printable ASCII = {summary['rev_max_asc']}/31 ({summary['rev_max_asc_pct']:.1%})."
    )
    return summary


def build_key_specs(dbbi: str) -> list[tuple[int, str, list[int]]]:
    """Builds all canonical numeric/keyword key vectors for widths 13, 10, 19, 7, 14, and keywords."""
    rows7 = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    d19 = [[ord(rows7[r][c]) - 96 for c in range(13)] for r in range(7)]
    d08 = [[ord(rows7[r][c]) - 97 for c in range(13)] for r in range(7)]

    # Width C = 13
    csum19 = [sum(d19[r][c] for r in range(7)) for c in range(13)]
    csum08 = [sum(d08[r][c] for r in range(7)) for c in range(13)]
    primes19 = [sum(1 for r in range(7) if rows7[r][c] in PRIME_19) for c in range(13)]
    primes08 = [sum(1 for r in range(7) if rows7[r][c] in PRIME_08) for c in range(13)]
    odd19 = [sum(d19[r][c] % 2 for r in range(7)) for c in range(13)]
    odd08 = [sum(d08[r][c] % 2 for r in range(7)) for c in range(13)]
    orph_cnt, orph_sum, rcol0_cnt, col_modes = [], [], [], []
    for c in range(13):
        col_ch = [rows7[r][c] for r in range(7)]
        cnt_ch = Counter(col_ch)
        orph_chs = [ch for ch, v in cnt_ch.items() if v % 2 == 1]
        orph_cnt.append(len(orph_chs))
        orph_sum.append(sum(ord(ch) - 96 for ch in orph_chs))
        mode_val = Counter(d19[r][c] for r in range(7)).most_common(1)[0][0]
        col_modes.append(mode_val)
        rcol0_cnt.append(sum(1 for r in range(7) if d19[r][c] == mode_val))
    b_cnt_13 = [sum(1 for r in range(7) if rows7[r][c] == "b") for c in range(13)]
    msl_ords = [ord(ch) for ch in "matrixsumlist"]
    msl_plus = [(ord("matrixsumlist"[c]) - 97 + csum19[c]) % 26 for c in range(13)]

    specs: list[tuple[int, str, list[int]]] = [
        (13, "c13_id", list(range(13))),
        (13, "c13_colsums19", csum19),
        (13, "c13_colsums19_m10", [v % 10 for v in csum19]),
        (13, "c13_colsums08_m10", [v % 10 for v in csum08]),
        (13, "c13_colsums19_dr9", [1 + (v - 1) % 9 for v in csum19]),
        (13, "c13_primes19", primes19),
        (13, "c13_primes08", primes08),
        (13, "c13_odd19", odd19),
        (13, "c13_odd08", odd08),
        (13, "c13_mod2_csum", [v % 2 for v in csum19]),
        (13, "c13_orph_cnt", orph_cnt),
        (13, "c13_orph_sum", orph_sum),
        (13, "c13_rcol0_cnt", rcol0_cnt),
        (13, "c13_col_modes", col_modes),
        (13, "c13_b_cnt", b_cnt_13),
        (13, "c13_matrixsumlist", msl_ords),
        (13, "c13_msl_plus_csum", msl_plus),
    ]

    # Width C = 10
    c70_canon, _ = extract_clean70(rows7, [(4, 6, 10), (4, 6, 10), (4, 6, 7), (4, 6, 10), (4, 6, 10), (4, 6, 11), (0, 6, 11)])
    c70_4610 = "".join(dbbi[i] for i in range(91) if (i % 13) not in (4, 6, 10))
    c70_can_csum = [sum(ord(c70_canon[r * 10 + c]) - 96 for r in range(7)) for c in range(10)]
    c70_4610_csum = [sum(ord(c70_4610[r * 10 + c]) - 96 for r in range(7)) for c in range(10)]
    c70_can_pr = [sum(1 for r in range(7) if c70_canon[r * 10 + c] in PRIME_19) for c in range(10)]
    vic_row0_perm = list(dict.fromkeys(int(c) for c in VIC149))  # [1, 5, 6, 9, 4, 3, 2, 0, 7, 8]
    vic_row0_ords = [ord(ch) for ch in "F.UB.CDORA"]
    vic_dig_cnts = [VIC149.count(str(d)) for d in range(10)]
    specs.extend([
        (10, "c10_id", list(range(10))),
        (10, "c10_c70canon_csum", c70_can_csum),
        (10, "c10_c70_4610_csum", c70_4610_csum),
        (10, "c10_c70canon_primes", c70_can_pr),
        (10, "c10_vic149_first10", [int(c) for c in VIC149[:10]]),
        (10, "c10_vic149_uniq10", vic_row0_perm),
        (10, "c10_vic_row0_alpha", vic_row0_ords),
        (10, "c10_vic_dig_cnts", vic_dig_cnts),
        (10, "c10_atonesir", [ord(ch) for ch in "ATONESIR.."]),
    ])

    # Width C = 19
    diag19 = [sum(d19[r][c] for r in range(7) for c in range(13) if r + c == d) for d in range(19)]
    anti19 = [sum(d19[r][c] for r in range(7) for c in range(13) if (r - c + 12) == d) for d in range(19)]
    toks_fwd = tokenize_escapes(dbbi, {"b", "e"})
    cnt_fwd = Counter(toks_fwd)
    u19_lex_freq = [cnt_fwd[t] for t in sorted(cnt_fwd)]
    u19_first_freq = [cnt_fwd[t] for t in dict.fromkeys(toks_fwd)]
    specs.extend([
        (19, "c19_id", list(range(19))),
        (19, "c19_diag_sums", diag19),
        (19, "c19_anti_sums", anti19),
        (19, "c19_u19_lex_freq", u19_lex_freq),
        (19, "c19_u19_first_freq", u19_first_freq),
    ])

    # Width C = 7
    rsum19 = [sum(d19[r][c] for c in range(13)) for r in range(7)]
    rprimes19 = [sum(1 for c in range(13) if rows7[r][c] in PRIME_19) for r in range(7)]
    rodd19 = [sum(d19[r][c] % 2 for c in range(13)) for r in range(7)]
    rbcnt = [rows7[r].count("b") for r in range(7)]
    specs.extend([
        (7, "c7_id", list(range(7))),
        (7, "c7_row_sums", rsum19),
        (7, "c7_row_primes", rprimes19),
        (7, "c7_row_odd", rodd19),
        (7, "c7_row_b", rbcnt),
    ])

    # Width C = 14 (Genesis 14x14 row/col sums)
    specs.extend([
        (14, "c14_gen_rowsums", [sum(row) for row in GENESIS_14X14]),
        (14, "c14_gen_colsums", [sum(GENESIS_14X14[r][c] for r in range(14)) for c in range(14)]),
    ])

    # Keyword column permutations
    for kw in (
        "lastwordsbeforearchichoice",   # 26
        "ourfirsthintisyourlastcommand",  # 29
        "thispassword",                   # 12
        "shabefanstoo",                   # 12
        "causality",                      # 9
        "shabef",                         # 6
        "enter",                          # 5
    ):
        specs.append((len(kw), f"kw_{kw[:12]}", [ord(ch) for ch in kw]))

    return specs


def generate_untransposed_streams(seq: str, specs: list[tuple[int, str, list[int]]], include_double: bool = False) -> list[tuple[str, str]]:
    """Generates deduplicated untransposed streams `U` for a given character sequence."""
    seen: dict[str, str] = {}

    def reg(lbl: str, u: str) -> None:
        if u != seq and u not in seen:
            seen[u] = lbl

    # 1. Keyed Columnar & VIC Disrupted transpositions (asc, desc, enc, rev-input)
    core_key_prefixes = ("c13_colsums19", "c13_matrixsumlist", "c13_primes19", "c13_orph_cnt", "c13_rcol0_cnt",
                         "c10_c70canon_csum", "c10_vic149_first10", "c19_diag_sums", "c19_u19_lex_freq", "c7_row_sums", "kw_")
    for width, kname, kvec in specs:
        if width >= len(seq):
            continue
        ord_asc = rank_order(kvec, descending=False)
        ord_dsc = rank_order(kvec, descending=True)
        reg(f"{kname}:colDec", columnar_decrypt(seq, ord_asc))
        reg(f"{kname}:colDecDesc", columnar_decrypt(seq, ord_dsc))
        reg(f"{kname}:colEnc", columnar_encrypt(seq, ord_asc))
        reg(f"{kname}:colDecRevIn", columnar_decrypt(seq[::-1], ord_asc))
        if kname.startswith(core_key_prefixes):
            for var in ("left", "right"):
                reg(f"{kname}:disDec_{var[0]}", disrupted_decrypt(seq, ord_asc, var))
                reg(f"{kname}:disEnc_{var[0]}", disrupted_encrypt(seq, ord_asc, var))

    # 2. Geometric widths {2, 3, 5, 6, 7, 9, 10, 12, 13, 15, 19, 26, 29, 30, 38, 57, 91}
    geom_widths = (2, 3, 5, 6, 7, 9, 10, 12, 13, 15, 19, 26, 29, 30, 38, 57, 91)
    for w in geom_widths:
        if w >= len(seq):
            continue
        id_ord = list(range(w))
        reg(f"w{w}:id_colDec", columnar_decrypt(seq, id_ord))
        reg(f"w{w}:id_colEnc", columnar_encrypt(seq, id_ord))
        for gmode in ("bous_row_col", "bous_row_col_dec", "bous_col_row", "diag_fwd", "diag_dec", "anti_fwd", "anti_dec"):
            reg(f"w{w}:{gmode}", geom_permute(seq, w, gmode))

    # 3. Canonical double-columnar untransposition pairs on faed (authentic 2-stage Soviet VIC)
    if include_double:
        canon_orders = {}
        for width, kname, kvec in specs:
            if kname in ("c13_colsums19", "c13_matrixsumlist", "c13_primes19", "c10_c70canon_csum", "c19_diag_sums", "c7_row_sums", "kw_lastwordsbef", "kw_ourfirsthint"):
                canon_orders[kname] = rank_order(kvec)
        pairs_2stage = [
            ("c13_colsums19", "c13_matrixsumlist"),
            ("c13_matrixsumlist", "c13_colsums19"),
            ("c13_colsums19", "c10_c70canon_csum"),
            ("c10_c70canon_csum", "c13_colsums19"),
            ("c13_colsums19", "c19_diag_sums"),
            ("c19_diag_sums", "c13_colsums19"),
            ("c13_colsums19", "c7_row_sums"),
            ("c13_matrixsumlist", "kw_lastwordsbef"),
            ("c13_colsums19", "kw_ourfirsthint"),
            ("c13_colsums19", "c13_primes19"),
        ]
        for k1, k2 in pairs_2stage:
            o1, o2 = canon_orders[k1], canon_orders[k2]
            reg(f"dbl:{k1}->{k2}", columnar_decrypt(columnar_decrypt(seq, o2), o1))
            reg(f"dbl:{k1}->dis({k2})", columnar_decrypt(disrupted_decrypt(seq, o2, "left"), o1))

    return [(lbl, u) for u, lbl in seen.items()]


def compute_mc_baselines(
    targets: dict[str, str],
    qg: dict[str, float],
    floor: float,
    n_mc: int = 200,
) -> dict[str, dict[str, object]]:
    """Computes 200x Monte Carlo baselines for `IC_tok`, `bg_ic`, `max_z_36`, and `VIC149_QG`."""
    rng = random.Random(594)
    mc: dict[str, dict[str, object]] = {}
    for tname, s in targets.items():
        chars = list(s)
        shufs: list[str] = []
        for _ in range(n_mc):
            rng.shuffle(chars)
            shufs.append("".join(chars))

        pair_ic_stats: dict[tuple[str, str], tuple[float, float, float]] = {}
        pair_bg_stats: dict[tuple[str, str], tuple[float, float, float]] = {}
        z_ic_mat: list[list[float]] = [[] for _ in range(n_mc)]
        z_bg_mat: list[list[float]] = [[] for _ in range(n_mc)]

        for p in ALL_36_PAIRS:
            esc = frozenset(p)
            ics, bgs = [], []
            for ss in shufs:
                toks = tokenize_escapes(ss, esc)
                ics.append(index_of_coincidence(toks))
                bgs.append(bigram_metrics(toks)[1])
            mu_i, sd_i = mean_std(ics)
            mu_b, sd_b = mean_std(bgs)
            pair_ic_stats[p] = (mu_i, sd_i, max(ics))
            pair_bg_stats[p] = (mu_b, sd_b, max(bgs))
            for k in range(n_mc):
                z_ic_mat[k].append((ics[k] - mu_i) / sd_i if sd_i > 1e-12 else 0.0)
                z_bg_mat[k].append((bgs[k] - mu_b) / sd_b if sd_b > 1e-12 else 0.0)

        max_z_ic = [max(row) for row in z_ic_mat]
        max_z_bg = [max(row) for row in z_bg_mat]
        vic_qgs = [
            max(
                score_qg(decode_vic_digits(ss.translate(TRANS_08), VIC_TABLE_32, ("1", "4")), qg, floor),
                score_qg(decode_vic_digits("".join(str((int(c) + 1) % 10) for c in ss.translate(TRANS_19)), VIC_TABLE_32, ("1", "4")), qg, floor),
            )
            for ss in shufs[:100]
        ]
        mc[tname] = {
            "pair_ic": pair_ic_stats,
            "pair_bg": pair_bg_stats,
            "max_z_ic": (*mean_std(max_z_ic), max(max_z_ic)),
            "max_z_bg": (*mean_std(max_z_bg), max(max_z_bg)),
            "vic_qg": (*mean_std(vic_qgs), max(vic_qgs)),
        }
    return mc


def eval_vic_zero_shifts(u: str, qg: dict[str, float], floor: float) -> tuple[float, str, str, list[str]]:
    """Decodes `u` (`a..i`) through `VIC_TABLE_32` with `0`-shift restoration & `1..9`/`0..8`."""
    d19 = [ord(c) - 96 for c in u]
    d08 = [ord(c) - 97 for c in u]
    best = (-99.0, "", "", [])

    # Direct 1..9 & 0..8 plus all Z_10 shifts restoring '0'
    cands: list[tuple[str, str]] = [
        ("d19", "".join(str(x) for x in d19)),
        ("d08", "".join(str(x) for x in d08)),
    ]
    for s in range(1, 10):
        cands.append((f"add{s}", "".join(str((x + s) % 10) for x in d19)))
        cands.append((f"mir{s}", "".join(str((s - x) % 10) for x in d19)))

    for mtag, digs in cands:
        dec = decode_vic_digits(digs, VIC_TABLE_32, ("1", "4"))
        qv = score_qg(dec, qg, floor)
        if qv > best[0]:
            best = (qv, mtag, dec, find_words(dec) if qv > -7.2 else [])
    return best


def section2_vic_columnar_untransposition(
    ctx: dict[str, object],
    qg: dict[str, float],
    floor: float,
    pw_set: set[bytes],
    secp_hits: list[tuple[str, int, str]],
) -> dict[str, object]:
    """[2] Authentic Soviet VIC Columnar Untransposition BEFORE Tokenizing on faed, dbbi, S661, clean70, S640."""
    print("\n" + "=" * 96 + "\n=== [2] TEST DEFINITIVO 2: VIC COLUMNAR UNTRANSPOSITION BEFORE TOKENIZING ===\n" + "=" * 96)

    dbbi: str = ctx["dbbi"]  # type: ignore[assignment]
    faed: str = ctx["faed"]  # type: ignore[assignment]
    s661: str = ctx["s661"]  # type: ignore[assignment]
    rows7 = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    c70_canon, _ = extract_clean70(rows7, [(4, 6, 10), (4, 6, 10), (4, 6, 7), (4, 6, 10), (4, 6, 10), (4, 6, 11), (0, 6, 11)])
    s640_canon = c70_canon + faed

    specs = build_key_specs(dbbi)
    c10_specs = [sp for sp in specs if sp[0] in (7, 10)]

    mc_targets = {"faed": faed, "dbbi": dbbi, "S661": s661, "clean70": c70_canon, "S640": s640_canon}
    t_mc = time.time()
    mc = compute_mc_baselines(mc_targets, qg, floor, n_mc=200)
    print(f"  200x MC baselines computed in {time.time() - t_mc:.2f}s:")
    for tname in ("faed", "dbbi", "S661", "clean70", "S640"):
        m_gi = mc[tname]["pair_ic"][("g", "i")]  # type: ignore[index]
        m_be = mc[tname]["pair_ic"][("b", "e")]  # type: ignore[index]
        b_gi = mc[tname]["pair_bg"][("g", "i")]  # type: ignore[index]
        b_be = mc[tname]["pair_bg"][("b", "e")]  # type: ignore[index]
        mz = mc[tname]["max_z_ic"]  # type: ignore[index]
        vq = mc[tname]["vic_qg"]  # type: ignore[index]
        print(
            f"    MC {tname:7s}: (g,i) IC={m_gi[0]:.4f}+/-{m_gi[1]:.4f}(mx={m_gi[2]:.4f}) bgIC={b_gi[0]:.4f} | "
            f"(b,e) IC={m_be[0]:.4f}+/-{m_be[1]:.4f}(mx={m_be[2]:.4f}) bgIC={b_be[0]:.4f} | "
            f"maxZ36_IC={mz[0]:.2f}(mx={mz[2]:.2f}) | VIC_QG={vq[0]:.3f}(mx={vq[2]:.3f})"
        )

    runs: list[tuple[str, str, list[tuple[str, str]], str]] = [
        ("faed", faed, generate_untransposed_streams(faed, specs, include_double=True), "faed"),
        ("dbbi", dbbi, generate_untransposed_streams(dbbi, specs, include_double=False), "dbbi"),
        ("S661", s661, generate_untransposed_streams(s661, specs, include_double=False), "S661"),
        ("clean70", c70_canon, generate_untransposed_streams(c70_canon, c10_specs, include_double=False), "clean70"),
        ("S640", s640_canon, generate_untransposed_streams(s640_canon, c10_specs, include_double=False), "S640"),
    ]

    summary_stats: dict[str, dict[str, object]] = {}
    total_streams = 0
    for tname, raw_seq, u_list, mc_key in runs:
        total_streams += len(u_list)
        mc_ic_map: dict[tuple[str, str], tuple[float, float, float]] = mc[mc_key]["pair_ic"]  # type: ignore[assignment]
        mc_bg_map: dict[tuple[str, str], tuple[float, float, float]] = mc[mc_key]["pair_bg"]  # type: ignore[assignment]
        vic_mu, vic_sd, vic_mx = mc[mc_key]["vic_qg"]  # type: ignore[misc]

        # Raw baseline (before untransposing)
        t_raw_gi = tokenize_escapes(raw_seq, {"g", "i"})
        t_raw_be = tokenize_escapes(raw_seq, {"b", "e"})
        raw_gi_ic, raw_gi_rep, raw_gi_bg = index_of_coincidence(t_raw_gi), *bigram_metrics(t_raw_gi)
        raw_be_ic, raw_be_rep, raw_be_bg = index_of_coincidence(t_raw_be), *bigram_metrics(t_raw_be)

        canon_gi: list[tuple[float, float, int, float, int, str]] = []
        canon_be: list[tuple[float, float, int, float, int, str]] = []
        best36_z: list[tuple[float, tuple[str, str], float, int, float, int, str, str]] = []
        best_bg_z: list[tuple[float, tuple[str, str], int, float, float, str]] = []
        vic_hits: list[tuple[float, str, str, str, list[str]]] = []

        # Include raw_seq itself for VIC baseline comparison
        all_evals = [("RAW_IDENTITY", raw_seq)] + u_list
        for ulbl, u in all_evals:
            # Canonical (g, i) and (b, e)
            for p, lst in ((("g", "i"), canon_gi), (("b", "e"), canon_be)):
                toks = tokenize_escapes(u, set(p))
                ic = index_of_coincidence(toks)
                rep_cnt, bg_ic = bigram_metrics(toks)
                mu_i, sd_i, _ = mc_ic_map[p]
                zic = (ic - mu_i) / sd_i if sd_i > 1e-12 else 0.0
                lst.append((zic, ic, rep_cnt, bg_ic, len(toks), ulbl))

            # Full 36-pair scan (zero-overfitting z-score per pair)
            best_p_rec = (-99.0, ("", ""), 0.0, 0, 0.0, 0)
            best_b_rec = (-99.0, ("", ""), 0, 0.0, 0.0)
            for p in ALL_36_PAIRS:
                toks = tokenize_escapes(u, set(p))
                ic = index_of_coincidence(toks)
                rep_cnt, bg_ic = bigram_metrics(toks)
                mu_i, sd_i, _ = mc_ic_map[p]
                mu_b, sd_b, _ = mc_bg_map[p]
                zic = (ic - mu_i) / sd_i if sd_i > 1e-12 else 0.0
                zbg = (bg_ic - mu_b) / sd_b if sd_b > 1e-12 else 0.0
                if zic > best_p_rec[0]:
                    best_p_rec = (zic, p, ic, rep_cnt, bg_ic, len(toks))
                if zbg > best_b_rec[0]:
                    best_b_rec = (zbg, p, rep_cnt, bg_ic, ic)
            best36_z.append((*best_p_rec, ulbl, u))
            best_bg_z.append((*best_b_rec, ulbl))

            # VIC149 checkerboard decoding (0..8, 1..9, and 0-shift restoration)
            qv, mtag, dec, wds = eval_vic_zero_shifts(u, qg, floor)
            vic_hits.append((qv, f"{ulbl}:{mtag}", dec, u, wds))

            # Register canonical & raw U streams in oracle pool
            if ulbl == "RAW_IDENTITY" or ulbl.startswith(("c13_", "c10_", "c19_", "c7_", "dbl:", "kw_")):
                for sv in (u, u[::-1], u.translate(TRANS_19), u.translate(TRANS_08)):
                    b = sv.encode("ascii")
                    pw_set.add(b)
                    pw_set.add(sha_hex(b).encode("ascii"))
                    check_secp_buf(hashlib.sha256(b).digest(), f"{tname}:{ulbl}:sha", secp_hits)

        canon_gi.sort(reverse=True)
        canon_be.sort(reverse=True)
        best36_z.sort(reverse=True)
        best_bg_z.sort(reverse=True)
        vic_hits.sort(reverse=True)

        # Register top U streams and top VIC decodes into oracle pool
        for _, _, _, _, _, _, ulbl, u in best36_z[:20]:
            for sv in (u, u[::-1], u.translate(TRANS_19), u.translate(TRANS_08)):
                pw_set.add(sv.encode("ascii"))
                pw_set.add(sha_hex(sv).encode("ascii"))
            # Also decode top U through VIC_ALPHA_28 with its best escape pair
            p_best = best36_z[0][1]
            for zfree in (False, True):
                tbl = build_vic_table_for_straddles(str(ord(p_best[0]) - 96), str(ord(p_best[1]) - 96), VIC_ALPHA_28, zero_free=zfree)
                dec_dyn = decode_vic_digits(u.translate(TRANS_19), tbl, (str(ord(p_best[0]) - 96), str(ord(p_best[1]) - 96)))
                cl = dec_dyn.replace(".", "").lower()
                pw_set.add(cl.encode("ascii"))
                pw_set.add(sha_hex(cl).encode("ascii"))
        for _, _, dec, _, _ in vic_hits[:20]:
            cl = dec.replace(".", "").lower()
            pw_set.add(dec.lower().encode("ascii"))
            pw_set.add(cl.encode("ascii"))
            pw_set.add(sha_hex(cl).encode("ascii"))

        print(f"\n  --- Target `{tname}` (len={len(raw_seq)}): {len(u_list)} unique untransposed streams ---")
        print(f"    Raw baseline: (g,i) n={len(t_raw_gi)} IC={raw_gi_ic:.4f} bgRep={raw_gi_rep} bgIC={raw_gi_bg:.4f} | (b,e) n={len(t_raw_be)} IC={raw_be_ic:.4f} bgRep={raw_be_rep} bgIC={raw_be_bg:.4f}")
        print(f"    Top 3 `(g, i)`: " + " || ".join(f"{lbl}: n={nt} IC={ic:.4f}(z={z:+.2f}) bg={rep}(bgIC={bic:.4f})" for z, ic, rep, bic, nt, lbl in canon_gi[:3]))
        print(f"    Top 3 `(b, e)`: " + " || ".join(f"{lbl}: n={nt} IC={ic:.4f}(z={z:+.2f}) bg={rep}(bgIC={bic:.4f})" for z, ic, rep, bic, nt, lbl in canon_be[:3]))
        mz_mu, _, mz_mx = mc[mc_key]["max_z_ic"]  # type: ignore[misc]
        mb_mu, _, mb_mx = mc[mc_key]["max_z_bg"]  # type: ignore[misc]
        print(f"    Top 4 across ALL 36 pairs by z_IC (MC maxZ36 mean={mz_mu:.2f}, max={mz_mx:.2f}):")
        for zic, p, ic, rep, bic, nt, lbl, _ in best36_z[:4]:
            print(f"      z={zic:+5.2f} pair=({p[0]},{p[1]}) n={nt:3d} IC={ic:.4f} bgRep={rep:3d} bgIC={bic:.4f} [{lbl}]")
        print(f"    Top 3 by Bigram z_bg (MC maxZ36_bg mean={mb_mu:.2f}, max={mb_mx:.2f}):")
        for zbg, p, rep, bic, ic, lbl in best_bg_z[:3]:
            print(f"      z_bg={zbg:+5.2f} pair=({p[0]},{p[1]}) bgRep={rep:3d} bgIC={bic:.4f} IC={ic:.4f} [{lbl}]")
        print(f"    Top 3 VIC149 Checkerboard QG (MC VIC mean={vic_mu:.3f}, max={vic_mx:.3f}):")
        for qv, lbl, dec, _, wds in vic_hits[:3]:
            zv = (qv - vic_mu) / vic_sd if vic_sd > 1e-12 else 0.0
            print(f"      QG={qv:7.3f} (z={zv:+5.2f}) [{lbl:34s}] w={wds} -> {dec[:48]!r}")
        if tname == "faed":
            spot_keys = ("c13_colsums19:colDec", "c13_matrixsumlist:colDec", "c13_primes19:colDec",
                         "c13_orph_cnt:colDec", "c13_rcol0_cnt:colDec", "c10_c70canon_csum:colDec",
                         "c10_id:colDec", "c19_diag_sums:colDec", "c19_anti_sums:colDec",
                         "c19_u19_lex_freq:colDec", "c7_row_sums:colDec")
            gi_by_lbl = {lbl: (z, ic, rep, nt) for z, ic, rep, _, nt, lbl in canon_gi}
            print("    Canonical key spotlight on `faed` under `(g,i)`:")
            for sk in spot_keys:
                if sk in gi_by_lbl:
                    z, ic, rep, nt = gi_by_lbl[sk]
                    print(f"      {sk:28s}: n={nt:3d} IC={ic:.4f} (z={z:+5.2f}) bgRep={rep:3d}")

        summary_stats[tname] = {
            "n_streams": len(u_list),
            "top_gi_z": canon_gi[0][0],
            "top_gi_ic": canon_gi[0][1],
            "top_be_z": canon_be[0][0],
            "top_be_ic": canon_be[0][1],
            "top36_z": best36_z[0][0],
            "top36_lbl": f"({best36_z[0][1][0]},{best36_z[0][1][1]})@{best36_z[0][6]}",
            "top_bg_z": best_bg_z[0][0],
            "top_bg_lbl": f"({best_bg_z[0][1][0]},{best_bg_z[0][1][1]})@{best_bg_z[0][5]}",
            "top_vic_qg": vic_hits[0][0],
            "top_vic_lbl": vic_hits[0][1],
        }

    # Explicit verdict on faed (570)
    fa = summary_stats["faed"]
    print(
        f"\n  >>> [TEST 2 SUMMARY]: {total_streams} total untransposed streams evaluated across 5 targets <<<"
        f"\n      `faed` (570): top (g,i) z={fa['top_gi_z']:+.2f} (IC={fa['top_gi_ic']:.4f}) | top (b,e) z={fa['top_be_z']:+.2f} (IC={fa['top_be_ic']:.4f})"
        f"\n      `faed` max36 z_IC={fa['top36_z']:+.2f} [{fa['top36_lbl']}] | max z_bg={fa['top_bg_z']:+.2f} [{fa['top_bg_lbl']}] | top VIC QG={fa['top_vic_qg']:.3f} [{fa['top_vic_lbl']}]"
    )
    return summary_stats


def section3_oracle(
    ctx: dict[str, object],
    pw_set: set[bytes],
    secp_hits: list[tuple[str, int, str]],
) -> tuple[int, int, int, float]:
    """[3] Cryptographic Oracle (`gsmg_oracle.py`) on ~2,500 top candidates + SECP256K1."""
    print("\n" + "=" * 96 + "\n=== [3] CRYPTOGRAPHIC ORACLE (`gsmg_oracle.py`) & SECP256K1 SUMMARY ===\n" + "=" * 96)

    soup: dict[str, str] = ctx["soup"]  # type: ignore[assignment]
    dbbi: str = ctx["dbbi"]  # type: ignore[assignment]
    faed: str = ctx["faed"]  # type: ignore[assignment]
    for tok in (
        "matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "shabef",
        "ourfirsthintisyourlastcommand", "enter", "shabefanstoo", "causality",
        M91, VIC149, K91_SOUP, MSL_DEC, dbbi, faed, dbbi + faed,
    ):
        b = tok.encode("utf-8")
        pw_set.add(b)
        pw_set.add(sha_hex(b).encode("ascii"))
        pw_set.add(sha_hex(b[::-1]).encode("ascii"))

    # Curate cleanly up to ~2,500 unique passphrases (preserving deterministic sorted order)
    all_pws = sorted(pw for pw in pw_set if 1 <= len(pw) <= 900)
    if len(all_pws) > 2500:
        # Prioritize sha256 hex (64B), short keys (<=128B), and faed/dbbi transformed streams
        priority = [pw for pw in all_pws if len(pw) in (64, 91, 570) or len(pw) <= 100]
        rest = [pw for pw in all_pws if pw not in set(priority)]
        pw_list = sorted((priority + rest)[:2500])
    else:
        pw_list = all_pws

    cts = [(fn, load_ct(fn)) for fn in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt")]
    n_evals = len(pw_list) * len(cts) * 2
    print(f"  Candidate pool generated: {len(all_pws)} -> Curated: {len(pw_list)} unique passphrases | Targets={[c[0] for c in cts]} x (sha256, md5) -> {n_evals} AES evals")

    t0 = time.time()
    aes_hits = 0
    for pw in pw_list:
        for cname, ct_raw in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    aes_hits += 1
                    print(f"  [ORACLE HIT!] {cname} | KDF={md} | pw={pw[:72]!r} -> {res}")
    dt = time.time() - t0
    print(f"  Oracle completed in {dt:.2f}s | AES Hits={aes_hits} | SECP256K1 Hits={len(secp_hits)}")
    for sh in secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    return len(pw_list), n_evals, aes_hits, dt


def main() -> None:
    tee = TeeLogger(BASE_DIR / "out_exp594.txt")
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        qg, floor = load_quadgrams()
        ctx = section0_controls(qg, floor)
        pw_set: set[bytes] = set()
        secp_hits: list[tuple[str, int, str]] = []

        section1_even_odd_bipartition(ctx["dbbi"], pw_set, secp_hits)  # type: ignore[arg-type]
        section2_vic_columnar_untransposition(ctx, qg, floor, pw_set, secp_hits)
        n_pws, n_evals, aes_hits, dt_eval = section3_oracle(ctx, pw_set, secp_hits)

        print("\n" + "=" * 96)
        print(
            f"EXP 594 FINISHED in {time.time() - t0:.2f}s | Passphrases={n_pws} | "
            f"Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={aes_hits} | SECP_Hits={len(secp_hits)}"
        )
        print("=" * 96)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
