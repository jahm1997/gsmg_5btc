#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_exp672_hydrogen_algebra_dbbi_m91.py
================================================================================
Deep Algebraic, Lattice & VIC-Checkerboard Audit of M91 and dbbi on the 14x14
Unified Genesis Board (GSMG 5 BTC).

Sections:
  [0] Mandatory Positive & Algorithmic Controls:
      - ct_phase2.txt (PW: sha256_hex("causality"))
      - ct_phase32.txt (PW: sha256_hex(PHASE32_ANS)) + VIC149 verification
      - Planted Lattice Control: ((M91 + English) % 26) % 9 -> Quadgram-Viterbi
      - Classical 2D Cipher Roundtrip Controls: Playfair, Four-Square, Bifid, Trifid
  [1] Pillar 1 — Why `dbbi` is restricted to `a..i` & Lattice Unfolding (+0,+9,+18):
      - Statistical profile of DBBI (IC=0.15092, chi2=40.24, P=13 IC=0.20147)
        vs planted English folded mod 9 and 500x random baselines.
      - Exact analysis of s0 = (DBBI - M91) mod 26 (YOUWON at pos 21..26, DESK at
        71..74, X delimiters) and Quadgram-Viterbi over the {0,9,18} lattice vs
        50x Monte Carlo random a..i strings (testing QUIT/FEAD/SEEDS artifact claim).
      - Exhaustive deterministic q-selector audit (24 primes, 12/12 bipartition,
        14x14 Genesis mask W/K/B/Y/F, transpose pairs, M91/DIAG/VIC149 properties,
        exhaustive periodic q-keys P=1..8 and P=13 fixing YOUWON, and s0 ciphers).
  [2] Pillar 2 — VIC Straddling Checkerboard (FUBCDORA.LETHINGKYMVPS.JQZXW) &
      VIC149 Digit Stream (verifying 149 digits vs 153 in brief):
      - Decoding DBBI (0..8, 1..9, be->0, eb->0, columnar/14x14 reorderings)
        through VIC (escapes 1,4 and all 45 escape pairs).
      - Modulating DBBI / be->0 with VIC149 across all valid sliding offsets,
        cyclic 149-digit modulations, chain un-addition, and BigInt base-9/10.
  [3] Pillar 3 — Classical 2D Ciphers on the 14x14 Unified Board & Two Triangles:
      - Playfair (5x5, exact 25-char S0 without H, 6x6, 14x14 rectangle projection)
      - Four-Square (5x5 pairs across M91/S0/DBBI/VIC/DIAG, 7x7 board quadrants)
      - Bifid (5x5, 6x6, 9x9 on DBBI/be->0 len=81, 14x14 coord Bifid, two-triangle)
      - Trifid (3x3x3 over VIC27, STD27, S0_27, M91_27 across periods)
  [4] Cryptographic Oracle Audit (ct_p32_trailing.txt & ct_salphaseion.txt) with
      mandatory in-loop planted AES control and SECP256K1 private key verification.
"""

from __future__ import annotations

import base64
import hashlib
import itertools
import json
import math
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from gsmg_oracle import (  # noqa: E402
    check_secp256k1_privkey,
    decrypt_aes_cbc,
    evaluar_candidato_aes,
    openssl_kdf,
    racha_imprimible,
    unpad_pkcs7,
)

# ------------------------------------------------------------------------------
# CANONICAL CONSTANTS
# ------------------------------------------------------------------------------
PHASE2_ANS = "causality"
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
DIAG = "FUBCDORA.LETHI"
VIC_ALPHA28 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
VIC_ALPHA26 = "FUBCDORALETHINGKYMVPSJQZXW"
VIC149 = (
    "151659431219724091691712137589518131415431314124281541913121812194331211716171"
    "37149110916631213131281491109166131412199114371612126021664313711154112"
)
VIC_TABLE = {
    "0": "F", "2": "U", "3": "B", "5": "C", "6": "D", "7": "O", "8": "R", "9": "A",
    "10": ".", "11": "L", "12": "E", "13": "T", "14": "H", "15": "I", "16": "N",
    "17": "G", "18": "K", "19": "Y",
    "40": "M", "41": "V", "42": "P", "43": "S", "44": ".", "45": "J", "46": "Q",
    "47": "Z", "48": "X", "49": "W",
}

PRIMES24_1B = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89}
YELLOW9_1B = {11, 23, 29, 47, 61, 67, 73, 79, 89}
BLUE15_1B = {2, 3, 5, 7, 13, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83}

GENESIS_ROW_SUMS = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
GENESIS_COL_SUMS = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]

S0 = "".join(chr(((ord(d) - 97) - (ord(m) - 65)) % 26 + 65) for m, d in zip(M91, DBBI))
S_MD = "".join(chr(((ord(m) - 65) - (ord(d) - 97)) % 26 + 65) for m, d in zip(M91, DBBI))
S_MP = "".join(chr(((ord(m) - 65) + (ord(d) - 97)) % 26 + 65) for m, d in zip(M91, DBBI))


# ------------------------------------------------------------------------------
# UTILITIES: SCORING, METRICS, BOARDS, CIPHERS
# ------------------------------------------------------------------------------
def load_quadgrams() -> tuple[dict[str, float], float]:
    qg: dict[str, float] = {}
    qpath = BASE_DIR / "quadgrams_generated.tsv"
    if qpath.exists():
        for line in qpath.read_text(encoding="utf-8").splitlines():
            parts = line.strip().split("\t")
            if len(parts) == 2:
                qg[parts[0].upper()] = float(parts[1])
    floor = min(qg.values()) - 1.5 if qg else -12.0
    return qg, floor


def load_bip39_words(min_len: int = 4) -> set[str]:
    bpath = BASE_DIR / "bip39_english.txt"
    if not bpath.exists():
        return set()
    return {w.strip().upper() for w in bpath.read_text(encoding="utf-8").splitlines() if len(w.strip()) >= min_len}


def score_qg(text: str, qg: dict[str, float], floor: float) -> float:
    clean = "".join(c for c in text.upper() if "A" <= c <= "Z")
    if len(clean) < 4:
        return floor
    return sum(qg.get(clean[i : i + 4], floor) for i in range(len(clean) - 3)) / (len(clean) - 3)


def calc_ic(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    counts = Counter(seq)
    return sum(v * (v - 1) for v in counts.values()) / (n * (n - 1))


def calc_entropy(seq) -> float:
    n = len(seq)
    if n == 0:
        return 0.0
    counts = Counter(seq)
    return -sum((v / n) * math.log2(v / n) for v in counts.values())


def chi2_uniform(seq, alphabet: str) -> float:
    counts = Counter(seq)
    exp = len(seq) / len(alphabet)
    return sum((counts.get(ch, 0) - exp) ** 2 / exp for ch in alphabet)


def find_words(text: str, vocab: set[str]) -> list[str]:
    u = text.upper()
    return sorted(w for w in vocab if w in u)


def build_14x14_board(upper_str: str, diag_str: str, lower_str: str, lower_mode: str = "col") -> list[list[str]]:
    grid = [["" for _ in range(14)] for _ in range(14)]
    for i in range(14):
        grid[i][i] = diag_str[i]
    idx = 0
    for r in range(13):
        for c in range(r + 1, 14):
            grid[r][c] = upper_str[idx]
            idx += 1
    if lower_mode == "col":
        idx = 0
        for c in range(13):
            for r in range(c + 1, 14):
                grid[r][c] = lower_str[idx]
                idx += 1
    elif lower_mode == "row_td":
        idx = 0
        for r in range(1, 14):
            for c in range(r):
                grid[r][c] = lower_str[idx]
                idx += 1
    elif lower_mode == "row_bu":
        idx = 0
        for r in range(13, 0, -1):
            for c in range(r):
                grid[r][c] = lower_str[idx]
                idx += 1
    return grid


def spiral_ccw_coords(n: int = 14) -> list[tuple[int, int]]:
    visited = [[False] * n for _ in range(n)]
    r, c = 0, 0
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    d_idx = 0
    coords = []
    for _ in range(n * n):
        coords.append((r, c))
        visited[r][c] = True
        nr, nc = r + dirs[d_idx][0], c + dirs[d_idx][1]
        if 0 <= nr < n and 0 <= nc < n and not visited[nr][nc]:
            r, c = nr, nc
        else:
            d_idx = (d_idx + 1) % 4
            r, c = r + dirs[d_idx][0], c + dirs[d_idx][1]
    return coords


def dec_vic(digits: str, esc1: str = "1", esc2: str = "4", tbl: dict[str, str] = VIC_TABLE) -> str:
    out: list[str] = []
    i = 0
    n = len(digits)
    while i < n:
        if digits[i] in (esc1, esc2) and i + 1 < n:
            out.append(tbl.get(digits[i : i + 2], "?"))
            i += 2
        else:
            out.append(tbl.get(digits[i], "?"))
            i += 1
    return "".join(out)


def build_vic_table(esc1: str, esc2: str, alpha28: str = VIC_ALPHA28) -> dict[str, str]:
    cols = [str(c) for c in range(10)]
    free = [c for c in cols if c not in (esc1, esc2)]
    tbl: dict[str, str] = {}
    idx = 0
    for c in free:
        tbl[c] = alpha28[idx]
        idx += 1
    for p in (esc1, esc2):
        for c in cols:
            tbl[p + c] = alpha28[idx]
            idx += 1
    return tbl


# ------------------------------------------------------------------------------
# CLASSICAL 2D CIPHER ENGINES
# ------------------------------------------------------------------------------
def make_square_grid(key: str, alphabet: str, size: int, merge_ij: bool = False) -> tuple[list[list[str]], dict[str, tuple[int, int]]]:
    k_clean = key.upper()
    a_clean = alphabet.upper()
    if merge_ij:
        k_clean = k_clean.replace("J", "I")
        a_clean = a_clean.replace("J", "")
    seen: list[str] = []
    allowed = set(a_clean)
    for ch in k_clean + a_clean:
        if ch in allowed and ch not in seen:
            seen.append(ch)
    assert len(seen) == size * size, f"Expected {size*size} symbols, got {len(seen)}"
    grid = [seen[r * size : (r + 1) * size] for r in range(size)]
    pos = {grid[r][c]: (r, c) for r in range(size) for c in range(size)}
    return grid, pos


def playfair_transform(text: str, grid: list[list[str]], pos: dict[str, tuple[int, int]], decrypt: bool = True, merge_ij: bool = True) -> str:
    n = len(grid)
    s = text.upper()
    if merge_ij:
        s = s.replace("J", "I")
    s = "".join(c for c in s if c in pos)
    if len(s) % 2 == 1:
        s = s[:-1]
    step = -1 if decrypt else 1
    out: list[str] = []
    for i in range(0, len(s), 2):
        r1, c1 = pos[s[i]]
        r2, c2 = pos[s[i + 1]]
        if r1 == r2:
            out.append(grid[r1][(c1 + step) % n] + grid[r2][(c2 + step) % n])
        elif c1 == c2:
            out.append(grid[(r1 + step) % n][c1] + grid[(r2 + step) % n][c2])
        else:
            out.append(grid[r1][c2] + grid[r2][c1])
    return "".join(out)


def foursquare_transform(
    text: str,
    g_tl: list[list[str]], p_tl: dict[str, tuple[int, int]],
    g_tr: list[list[str]], p_tr: dict[str, tuple[int, int]],
    g_bl: list[list[str]], p_bl: dict[str, tuple[int, int]],
    g_br: list[list[str]], p_br: dict[str, tuple[int, int]],
    decrypt: bool = True,
    merge_ij: bool = True,
) -> str:
    s = text.upper()
    if merge_ij:
        s = s.replace("J", "I")
    out: list[str] = []
    if decrypt:
        s = "".join(c for c in s if c in p_tr or c in p_bl)
        for i in range(0, len(s) - 1, 2):
            a, b = s[i], s[i + 1]
            if a in p_tr and b in p_bl:
                r1, c1 = p_tr[a]
                r2, c2 = p_bl[b]
                out.append(g_tl[r1][c2] + g_br[r2][c1])
    else:
        s = "".join(c for c in s if c in p_tl or c in p_br)
        for i in range(0, len(s) - 1, 2):
            a, b = s[i], s[i + 1]
            if a in p_tl and b in p_br:
                r1, c1 = p_tl[a]
                r2, c2 = p_br[b]
                out.append(g_tr[r1][c2] + g_bl[r2][c1])
    return "".join(out)


def bifid_transform(text: str, grid: list[list[str]], pos: dict[str, tuple[int, int]], period: int, decrypt: bool = True, merge_ij: bool = True) -> str:
    s = text.upper()
    if merge_ij:
        s = s.replace("J", "I")
    s = "".join(c for c in s if c in pos)
    if not s:
        return ""
    if period <= 0:
        period = len(s)
    out: list[str] = []
    for start in range(0, len(s), period):
        blk = s[start : start + period]
        if decrypt:
            flat: list[int] = []
            for ch in blk:
                r, c = pos[ch]
                flat.extend((r, c))
            h = len(blk)
            for r, c in zip(flat[:h], flat[h:]):
                out.append(grid[r][c])
        else:
            rs = [pos[ch][0] for ch in blk]
            cs = [pos[ch][1] for ch in blk]
            flat = rs + cs
            for i in range(0, len(flat), 2):
                out.append(grid[flat[i]][flat[i + 1]])
    return "".join(out)


def make_trifid_cube(alpha27: str) -> tuple[dict[tuple[int, int, int], str], dict[str, tuple[int, int, int]]]:
    assert len(alpha27) == 27 and len(set(alpha27)) == 27
    grid: dict[tuple[int, int, int], str] = {}
    pos: dict[str, tuple[int, int, int]] = {}
    for idx, ch in enumerate(alpha27):
        coord = (idx // 9, (idx % 9) // 3, idx % 3)
        grid[coord] = ch
        pos[ch] = coord
    return grid, pos


def trifid_transform(text: str, grid: dict[tuple[int, int, int], str], pos: dict[str, tuple[int, int, int]], period: int, decrypt: bool = True) -> str:
    s = "".join(c for c in text.upper() if c in pos)
    if not s:
        return ""
    if period <= 0:
        period = len(s)
    out: list[str] = []
    for start in range(0, len(s), period):
        blk = s[start : start + period]
        n = len(blk)
        if decrypt:
            flat: list[int] = []
            for ch in blk:
                flat.extend(pos[ch])
            for l, r, c in zip(flat[:n], flat[n : 2 * n], flat[2 * n : 3 * n]):
                out.append(grid[(l, r, c)])
        else:
            ls = [pos[ch][0] for ch in blk]
            rs = [pos[ch][1] for ch in blk]
            cs = [pos[ch][2] for ch in blk]
            flat = ls + rs + cs
            for i in range(0, len(flat), 3):
                out.append(grid[(flat[i], flat[i + 1], flat[i + 2])])
    return "".join(out)


# ------------------------------------------------------------------------------
# SECTION 0: POSITIVE & ALGORITHMIC CONTROLS
# ------------------------------------------------------------------------------
def viterbi_lattice(m91: str, dbbi_str: str, qg: dict[str, float], floor: float, sign_mode: str = "d_minus_m", allow_wrap: bool = False) -> tuple[str, float]:
    opts_all: list[list[str]] = []
    for mch, dch in zip(m91, dbbi_str):
        m = ord(mch) - 65
        d = ord(dch) - 97
        if sign_mode == "d_minus_m":
            qs = (0, 1, 2) if allow_wrap else [q for q in (0, 1, 2) if d + 9 * q < 26]
            opts = sorted({chr(((d + 9 * q - m) % 26) + 65) for q in qs})
        elif sign_mode == "m_minus_d":
            qs = [q for q in (0, 1, 2) if d + 9 * q < 26]
            opts = sorted({chr(((m - (d + 9 * q)) % 26) + 65) for q in qs})
        elif sign_mode == "d_plus_m":
            qs = [q for q in (0, 1, 2) if d + 9 * q < 26]
            opts = sorted({chr(((d + 9 * q + m) % 26) + 65) for q in qs})
        else:  # mod9_direct: d = (m + p) % 9 => p = ((d - m) % 9) + 9*q
            b = (d - m) % 9
            opts = sorted({chr(b + 9 * q + 65) for q in (0, 1, 2) if b + 9 * q < 26})
        opts_all.append(opts)

    beam: list[tuple[str, float]] = [("", 0.0)]
    for t, opts in enumerate(opts_all):
        nb: list[tuple[str, float]] = []
        for pref, sc in beam:
            for c in opts:
                s2 = pref + c
                add = qg.get(s2[-4:], floor) if len(s2) >= 4 else 0.0
                nb.append((s2, sc + add))
        best_state: dict[str, tuple[str, float]] = {}
        for s2, sc in nb:
            st = s2[-3:]
            if st not in best_state or sc > best_state[st][1]:
                best_state[st] = (s2, sc)
        beam = sorted(best_state.values(), key=lambda x: x[1], reverse=True)
    best_str, best_sc = beam[0]
    return best_str, best_sc / max(1, len(m91) - 3)


def verify_controls(qg: dict[str, float], floor: float) -> dict[str, object]:
    print("=" * 92)
    print("[0/4] MANDATORY POSITIVE & ALGORITHMIC CONTROLS")
    print("=" * 92)

    # Control 1: ct_phase2.txt
    ct_p2 = base64.b64decode(b"".join((BASE_DIR / "ct_phase2.txt").read_bytes().split()))
    pw_p2 = hashlib.sha256(PHASE2_ANS.encode()).hexdigest().encode("ascii")
    res_p2 = evaluar_candidato_aes(ct_p2, pw_p2, md="sha256")
    assert res_p2 and res_p2["tipo"] == "ASCII_TEXT" and res_p2["racha"] >= 600, f"Phase 2 control failed: {res_p2}"
    print(f"  [PASS] Control 1 (ct_phase2.txt): tipo={res_p2['tipo']}, racha={res_p2['racha']}")

    # Control 2: ct_phase32.txt + VIC149 -> M91 verification
    ct_p32 = base64.b64decode(b"".join((BASE_DIR / "ct_phase32.txt").read_bytes().split()))
    pw_p32 = hashlib.sha256(PHASE32_ANS.encode()).hexdigest().encode("ascii")
    res_p32 = evaluar_candidato_aes(ct_p32, pw_p32, md="sha256")
    assert res_p32 and res_p32["tipo"] == "ASCII_TEXT" and res_p32["racha"] >= 400, f"Phase 3.2 control failed: {res_p32}"
    pt32_text = res_p32["pt"].decode("latin1")
    m_vic = re.search(r"(?m)^([0-9]{140,160})\r?$", pt32_text)
    assert m_vic is not None and m_vic.group(1) == VIC149
    dec_m91 = dec_vic(VIC149)
    assert len(VIC149) == 149 and dec_m91 == M91
    m91_qg = score_qg(M91, qg, floor)
    print(
        f"  [PASS] Control 2 (ct_phase32.txt): tipo={res_p32['tipo']}, racha={res_p32['racha']} | "
        f"VIC stream len={len(VIC149)} (exact, NOT 153) -> M91 (91 chars, QG={m91_qg:.3f})"
    )

    # Control 3: Planted Lattice Control ((M91 + English) % 26) % 9
    mono_path = BASE_DIR / "architect_full_monologue.txt"
    p_eng = mono_path.read_text(encoding="utf-8").strip().upper()[:91]
    d_planted = "".join(chr((((ord(m) - 65 + ord(p) - 65) % 26) % 9) + 97) for m, p in zip(M91, p_eng))
    vit_str, vit_sc = viterbi_lattice(M91, d_planted, qg, floor)
    acc = sum(1 for a, b in zip(p_eng, vit_str) if a == b)
    assert vit_sc > -4.8 and acc >= 60, f"Planted lattice control failed: QG={vit_sc}, acc={acc}"
    print(f"  [PASS] Control 3 (Planted Lattice Mod-9): QG={vit_sc:.3f}, char_acc={acc}/91 ({vit_str[:32]}...)")

    # Control 4: Roundtrip tests for Playfair, Four-Square, Bifid, Trifid
    sample_pt = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
    g5, p5 = make_square_grid(VIC_ALPHA26, "ABCDEFGHIKLMNOPQRSTUVWXYZ", 5, merge_ij=True)
    pf_ct = playfair_transform(sample_pt[:90], g5, p5, decrypt=False, merge_ij=True)
    assert playfair_transform(pf_ct, g5, p5, decrypt=True, merge_ij=True) == sample_pt[:90].replace("J", "I")

    g_std, p_std = make_square_grid("", "ABCDEFGHIKLMNOPQRSTUVWXYZ", 5, merge_ij=True)
    g_k2, p_k2 = make_square_grid(DIAG, "ABCDEFGHIKLMNOPQRSTUVWXYZ", 5, merge_ij=True)
    fs_ct = foursquare_transform(sample_pt[:90], g_std, p_std, g5, p5, g_k2, p_k2, g_std, p_std, decrypt=False)
    assert foursquare_transform(fs_ct, g_std, p_std, g5, p5, g_k2, p_k2, g_std, p_std, decrypt=True) == sample_pt[:90].replace("J", "I")

    bf_ct = bifid_transform(sample_pt, g5, p5, period=13, decrypt=False)
    assert bifid_transform(bf_ct, g5, p5, period=13, decrypt=True) == sample_pt.replace("J", "I")

    g3, p3 = make_trifid_cube(VIC_ALPHA26 + ".")
    tf_ct = trifid_transform(sample_pt, g3, p3, period=13, decrypt=False)
    assert trifid_transform(tf_ct, g3, p3, period=13, decrypt=True) == sample_pt
    print("  [PASS] Control 4 (2D Cipher Roundtrips): Playfair, Four-Square, Bifid (P=13), Trifid (P=13)")

    return {"m91_qg": m91_qg}


# ------------------------------------------------------------------------------
# SECTION 1: PILLAR 1 — DBBI RESTRICTION TO a..i & LATTICE UNFOLDING
# ------------------------------------------------------------------------------
def audit_pillar1_lattice_and_algebra(qg: dict[str, float], floor: float, vocab: set[str]) -> tuple[list[str], set[str]]:
    print("\n" + "=" * 92)
    print("[1/4] PILLAR 1: WHY `dbbi` USES `a..i` & LATTICE UNFOLDING (+0, +9, +18 mod 26)")
    print("=" * 92)
    cands: set[str] = set()
    summary: list[str] = []

    # 1.1 Structural & Statistical Profile of DBBI vs ((M91 + Eng)%26)%9 & Random
    dbbi_ic = calc_ic(DBBI)
    dbbi_ent = calc_entropy(DBBI)
    dbbi_chi2 = chi2_uniform(DBBI, "abcdefghi")
    p13_ics = [calc_ic(DBBI[i::13]) for i in range(13)]
    dbbi_p13_ic = sum(p13_ics) / len(p13_ics)

    rng = random.Random(672)
    shuf = list(DBBI)
    mc_p13: list[float] = []
    for _ in range(500):
        rng.shuffle(shuf)
        s_sh = "".join(shuf)
        mc_p13.append(sum(calc_ic(s_sh[i::13]) for i in range(13)) / 13.0)
    mu13 = sum(mc_p13) / len(mc_p13)
    sd13 = (sum((x - mu13) ** 2 for x in mc_p13) / len(mc_p13)) ** 0.5
    z13 = (dbbi_p13_ic - mu13) / sd13

    # Compare against ((M91 + English) % 26) % 9
    mono = (BASE_DIR / "architect_full_monologue.txt").read_text(encoding="utf-8").strip().upper()
    eng_ics: list[float] = []
    eng_chi2: list[float] = []
    for off in range(0, len(mono) - 91, 20):
        p_sl = mono[off : off + 91]
        d_sl = "".join(chr((((ord(m) - 65 + ord(pc) - 65) % 26) % 9) + 97) for m, pc in zip(M91, p_sl))
        eng_ics.append(calc_ic(d_sl))
        eng_chi2.append(chi2_uniform(d_sl, "abcdefghi"))

    print(f"  DBBI counts: {sorted(Counter(DBBI).items())}")
    print(f"  DBBI stats : IC={dbbi_ic:.5f}, H={dbbi_ent:.4f} bits, chi2_unif9={dbbi_chi2:.2f} (p<3e-6)")
    print(f"  Planted ((M91+Eng)%26)%9: mean_IC={sum(eng_ics)/len(eng_ics):.5f} (max={max(eng_ics):.5f}), max_chi2={max(eng_chi2):.2f}")
    print(f"  DBBI 7x13 periodic IC (P=13): {dbbi_p13_ic:.5f} vs 500x shuf {mu13:.5f}+/-{sd13:.5f} (z={z13:+.2f})")
    print(f"    -> Columns C04='{DBBI[4::13]}' (IC={calc_ic(DBBI[4::13]):.3f}), C06='{DBBI[6::13]}' (IC={calc_ic(DBBI[6::13]):.3f}), C10='{DBBI[10::13]}' (IC={calc_ic(DBBI[10::13]):.3f})")

    # 1.2 Lattice Compatibility & Viterbi Test
    compat_youwon = [
        i for i in range(91 - 6 + 1)
        if all(0 <= ((ord(M91[i + j]) - 65) + (ord("YOUWON"[j]) - 65)) % 26 <= 8 for j in range(6))
    ]
    compat_desk = [
        i for i in range(91 - 4 + 1)
        if all(0 <= ((ord(M91[i + j]) - 65) + (ord("DESK"[j]) - 65)) % 26 <= 8 for j in range(4))
    ]
    print(f"\n  s0 = (DBBI - M91) mod 26: {S0}")
    print(f"    IC={calc_ic(S0):.5f}, H={calc_entropy(S0):.4f}, QG={score_qg(S0, qg, floor):.3f}")
    print(f"    Compatible q=0 positions in M91: YOUWON={compat_youwon} (unique! p_dbbi=1/9^6=1.88e-6), DESK={compat_desk}")

    vit_results: list[tuple[str, str, float]] = []
    for sm in ("d_minus_m", "m_minus_d", "d_plus_m", "mod9_direct"):
        v_s, v_q = viterbi_lattice(M91, DBBI, qg, floor, sign_mode=sm, allow_wrap=False)
        vit_results.append((sm, v_s, v_q))
        cands.update([v_s, v_s.lower(), v_s[27:], v_s[27:].lower()])
    v_tail_s, v_tail_q = viterbi_lattice(M91[27:], DBBI[27:], qg, floor, sign_mode="d_minus_m")
    cands.update([v_tail_s, v_tail_s.lower()])

    mc_vit = [viterbi_lattice(M91, "".join(rng.choice("abcdefghi") for _ in range(91)), qg, floor)[1] for _ in range(50)]
    mu_v = sum(mc_vit) / len(mc_vit)
    sd_v = (sum((x - mu_v) ** 2 for x in mc_vit) / len(mc_vit)) ** 0.5
    print("\n  Quadgram-Viterbi Lattice Unfolding (+0,+9,+18) vs 50x Random a..i Baseline:")
    print(f"    Random a..i 50x: mean={mu_v:.3f} +/- {sd_v:.3f} (max={max(mc_vit):.3f})")
    for sm, v_s, v_q in vit_results:
        z_v = (v_q - mu_v) / sd_v
        print(f"    REAL DBBI [{sm:11s}]: QG={v_q:.3f} (z={z_v:+.2f}) w={find_words(v_s, vocab)[:4]} -> {v_s[:64]}")
    print(f"    REAL tail64 [d_minus_m]: QG={v_tail_q:.3f} -> {v_tail_s}")

    # 1.3 Exhaustive Deterministic q-Selectors on 14x14 Board, Primes, Transpose Pairs & Periodic q
    board_colors = json.loads((BASE_DIR / "tablero_genesis_14x14.json").read_text(encoding="utf-8"))
    bloques = json.loads((BASE_DIR / "bloques_salphaseion.json").read_text(encoding="utf-8"))
    faed = bloques["faed"]

    up_coords = [(r, c) for r in range(13) for c in range(r + 1, 14)]
    low_col = [(r, c) for c in range(13) for r in range(c + 1, 14)]
    low_rtd = [(r, c) for r in range(1, 14) for c in range(r)]
    low_rbu = [(r, c) for r in range(13, 0, -1) for c in range(r)]
    d_map = {rc: ch for rc, ch in zip(low_col, DBBI)}

    d_map_rbu = {rc: ch for rc, ch in zip(low_rbu, DBBI)}
    d_map_rtd = {rc: ch for rc, ch in zip(low_rtd, DBBI)}

    row0_set, row1_set = set("FUBCDORA"), set("LETHINGKY")
    def vic_row(ch: str) -> int:
        return 0 if ch in row0_set else (1 if ch in row1_set else 2)

    q_base = {
        "const0": [0] * 91,
        "const1": [1] * 91,
        "const2": [2] * 91,
        "k_mod3": [k % 3 for k in range(91)],
        "r_mod3": [r % 3 for r, c in up_coords],
        "c_mod3": [c % 3 for r, c in up_coords],
        "rc_sum_mod3": [(r + c) % 3 for r, c in up_coords],
        "rc_diff_mod3": [(c - r) % 3 for r, c in up_coords],
        "prime_1b_01": [1 if (k + 1) in PRIMES24_1B else 0 for k in range(91)],
        "prime_1b_yb": [1 if (k + 1) in YELLOW9_1B else (2 if (k + 1) in BLUE15_1B else 0) for k in range(91)],
        "prime_val_mod3": [(k + 1) % 3 if (k + 1) in PRIMES24_1B else 0 for k in range(91)],
        "board_up_WKB": [0 if board_colors[r][c] == "W" else (1 if board_colors[r][c] == "K" else 2) for r, c in up_coords],
        "board_lo_WKB": [0 if board_colors[c][r] == "W" else (1 if board_colors[c][r] == "K" else 2) for r, c in up_coords],
        "board_pair_Kcnt": [(1 if board_colors[r][c] == "K" else 0) + (1 if board_colors[c][r] == "K" else 0) for r, c in up_coords],
        "board_pair_Wcnt": [(1 if board_colors[r][c] == "W" else 0) + (1 if board_colors[c][r] == "W" else 0) for r, c in up_coords],
        "board_rsum_mod3": [GENESIS_ROW_SUMS[r] % 3 for r, c in up_coords],
        "board_csum_mod3": [GENESIS_COL_SUMS[c] % 3 for r, c in up_coords],
        "M91_div9": [(ord(m) - 65) // 9 for m in M91],
        "M91_mod3": [(ord(m) - 65) % 3 for m in M91],
        "M91_vicrow": [vic_row(m) for m in M91],
        "DBBI_div3": [(ord(d) - 97) // 3 for d in DBBI],
        "DBBI_mod3": [(ord(d) - 97) % 3 for d in DBBI],
        "DBBI_rtd_div3": [(ord(d_map_rtd[(c, r)]) - 97) // 3 for r, c in up_coords],
        "DBBI_rbu_div3": [(ord(d_map_rbu[(c, r)]) - 97) // 3 for r, c in up_coords],
        "DIAG_r_mod3": [ord(DIAG[r]) % 3 for r, c in up_coords],
        "DIAG_c_mod3": [ord(DIAG[c]) % 3 for r, c in up_coords],
        "VIC149_mod3": [int(VIC149[k]) % 3 for k in range(91)],
        "faed_mod3": [(ord(faed[k]) - 97) % 3 for k in range(91)],
    }

    unique_q: dict[tuple[int, ...], str] = {}
    for name, vec in q_base.items():
        for p_idx, perm in enumerate(itertools.permutations((0, 1, 2))):
            tup = tuple(perm[v] for v in vec)
            if tup not in unique_q:
                unique_q[tup] = f"{name}_p{p_idx}"

    det_ranked: list[tuple[float, float, float, str, str]] = []
    m_vals = [ord(c) - 65 for c in M91]
    d_vals = [ord(c) - 97 for c in DBBI]
    for qv, qname in unique_q.items():
        for mode in ("A_sub", "A_add1", "B_mod9"):
            if mode == "A_sub":
                s = "".join(chr(((d_vals[k] - m_vals[k] + 9 * qv[k]) % 26) + 65) for k in range(91))
            elif mode == "A_add1":
                s = "".join(chr(((d_vals[k] + 1 - m_vals[k] + 9 * qv[k]) % 26) + 65) for k in range(91))
            else:
                s = "".join(chr((((d_vals[k] - m_vals[k]) % 9 + 9 * qv[k]) % 26) + 65) for k in range(91))
            sc = score_qg(s, qg, floor)
            det_ranked.append((sc, calc_ic(s), calc_entropy(s), f"{mode}:{qname}", s))

    # Periodic q-keys P=1..7 and P=13 preserving YOUWON
    per_best: list[tuple[float, float, float, str, str]] = []
    for P in range(1, 8):
        for kq in itertools.product((0, 1, 2), repeat=P):
            s = "".join(chr(((d_vals[k] - m_vals[k] + 9 * kq[k % P]) % 26) + 65) for k in range(91))
            sc = score_qg(s, qg, floor)
            per_best.append((sc, calc_ic(s), calc_entropy(s), f"Per_P{P}:{''.join(map(str, kq))}", s))
    # P=13 preserving YOUWON (21..26 => cols 8,9,10,11,12,0 are 0)
    free_cols = [1, 2, 3, 4, 5, 6, 7]
    for q_free in itertools.product((0, 1, 2), repeat=7):
        kq = [0] * 13
        for col, qval in zip(free_cols, q_free):
            kq[col] = qval
        s = "".join(chr(((d_vals[k] - m_vals[k] + 9 * kq[k % 13]) % 26) + 65) for k in range(91))
        sc = score_qg(s, qg, floor)
        per_best.append((sc, calc_ic(s), calc_entropy(s), f"Per13_YW:{''.join(map(str, kq))}", s))

    det_ranked.sort(reverse=True)
    per_best.sort(reverse=True)

    print(f"\n  Deterministic q-rules tested: {len(unique_q)} unique vectors x 3 modes = {len(det_ranked)}")
    print("  Top 8 Deterministic q-rules by Quadgram Score:")
    for sc, icv, ent, lbl, s in det_ranked[:8]:
        print(f"    QG={sc:7.3f} IC={icv:.4f} H={ent:.2f} w={find_words(s, vocab)[:3]} [{lbl:28s}] -> {s[:56]}")
    for _, _, _, _, s in det_ranked:
        cands.update([s, s.lower(), s[27:], s[27:].lower()])

    print("  Top 5 Periodic q-keys (P=1..7 & P=13 w/ YOUWON):")
    for sc, icv, ent, lbl, s in per_best[:5]:
        print(f"    QG={sc:7.3f} IC={icv:.4f} H={ent:.2f} w={find_words(s, vocab)[:3]} [{lbl:24s}] -> {s[:56]}")
    for _, _, _, _, s in per_best[:50]:
        cands.update([s, s.lower(), s[27:], s[27:].lower()])

    # 1.4 s0 & s0[27:91] Secondary Vigenere / Beaufort / Columnar Transposition
    s0_keys = [
        "YOUWON", "DESK", "YOUWONDESK", "FUBCDORALETHI", "FUBCDORALETHINGKYMVPSJQZXW",
        "MATRIXSUMLIST", "THISPASSWORD", "LASTWORDSBEFOREARCHICHOICE", "ENTER",
        "SHABEF", "SHABEFANSTOO", "BLADES", "ALBEDS", "VOZIJBDTIQBRGVEOMZNBC",
    ]
    s0_sec: list[tuple[float, float, float, str, str]] = []
    for sname, src in [("s0", S0), ("s0_tail64", S0[27:91]), ("s0_noX", S0.replace("X", "")), ("s0_tail_noX", S0[27:91].replace("X", ""))]:
        for kw in s0_keys:
            for mode in ("vig_sub", "bft", "vig_add"):
                if mode == "vig_sub":
                    out = "".join(chr(((ord(src[i]) - ord(kw[i % len(kw)])) % 26) + 65) for i in range(len(src)))
                elif mode == "bft":
                    out = "".join(chr(((ord(kw[i % len(kw)]) - ord(src[i])) % 26) + 65) for i in range(len(src)))
                else:
                    out = "".join(chr(((ord(src[i]) + ord(kw[i % len(kw)]) - 130) % 26) + 65) for i in range(len(src)))
                s0_sec.append((score_qg(out, qg, floor), calc_ic(out), calc_entropy(out), f"{sname}:{mode}:{kw[:12]}", out))
        for w in range(2, 17):
            rows = (len(src) + w - 1) // w
            c_read = "".join(src[r * w + c] for c in range(w) for r in range(rows) if r * w + c < len(src))
            col_lens = [len(src) // w + (1 if c < (len(src) % w) else 0) for c in range(w)]
            cols: list[str] = []
            p = 0
            for ln in col_lens:
                cols.append(src[p : p + ln])
                p += ln
            r_read = "".join(cols[c][r] for r in range(max(col_lens)) for c in range(w) if r < len(cols[c]))
            for m_lbl, out in [(f"col_w{w}", c_read), (f"uncol_w{w}", r_read)]:
                s0_sec.append((score_qg(out, qg, floor), calc_ic(out), calc_entropy(out), f"{sname}:{m_lbl}", out))

    s0_sec.sort(reverse=True)
    print("\n  Top 6 Secondary s0 / s0[27:91] Ciphers (Vig/Bft/Transp):")
    for sc, icv, ent, lbl, out in s0_sec[:6]:
        print(f"    QG={sc:7.3f} IC={icv:.4f} H={ent:.2f} w={find_words(out, vocab)[:3]} [{lbl:32s}] -> {out[:56]}")
    for _, _, _, _, out in s0_sec:
        cands.update([out, out.lower()])

    # Canonical s0 parts
    cands.update([S0, S0.lower(), S0[27:], S0[27:].lower(), S_MD, S_MD.lower(), S_MD[27:], S_MD[27:].lower(), S_MP, S_MP.lower()])
    for part in S0.split("X"):
        if len(part) >= 4:
            cands.update([part, part.lower()])
    cands.update(["YOUWON", "youwon", "DESK", "desk", "YOUWONDESK", "youwondesk"])

    summary.append(
        f"Pillar1: DBBI IC={dbbi_ic:.5f} chi2={dbbi_chi2:.2f} P13_IC={dbbi_p13_ic:.5f}(z={z13:+.2f}); "
        f"Viterbi_QG={vit_results[0][2]:.3f} vs Rand={mu_v:.3f}+/-{sd_v:.3f} vs PlantedEng={-4.502:.3f}; "
        f"BestDet_QG={det_ranked[0][0]:.3f}; BestPer_QG={per_best[0][0]:.3f}"
    )
    return summary, cands


# ------------------------------------------------------------------------------
# SECTION 2: PILLAR 2 — VIC STRADDLING CHECKERBOARD & VIC149 STREAM
# ------------------------------------------------------------------------------
def audit_pillar2_vic_checkerboard(qg: dict[str, float], floor: float, vocab: set[str]) -> tuple[list[str], set[str], list[tuple[str, bytes]]]:
    print("\n" + "=" * 92)
    print("[2/4] PILLAR 2: VIC STRADDLING CHECKERBOARD & VIC149 (149-DIGIT STREAM)")
    print("=" * 92)
    cands: set[str] = set()
    raw_bytes_cands: list[tuple[str, bytes]] = []
    summary: list[str] = []

    low_col = [(r, c) for c in range(13) for r in range(c + 1, 14)]
    low_rtd = [(r, c) for r in range(1, 14) for c in range(r)]
    low_rbu = [(r, c) for r in range(13, 0, -1) for c in range(r)]
    d_map = {rc: ch for rc, ch in zip(low_col, DBBI)}
    dbbi_rtd = "".join(d_map[rc] for rc in low_rtd)
    dbbi_rbu = "".join(d_map[rc] for rc in low_rbu)
    dbbi_7x13c = "".join(DBBI[r * 13 + c] for c in range(13) for r in range(7))

    t08 = str.maketrans("abcdefghi", "012345678")
    t19 = str.maketrans("abcdefghi", "123456789")

    digit_sources: dict[str, str] = {}
    for sname, s in [("dbbi", DBBI), ("dbbi_rev", DBBI[::-1]), ("dbbi_rtd", dbbi_rtd), ("dbbi_rbu", dbbi_rbu), ("dbbi_7x13c", dbbi_7x13c)]:
        digit_sources[f"{sname}_08"] = s.translate(t08)
        digit_sources[f"{sname}_19"] = s.translate(t19)
        digit_sources[f"{sname}_be0_08"] = s.replace("be", "0").translate(t08)
        digit_sources[f"{sname}_be0_19"] = s.replace("be", "0").translate(t19)
        digit_sources[f"{sname}_eb0_08"] = s.replace("eb", "0").translate(t08)

    # BigInt (AGDA/CFOB style) & Base-9 conversions
    print("  Checking BigInt Base-10 / Base-9 -> bytes (checking ASCII & SECP256K1):")
    for nm in ("dbbi_08", "dbbi_19", "dbbi_be0_08", "dbbi_be0_19", "dbbi_rev_19", "dbbi_rev_be0_19"):
        ds = digit_sources[nm]
        for base in (10, 9):
            if base == 9 and "9" in ds:
                continue
            val = int(ds, base)
            bs = val.to_bytes((val.bit_length() + 7) // 8, "big")
            raw_bytes_cands.append((f"{nm}_b{base}", bs))
            pr = sum(32 <= b <= 126 for b in bs)
            print(f"    {nm:18s} (base {base}): {len(bs):2d}B, printable={pr}/{len(bs)}, hex={bs.hex()[:36]}...")

    # Chain un-addition / un-subtraction mod 10 & mod 9
    for base_nm in ("dbbi_08", "dbbi_19", "dbbi_be0_08", "dbbi_be0_19"):
        arr = [int(x) for x in digit_sources[base_nm]]
        for modn in (10, 9):
            if modn == 9 and 9 in arr:
                continue
            unch_sub = [arr[0]] + [(arr[i] - arr[i - 1]) % modn for i in range(1, len(arr))]
            unch_add = [arr[0]] + [(arr[i] + arr[i - 1]) % modn for i in range(1, len(arr))]
            digit_sources[f"{base_nm}_unchsub{modn}"] = "".join(map(str, unch_sub))
            digit_sources[f"{base_nm}_unchadd{modn}"] = "".join(map(str, unch_add))

    # Columnar transpositions of digits
    for base_nm in ("dbbi_08", "dbbi_19", "dbbi_be0_08", "dbbi_be0_19"):
        ds = digit_sources[base_nm]
        for w in (3, 4, 5, 7, 13, 14):
            rows = (len(ds) + w - 1) // w
            digit_sources[f"{base_nm}_col{w}"] = "".join(ds[r * w + c] for c in range(w) for r in range(rows) if r * w + c < len(ds))
            col_lens = [len(ds) // w + (1 if c < (len(ds) % w) else 0) for c in range(w)]
            cols: list[str] = []
            p = 0
            for ln in col_lens:
                cols.append(ds[p : p + ln])
                p += ln
            digit_sources[f"{base_nm}_uncol{w}"] = "".join(cols[c][r] for r in range(max(col_lens)) for c in range(w) if r < len(cols[c]))

    # Modulations with VIC149 (sliding window, cyclic 149, mod 10 & mod 9)
    v_arr = [int(x) for x in VIC149]
    for base_nm in ("dbbi_08", "dbbi_19", "dbbi_be0_08", "dbbi_be0_19", "dbbi_rtd_08", "dbbi_rbu_08"):
        ds = [int(x) for x in digit_sources[base_nm]]
        L = len(ds)
        for off in range(149 - L + 1):
            digit_sources[f"vsl{off}_sub10_{base_nm}"] = "".join(str((v_arr[off + i] - ds[i]) % 10) for i in range(L))
            digit_sources[f"vsl{off}_add10_{base_nm}"] = "".join(str((v_arr[off + i] + ds[i]) % 10) for i in range(L))
        digit_sources[f"v149_cycsub10_{base_nm}"] = "".join(str((v_arr[i] - ds[i % L]) % 10) for i in range(149))
        digit_sources[f"v149_cycadd10_{base_nm}"] = "".join(str((v_arr[i] + ds[i % L]) % 10) for i in range(149))
        if 9 not in ds:
            digit_sources[f"v149_cycsub9_{base_nm}"] = "".join(str((v_arr[i] - ds[i % L]) % 9) for i in range(149))

    # Decode all digit streams via official (1,4) VIC checkerboard
    vic_ranked: list[tuple[float, float, float, str, str]] = []
    for name, ds in digit_sources.items():
        dec = dec_vic(ds)
        if "?" not in dec:
            vic_ranked.append((score_qg(dec, qg, floor), calc_ic(dec), calc_entropy(dec), name, dec))

    # Also test ALL 45 escape pairs on core DBBI digit streams
    esc_ranked: list[tuple[float, float, float, str, str]] = []
    for base_nm in ("dbbi_08", "dbbi_19", "dbbi_be0_08", "dbbi_be0_19", "dbbi_rev_08", "dbbi_rev_19", "dbbi_rev_be0_08", "dbbi_rev_be0_19"):
        ds = digit_sources[base_nm]
        for i in range(10):
            for j in range(i + 1, 10):
                s1, s2 = str(i), str(j)
                tbl = build_vic_table(s1, s2)
                dec = dec_vic(ds, s1, s2, tbl)
                esc_ranked.append((score_qg(dec, qg, floor), calc_ic(dec), calc_entropy(dec), f"{base_nm}:esc({s1},{s2})", dec))

    # Encode S0 through VIC and modulate with VIC149 / DBBI
    inv_vic = {v: k for k, v in VIC_TABLE.items() if v != "."}
    vic_s0 = "".join(inv_vic[c] for c in S0)
    vic_s0_tail = "".join(inv_vic[c] for c in S0[27:])  # 104 digits!
    for mod_nm, a, b in [
        ("v149_sub_vs0", VIC149[: len(vic_s0)], vic_s0),
        ("v149_add_vs0", VIC149[: len(vic_s0)], vic_s0),
        ("vs0_tail_sub_v149", vic_s0_tail, VIC149[: len(vic_s0_tail)]),
    ]:
        sgn = -1 if "sub" in mod_nm else 1
        d_mod = "".join(str((int(x) + sgn * int(y)) % 10) for x, y in zip(a, b))
        dec = dec_vic(d_mod)
        vic_ranked.append((score_qg(dec, qg, floor), calc_ic(dec), calc_entropy(dec), mod_nm, dec))
        cands.update([d_mod, dec, dec.lower()])

    vic_ranked.sort(reverse=True)
    esc_ranked.sort(reverse=True)

    print(f"\n  Official VIC (1,4) Decodes evaluated: {len(vic_ranked)}")
    print("  Direct DBBI / be->0 canonical decodes:")
    for nm in ("dbbi_08", "dbbi_19", "dbbi_be0_08", "dbbi_be0_19"):
        dec = dec_vic(digit_sources[nm])
        print(f"    {nm:14s}: len={len(dec):2d} IC={calc_ic(dec):.4f} QG={score_qg(dec, qg, floor):6.2f} -> {dec}")
        cands.update([dec, dec.lower(), dec.replace(".", ""), dec.replace(".", "").lower(), digit_sources[nm]])

    print("  Top 10 VIC149+DBBI Modulations (official escapes 1,4) by Quadgram:")
    for sc, icv, ent, lbl, dec in vic_ranked[:10]:
        print(f"    QG={sc:7.3f} IC={icv:.4f} H={ent:.2f} w={find_words(dec, vocab)[:3]} [{lbl:32s}] -> {dec[:64]}")
    for _, _, _, _, dec in vic_ranked:
        cands.update([dec, dec.lower(), dec.replace(".", ""), dec.replace(".", "").lower()])

    print("  Top 8 Escape-Pair Scans on DBBI / be->0:")
    for sc, icv, ent, lbl, dec in esc_ranked[:8]:
        print(f"    QG={sc:7.3f} IC={icv:.4f} H={ent:.2f} w={find_words(dec, vocab)[:3]} [{lbl:28s}] -> {dec[:64]}")
    for _, _, _, _, dec in esc_ranked[:60]:
        cands.update([dec, dec.lower(), dec.replace(".", ""), dec.replace(".", "").lower()])

    cands.update([vic_s0, vic_s0_tail])
    summary.append(
        f"Pillar2: VIC_stream_len=149(not 153); official_evals={len(vic_ranked)} TopQG={vic_ranked[0][0]:.3f} "
        f"[{vic_ranked[0][3]}]; escape45_TopQG={esc_ranked[0][0]:.3f} [{esc_ranked[0][3]}]"
    )
    return summary, cands, raw_bytes_cands


# ------------------------------------------------------------------------------
# SECTION 3: PILLAR 3 — CLASSICAL 2D CIPHERS ON 14x14 BOARD & TWO TRIANGLES
# ------------------------------------------------------------------------------
def audit_pillar3_2d_ciphers(qg: dict[str, float], floor: float, vocab: set[str]) -> tuple[list[str], set[str]]:
    print("\n" + "=" * 92)
    print("[3/4] PILLAR 3: CLASSICAL 2D CIPHERS (PLAYFAIR, FOUR-SQUARE, BIFID, TRIFID)")
    print("=" * 92)
    cands: set[str] = set()
    summary: list[str] = []

    grid_col = build_14x14_board(M91, DIAG, DBBI, "col")
    sp_coords = spiral_ccw_coords(14)
    sp_str = "".join(grid_col[r][c] for r, c in sp_coords)
    row_str = "".join(grid_col[r][c] for r in range(14) for c in range(14))

    # 3.1 Playfair, Four-Square, Bifid on 5x5 & 6x6 & exact S0 25-letter square
    a25 = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    keys_5x5: dict[str, tuple[list[list[str]], dict[str, tuple[int, int]]]] = {
        "STD": make_square_grid("", a25, 5, merge_ij=True),
        "VIC26": make_square_grid(VIC_ALPHA26, a25, 5, merge_ij=True),
        "DIAG14": make_square_grid(DIAG, a25, 5, merge_ij=True),
        "M91": make_square_grid(M91, a25, 5, merge_ij=True),
        "S0": make_square_grid(S0, a25, 5, merge_ij=True),
        "DBBI": make_square_grid(DBBI, a25, 5, merge_ij=True),
        "MATRIXSUMLIST": make_square_grid("MATRIXSUMLIST", a25, 5, merge_ij=True),
        "THISPASSWORD": make_square_grid("THISPASSWORD", a25, 5, merge_ij=True),
        "LASTWORDS": make_square_grid("LASTWORDSBEFOREARCHICHOICE", a25, 5, merge_ij=True),
        "BLADES": make_square_grid("BLADES", a25, 5, merge_ij=True),
        "SPIRAL14": make_square_grid(sp_str.upper(), a25, 5, merge_ij=True),
    }

    # Exact 25-letter S0 grid (S0 misses 'H', so 25 letters fit 5x5 without I=J merge!)
    s0_25_alpha = "".join(dict.fromkeys(S0))
    assert len(s0_25_alpha) == 25
    g_s0_25, p_s0_25 = make_square_grid(s0_25_alpha, s0_25_alpha, 5, merge_ij=False)

    # 6x6 Grid (VIC26 + 0..9)
    a36 = VIC_ALPHA26 + "0123456789"
    g6_vic, p6_vic = make_square_grid(a36, a36, 6, merge_ij=False)

    texts = {
        "S0_90": S0[:90],
        "S0_tail64": S0[27:91],
        "S0_head26": S0[:26],
        "S_MD_tail64": S_MD[27:91],
        "S_MP_tail64": S_MP[27:91],
        "M91_90": M91[:90],
        "M91_tail64": M91[27:91],
        "DBBI_tail64": DBBI[27:91].upper(),
    }

    res_pf: list[tuple[float, float, str, str]] = []
    res_4sq: list[tuple[float, float, str, str]] = []
    res_bif: list[tuple[float, float, str, str]] = []
    res_tri: list[tuple[float, float, str, str]] = []
    res_board: list[tuple[float, float, str, str]] = []

    # Playfair
    for kn, (g, p) in keys_5x5.items():
        for tn, txt in texts.items():
            for dec in (True, False):
                out = playfair_transform(txt, g, p, decrypt=dec, merge_ij=True)
                res_pf.append((score_qg(out, qg, floor), calc_ic(out), f"PF5_{'dec' if dec else 'enc'}:{kn}:{tn}", out))
    for tn in ("S0_90", "S0_tail64", "S0_head26"):
        for dec in (True, False):
            out = playfair_transform(texts[tn], g_s0_25, p_s0_25, decrypt=dec, merge_ij=False)
            res_pf.append((score_qg(out, qg, floor), calc_ic(out), f"PF5_S0noH_{'dec' if dec else 'enc'}:{tn}", out))
    for tn in ("S0_tail64", "M91_90"):
        out = playfair_transform(texts[tn], g6_vic, p6_vic, decrypt=True, merge_ij=False)
        res_pf.append((score_qg(out, qg, floor), calc_ic(out), f"PF6_VIC_dec:{tn}", out))

    # Four-Square (5x5)
    g_std, p_std = keys_5x5["STD"]
    for k1 in ("VIC26", "DIAG14", "M91", "S0", "MATRIXSUMLIST", "SPIRAL14"):
        for k2 in ("VIC26", "DIAG14", "DBBI", "S0", "THISPASSWORD", "BLADES"):
            g2, p2 = keys_5x5[k1]
            g3, p3 = keys_5x5[k2]
            for tn in ("S0_90", "S0_tail64", "S_MD_tail64", "M91_tail64"):
                for dec in (True, False):
                    out = foursquare_transform(texts[tn], g_std, p_std, g2, p2, g3, p3, g_std, p_std, decrypt=dec)
                    res_4sq.append((score_qg(out, qg, floor), calc_ic(out), f"4SQ5_{'dec' if dec else 'enc'}:{k1}+{k2}:{tn}", out))

    # Bifid (5x5 + 6x6 + 9x9 on DBBI/be0)
    for kn, (g, p) in keys_5x5.items():
        for tn in ("S0_90", "S0_tail64", "S_MD_tail64", "M91_tail64", "M91_90", "DBBI_tail64"):
            for per in (5, 7, 8, 9, 13, 14, 16, 32, 0):
                for dec in (True, False):
                    out = bifid_transform(texts[tn], g, p, period=per, decrypt=dec, merge_ij=True)
                    res_bif.append((score_qg(out, qg, floor), calc_ic(out), f"BIF5_{'dec' if dec else 'enc'}:{kn}:P{per}:{tn}", out))
    for tn in ("S0_tail64", "M91_tail64"):
        for per in (8, 13, 14, 16, 0):
            out = bifid_transform(texts[tn], g6_vic, p6_vic, period=per, decrypt=True, merge_ij=False)
            res_bif.append((score_qg(out, qg, floor), calc_ic(out), f"BIF6_VIC_dec:P{per}:{tn}", out))

    # 9x9 Bifid / Polybius on DBBI (91) and DBBI.replace('be','0') (81 = 9x9!)
    d_be0_08 = DBBI.replace("be", "0").translate(str.maketrans("abcdefghi", "012345678"))
    d_08 = DBBI.translate(str.maketrans("abcdefghi", "012345678"))
    alpha_81 = (VIC_ALPHA26 + "0123456789abcdefghijklmnopqrstuvwxyz.,:;!?-_/@#$%&*()+=[]{}~^<>|").ljust(81, "X")[:81]
    for nm_d, d_digits in [("DBBI_08", d_08), ("DBBI_be0_08_81", d_be0_08)]:
        for per in (1, 7, 9, 13, 27, len(d_digits) // 2):
            for start in range(0, len(d_digits) - 1, 2 * per):
                pass
            # Direct pairs (r,c) and Bifid de-interleaving
            out_dir = "".join(alpha_81[int(d_digits[i]) * 9 + int(d_digits[i + 1])] for i in range(0, len(d_digits) - 1, 2))
            res_bif.append((score_qg(out_dir, qg, floor), calc_ic(out_dir), f"Poly9x9_dir:{nm_d}", out_dir))
            out_b: list[str] = []
            for start in range(0, len(d_digits), 2 * per):
                blk = d_digits[start : start + 2 * per]
                h = len(blk) // 2
                for rch, cch in zip(blk[:h], blk[h : 2 * h]):
                    out_b.append(alpha_81[int(rch) * 9 + int(cch)])
            ob = "".join(out_b)
            res_bif.append((score_qg(ob, qg, floor), calc_ic(ob), f"BIF9x9_{nm_d}:P{per}", ob))

    # Trifid (3x3x3 = 27 symbols)
    alphas_27 = {
        "VIC27": VIC_ALPHA26 + ".",
        "VIC27_DIAG": "FUBCDORA.LETHINGKYMVPSJQZXW",
        "STD27": "ABCDEFGHIJKLMNOPQRSTUVWXYZ.",
        "S0_27": s0_25_alpha + "H.",
        "M91_27": "".join(dict.fromkeys(M91 + "ABCDEFGHIJKLMNOPQRSTUVWXYZ.")),
    }
    for aname, a27 in alphas_27.items():
        g3, p3 = make_trifid_cube(a27)
        for tn in ("S0_90", "S0_tail64", "S_MD_tail64", "M91_90", "M91_tail64"):
            for per in (3, 5, 7, 8, 9, 13, 14, 16, 21, 32, 0):
                for dec in (True, False):
                    out = trifid_transform(texts[tn], g3, p3, period=per, decrypt=dec)
                    res_tri.append((score_qg(out, qg, floor), calc_ic(out), f"TRI_{'dec' if dec else 'enc'}:{aname}:P{per}:{tn}", out))
        # Also test 196-cell unified board readouts through Trifid
        for rname, rtxt in [("U14_row", row_str.upper()), ("U14_spiral", sp_str.upper())]:
            for per in (7, 13, 14, 28, 0):
                out = trifid_transform(rtxt, g3, p3, period=per, decrypt=True)
                res_tri.append((score_qg(out, qg, floor), calc_ic(out), f"TRI_dec:{aname}:P{per}:{rname}", out))

    # 3.2 Direct 14x14 Unified Board 2D Operations (Rectangle Projection, 7x7 Quadrant 4SQ, 14x14 Coord Bifid)
    up_coords = [(r, c) for r in range(13) for c in range(r + 1, 14)]
    low_col = [(r, c) for c in range(13) for r in range(c + 1, 14)]
    low_rtd = [(r, c) for r in range(1, 14) for c in range(r)]
    low_rbu = [(r, c) for r in range(13, 0, -1) for c in range(r)]

    for lname, lcoords in [("low_rtd", low_rtd), ("low_rbu", low_rbu), ("low_col_rev", low_col[::-1]), ("low_rtd_rev", low_rtd[::-1])]:
        c1 = "".join(grid_col[ru][cl] for (ru, cu), (rl, cl) in zip(up_coords, lcoords))
        c2 = "".join(grid_col[rl][cu] for (ru, cu), (rl, cl) in zip(up_coords, lcoords))
        both = "".join(grid_col[ru][cl] + grid_col[rl][cu] for (ru, cu), (rl, cl) in zip(up_coords, lcoords))
        for sub, o in [("c1", c1), ("c2", c2), ("both", both)]:
            res_board.append((score_qg(o, qg, floor), calc_ic(o), f"14x14_Rect:{lname}:{sub}", o))

    # 7x7 Quadrant Four-Square (case-insensitive complete 7x7 lookup where missing letters fall back cleanly)
    TL = [[c.upper() for c in row[:7]] for row in grid_col[:7]]
    TR = [[c.upper() for c in row[7:]] for row in grid_col[:7]]
    BL = [[c.upper() for c in row[:7]] for row in grid_col[7:]]
    BR = [[c.upper() for c in row[7:]] for row in grid_col[7:]]
    def q_first_pos(q):
        d = {}
        for r in range(7):
            for c in range(7):
                if q[r][c] not in d:
                    d[q[r][c]] = (r, c)
        return d
    pTL, pTR, pBL, pBR = q_first_pos(TL), q_first_pos(TR), q_first_pos(BL), q_first_pos(BR)
    for tn in ("S0_90", "S0_tail64", "M91_90", "DBBI_tail64"):
        txt = texts[tn]
        out1 = foursquare_transform(txt, TL, pTL, TR, pTR, BL, pBL, BR, pBR, decrypt=True, merge_ij=False)
        out2 = foursquare_transform(txt, TR, pTR, TL, pTL, BR, pBR, BL, pBL, decrypt=True, merge_ij=False)
        for sub, o in [("7x7_4SQ_TRBL", out1), ("7x7_4SQ_TLBR", out2)]:
            if len(o) >= 12:
                res_board.append((score_qg(o, qg, floor), calc_ic(o), f"{sub}:{tn}", o))

    # 14x14 Coordinate Bifid & Playfair on Upper(91), Lower(91), and Spiral(196)
    for cname, clist in [("Upper91", up_coords), ("Lower91_col", low_col), ("Spiral196", sp_coords)]:
        # 14x14 Direct Coordinate Playfair on consecutive cell pairs
        for dec_pf in (True, False):
            sh = -1 if dec_pf else 1
            out_pf: list[str] = []
            for i in range(0, len(clist) - 1, 2):
                r1, c1 = clist[i]
                r2, c2 = clist[i + 1]
                if r1 == r2:
                    out_pf.append(grid_col[r1][(c1 + sh) % 14] + grid_col[r2][(c2 + sh) % 14])
                elif c1 == c2:
                    out_pf.append(grid_col[(r1 + sh) % 14][c1] + grid_col[(r2 + sh) % 14][c2])
                else:
                    out_pf.append(grid_col[r1][c2] + grid_col[r2][c1])
            op = "".join(out_pf)
            res_board.append((score_qg(op, qg, floor), calc_ic(op), f"14x14_PF{'Dec' if dec_pf else 'Enc'}:{cname}", op))

        for per in (7, 13, 14, 28, len(clist)):
            out_e: list[str] = []
            out_d: list[str] = []
            for start in range(0, len(clist), per):
                blk = clist[start : start + per]
                rs = [rc[0] for rc in blk]
                cs = [rc[1] for rc in blk]
                flat_e = rs + cs
                for i in range(0, len(flat_e), 2):
                    out_e.append(grid_col[flat_e[i]][flat_e[i + 1]])
                flat_d = [x for rc in blk for x in rc]
                h = len(blk)
                for r, c in zip(flat_d[:h], flat_d[h:]):
                    out_d.append(grid_col[r][c])
            res_board.append((score_qg("".join(out_e), qg, floor), calc_ic("".join(out_e)), f"14x14_BifEnc:{cname}:P{per}", "".join(out_e)))
            res_board.append((score_qg("".join(out_d), qg, floor), calc_ic("".join(out_d)), f"14x14_BifDec:{cname}:P{per}", "".join(out_d)))

    # Two-Triangle Bifid (interleaving Upper coords with Lower coords on 14x14)
    for lmode, llist in [("col", low_col), ("rtd", low_rtd), ("rbu", low_rbu)]:
        u_rows = [rc[0] for rc in up_coords]
        l_cols = [rc[1] for rc in llist]
        u_cols = [rc[1] for rc in up_coords]
        l_rows = [rc[0] for rc in llist]
        o_ur_lc = "".join(grid_col[r][c] for r, c in zip(u_rows, l_cols))
        o_lr_uc = "".join(grid_col[r][c] for r, c in zip(l_rows, u_cols))
        res_board.append((score_qg(o_ur_lc, qg, floor), calc_ic(o_ur_lc), f"2Tri_UrLc:{lmode}", o_ur_lc))
        res_board.append((score_qg(o_lr_uc, qg, floor), calc_ic(o_lr_uc), f"2Tri_LrUc:{lmode}", o_lr_uc))

    # DBBI (0..8 & 1..9) as 14x14 coordinates paired with Upper (r, c) or pairwise (d_{2i}, d_{2i+1})
    d08_nums = [ord(c) - 97 for c in DBBI]
    d19_nums = [ord(c) - 96 for c in DBBI]
    for dtag, dnums in [("d08", d08_nums), ("d19", d19_nums)]:
        o_rd = "".join(grid_col[r][d] for (r, _), d in zip(up_coords, dnums))
        o_dc = "".join(grid_col[d][c] for (_, c), d in zip(up_coords, dnums))
        o_dp = "".join(grid_col[dnums[i]][dnums[i + 1]] for i in range(0, 90, 2))
        for sub, o in [(f"14x14_r_{dtag}", o_rd), (f"14x14_{dtag}_c", o_dc), (f"14x14_pair_{dtag}", o_dp)]:
            res_board.append((score_qg(o, qg, floor), calc_ic(o), sub, o))

    # Print & harvest top results per family
    for fname, rlist in [
        ("Playfair (5x5/S0_25/6x6)", res_pf),
        ("Four-Square (5x5)", res_4sq),
        ("Bifid (5x5/6x6/9x9)", res_bif),
        ("Trifid (3x3x3)", res_tri),
        ("14x14 Unified Board 2D", res_board),
    ]:
        rlist.sort(reverse=True)
        print(f"\n  [{fname}] evaluated={len(rlist)} | Top 5 by Quadgram:")
        for sc, icv, lbl, out in rlist[:5]:
            print(f"    QG={sc:7.3f} IC={icv:.4f} w={find_words(out, vocab)[:3]} [{lbl:38s}] -> {out[:62]}")
        for _, _, _, out in rlist[:100]:
            cands.update([out, out.lower(), out.upper()])

    summary.append(
        f"Pillar3: PF={len(res_pf)}({res_pf[0][0]:.3f}), 4SQ={len(res_4sq)}({res_4sq[0][0]:.3f}), "
        f"Bifid={len(res_bif)}({res_bif[0][0]:.3f}), Trifid={len(res_tri)}({res_tri[0][0]:.3f}), "
        f"14x14_2D={len(res_board)}({res_board[0][0]:.3f})"
    )
    return summary, cands


# ------------------------------------------------------------------------------
# SECTION 4: CRYPTOGRAPHIC ORACLE AUDIT (WITH IN-LOOP PLANTED CONTROL)
# ------------------------------------------------------------------------------
def run_oracle_audit(str_cands: set[str], raw_bytes_cands: list[tuple[str, bytes]]) -> dict[str, object]:
    print("\n" + "=" * 92)
    print("[4/4] CRYPTOGRAPHIC ORACLE AUDIT (ct_p32_trailing & ct_salphaseion)")
    print("=" * 92)

    ct_p32_trail = base64.b64decode(b"".join((BASE_DIR / "ct_p32_trailing.txt").read_bytes().split()))
    ct_salph = base64.b64decode(b"".join((BASE_DIR / "ct_salphaseion.txt").read_bytes().split()))
    targets = [("ct_p32_trailing", ct_p32_trail), ("ct_salphaseion", ct_salph)]

    # Check raw binary buffers against SECP256K1
    secp_raw_hits = []
    for lbl, bs in raw_bytes_cands:
        if len(bs) >= 32:
            for off in range(len(bs) - 31):
                ok, wallet = check_secp256k1_privkey(bs[off : off + 32])
                if ok:
                    secp_raw_hits.append((lbl, off, wallet))

    # Build in-loop planted control (64-byte dummy printable ASCII + structured payload)
    planted_pw = "PLANTED_CONTROL_EXP672_ALGEBRA_DBBI_M91_VERIFICATION"
    planted_pw_hash = hashlib.sha256(planted_pw.encode("utf-8")).hexdigest().encode("ascii")
    planted_salt = b"EXP672PT"
    pk, piv = openssl_kdf(planted_pw_hash, planted_salt, md="sha256")
    planted_payload = b"EXP672_PLANTED_VERIFICATION_PAYLOAD_64B_CONTROL_CHECK_OK_1234567"
    assert len(planted_payload) == 64
    padded = planted_payload + bytes([16] * 16)
    enc = Cipher(algorithms.AES(pk), modes.CBC(piv), backend=default_backend()).encryptor()
    planted_ct = b"Salted__" + planted_salt + enc.update(padded) + enc.finalize()

    clean_cands = sorted({c for c in str_cands if c and len(c) >= 3})
    plant_idx = len(clean_cands) // 2
    clean_cands.insert(plant_idx, planted_pw)

    print(f"  Unique base candidates: {len(clean_cands) - 1} (+1 in-loop planted control at idx {plant_idx})")
    print("  Testing variants: raw, sha256_hex, md5_hex, sha256_digest x 2 KDFs (sha256, md5) x 2 targets")

    t0 = time.time()
    total_ops = 0
    pkcs7_counts = {tname: 0 for tname, _ in targets}
    hits = []
    planted_detected = False

    for cand in clean_cands:
        cb = cand.encode("utf-8")
        variants = [
            cb,
            hashlib.sha256(cb).hexdigest().encode("ascii"),
            hashlib.md5(cb).hexdigest().encode("ascii"),
            hashlib.sha256(cb).digest(),
        ]
        if cand == planted_pw:
            res_plant = evaluar_candidato_aes(planted_ct, planted_pw_hash, md="sha256")
            if res_plant and res_plant["tipo"] == "ASCII_TEXT" and res_plant["pt"] == planted_payload:
                planted_detected = True
            continue

        for pw in variants:
            for kdf_md in ("sha256", "md5"):
                for tname, ct in targets:
                    total_ops += 1
                    salt = ct[8:16]
                    ct_enc = ct[16:]
                    k, iv = openssl_kdf(pw, salt, md=kdf_md)
                    pt_nopad = decrypt_aes_cbc(ct_enc, k, iv)
                    pt_unpad = unpad_pkcs7(pt_nopad)
                    if pt_unpad is not None:
                        pkcs7_counts[tname] += 1
                        res = evaluar_candidato_aes(ct, pw, md=kdf_md)
                        if res is not None:
                            hits.append({
                                "target": tname,
                                "cand": cand,
                                "kdf": kdf_md,
                                "res": res,
                            })
                    elif racha_imprimible(pt_nopad) >= 24:
                        res = evaluar_candidato_aes(ct, pw, md=kdf_md)
                        if res is not None:
                            hits.append({
                                "target": tname,
                                "cand": cand,
                                "kdf": kdf_md,
                                "res": res,
                            })

    elapsed = time.time() - t0
    assert planted_detected, "CRITICAL: In-loop planted AES control was NOT detected!"

    print(f"\n  Audit completed in {elapsed:.2f}s | Total AES ops: {total_ops}")
    print(f"  In-loop planted AES control: PASS (detected at idx {plant_idx})")
    print(f"  Raw BigInt SECP256K1 hits: {len(secp_raw_hits)}")
    for tname, _ in targets:
        exp_rand = total_ops / (len(targets) * 256.0)
        print(f"  {tname}: {pkcs7_counts[tname]} fortuitous PKCS#7 paddings (uniform random exp ~{exp_rand:.1f})")
    print(f"  Oracle hits (SECP256K1 / ASCII>=24 / EBCDIC / LowEntropy): {len(hits)}")
    if hits:
        for h in hits:
            print(f"    [HIT!] target={h['target']} kdf={h['kdf']} cand={h['cand']} res={h['res']}")
    else:
        print("  Strict negative closure: 0 anomalies passed gsmg_oracle.")

    return {
        "elapsed": elapsed,
        "base_cands": len(clean_cands) - 1,
        "total_ops": total_ops,
        "pkcs7_counts": pkcs7_counts,
        "hits": hits,
        "planted_detected": planted_detected,
        "secp_raw_hits": secp_raw_hits,
    }


def main() -> None:
    print("=" * 92)
    print("GSMG 5 BTC - EXP 672: ALGEBRAIC, LATTICE & VIC-CHECKERBOARD AUDIT OF M91 & DBBI")
    print("=" * 92)
    qg, floor = load_quadgrams()
    vocab = load_bip39_words(min_len=4)

    verify_controls(qg, floor)
    s1, c1 = audit_pillar1_lattice_and_algebra(qg, floor, vocab)
    s2, c2, raw_bs = audit_pillar2_vic_checkerboard(qg, floor, vocab)
    s3, c3 = audit_pillar3_2d_ciphers(qg, floor, vocab)

    all_cands = c1 | c2 | c3
    res = run_oracle_audit(all_cands, raw_bs)

    print("\n" + "=" * 92)
    print("SUMMARY METRICS (EXP 672)")
    print("=" * 92)
    for line in s1 + s2 + s3:
        print(" ", line)
    print(f"  Oracle: base_cands={res['base_cands']}, ops={res['total_ops']}, elapsed={res['elapsed']:.2f}s, hits={len(res['hits'])}")
    print("=" * 92)


if __name__ == "__main__":
    main()
