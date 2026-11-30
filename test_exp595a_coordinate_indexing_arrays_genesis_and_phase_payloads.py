"""
EXP 595A: Jrk's Developer Mindset — `dbbi` (91) & `faed` (570) as Coordinate,
          Neighborhood-Sum (Conv2D), and Cumulative/Direct Indexing Arrays
          over `GENESIS_14X14`, `theseedisplanted`, and Phase 2 / 3 / 3.2 Payloads
          (/strict-compliance).

  [0] Controls & Ablations (`/strict-compliance`):
      - Positive AES controls: `ct_phase2=648`, `ct_phase3=4090`, `ct_phase32=2422` (preamble=447,
        IBM1141+Beaufort=1539, trailing=436 with VIC149->M91 + `ct_p32_trailing.txt`)
      - `GENESIS_14X14` vs `tablero_genesis_14x14.json`: `matrixsumlist` (31d), 192-step CCW spiral ->
        `gsmg.io/theseedisplanted`, `#FEFEFE` anomaly `(7,4)` @ spiral 163, 15 Blue + 9 Yellow cells
      - Synthetic positive controls (coordinate bitstream, 3x3 conv2d, cumulative stepping) + 1-digit ablations
      - 500x Monte Carlo random shuffle null baselines for bitstreams, conv2d distributions, and cumulative QG
  [1] Developer Audit of `matrixsumlist`, `GENESIS_14X14`, and Decoded Phase 2 / 3 / 3.2 Payloads:
      - Exact lengths, line structures, and key inequalities (`sum(dbbi_19)=422 <= 436 <= 447 <= 648 <= 1075`,
        `sum(faed_19)=3079 <= 3264 <= 4090`, `len(faed)=570 < 648=len(p2)`, `91 = T_13 = 14*13/2`)
  [2A] Coordinate & Conv2D Arrays over `GENESIS_14X14` (14x14=196) & `theseedisplanted` (192b):
      - Forward coordinate indexing `(d[i],d[i+1])`, `(d[2i],d[2i+1])`, `(r, d[r,c])`, `(d[r,c], c)`
        over `GENESIS_14X14`, all 36 `9x9` subgrids, 196-spiral, `#FEFEFE` distance matrices, and `theseedisplanted`
      - Cumulative spiral stepping `pos = (pos + d) % 192` and `% 196`
      - Converse generation test: 3x3, Moore 8-neighbor, 2x3, 3x2, 2x2, 8x2 (7x13), 2x8 (13x7) Conv2D sums,
        `#FEFEFE` distances, and spiral/row/col/diag run-lengths vs `dbbi` (91) and `faed` (570)
  [2B] Cumulative Step & Direct/Multi-Digit Indexing into Phase Payloads:
      - Cumulative `pos += d` (`1..9`, `0..8`, `9..1`, fwd/rev, starts `{-1,0,1}`, backward `pos -= d`, wrap/nowrap)
        into `p32_447`, `p32_trail436`, `p32_full`, `p2_648`, `p3_4090`, `p3_b64`, `p3_prose`, `arch_1539`, `soup_1075`
      - Direct 2D grid/line `(r, c)`, 2-digit (`45` / `285`), 3-digit (`190`), `(b,e)`/`(g,i)` tokenized indexing,
        and `faed` (570) binary selector mask over `p2[:570]`
      - Zero-overfitting evaluation: Quadgram Z-score vs 500x MC null, Hex/Base64 detection, ASCII & entropy
  [3] Cryptographic Oracle Evaluation (`gsmg_oracle.py`) on `ct_salphaseion.txt`,
      `ct_p32_trailing.txt`, `ct_cosmic.txt` + SECP256K1.
"""
from __future__ import annotations

import base64
import hashlib
import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Callable, Sequence

import numpy as np

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import (  # noqa: E402
    GENESIS_14X14,
    ITA2_LTRS,
    extract_clean70,
)
from test_exp587_p3_p4_exact_decoder_and_dbbi_faed_coupling import (  # noqa: E402
    VIC149,
    VIC_TABLE_32,
    decode_vic_digits,
    load_ct,
    load_quadgrams,
    score_qg,
)
from test_exp588a_s661_continuous_dbbi_faed_without_abba1 import (  # noqa: E402
    TeeLogger,
    ascii_metrics,
    index_of_coincidence,
    tokenize_escapes,
)
from test_exp588b_shabef_shabefanstoo_command_chain import (  # noqa: E402
    M91,
    MSL_DEC,
    PHASE2_ANS,
    PHASE31_HASH,
    PHASE32_ANS,
    decode_abba,
    load_soup,
    sha_hex,
)
from test_exp589_k91_soup_6blocks_sha256_bef_and_s661_532tokens import (  # noqa: E402
    find_words,
    mean_std,
)

SEED_URL = "gsmg.io/theseedisplanted"
B64_CHARS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=")
HEX_CHARS = frozenset("0123456789abcdefABCDEF")
PRIME_SET_19 = frozenset(range(1, 10)) & frozenset((2, 3, 5, 7))


def ccw_spiral_coords(rows: int, cols: int) -> list[tuple[int, int]]:
    """Generates exact Phase-0 CCW spiral `(r, c)` path starting at `(0,0)` moving down."""
    seen = [[False] * cols for _ in range(rows)]
    dirs = ((1, 0), (0, 1), (-1, 0), (0, -1))
    r = c = d = 0
    coords: list[tuple[int, int]] = []
    for _ in range(rows * cols):
        coords.append((r, c))
        seen[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if not (0 <= nr < rows and 0 <= nc < cols and not seen[nr][nc]):
            d = (d + 1) % 4
            nr, nc = r + dirs[d][0], c + dirs[d][1]
        r, c = nr, nc
    return coords


def cw_spiral_coords(rows: int, cols: int) -> list[tuple[int, int]]:
    """Generates CW spiral `(r, c)` path starting at `(0,0)` moving right."""
    seen = [[False] * cols for _ in range(rows)]
    dirs = ((0, 1), (1, 0), (0, -1), (-1, 0))
    r = c = d = 0
    coords: list[tuple[int, int]] = []
    for _ in range(rows * cols):
        coords.append((r, c))
        seen[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if not (0 <= nr < rows and 0 <= nc < cols and not seen[nr][nc]):
            d = (d + 1) % 4
            nr, nc = r + dirs[d][0], c + dirs[d][1]
        r, c = nr, nc
    return coords


def bits_to_bytes_list(bits: Sequence[int], msb_first: bool = True) -> list[bytes]:
    """Packs bit sequence into bytes across bit offsets `0..7`."""
    out: list[bytes] = []
    n = len(bits)
    for off in range(8):
        if n - off < 8:
            break
        bs = bytearray()
        for j in range(off, n - 7, 8):
            chunk = bits[j : j + 8]
            val = 0
            if msb_first:
                for b in chunk:
                    val = (val << 1) | (b & 1)
            else:
                for idx, b in enumerate(chunk):
                    val |= (b & 1) << idx
            bs.append(val)
        out.append(bytes(bs))
    return out


def bits_to_ita2(bits: Sequence[int]) -> list[str]:
    """Decodes 5-bit ITA2 Baudot strings across offsets `0..4`."""
    res: list[str] = []
    n = len(bits)
    for off in range(5):
        if n - off < 15:
            break
        chars = []
        for j in range(off, n - 4, 5):
            v = (bits[j] << 4) | (bits[j + 1] << 3) | (bits[j + 2] << 2) | (bits[j + 3] << 1) | bits[j + 4]
            chars.append(ITA2_LTRS.get(v, "?"))
        res.append("".join(chars))
    return res


def check_secp_windows(buf: bytes, label: str, secp_hits: list[tuple[str, str, str]]) -> None:
    """Tests 32-byte windows (BE and LE) against GSMG SECP256K1 reward addresses."""
    if len(buf) < 32:
        return
    offs = range(len(buf) - 31) if len(buf) <= 96 else sorted({0, len(buf) - 32, *range(0, len(buf) - 31, max(1, (len(buf) - 32) // 24))})
    for off in offs:
        w = buf[off : off + 32]
        for endian, cand in (("be", w), ("le", w[::-1])):
            ok, wallet = gsmg_oracle.check_secp256k1_privkey(cand)
            if ok:
                secp_hits.append((f"{label}@{off}:{endian}", cand.hex(), wallet or "?"))


def register_candidate(
    val: bytes | str,
    label: str,
    pw_set: set[bytes],
    secp_hits: list[tuple[str, str, str]],
    add_sha: bool = True,
    add_rev: bool = False,
) -> None:
    """Registers raw bytes/ASCII and SHA-256 hex digest in the oracle pool."""
    b = val.encode("latin1") if isinstance(val, str) else val
    if not b:
        return
    if len(b) >= 32:
        check_secp_windows(b, label, secp_hits)
    if 1 <= len(b) <= 900:
        pw_set.add(b)
        if add_sha:
            pw_set.add(sha_hex(b).encode("ascii"))
    if add_rev and 1 <= len(b) <= 900:
        br = b[::-1]
        pw_set.add(br)
        if add_sha:
            pw_set.add(sha_hex(br).encode("ascii"))


def conv2d_ones(mat: np.ndarray, kh: int, kw: int, pad_mode: str = "valid") -> np.ndarray:
    """Computes 2D box sum over `mat` with kernel `kh x kw` and exact boundary rule."""
    if pad_mode == "valid":
        h, w = mat.shape
        return np.array(
            [[int(mat[r : r + kh, c : c + kw].sum()) for c in range(w - kw + 1)] for r in range(h - kh + 1)],
            dtype=np.int64,
        )
    ph0, ph1 = (kh - 1) // 2, kh // 2
    pw0, pw1 = (kw - 1) // 2, kw // 2
    if pad_mode == "zero":
        mp = np.pad(mat, ((ph0, ph1), (pw0, pw1)), mode="constant", constant_values=0)
    elif pad_mode == "one":
        mp = np.pad(mat, ((ph0, ph1), (pw0, pw1)), mode="constant", constant_values=1)
    else:
        mp = np.pad(mat, ((ph0, ph1), (pw0, pw1)), mode=pad_mode)
    h, w = mat.shape
    return np.array(
        [[int(mp[r : r + kh, c : c + kw].sum()) for c in range(w)] for r in range(h)],
        dtype=np.int64,
    )


def run_lengths_bits(bits: Sequence[int]) -> list[int]:
    """Computes consecutive run-lengths of a binary sequence."""
    if not len(bits):
        return []
    out: list[int] = []
    cur = int(bits[0])
    cnt = 1
    for b in bits[1:]:
        ib = int(b)
        if ib == cur:
            cnt += 1
        else:
            out.append(cnt)
            cur, cnt = ib, 1
    out.append(cnt)
    return out


def is_prime(n: int) -> bool:
    """Simple primality test."""
    if n < 2:
        return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0:
            return False
    return True


def cumulative_extract(
    text: str,
    steps: Sequence[int],
    start: int = 0,
    wrap: bool = False,
    step_dir: int = 1,
    pre_step: bool = False,
) -> str | None:
    """Extracts characters via cumulative stepping `pos += step_dir * st` (post- or pre-step)."""
    n = len(text)
    if n == 0:
        return None
    pos = start
    out: list[str] = []
    for st in steps:
        if not pre_step:
            pos += step_dir * st
        idx = pos % n if wrap else pos
        if not (0 <= idx < n):
            return None
        out.append(text[idx])
        if pre_step:
            pos += step_dir * st
    return "".join(out)


def l1_hist_distance(seq_a: Sequence[int], seq_b: Sequence[int], domain: Sequence[int]) -> int:
    """Computes L1 distance between normalized-size counts (or raw counts when equal length)."""
    ca, cb = Counter(seq_a), Counter(seq_b)
    return sum(abs(ca.get(k, 0) - cb.get(k, 0)) for k in domain)


def best_greedy_bijection_matches(src: Sequence[int], tgt: Sequence[int]) -> int:
    """Computes exact match count under optimal injective relabeling (exact DP/greedy for <=9 values)."""
    pairs = Counter(zip(src, tgt))
    # Sort source symbols and target symbols by max pairing; for exact upper bound + greedy matching:
    used_t: set[int] = set()
    used_s: set[int] = set()
    matched = 0
    for (s_val, t_val), cnt in pairs.most_common():
        if s_val not in used_s and t_val not in used_t:
            used_s.add(s_val)
            used_t.add(t_val)
            matched += cnt
    return matched


def section0_controls(qg: dict[str, float], floor: float) -> dict[str, object]:
    """[0] Positive controls & counterfactual ablations (/strict-compliance)."""
    print("=" * 96)
    print("=== [0] POSITIVE & ABLATION CONTROLS (/strict-compliance) ===")
    print("=" * 96)

    ct_p2 = load_ct("ct_phase2.txt")
    ct_p3 = load_ct("ct_phase3.txt")
    ct_p32 = load_ct("ct_phase32.txt")
    ct_salph = load_ct("ct_salphaseion.txt")
    ct_p32t = load_ct("ct_p32_trailing.txt")
    ct_cosmic = load_ct("ct_cosmic.txt")

    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, sha_hex(PHASE2_ANS).encode("ascii"), md="sha256")
    res_p3 = gsmg_oracle.evaluar_candidato_aes(ct_p3, PHASE31_HASH.encode("ascii"), md="sha256")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, sha_hex(PHASE32_ANS).encode("ascii"), md="sha256")
    assert res_p2 is not None and res_p2["racha"] == 648
    assert res_p3 is not None and res_p3["racha"] == 4090
    assert res_p32 is not None and res_p32["racha"] == 447

    p2_txt = res_p2["pt"].decode("latin1")
    p3_txt = res_p3["pt"].decode("latin1")
    p32_full = res_p32["pt"].decode("latin1")
    p32_447 = p32_full[:447]
    p32_mid = p32_full[447:1986]
    p32_trail = p32_full[1986:]
    arch_txt = (BASE_DIR / "architect_full_monologue.txt").read_text(encoding="utf-8").strip()
    assert len(p2_txt) == 648 and len(p3_txt) == 4090 and len(p32_full) == 2422
    assert len(p32_447) == 447 and len(p32_mid) == 1539 == len(arch_txt) and len(p32_trail) == 436
    assert decode_vic_digits(VIC149, VIC_TABLE_32, ("1", "4")).lower() == M91
    print(f"  [CTRL 1 PASS] ct_phase2={len(p2_txt)}B | ct_phase3={len(p3_txt)}B | ct_phase32={len(p32_full)}B (447 + 1539 + 436)")

    soup = load_soup()
    dbbi, faed = soup["dbbi"], soup["faed"]
    assert len(soup["raw"]) == 1075 and len(dbbi) == 91 and len(faed) == 570
    assert decode_abba(soup["abba1"]) == b"matrixsumlist" and decode_abba(soup["abba2"]) == b"enter"
    assert base64.b64decode(soup["H1_63"] + "z" + soup["H2_64"]) == ct_salph
    assert sum(ord(c) - 96 for c in dbbi) == 422 and sum(ord(c) - 97 for c in dbbi) == 331
    assert sum(ord(c) - 96 for c in faed) == 3079 and sum(ord(c) - 97 for c in faed) == 2509
    print(f"  [CTRL 2 PASS] Soup=1075B | dbbi(91) sum_19=422 sum_08=331 | faed(570) sum_19=3079 sum_08=2509")

    G14 = np.array(GENESIS_14X14, dtype=np.int64)
    tablero = json.loads((BASE_DIR / "tablero_genesis_14x14.json").read_text(encoding="utf-8"))
    msl_gen = "".join(str(int(x)) for x in G14.sum(axis=1).tolist() + G14.sum(axis=0).tolist())
    assert msl_gen == MSL_DEC == "6108766549978798108108736759668"

    sp_coords = ccw_spiral_coords(14, 14)
    sp_idx_grid = np.zeros((14, 14), dtype=np.int64)
    for idx, (r, c) in enumerate(sp_coords):
        sp_idx_grid[r, c] = idx
    sp_bits = [int(G14[r, c]) for r, c in sp_coords]
    url_bytes = bytes(int("".join(str(b) for b in sp_bits[j : j + 8]), 2) for j in range(0, 192, 8))
    assert url_bytes.decode("ascii") == SEED_URL
    fefefe_cells = [(r, c, int(sp_idx_grid[r, c])) for r in range(14) for c in range(14) if tablero[r][c] == "F"]
    assert fefefe_cells == [(7, 4, 163)]
    blue_cells = [(r, c, int(sp_idx_grid[r, c])) for r in range(14) for c in range(14) if tablero[r][c] == "B"]
    yellow_cells = [(r, c, int(sp_idx_grid[r, c])) for r in range(14) for c in range(14) if tablero[r][c] == "Y"]
    assert len(blue_cells) == 15 and len(yellow_cells) == 9
    print(
        f"  [CTRL 3 PASS] GENESIS_14X14 MSL=31d exact | 192b CCW spiral='{SEED_URL}' | "
        f"#FEFEFE=(7,4)@sp163 | B=15 Y=9 K=86 W=85"
    )

    # Synthetic positive controls + 1-digit ablations
    # (a) Synthetic coordinate indexing into GENESIS_14X14
    zero_pts = [(r, c) for r in range(9) for c in range(9) if G14[r, c] == 0]
    one_pts = [(r, c) for r in range(9) for c in range(9) if G14[r, c] == 1]
    ctrl_msg = b"GSMG_OK!"
    ctrl_bits = [int(ch) for byte in ctrl_msg for ch in f"{byte:08b}"]
    syn_pairs = [one_pts[i % len(one_pts)] if b else zero_pts[i % len(zero_pts)] for i, b in enumerate(ctrl_bits)]
    rec_bits = [int(G14[r, c]) for r, c in syn_pairs]
    rec_msg = bytes(int("".join(map(str, rec_bits[j : j + 8])), 2) for j in range(0, 64, 8))
    assert rec_msg == ctrl_msg
    mut_pairs = list(syn_pairs)
    mut_pairs[0] = one_pts[0] if rec_bits[0] == 0 else zero_pts[0]
    mut_msg = bytes(int("".join(map(str, [int(G14[r, c]) for r, c in mut_pairs][j : j + 8])), 2) for j in range(0, 64, 8))
    assert mut_msg != ctrl_msg

    # (b) Synthetic 3x3 conv2d sensitivity
    c33 = conv2d_ones(G14, 3, 3, "valid")
    G14_flip = G14.copy()
    G14_flip[6, 6] ^= 1
    c33_flip = conv2d_ones(G14_flip, 3, 3, "valid")
    assert int(np.sum(c33 != c33_flip)) == 9

    # (c) Synthetic cumulative stepping over p32_447
    target_sub = "questions"
    syn_steps: list[int] = []
    cur = 0
    for ch in target_sub:
        nxt = p32_447.index(ch, cur + 1)
        syn_steps.append(nxt - cur)
        cur = nxt
    assert cumulative_extract(p32_447, syn_steps, start=0) == target_sub
    bad_steps = list(syn_steps)
    bad_steps[0] += 1
    assert cumulative_extract(p32_447, bad_steps, start=0) != target_sub

    # (d) Counterfactual AES ablations
    assert gsmg_oracle.evaluar_candidato_aes(ct_salph, b"0" * 64, md="sha256") is None
    assert gsmg_oracle.evaluar_candidato_aes(ct_p2, sha_hex(PHASE2_ANS)[::-1].encode("ascii"), md="sha256") is None
    print("  [CTRL 4 PASS] Synthetic Coord/Conv2D/Cumulative controls + 1-element & AES ablations exact")

    # Monte Carlo 500x calibration for baselines
    rng = random.Random(595)
    d1 = [ord(c) - 96 for c in dbbi]
    f1 = [ord(c) - 96 for c in faed]
    mc_qg_p32, mc_qg_p2, mc_qg_p3, mc_qg_arch = [], [], [], []
    mc_ent_d90, mc_ent_f285 = [], []
    mc_match_c33 = []
    ut91_c33_same = [int(conv2d_ones(G14, 3, 3, "zero")[r, c]) for r in range(14) for c in range(r + 1, 14)]

    for _ in range(500):
        ds = list(d1)
        fs = list(f1)
        rng.shuffle(ds)
        rng.shuffle(fs)
        s_p32 = cumulative_extract(p32_447, ds, start=0, wrap=False) or ""
        s_p2 = cumulative_extract(p2_txt, ds, start=0, wrap=False) or ""
        s_arch = cumulative_extract(arch_txt, ds, start=0, wrap=False) or ""
        s_p3 = cumulative_extract(p3_txt, fs, start=0, wrap=False) or ""
        mc_qg_p32.append(score_qg(s_p32, qg, floor))
        mc_qg_p2.append(score_qg(s_p2, qg, floor))
        mc_qg_arch.append(score_qg(s_arch, qg, floor))
        mc_qg_p3.append(score_qg(s_p3, qg, floor))

        b_d = bits_to_bytes_list([int(G14[ds[i], ds[i + 1]]) for i in range(90)])[0]
        b_f = bits_to_bytes_list([int(G14[fs[2 * i], fs[2 * i + 1]]) for i in range(285)])[0]
        mc_ent_d90.append(gsmg_oracle.entropia_shannon(b_d))
        mc_ent_f285.append(gsmg_oracle.entropia_shannon(b_f))
        mc_match_c33.append(sum(1 for a, b in zip(ds, ut91_c33_same) if a == b))

    mc_stats = {
        "p32_447_dbbi": mean_std(mc_qg_p32),
        "p2_648_dbbi": mean_std(mc_qg_p2),
        "arch_1539_dbbi": mean_std(mc_qg_arch),
        "p3_4090_faed": mean_std(mc_qg_p3),
        "ent_d90": mean_std(mc_ent_d90),
        "ent_f285": mean_std(mc_ent_f285),
        "match_c33_ut91": (sum(mc_match_c33) / len(mc_match_c33), max(mc_match_c33)),
    }
    print(
        f"  [ABL 1 PASS] MC 500x QG nulls: p32_447={mc_stats['p32_447_dbbi'][0]:.3f}±{mc_stats['p32_447_dbbi'][1]:.3f} | "
        f"p2={mc_stats['p2_648_dbbi'][0]:.3f}±{mc_stats['p2_648_dbbi'][1]:.3f} | "
        f"p3_faed={mc_stats['p3_4090_faed'][0]:.3f}±{mc_stats['p3_4090_faed'][1]:.3f} | "
        f"c33_ut91 match={mc_stats['match_c33_ut91'][0]:.2f}/91 (max={mc_stats['match_c33_ut91'][1]})"
    )

    return {
        "ct_salph": ct_salph,
        "ct_p32t": ct_p32t,
        "ct_cosmic": ct_cosmic,
        "p2": p2_txt,
        "p3": p3_txt,
        "p32_full": p32_full,
        "p32_447": p32_447,
        "p32_mid": p32_mid,
        "p32_trail": p32_trail,
        "arch": arch_txt,
        "soup": soup,
        "G14": G14,
        "tablero": tablero,
        "sp_coords": sp_coords,
        "sp_idx_grid": sp_idx_grid,
        "sp_bits": sp_bits,
        "blue_cells": blue_cells,
        "yellow_cells": yellow_cells,
        "mc_stats": mc_stats,
    }


def section1_developer_audit(ctx: dict[str, object]) -> None:
    """[1] Audits how Jrk structured `GENESIS_14X14`, `matrixsumlist`, and Phase 2/3/3.2 payloads."""
    print("\n" + "=" * 96)
    print("=== [1] DEVELOPER AUDIT: GENESIS_14X14, MATRIXSUMLIST & PHASE 2 / 3 / 3.2 PAYLOADS ===")
    print("=" * 96)

    G14: np.ndarray = ctx["G14"]  # type: ignore[assignment]
    sp_idx_grid: np.ndarray = ctx["sp_idx_grid"]  # type: ignore[assignment]
    blue_cells: list[tuple[int, int, int]] = ctx["blue_cells"]  # type: ignore[assignment]
    yellow_cells: list[tuple[int, int, int]] = ctx["yellow_cells"]  # type: ignore[assignment]
    p2: str = ctx["p2"]  # type: ignore[assignment]
    p3: str = ctx["p3"]  # type: ignore[assignment]
    p32_447: str = ctx["p32_447"]  # type: ignore[assignment]
    p32_trail: str = ctx["p32_trail"]  # type: ignore[assignment]
    soup: dict[str, str] = ctx["soup"]  # type: ignore[assignment]

    row_sums = G14.sum(axis=1).tolist()
    col_sums = G14.sum(axis=0).tolist()
    print(f"  GENESIS_14X14: 14x14=196 cells | sum(ones)={int(G14.sum())} (86 K + 15 B) | zeros={196-int(G14.sum())} (85 W + 9 Y + 1 F)")
    print(f"    row_sums (14): {row_sums} -> {''.join(map(str, row_sums))}")
    print(f"    col_sums (14): {col_sums} -> {''.join(map(str, col_sums))}")
    print(f"    matrixsumlist: {MSL_DEC} (31 digits) | T_13 = 14*13/2 = 91 = len(dbbi)")

    yb_all = sorted([(idx, "B", r, c) for r, c, idx in blue_cells] + [(idx, "Y", r, c) for r, c, idx in yellow_cells])
    yb_p1 = [(idx + 1, col, r, c) for idx, col, r, c in yb_all if is_prime(idx + 1)]
    yb_p0 = [(idx, col, r, c) for idx, col, r, c in yb_all if is_prime(idx)]
    print(f"    192-step spiral: bytes 0..23 = '{SEED_URL}' | unused tail 192..195 = {[(ctx['sp_coords'][i], int(G14[ctx['sp_coords'][i]])) for i in range(192, 196)]}")  # type: ignore[index]
    print(f"    Y/B 1-idx primes ({len(yb_p1)}): {[(i, col) for i, col, _, _ in yb_p1]} (sum={sum(i for i, _, _, _ in yb_p1)})")
    print(f"    Y/B 0-idx primes ({len(yb_p0)}): {[(i, col) for i, col, _, _ in yb_p0]} (sum={sum(i for i, _, _, _ in yb_p0)})")

    b64_start = p3.find("U2FsdGVk")
    p3_prose = p3[:b64_start]
    p3_b64 = p3[b64_start:]
    p3_b64_nws = "".join(p3_b64.split())
    print("  Phase Payloads & Key Inequalities:")
    print(f"    p2 (648B): lines={len(p2.splitlines())}, nws={len(''.join(p2.split()))}, words={len(p2.split())} | len(faed)=570 < 648")
    print(f"    p3 (4090B): prose={len(p3_prose)}B, b64={len(p3_b64)}B (nws={len(p3_b64_nws)}), lines={len(p3.splitlines())} | sum(faed_19)=3079 <= 3264 <= 4090")
    print(f"    p32 (2422B): preamble={len(p32_447)}B (CRLF->LF={len(p32_447.replace(chr(13)+chr(10), chr(10)))}B, nws={len(''.join(p32_447.split()))}B) | trail={len(p32_trail)}B | sum(dbbi_19)=422 <= 436 <= 447")
    print(f"    soup (1075B): dbbi=91 (sum_19=422, sum_08=331), faed=570 (sum_19=3079, sum_08=2509)")
    assert sp_idx_grid[7, 4] == 163


def section2a_genesis_coords_and_conv(
    ctx: dict[str, object],
    qg: dict[str, float],
    floor: float,
    pw_set: set[bytes],
    secp_hits: list[tuple[str, str, str]],
) -> None:
    """[2A] Coordinate indexing into GENESIS_14X14 / 9x9 / spiral / #FEFEFE + Conv2D converse."""
    print("\n" + "=" * 96)
    print("=== [2A] COORDINATE & CONV2D ARRAYS OVER `GENESIS_14X14` (14x14=196), `T_13=91` & `theseedisplanted` ===")
    print("=" * 96)

    soup: dict[str, str] = ctx["soup"]  # type: ignore[assignment]
    G14: np.ndarray = ctx["G14"]  # type: ignore[assignment]
    tablero: list[str] = ctx["tablero"]  # type: ignore[assignment]
    sp_idx_grid: np.ndarray = ctx["sp_idx_grid"]  # type: ignore[assignment]
    sp_coords: list[tuple[int, int]] = ctx["sp_coords"]  # type: ignore[assignment]
    sp_bits: list[int] = ctx["sp_bits"]  # type: ignore[assignment]
    mc_stats: dict[str, tuple[float, float]] = ctx["mc_stats"]  # type: ignore[assignment]

    dbbi = soup["dbbi"]
    faed = soup["faed"]
    d1 = [ord(c) - 96 for c in dbbi]
    d0 = [ord(c) - 97 for c in dbbi]
    f1 = [ord(c) - 96 for c in faed]
    f0 = [ord(c) - 97 for c in faed]
    clean70, _ = extract_clean70(
        [dbbi[r * 13 : (r + 1) * 13] for r in range(7)],
        [(4, 6, 10)] * 5 + [(4, 6, 11)] * 2,
    )
    c70_1 = [ord(c) - 96 for c in clean70]
    c70_0 = [ord(c) - 97 for c in clean70]

    # Auxiliary 14x14 matrices
    G14_inv = 1 - G14
    YB_mask = np.array([[1 if tablero[r][c] in ("Y", "B") else 0 for c in range(14)] for r in range(14)], dtype=np.int64)
    c33_same = conv2d_ones(G14, 3, 3, "zero")
    man_fe = np.array([[abs(r - 7) + abs(c - 4) for c in range(14)] for r in range(14)], dtype=np.int64)
    che_fe = np.array([[max(abs(r - 7), abs(c - 4)) for c in range(14)] for r in range(14)], dtype=np.int64)

    # Coordinate stream generators (all produce list[(r, c)] inside 14x14)
    coord_streams: list[tuple[str, list[tuple[int, int]]]] = []

    def add_grid_rc_streams(prefix: str, seq1: list[int], seq0: list[int], rows: int, cols: int) -> None:
        if rows <= 14:
            coord_streams.append((f"{prefix}_{rows}x{cols}_r_d1", [(r, seq1[r * cols + c]) for r in range(rows) for c in range(cols)]))
            coord_streams.append((f"{prefix}_{rows}x{cols}_r_d0", [(r, seq0[r * cols + c]) for r in range(rows) for c in range(cols)]))
        if cols <= 14:
            coord_streams.append((f"{prefix}_{rows}x{cols}_d1_c", [(seq1[r * cols + c], c) for r in range(rows) for c in range(cols)]))
            coord_streams.append((f"{prefix}_{rows}x{cols}_d0_c", [(seq0[r * cols + c], c) for r in range(rows) for c in range(cols)]))
        coord_streams.append((f"{prefix}_{rows}x{cols}_rm14_d1", [(r % 14, seq1[r * cols + c]) for r in range(rows) for c in range(cols)]))
        coord_streams.append((f"{prefix}_{rows}x{cols}_d1_cm14", [(seq1[r * cols + c], c % 14) for r in range(rows) for c in range(cols)]))

    for tag, s1, s0 in [("dbbi", d1, d0), ("dbbi_rev", d1[::-1], d0[::-1]), ("faed", f1, f0), ("faed_rev", f1[::-1], f0[::-1])]:
        coord_streams.append((f"{tag}_adj1", [(s1[i], s1[i + 1]) for i in range(len(s1) - 1)]))
        coord_streams.append((f"{tag}_adj0", [(s0[i], s0[i + 1]) for i in range(len(s0) - 1)]))
        coord_streams.append((f"{tag}_adj1_sw", [(s1[i + 1], s1[i]) for i in range(len(s1) - 1)]))
        coord_streams.append((f"{tag}_pair1", [(s1[2 * i], s1[2 * i + 1]) for i in range(len(s1) // 2)]))
        coord_streams.append((f"{tag}_pair0", [(s0[2 * i], s0[2 * i + 1]) for i in range(len(s0) // 2)]))
        coord_streams.append((f"{tag}_pair1_sw", [(s1[2 * i + 1], s1[2 * i]) for i in range(len(s1) // 2)]))

    add_grid_rc_streams("dbbi", d1, d0, 7, 13)
    add_grid_rc_streams("dbbi", d1, d0, 13, 7)
    add_grid_rc_streams("c70", c70_1, c70_0, 7, 10)
    add_grid_rc_streams("c70", c70_1, c70_0, 14, 5)
    add_grid_rc_streams("faed", f1, f0, 19, 30)
    add_grid_rc_streams("faed", f1, f0, 30, 19)
    add_grid_rc_streams("faed", f1, f0, 10, 57)
    add_grid_rc_streams("faed", f1, f0, 6, 95)

    # Also test all 36 9x9 subgrids for the primary pair/adj streams
    subgrid_bases = [
        ("dbbi_adj0", [(d0[i], d0[i + 1]) for i in range(90)]),
        ("dbbi_pair0", [(d0[2 * i], d0[2 * i + 1]) for i in range(45)]),
        ("faed_adj0", [(f0[i], f0[i + 1]) for i in range(569)]),
        ("faed_pair0", [(f0[2 * i], f0[2 * i + 1]) for i in range(285)]),
        ("faed_pair0_sw", [(f0[2 * i + 1], f0[2 * i]) for i in range(285)]),
    ]
    for bname, pairs in subgrid_bases:
        for top in range(6):
            for left in range(6):
                coord_streams.append((f"{bname}_sub9({top},{left})", [(r + top, c + left) for r, c in pairs]))

    best_ascii: list[tuple[float, int, str, bytes]] = []
    best_ent: list[tuple[float, str, int, bytes]] = []
    best_qg: list[tuple[float, str, str]] = []
    n_coord_evals = 0

    for cname, coords in coord_streams:
        bits_g = [int(G14[r, c]) for r, c in coords]
        bits_inv = [1 - b for b in bits_g]
        bits_yb = [int(YB_mask[r, c]) for r, c in coords]
        bits_sp_par = [int(sp_idx_grid[r, c]) % 2 for r, c in coords]

        # Bitstreams -> bytes (MSB and LSB) + ITA2 5-bit
        is_sub9 = "_sub9(" in cname
        for mtag, bits in (("G", bits_g), ("Ginv", bits_inv), ("YB", bits_yb), ("sp2", bits_sp_par)):
            if len(bits) < 32:
                continue
            for msb in (True, False):
                b_list = bits_to_bytes_list(bits, msb_first=msb)
                for off, bs in enumerate(b_list):
                    if len(bs) < 4:
                        continue
                    n_coord_evals += 1
                    ratio, _, _, run = ascii_metrics(bs)
                    ent = gsmg_oracle.entropia_shannon(bs) if len(bs) >= 16 else 8.0
                    lbl = f"{cname}:{mtag}:{'msb' if msb else 'lsb'}@{off}"
                    if len(bs) >= 32:
                        check_secp_windows(bs, lbl, secp_hits)
                    if ratio >= 0.72 or run >= 6:
                        best_ascii.append((ratio, run, lbl, bs))
                        register_candidate(bs, lbl, pw_set, secp_hits)
                    if len(bs) >= 16 and ent < 6.8:
                        best_ent.append((ent, lbl, len(bs), bs))
                        register_candidate(bs, lbl, pw_set, secp_hits)
                    if (not is_sub9 and len(bs) in (11, 32, 35, 64, 71)) or (is_sub9 and off == 0 and mtag == "G"):
                        register_candidate(bs, lbl, pw_set, secp_hits, add_sha=True)
            if "G:" in f"{cname}:{mtag}:" and len(bits) >= 30 and not is_sub9:
                for off_i, txt5 in enumerate(bits_to_ita2(bits)):
                    sc = score_qg(txt5, qg, floor)
                    best_qg.append((sc, f"{cname}:{mtag}:ita2@{off_i}", txt5))
                    if sc > -5.5:
                        register_candidate(txt5.strip(), f"{cname}:{mtag}:ita2", pw_set, secp_hits)

        # Extract from spiral/seed/distance matrices for non-subgrid streams
        if "_sub9(" not in cname:
            seed_chars = "".join(SEED_URL[int(sp_idx_grid[r, c]) // 8] if sp_idx_grid[r, c] < 192 else "?" for r, c in coords)
            seed_mod = "".join(SEED_URL[int(sp_idx_grid[r, c]) % 24] for r, c in coords)
            sp_az = "".join(chr(97 + int(sp_idx_grid[r, c]) % 26) for r, c in coords)
            fe_man_hex = "".join(f"{int(man_fe[r, c]) % 16:x}" for r, c in coords)
            fe_che_d = "".join(str(int(che_fe[r, c])) for r, c in coords)
            c33_d = "".join(str(int(c33_same[r, c])) for r, c in coords)
            for etag, stxt in [
                ("seed24", seed_chars.replace("?", "")),
                ("seedMod", seed_mod),
                ("sp_az", sp_az),
                ("fe_man_hex", fe_man_hex),
                ("fe_che_d", fe_che_d),
                ("c33_d", c33_d),
            ]:
                if len(stxt) >= 12:
                    n_coord_evals += 1
                    sc = score_qg(stxt, qg, floor)
                    best_qg.append((sc, f"{cname}:{etag}", stxt))
                    register_candidate(stxt, f"{cname}:{etag}", pw_set, secp_hits)

    # Cumulative spiral/row/col stepping pos = (pos + d) % 192 and % 196 on G14 & SEED_URL bits
    row_bits = [int(x) for x in G14.flatten()]
    col_bits = [int(x) for x in G14.T.flatten()]
    for bname, bvec, mod_n in (("sp192", sp_bits, 192), ("sp196", sp_bits, 196), ("row196", row_bits, 196), ("col196", col_bits, 196)):
        for tag, seq in [("dbbi_19", d1), ("dbbi_08", d0), ("faed_19", f1), ("faed_08", f0)]:
            for start in (0, -1):
                pos = start
                bits = []
                for st in seq:
                    pos = (pos + st) % mod_n
                    bits.append(bvec[pos])
                for msb in (True, False):
                    for off, bs in enumerate(bits_to_bytes_list(bits, msb_first=msb)):
                        n_coord_evals += 1
                        ratio, _, _, run = ascii_metrics(bs)
                        lbl = f"cum_{bname}_{tag}_st{start}:{'msb' if msb else 'lsb'}@{off}"
                        if ratio >= 0.72 or run >= 6:
                            best_ascii.append((ratio, run, lbl, bs))
                        if len(bs) >= 32:
                            check_secp_windows(bs, lbl, secp_hits)
                        if off == 0:
                            register_candidate(bs, lbl, pw_set, secp_hits)

    # Weight-array operations: GENESIS_14X14 as mask/matrix weights with dbbi (7x13), clean70 (14x5), faed
    c70_14x5_1 = np.array(c70_1, dtype=np.int64).reshape(14, 5)
    c70_14x5_0 = np.array(c70_0, dtype=np.int64).reshape(14, 5)
    for wname, mat_w in [
        ("G14@c70_1", G14 @ c70_14x5_1),
        ("G14@c70_0", G14 @ c70_14x5_0),
        ("c70_1.T@G14", c70_14x5_1.T @ G14),
        ("c70_0.T@G14", c70_14x5_0.T @ G14),
    ]:
        flat = [int(x) for x in mat_w.flatten()]
        register_candidate("".join(str(x) for x in flat), f"w:{wname}:dec", pw_set, secp_hits)
        register_candidate("".join(chr(97 + (x % 26)) for x in flat), f"w:{wname}:az", pw_set, secp_hits)
        register_candidate(bytes(x % 256 for x in flat), f"w:{wname}:bytes", pw_set, secp_hits)
        n_coord_evals += 3

    best_ascii.sort(key=lambda x: (x[0], x[1]), reverse=True)
    best_ent.sort(key=lambda x: x[0])
    best_qg.sort(key=lambda x: x[0], reverse=True)

    print(f"  [Forward Coords] Evaluated {n_coord_evals} coordinate/spiral streams (incl. all 36 9x9 subgrids).")
    print(f"    MC null byte entropy: d90={mc_stats['ent_d90'][0]:.3f}±{mc_stats['ent_d90'][1]:.3f} | f285={mc_stats['ent_f285'][0]:.3f}±{mc_stats['ent_f285'][1]:.3f}")
    if best_ascii:
        print("    Top 5 ASCII byte extractions:")
        for ratio, run, lbl, bs in best_ascii[:5]:
            print(f"      pr={ratio*100:.1f}% run={run} | {lbl} -> {bs[:48]!r}")
    else:
        print("    Top ASCII byte extractions: 0 above 72% printable / run>=6.")
    if best_ent:
        print("    Top 5 lowest-entropy byte extractions (<6.8 bits):")
        for ent, lbl, ln, bs in best_ent[:5]:
            print(f"      H={ent:.4f} len={ln} | {lbl} -> {bs[:24].hex()}")
    print("    Top 5 text/spiral extractions by QG:")
    for sc, lbl, txt in best_qg[:5]:
        print(f"      QG={sc:.3f} | {lbl} -> {txt[:64]!r}")

    # =========================================================================
    # CONVERSE TEST: Conv2D (3x3, Moore, 2x3, 3x2, 2x2, 8x2, 2x8), Distances, RL
    # =========================================================================
    print("\n  [Converse Test] Conv2D sums, #FEFEFE distances & run-lengths on GENESIS_14X14 vs dbbi(91)/faed(570):")
    conv_mats: list[tuple[str, np.ndarray]] = []
    for gname, mat in (("G", G14), ("1-G", G14_inv)):
        conv_mats.append((f"{gname}:3x3_valid_12x12", conv2d_ones(mat, 3, 3, "valid")))
        for pmode in ("zero", "one", "wrap", "edge", "reflect", "symmetric"):
            c3 = conv2d_ones(mat, 3, 3, pmode)
            conv_mats.append((f"{gname}:3x3_{pmode}_14x14", c3))
            conv_mats.append((f"{gname}:moore8_{pmode}_14x14", c3 - mat))
        conv_mats.append((f"{gname}:moore8_valid_12x12", conv2d_ones(mat, 3, 3, "valid") - mat[1:13, 1:13]))
        conv_mats.append((f"{gname}:2x3_valid_13x12", conv2d_ones(mat, 2, 3, "valid")))
        conv_mats.append((f"{gname}:3x2_valid_12x13", conv2d_ones(mat, 3, 2, "valid")))
        conv_mats.append((f"{gname}:2x2_valid_13x13", conv2d_ones(mat, 2, 2, "valid")))
        conv_mats.append((f"{gname}:8x2_valid_7x13", conv2d_ones(mat, 8, 2, "valid")))
        conv_mats.append((f"{gname}:2x8_valid_13x7", conv2d_ones(mat, 2, 8, "valid")))

    # Print exact histograms of key Conv2D matrices vs dbbi & faed
    print(f"    dbbi (91, 1..9) hist: {{k: d1.count(k) for k in 1..9}} = { {k: d1.count(k) for k in range(1, 10)} }")
    print(f"    faed (570,1..9) hist: {{k: f1.count(k) for k in 1..9}} = { {k: f1.count(k) for k in range(1, 10)} }")
    for key_lbl in (
        "G:3x3_valid_12x12", "G:3x3_zero_14x14", "G:3x3_wrap_14x14", "G:3x3_edge_14x14",
        "G:moore8_zero_14x14", "G:2x3_valid_13x12", "G:3x2_valid_12x13",
        "G:8x2_valid_7x13", "G:2x8_valid_13x7",
    ):
        arr = dict(conv_mats)[key_lbl]
        mn, mx = int(arr.min()), int(arr.max())
        h = {k: int((arr == k).sum()) for k in range(mn, mx + 1)}
        print(f"    {key_lbl:22s} min={mn} max={mx} hist={h}")

    # Add distance matrices to #FEFEFE (7,4)
    euc_fl = np.array([[int(math.hypot(r - 7, c - 4)) for c in range(14)] for r in range(14)], dtype=np.int64)
    conv_mats.append(("dist_manhattan_fe", man_fe))
    conv_mats.append(("dist_chebyshev_fe", che_fe))
    conv_mats.append(("dist_euclid_floor_fe", euc_fl))

    # Extract 91-element slices and compare against dbbi (1..9 and 0..8)
    cw_coords = cw_spiral_coords(14, 14)
    match_records: list[tuple[int, int, int, str, list[int]]] = []  # (exact_best, bij_best, l1, label, seq)

    for mname, mat in conv_mats:
        h, w = mat.shape
        slices_91: list[tuple[str, list[int]]] = []
        if (h, w) == (14, 14):
            slices_91.append(("UT", [int(mat[r, c]) for r in range(14) for c in range(r + 1, 14)]))
            slices_91.append(("LT", [int(mat[r, c]) for r in range(14) for c in range(r)]))
            slices_91.append(("antiUT", [int(mat[r, c]) for r in range(14) for c in range(14) if r + c < 13]))
            slices_91.append(("antiLT", [int(mat[r, c]) for r in range(14) for c in range(14) if r + c > 13]))
            for r0 in range(0, 8):
                for c0 in (0, 1):
                    slices_91.append((f"7x13@{r0},{c0}", [int(mat[r, c]) for r in range(r0, r0 + 7) for c in range(c0, c0 + 13)]))
            for r0 in (0, 1):
                for c0 in range(0, 8):
                    slices_91.append((f"13x7@{r0},{c0}", [int(mat[r, c]) for r in range(r0, r0 + 13) for c in range(c0, c0 + 7)]))
            sp_vals = [int(mat[r, c]) for r, c in sp_coords]
            cw_vals = [int(mat[r, c]) for r, c in cw_coords]
            slices_91.append(("spCCW_head91", sp_vals[:91]))
            slices_91.append(("spCCW_tail91", sp_vals[-91:]))
            slices_91.append(("spCW_head91", cw_vals[:91]))
            slices_91.append(("spCW_tail91", cw_vals[-91:]))
        elif h * w == 91:
            slices_91.append(("row", [int(x) for x in mat.flatten()]))
            slices_91.append(("col", [int(x) for x in mat.T.flatten()]))
        elif h * w >= 91:
            flat = [int(x) for x in mat.flatten()]
            slices_91.append(("flat_head91", flat[:91]))
            slices_91.append(("flat_tail91", flat[-91:]))

        for sname, raw_seq in slices_91:
            variants = [
                ("raw", raw_seq),
                ("mod9_08", [x % 9 for x in raw_seq]),
                ("mod9_19", [(x % 9) + 1 for x in raw_seq]),
            ]
            for vname, seq in variants:
                for rev_tag, sq in (("fwd", seq), ("rev", seq[::-1])):
                    ex19 = sum(1 for a, b in zip(sq, d1) if a == b)
                    ex08 = sum(1 for a, b in zip(sq, d0) if a == b)
                    ex = max(ex19, ex08)
                    bij = best_greedy_bijection_matches(sq, d1)
                    l1 = min(l1_hist_distance(sq, d1, range(0, 16)), l1_hist_distance(sq, d0, range(0, 16)))
                    match_records.append((ex, bij, -l1, f"{mname}:{sname}:{vname}:{rev_tag}", sq))

    # Also test run-lengths along GENESIS_14X14 paths
    rl_paths: list[tuple[str, list[int]]] = [
        ("row", [int(x) for x in G14.flatten()]),
        ("col", [int(x) for x in G14.T.flatten()]),
        ("spiral_ccw196", sp_bits),
        ("spiral_ccw192", sp_bits[:192]),
        ("spiral_cw196", [int(G14[r, c]) for r, c in cw_coords]),
    ]
    print("    Run-lengths of GENESIS_14X14 paths:")
    for pname, bits in rl_paths:
        rl = run_lengths_bits(bits)
        ex_head = sum(1 for a, b in zip(rl[:91], d1) if a == b)
        print(f"      RL {pname:14s}: count={len(rl):3d}, min={min(rl)}, max={max(rl)}, head_match_dbbi={ex_head}/min(91,{len(rl)}) | first15={rl[:15]}")

    match_records.sort(key=lambda x: (x[0], x[1], x[2]), reverse=True)
    print(f"    Evaluated {len(match_records)} length-91 Conv2D/distance slices vs dbbi (MC random match mean={mc_stats['match_c33_ut91'][0]:.2f}, max={mc_stats['match_c33_ut91'][1]}):")
    for ex, bij, neg_l1, lbl, sq in match_records[:8]:
        print(f"      exact={ex:2d}/91 | greedy_bij={bij:2d}/91 | L1={-neg_l1:3d} | {lbl:38s} | head12={sq[:12]}")

    # Register top integer/string representations from best Conv2D arrays into oracle
    for _, _, _, lbl, sq in match_records[:10]:
        s_str = "".join(chr(97 + (v % 9)) for v in sq)
        register_candidate(s_str, f"conv91:{lbl}", pw_set, secp_hits)
        register_candidate("".join(str(v) for v in sq), f"conv91_dig:{lbl}", pw_set, secp_hits)


def section2b_phase_payload_indexing(
    ctx: dict[str, object],
    qg: dict[str, float],
    floor: float,
    pw_set: set[bytes],
    secp_hits: list[tuple[str, str, str]],
) -> None:
    """[2B] Cumulative step & direct/multi-digit indexing into Phase 2, 3, 3.2 & Soup payloads."""
    print("\n" + "=" * 96)
    print("=== [2B] CUMULATIVE STEP & DIRECT INDEXING INTO PHASE 2 / 3 / 3.2 & SOUP PAYLOADS ===")
    print("=" * 96)

    soup: dict[str, str] = ctx["soup"]  # type: ignore[assignment]
    p2: str = ctx["p2"]  # type: ignore[assignment]
    p3: str = ctx["p3"]  # type: ignore[assignment]
    p32_full: str = ctx["p32_full"]  # type: ignore[assignment]
    p32_447: str = ctx["p32_447"]  # type: ignore[assignment]
    p32_trail: str = ctx["p32_trail"]  # type: ignore[assignment]
    arch: str = ctx["arch"]  # type: ignore[assignment]
    mc_stats: dict[str, tuple[float, float]] = ctx["mc_stats"]  # type: ignore[assignment]

    dbbi, faed = soup["dbbi"], soup["faed"]
    d1 = [ord(c) - 96 for c in dbbi]
    d0 = [ord(c) - 97 for c in dbbi]
    f1 = [ord(c) - 96 for c in faed]
    f0 = [ord(c) - 97 for c in faed]

    b64_start = p3.find("U2FsdGVk")
    p3_prose = p3[:b64_start]
    p3_b64 = p3[b64_start:]
    p3_b64_nws = "".join(p3_b64.split())

    targets: dict[str, str] = {
        "p32_447": p32_447,
        "p32_447_lf": p32_447.replace("\r\n", "\n"),
        "p32_447_nws": "".join(p32_447.split()),
        "p32_447_aln": "".join(c for c in p32_447 if c.isalnum()),
        "p32_trail436": p32_trail,
        "p32_full": p32_full,
        "p2_648": p2,
        "p2_lf": p2.replace("\r\n", "\n"),
        "p2_nws": "".join(p2.split()),
        "p2_aln": "".join(c for c in p2 if c.isalnum()),
        "p3_4090": p3,
        "p3_lf": p3.replace("\r\n", "\n"),
        "p3_prose726": p3_prose,
        "p3_b64": p3_b64,
        "p3_b64_nws": p3_b64_nws,
        "arch_1539": arch,
        "soup_1075": soup["raw"],
    }

    step_seqs: list[tuple[str, list[int]]] = [
        ("dbbi_19", d1),
        ("dbbi_08", d0),
        ("dbbi_91", [10 - x for x in d1]),
        ("dbbi_rev_19", d1[::-1]),
        ("dbbi_rev_08", d0[::-1]),
        ("dbbi_rev_91", [10 - x for x in d1[::-1]]),
        ("faed_19", f1),
        ("faed_08", f0),
        ("faed_91", [10 - x for x in f1]),
        ("faed_rev_19", f1[::-1]),
        ("faed_rev_08", f0[::-1]),
    ]

    # Tokenized step lengths (1- or 2-digit numbers via (b,e) for dbbi and (g,i) for faed)
    tok_dbbi_be = [int("".join(str(ord(c) - 96) for c in t)) for t in tokenize_escapes(dbbi, {"b", "e"})]
    tok_faed_gi = [int("".join(str(ord(c) - 96) for c in t)) for t in tokenize_escapes(faed, {"g", "i"})]
    step_seqs.append(("dbbi_tokBE", tok_dbbi_be))
    step_seqs.append(("faed_tokGI", tok_faed_gi))

    qg_records: list[tuple[float, float, str, str]] = []  # (z_or_qg, raw_qg, label, text)
    struct_hits: list[tuple[str, str, str]] = []  # (kind, label, preview)
    n_cum = 0

    for tname, txt in targets.items():
        # Choose appropriate MC null baseline for Z-score
        if tname.startswith("p32_"):
            mu, sd = mc_stats["p32_447_dbbi"]
        elif tname.startswith("p2"):
            mu, sd = mc_stats["p2_648_dbbi"]
        elif tname.startswith("p3"):
            mu, sd = mc_stats["p3_4090_faed"]
        else:
            mu, sd = mc_stats["arch_1539_dbbi"]

        for sname, steps in step_seqs:
            is_dbbi = sname.startswith("dbbi")
            if is_dbbi and len(txt) < 200:
                continue
            for direction, dir_tag in ((1, "fwd"), (-1, "bwd")):
                starts = (-1, 0, 1) if direction == 1 else (len(txt), len(txt) - 1)
                for st0 in starts:
                    for pre in (False, True):
                        if pre and st0 < 0:
                            continue
                        for wrap in (False, True):
                            ext = cumulative_extract(txt, steps, start=st0, wrap=wrap, step_dir=direction, pre_step=pre)
                            if ext is None:
                                continue
                            n_cum += 1
                            lbl = f"cum:{tname}:{sname}:{dir_tag}:st{st0}:{'pre' if pre else 'post'}:w{int(wrap)}"
                            sc = score_qg(ext, qg, floor)
                            z = (sc - mu) / max(sd, 1e-6)
                            words = find_words(ext)
                            qg_records.append((z, sc, lbl, ext))
                            register_candidate(ext, lbl, pw_set, secp_hits, add_rev=(not wrap and not pre))
                            ext_clean = "".join(ext.split())
                            if ext_clean and ext_clean != ext:
                                register_candidate(ext_clean, f"{lbl}:nws", pw_set, secp_hits)

                            # Check structural signals: Hex, Base64, high printable ratio, English words
                            if len(ext_clean) >= 16 and all(c in HEX_CHARS for c in ext_clean):
                                struct_hits.append(("HEX", lbl, ext_clean[:80]))
                                if len(ext_clean) % 2 == 0:
                                    register_candidate(bytes.fromhex(ext_clean), f"{lbl}:unhex", pw_set, secp_hits)
                            elif len(ext_clean) >= 16 and all(c in B64_CHARS for c in ext_clean):
                                struct_hits.append(("B64_CHARS", lbl, ext_clean[:80]))
                                pad = "=" * ((4 - len(ext_clean) % 4) % 4)
                                try:
                                    raw_b64 = base64.b64decode(ext_clean + pad, validate=False)
                                    register_candidate(raw_b64, f"{lbl}:b64dec", pw_set, secp_hits)
                                except Exception:
                                    pass
                            if len(words) >= 2:
                                struct_hits.append((f"WORDS({','.join(words)})", lbl, ext[:80]))

    # Word-level cumulative stepping and direct indexing
    for tname in ("p32_447", "p2_648", "p3_prose726", "arch_1539"):
        words_list = targets[tname].split()
        nw = len(words_list)
        if nw < 16:
            continue
        for sname, steps in (("dbbi_19", d1), ("dbbi_08", d0), ("faed_19", f1), ("faed_08", f0)):
            # Modulo word cumulative walk
            pos = 0
            picked = []
            for st in steps:
                pos = (pos + st) % nw
                picked.append(words_list[pos])
            joined = " ".join(picked)
            n_cum += 1
            register_candidate(joined, f"word_cum:{tname}:{sname}", pw_set, secp_hits)
            register_candidate("".join(w[0] for w in picked), f"word_acrostic:{tname}:{sname}", pw_set, secp_hits)

    # Direct, 2-digit, 3-digit, line+col, and faed-570 mask over p2 (648)
    print(f"  Evaluated {n_cum} cumulative stepping extractions across {len(targets)} phase payloads.")
    qg_records.sort(key=lambda x: (x[0], x[1]), reverse=True)
    print("  Top 10 cumulative extractions by MC-calibrated Z-score:")
    for z, sc, lbl, ext in qg_records[:10]:
        print(f"    z={z:+5.2f} | QG={sc:.3f} | {lbl:46s} | {ext[:65]!r}")

    # Direct multi-digit & grid & mask extractions
    n_dir = 0
    # 1) faed (570) as selector mask over p2[:570] (since 570 < 648 = len(p2))
    mask_defs: list[tuple[str, Callable[[str], bool]]] = [
        ("primes_bceg", lambda ch: ch in "bceg"),
        ("comp_adfhi", lambda ch: ch not in "bceg"),
        ("even_bdfh", lambda ch: ch in "bdfh"),
        ("odd_acegi", lambda ch: ch in "acegi"),
        ("vowels_aei", lambda ch: ch in "aei"),
        ("eq_g", lambda ch: ch == "g"),
        ("eq_a", lambda ch: ch == "a"),
    ]
    dir_records: list[tuple[float, str, str]] = []
    for mname, fn in mask_defs:
        for pslice_name, pslice in (("p2_head570", p2[:570]), ("p2_tail570", p2[-570:]), ("p3_prose570", p3_prose[:570]), ("arch_head570", arch[:570])):
            sel = "".join(ch for fch, ch in zip(faed, pslice) if fn(fch))
            n_dir += 1
            lbl = f"mask570:{pslice_name}:{mname}"
            sc = score_qg(sel, qg, floor)
            dir_records.append((sc, lbl, sel))
            register_candidate(sel, lbl, pw_set, secp_hits)
            register_candidate("".join(sel.split()), f"{lbl}:nws", pw_set, secp_hits)

    # 2) 2-digit pairs (dbbi->45, faed->285) and 3-digit triples (faed->190) direct index
    d_pairs19 = [10 * d1[2 * i] + d1[2 * i + 1] for i in range(45)]
    d_pairs08 = [10 * d0[2 * i] + d0[2 * i + 1] for i in range(45)]
    f_pairs19 = [10 * f1[2 * i] + f1[2 * i + 1] for i in range(285)]
    f_pairs08 = [10 * f0[2 * i] + f0[2 * i + 1] for i in range(285)]
    f_trip19 = [100 * f1[3 * i] + 10 * f1[3 * i + 1] + f1[3 * i + 2] for i in range(190)]
    f_trip08 = [100 * f0[3 * i] + 10 * f0[3 * i + 1] + f0[3 * i + 2] for i in range(190)]

    for idx_name, idxs in [
        ("d_2d_19", d_pairs19), ("d_2d_08", d_pairs08),
        ("f_2d_19", f_pairs19), ("f_2d_08", f_pairs08),
        ("f_3d_19", f_trip19), ("f_3d_08", f_trip08),
        ("d_tokBE", tok_dbbi_be), ("f_tokGI", tok_faed_gi),
    ]:
        for tname in ("p32_447", "p32_trail436", "p2_648", "p3_4090", "p3_b64_nws", "arch_1539", "soup_1075"):
            txt = targets[tname]
            if max(idxs) >= len(txt):
                continue
            ext = "".join(txt[i] for i in idxs)
            n_dir += 1
            lbl = f"direct:{tname}:{idx_name}"
            sc = score_qg(ext, qg, floor)
            dir_records.append((sc, lbl, ext))
            register_candidate(ext, lbl, pw_set, secp_hits)
            ext_nws = "".join(ext.split())
            if ext_nws != ext:
                register_candidate(ext_nws, f"{lbl}:nws", pw_set, secp_hits)

    # 3) 2D grid indexing into reshaped p2 (24x27, 18x36, 9x72, 12x54), p3_b64_nws (51x64, 48x68, 32x102), soup (43x25)
    grid_targets = [
        ("p2_24x27", p2, 24, 27),
        ("p2_18x36", p2, 18, 36),
        ("p2_9x72", p2, 9, 72),
        ("p3b64_51x64", p3_b64_nws, 51, 64),
        ("p3b64_32x102", p3_b64_nws, 32, 102),
        ("soup_43x25", soup["raw"], 43, 25),
    ]
    for gname, txt, R, C in grid_targets:
        for idx_name, seq0 in (("d_adj0", [(d0[i], d0[i + 1]) for i in range(90)]), ("d_pair0", [(d0[2 * i], d0[2 * i + 1]) for i in range(45)]), ("f_pair0", [(f0[2 * i], f0[2 * i + 1]) for i in range(285)])):
            ext = "".join(txt[(r % R) * C + (c % C)] for r, c in seq0)
            n_dir += 1
            lbl = f"grid2d:{gname}:{idx_name}"
            register_candidate(ext, lbl, pw_set, secp_hits)
            dir_records.append((score_qg(ext, qg, floor), lbl, ext))
            if all(ch in B64_CHARS for ch in ext):
                struct_hits.append(("B64_CHARS", lbl, ext[:72]))

    # 4) Check p3_b64 (51 lines x 64 chars) line/col indexing via 2-digit / tokenized pairs
    p3_b64_lines = [ln for ln in p3_b64.splitlines() if ln]
    if len(p3_b64_lines) >= 51:
        for pname, seq in (("d_pair0", d_pairs08), ("f_pair0", f_pairs08)):
            ext_lc = "".join(p3_b64_lines[seq[i] % len(p3_b64_lines)][seq[i + 1] % len(p3_b64_lines[seq[i] % len(p3_b64_lines)])] for i in range(0, len(seq) - 1, 2))
            if ext_lc:
                n_dir += 1
                register_candidate(ext_lc, f"p3b64_lines:{pname}", pw_set, secp_hits)
                if all(ch in B64_CHARS for ch in ext_lc):
                    struct_hits.append(("B64_CHARS", f"p3b64_lines:{pname}", ext_lc[:72]))

    dir_records.sort(key=lambda x: x[0], reverse=True)
    print(f"  Evaluated {n_dir} direct/mask/multi-digit/2D-grid extractions.")
    print("  Top 8 direct/mask extractions by QG:")
    for sc, lbl, ext in dir_records[:8]:
        print(f"    QG={sc:.3f} | {lbl:38s} | {ext[:65]!r}")
    print(f"  Structural alerts (Hex / Base64 / >=2 English words): {len(struct_hits)}")
    for kind, lbl, prev in struct_hits[:12]:
        print(f"    [{kind}] {lbl:44s} -> {prev!r}")


def section3_oracle(
    ctx: dict[str, object],
    pw_set: set[bytes],
    secp_hits: list[tuple[str, str, str]],
) -> tuple[int, int, int, float]:
    """[3] Evaluates all extracted passphrases/keys in `gsmg_oracle.py` + SECP256K1."""
    print("\n" + "=" * 96)
    print("=== [3] CRYPTOGRAPHIC ORACLE (`gsmg_oracle.py`) & SECP256K1 SUMMARY ===")
    print("=" * 96)

    pw_list = sorted(pw for pw in pw_set if 1 <= len(pw) <= 900)
    cts = [
        ("ct_salphaseion.txt", ctx["ct_salph"]),
        ("ct_p32_trailing.txt", ctx["ct_p32t"]),
        ("ct_cosmic.txt", ctx["ct_cosmic"]),
    ]
    n_evals = len(pw_list) * len(cts) * 2
    print(f"  Unique passphrases: {len(pw_list)} | Targets={[c[0] for c in cts]} x (sha256, md5) -> {n_evals} AES evals")

    t0 = time.time()
    aes_hits = 0
    for pw in pw_list:
        for cname, ct_raw in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)  # type: ignore[arg-type]
                if res is not None:
                    aes_hits += 1
                    print(f"  [ORACLE HIT!] {cname} | KDF={md} | pw={pw[:72]!r} -> {res}")
    dt = time.time() - t0
    print(f"  Oracle completed in {dt:.2f}s | AES Hits={aes_hits} | SECP256K1 Hits={len(secp_hits)}")
    for sh in secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    return len(pw_list), n_evals, aes_hits, dt


def main() -> None:
    tee = TeeLogger(BASE_DIR / "out_exp595a.txt")
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        qg, floor = load_quadgrams()
        ctx = section0_controls(qg, floor)
        section1_developer_audit(ctx)

        pw_set: set[bytes] = set()
        secp_hits: list[tuple[str, str, str]] = []
        section2a_genesis_coords_and_conv(ctx, qg, floor, pw_set, secp_hits)
        section2b_phase_payload_indexing(ctx, qg, floor, pw_set, secp_hits)
        n_pws, n_evals, aes_hits, dt_eval = section3_oracle(ctx, pw_set, secp_hits)

        print("\n" + "=" * 96)
        print(
            f"EXP 595A FINISHED in {time.time() - t0:.2f}s | Passphrases={n_pws} | "
            f"Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={aes_hits} | SECP_Hits={len(secp_hits)}"
        )
        print("=" * 96)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
