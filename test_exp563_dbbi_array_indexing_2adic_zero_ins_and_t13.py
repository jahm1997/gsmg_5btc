"""
EXP 563: dbbi (91 chars, 100% dbbi only) + abba1 (matrixsumlist) + GENESIS_14X14.
(0) Mandatory Positive Controls & Ablation (Ctrl 1a/1b, Ctrl 2, Ctrl 3, Ctrl 4, Abl 1).
(A) Option A: dbbi as Array Indices / Coordinates / Cumulative Steps into GENESIS_14X14,
    sopa_salphaseion_cruda.txt (1075 chars), and puzzle key strings.
(B) Option B: 2-Adic & Archimedean Inverse Zero-Insertion Solver (no guessing rules)
    + beam/backtracking + matrixsumlist / 479 / 484 / cfob / agda zero positions.
(C) Option C: Triangular T_13 = 91 (1..13) & 7! = 5,040 Row-Permutation guided by msl.
(D) gsmg_oracle.py AES sweep & SECP256K1 check.
"""

import os
import sys
import time
import hashlib
import itertools
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import GENESIS_14X14
from test_exp562_dbbi_zero_insertion_primes_spiral_and_field_decode import (
    MATRIXSUMLIST,
    load_ct,
    load_quadgrams,
    score_qg,
    ioc,
    printable_ratio,
    int_to_min_bytes,
    digits_to_base9_int,
    rank_perm_l2r,
    rank_perm_r2l,
    invert_perm,
)

LOWER_VALID = set(b"abcdefghijklmnopqrstuvwxyz0123456789_ ")
PUZZLE_KEYS = [
    "ourfirsthintisyourlastcommand",
    "lastwordsbeforearchichoice",
    "thispassword",
    "matrixsumlist",
    "yellowblueprimes",
    "479484",
]


def load_sopa() -> str:
    with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8") as f:
        return f.read().strip()


def extract_pairs42_and_loose(dbbi: str) -> tuple[list[str], list[str]]:
    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    pairs42, loose7 = [], []
    for r_idx, r in enumerate(rows):
        if r_idx < 5:
            pairs42.extend([r[0:2], r[2:4], r[4:6], r[6:8], r[8:10], r[10:12]])
            loose7.append(r[12])
        else:
            pairs42.extend([r[0:2], r[2:4], r[4:6], r[6:8], r[8:10], r[11:13]])
            loose7.append(r[10])
    return pairs42, loose7


def bits_to_bytes(bits: list[int], msb_first: bool = True) -> bytes:
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        val = 0
        for b in range(8):
            bit = bits[i + b]
            val = (val << 1) | bit if msb_first else val | (bit << b)
        out.append(val)
    return bytes(out)


def insert_zeros_multi(s: str, positions: tuple[int, ...]) -> str:
    # positions are non-decreasing indices in 0..len(s) where '0' is inserted
    buf = list(s)
    for idx in sorted(positions, reverse=True):
        buf.insert(idx, "0")
    return "".join(buf)


def find_2adic_tail_insertions(
    full_digits: str, tail_window: int = 6, max_zeros: int = 3, valid_bytes: set[int] = LOWER_VALID
) -> list[tuple[tuple[int, ...], str, int, bytes]]:
    hits = []
    prefix = full_digits[:-tail_window]
    tail_digits = full_digits[-tail_window:]
    n = len(tail_digits)
    pfx_16 = prefix[-16:]
    for nz in range(max_zeros + 1):
        for pos in itertools.combinations_with_replacement(range(n + 1), nz):
            cand = insert_zeros_multi(tail_digits, pos)
            val = int(pfx_16 + cand, 10)
            b1 = val & 0xFF
            if b1 in valid_bytes:
                b2 = (val >> 8) & 0xFF
                if b2 in valid_bytes:
                    hits.append((pos, cand, val & 0xFFFF, bytes([b2, b1])))
    return hits


def find_archimedean_head_insertions(
    head_digits: str,
    rest_digits: str,
    total_lens: range,
    max_zeros: int = 3,
    valid_bytes: set[int] = LOWER_VALID,
) -> list[tuple[tuple[int, ...], str, int, bytes]]:
    hits = []
    n = len(head_digits)
    for nz in range(max_zeros + 1):
        for pos in itertools.combinations_with_replacement(range(n + 1), nz):
            cand_head = insert_zeros_multi(head_digits, pos)
            if cand_head.startswith("0"):
                continue
            base_str = cand_head + rest_digits
            base_val = int(base_str, 10)
            for L in total_lens:
                if L < len(base_str):
                    continue
                val = base_val * (10 ** (L - len(base_str)))
                bs = int_to_min_bytes(val, "big")
                if len(bs) >= 2 and bs[0] in valid_bytes and bs[1] in valid_bytes:
                    hits.append((pos, cand_head, L, bs[:4]))
    return hits


def build_t13_readings(dbbi: str) -> list[tuple[str, str]]:
    res = []
    for top_down in (True, False):
        lens = list(range(1, 14)) if top_down else list(range(13, 0, -1))
        for rev_in in (False, True):
            s = dbbi[::-1] if rev_in else dbbi
            rows = []
            idx = 0
            for L in lens:
                rows.append(s[idx : idx + L])
                idx += L
            tag = f"t13_{'td' if top_down else 'bu'}_{'rev' if rev_in else 'fwd'}"
            res.append((f"{tag}_rows", "".join(rows)))
            res.append((f"{tag}_bous", "".join(r if i % 2 == 0 else r[::-1] for i, r in enumerate(rows))))
            max_c = 13
            cols_tb = ["".join(r[c] for r in rows if c < len(r)) for c in range(max_c)]
            res.append((f"{tag}_col_tb", "".join(cols_tb)))
            cols_bt = ["".join(r[c] for r in reversed(rows) if c < len(r)) for c in range(max_c)]
            res.append((f"{tag}_col_bt", "".join(cols_bt)))
            diags = []
            for d in range(-12, 13):
                diags.append("".join(rows[r][r - d] for r in range(13) if 0 <= r - d < len(rows[r])))
            res.append((f"{tag}_diag", "".join(diags)))
    return res


def run_controls() -> None:
    print("=== (0) MANDATORY POSITIVE CONTROLS & ABLATION ===")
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

    # Ctrl 2: Option A - Array Indexing roundtrip (GENESIS_14X14 + reference string)
    ref_str = "ourfirsthintisyourlastcommandmatrixsumlistyellowblueprimes"
    ctrl2_key = "matrixsum"
    coords = []
    pos = 0
    steps = []
    for ch in ctrl2_key:
        target_idx = ref_str.index(ch, pos) if ch in ref_str[pos:] else ref_str.index(ch)
        step = (target_idx - pos) % len(ref_str)
        steps.append(step)
        pos = (pos + step) % len(ref_str)
        coords.append((target_idx // 14, target_idx % 14))
    rec_pos = 0
    rec_chars = []
    for st in steps:
        rec_pos = (rec_pos + st) % len(ref_str)
        rec_chars.append(ref_str[rec_pos])
    assert "".join(rec_chars) == ctrl2_key
    gen_bits = [GENESIS_14X14[r % 14][c % 14] for r, c in coords]
    assert len(gen_bits) == len(ctrl2_key)
    print(f"  [CTRL 2 PASS] Option A Array Indexing exact recovery: {''.join(rec_chars)!r} (bits={gen_bits})")

    # Ctrl 3: Option B - 2-adic + Archimedean Zero-Insertion Finder
    ctrl3_pt = b"gsmg_exp563_2adic_zero_finder_ctrl_ok!"
    assert len(ctrl3_pt) == 38
    ctrl3_dec = str(int.from_bytes(ctrl3_pt, "big"))
    z_pos = [i for i, ch in enumerate(ctrl3_dec) if ch == "0"]
    stripped = "".join(ch for ch in ctrl3_dec if ch != "0")
    valid_ctrl3 = LOWER_VALID | {ord("!")}
    tail_hits = find_2adic_tail_insertions(stripped, tail_window=10, max_zeros=1, valid_bytes=valid_ctrl3)
    assert any(tb == b"k!" for _, _, _, tb in tail_hits), "Tail solver missed b'k!'"
    head_hits = find_archimedean_head_insertions(
        stripped[:6], stripped[6:], range(len(ctrl3_dec), len(ctrl3_dec) + 1), max_zeros=2, valid_bytes=valid_ctrl3
    )
    assert any(hb.startswith(b"gs") for _, _, _, hb in head_hits), "Head solver missed b'gs'"
    # Full recovery from stripped + exact zero positions
    rebuilt = list(stripped)
    for zp in z_pos:
        rebuilt.insert(zp, "0")
    rec_pt = int_to_min_bytes(int("".join(rebuilt), 10), "big")
    assert rec_pt == ctrl3_pt
    print(f"  [CTRL 3 PASS] 2-adic tail hits={len(tail_hits)} (found b'k!'), head hits={len(head_hits)} (found b'gs'), full 38B exact")

    # Abl 1: Changing last 2 digits destroys 2-adic lowercase/target ASCII tail match
    mut_stripped = stripped[:-2] + "17"  # 0x11 / non-valid tail
    mut_tail_hits = find_2adic_tail_insertions(mut_stripped, tail_window=10, max_zeros=1, valid_bytes=valid_ctrl3)
    assert not any(tb == b"k!" for _, _, _, tb in mut_tail_hits)
    assert len(mut_tail_hits) == 0, f"Expected 0 tail hits after mutation, got {mut_tail_hits}"
    print(f"  [ABL 1 PASS] Mutating last 2 digits ('45'->'17') destroys 2-adic tail match ({len(tail_hits)} -> 0 hits)")

    # Ctrl 4: Option C - T_13 & 7! Row-Order roundtrip
    ctrl4_msg = "THISISASYNTHETIC91CHARKEYFORTRIANGULART13ANDSEVENFACTORIALROWPERMUTATIONCONTROLCHECK0123456"
    assert len(ctrl4_msg) == 91, len(ctrl4_msg)
    perm7 = rank_perm_l2r(MATRIXSUMLIST[:7])
    inv7 = invert_perm(perm7)
    rows7 = [ctrl4_msg[r * 13 : (r + 1) * 13] for r in range(7)]
    permed_7x13 = "".join(rows7[p] for p in perm7)
    rec_7x13 = "".join([permed_7x13[r * 13 : (r + 1) * 13] for r in range(7)][i] for i in inv7)
    assert rec_7x13 == ctrl4_msg
    t13_fwd = build_t13_readings(ctrl4_msg)
    assert t13_fwd[0][1] == ctrl4_msg
    print("  [CTRL 4 PASS] T_13 & 7! row-order roundtrip 100% exact")


def main() -> None:
    t0 = time.time()
    run_controls()

    sopa = load_sopa()
    dbbi = sopa[:91]
    assert len(dbbi) == 91 and len(sopa) == 1075
    pairs42, loose7 = extract_pairs42_and_loose(dbbi)
    pairs45 = [dbbi[i : i + 2] for i in range(0, 90, 2)]
    qg, qg_floor = load_quadgrams(os.path.join(BASE_DIR, "quadgrams_generated.tsv"))

    cands: dict[bytes, str] = {}
    secp_hits: list[tuple[str, str, str]] = []
    best_ascii: list[tuple[float, int, int, str, bytes]] = []

    def record_bytes(bs: bytes, lbl: str) -> None:
        if not bs:
            return
        pr = printable_ratio(bs)
        racha = gsmg_oracle.racha_imprimible(bs)
        if pr >= 0.63 or racha >= 8:
            best_ascii.append((pr, racha, len(bs), lbl, bs))
            cands.setdefault(bs, lbl)
        if len(bs) >= 32:
            for off in range(len(bs) - 31):
                w = bs[off : off + 32]
                ok, who = gsmg_oracle.check_secp256k1_privkey(w)
                if ok:
                    secp_hits.append((f"{lbl}@off{off}", who, w.hex()))
                if len(bs) == 32:
                    cands.setdefault(w, f"{lbl}_32B")

    def record_text(txt: str, lbl: str) -> None:
        if len(txt) < 12:
            return
        sc = score_qg(txt, qg, qg_floor)
        if sc > -5.2:
            cands.setdefault(txt.encode("ascii", "ignore"), lbl)

    # =========================================================================
    # PART (A): Option A - Array Indexing / Coordinates / Cumulative Steps
    # =========================================================================
    print("\n=== (A) OPTION A: ARRAY INDEXING (GENESIS_14X14, SOPA 1075, PUZZLE KEYS) ===")
    d_1b = [ord(c) - 96 for c in dbbi]  # 1..9
    d_0b = [ord(c) - 97 for c in dbbi]  # 0..8
    pair_sources = [
        ("p45_0b", [(ord(p[0]) - 97, ord(p[1]) - 97) for p in pairs45]),
        ("p45_1b", [(ord(p[0]) - 96, ord(p[1]) - 96) for p in pairs45]),
        ("p42_0b", [(ord(p[0]) - 97, ord(p[1]) - 97) for p in pairs42]),
        ("p42_1b", [(ord(p[0]) - 96, ord(p[1]) - 96) for p in pairs42]),
        ("p45_0b_off5", [(ord(p[0]) - 97 + 5, ord(p[1]) - 97 + 5) for p in pairs45]),
        ("p42_0b_off5", [(ord(p[0]) - 97 + 5, ord(p[1]) - 97 + 5) for p in pairs42]),
    ]
    a_evals = 0
    for pname, coords in pair_sources:
        bits = [GENESIS_14X14[r % 14][c % 14] for r, c in coords]
        bits_tr = [GENESIS_14X14[c % 14][r % 14] for r, c in coords]
        for bname, bseq in [("rc", bits), ("cr", bits_tr)]:
            for msb in (True, False):
                bs = bits_to_bytes(bseq, msb_first=msb)
                record_bytes(bs, f"A_gen_{pname}_{bname}_{'msb' if msb else 'lsb'}")
                a_evals += 1
            bstr = "".join(str(x) for x in bseq)
            record_bytes(int_to_min_bytes(int(bstr, 2), "big"), f"A_gen_{pname}_{bname}_binbig")
            a_evals += 1

    # Cumulative walk on GENESIS_14X14 + row/col reads via dbbi and loose7
    for dname, seq in [("d1b", d_1b), ("d0b", d_0b)]:
        for start in (0, 13, 91):
            pos = start
            bits = []
            for d in seq:
                pos = (pos + d) % 196
                bits.append(GENESIS_14X14[pos // 14][pos % 14])
            for msb in (True, False):
                record_bytes(bits_to_bytes(bits, msb_first=msb), f"A_gen_walk_{dname}_s{start}_{msb}")
                a_evals += 1
            digs = "".join(str(x) for x in bits)
            record_bytes(int_to_min_bytes(int(digs, 2), "big"), f"A_gen_walk_{dname}_s{start}_big")
            a_evals += 1
        # Row/col reads of GENESIS_14X14 indexed by loose7 (ggefbia)
        l7_idx = [ord(c) - (96 if dname == "d1b" else 97) for c in loose7]
        for mode, lbits in [
            ("rows", [b for idx in l7_idx for b in GENESIS_14X14[idx % 14]]),
            ("cols", [GENESIS_14X14[r][idx % 14] for idx in l7_idx for r in range(14)]),
        ]:
            record_bytes(bits_to_bytes(lbits, msb_first=True), f"A_gen_loose7_{dname}_{mode}_msb")
            record_bytes(bits_to_bytes(lbits, msb_first=False), f"A_gen_loose7_{dname}_{mode}_lsb")
            a_evals += 2

    # Indexing into sopa (1075 chars) and puzzle keys
    targets = [("sopa1075", sopa)] + [(f"key_{k[:12]}", k) for k in PUZZLE_KEYS]
    best_a_qg = (-999.0, "", "")
    for tname, tstr in targets:
        L = len(tstr)
        for dname, seq in [("d1b", d_1b), ("d0b", d_0b)]:
            # Cumulative walk
            pos = 0
            out_cum = []
            for d in seq:
                pos = (pos + d) % L
                out_cum.append(tstr[pos])
            s_cum = "".join(out_cum)
            sc = score_qg(s_cum, qg, qg_floor)
            if sc > best_a_qg[0]:
                best_a_qg = (sc, f"{tname}_cum_{dname}", s_cum)
            record_text(s_cum, f"A_{tname}_cum_{dname}")
            if s_cum.isdigit():
                record_bytes(int_to_min_bytes(int(s_cum, 10), "big"), f"A_{tname}_cum_{dname}_b10")
            a_evals += 1
            # Modular direct indexing
            out_mod = "".join(tstr[(i * d) % L] for i, d in enumerate(seq))
            sc2 = score_qg(out_mod, qg, qg_floor)
            if sc2 > best_a_qg[0]:
                best_a_qg = (sc2, f"{tname}_imod_{dname}", out_mod)
            record_text(out_mod, f"A_{tname}_imod_{dname}")
            if out_mod.isdigit():
                record_bytes(int_to_min_bytes(int(out_mod, 10), "big"), f"A_{tname}_imod_{dname}_b10")
            a_evals += 1
        # Pair coordinates into sopa / key
        for pname, coords in pair_sources[:4]:
            out_p = "".join(tstr[(r * 14 + c) % L] for r, c in coords)
            sc3 = score_qg(out_p, qg, qg_floor)
            if sc3 > best_a_qg[0]:
                best_a_qg = (sc3, f"{tname}_{pname}", out_p)
            record_text(out_p, f"A_{tname}_{pname}")
            if out_p.isdigit():
                record_bytes(int_to_min_bytes(int(out_p, 10), "big"), f"A_{tname}_{pname}_b10")
            a_evals += 1
    print(f"  Part (A) evals: {a_evals} | Best QG/char: {best_a_qg[0]:.3f} @ {best_a_qg[1]} -> {best_a_qg[2][:50]!r}")

    # =========================================================================
    # PART (B): Option B - 2-Adic & Archimedean Inverse Zero-Insertion Solver
    # =========================================================================
    print("\n=== (B) OPTION B: 2-ADIC & ARCHIMEDEAN ZERO-INSERTION SOLVER ===")
    g7 = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    p_l2r = rank_perm_l2r(MATRIXSUMLIST)
    p_r2l = rank_perm_r2l(MATRIXSUMLIST)
    streams_b = {
        "raw": dbbi,
        "msl_l2r": "".join("".join(g7[r][p_l2r[c]] for c in range(13)) for r in range(7)),
        "msl_r2l": "".join("".join(g7[r][p_r2l[c]] for c in range(13)) for r in range(7)),
    }
    dmaps_b = {
        "std1": {chr(97 + i): str(i + 1) for i in range(9)},
        "rev9": {chr(97 + i): str(9 - i) for i in range(9)},
        "sh_p1_m9": {chr(97 + i): str((i + 1) % 9 + 1) for i in range(9)},
        "sh_m1_m9": {chr(97 + i): str((i - 1) % 9 + 1) for i in range(9)},
    }
    b_tail_total = 0
    b_head_total = 0
    b_combo_total = 0
    for sname, sstr in streams_b.items():
        for mname, dmap in dmaps_b.items():
            digs = "".join(dmap[ch] for ch in sstr)
            thits = find_2adic_tail_insertions(digs, tail_window=6, max_zeros=3, valid_bytes=LOWER_VALID)
            hhits = find_archimedean_head_insertions(
                digs[:6], digs[6:], range(91, 121), max_zeros=3, valid_bytes=LOWER_VALID
            )
            b_tail_total += len(thits)
            b_head_total += len(hhits)
            # Deduplicate head candidates matching lengths 91..97 (actual h_cand+mid+t_cand lengths)
            h_by_len = {}
            for _, h_cand, L, _ in hhits:
                h_by_len.setdefault((h_cand, L), True)
            uniq_heads = list(dict.fromkeys(h_cand for _, h_cand, L, _ in hhits if 91 <= L <= 97))
            for _, t_cand, _, tb in thits[:15]:
                for h_cand in uniq_heads[:15]:
                    full = h_cand + digs[6:-6] + t_cand
                    if (h_cand, len(full)) in h_by_len:
                        bs = int_to_min_bytes(int(full, 10), "big")
                        record_bytes(bs, f"B_2adic_{sname}_{mname}_{tb.decode('ascii','ignore')}")
                        b_combo_total += 1
            # Exact right-to-left 2-adic byte-by-byte beam extension (k >= 8*nbytes preserves lower bytes)
            for _, t_cand, _, _ in thits[:5]:
                beam = [(digs[:-6] + t_cand, 2)]
                for _step in range(4):
                    next_beam = []
                    for cur_d, nbytes in beam:
                        val = int(cur_d, 10)
                        if ((val >> (8 * nbytes)) & 0xFF) in LOWER_VALID:
                            next_beam.append((cur_d, nbytes + 1))
                        k_lo = 8 * nbytes
                        k_hi = min(len(cur_d) - 1, 8 * (nbytes + 1) - 1)
                        for k in range(k_lo, k_hi + 1):
                            ins = len(cur_d) - k
                            nd = cur_d[:ins] + "0" + cur_d[ins:]
                            nv = int(nd, 10)
                            if ((nv >> (8 * nbytes)) & 0xFF) in LOWER_VALID:
                                next_beam.append((nd, nbytes + 1))
                    beam = next_beam[:8]
                for bd, nb in beam:
                    record_bytes(int_to_min_bytes(int(bd, 10), "big"), f"B_beam_{sname}_{mname}_nb{nb}")

    # Matrixsumlist cumulative, GENESIS sums, 479/484/cfob/agda zero positions
    msl_a1 = [ord(c) - 96 for c in MATRIXSUMLIST]
    msl_a0 = [ord(c) - 97 for c in MATRIXSUMLIST]
    gen_rsums = [sum(r) for r in GENESIS_14X14]
    cfob_z = {2, 8, 13, 14, 20, 23, 24}
    agda_z = {ord(c) - 97 for c in "agda"}
    cum_sets = {}
    for cname, seq in [("msl_a1", msl_a1), ("msl_a0", msl_a0), ("gen_rsums", gen_rsums), ("479484", [4, 7, 9, 4, 8, 4])]:
        pos, s_set = 0, set()
        for v in seq:
            pos = (pos + v) % 91
            s_set.add(pos)
        cum_sets[cname] = s_set
    cum_sets["cfob"] = cfob_z
    cum_sets["agda"] = agda_z
    cum_sets["479_484_mod"] = {(479 * i + 484) % 91 for i in range(13)}

    for sname, sstr in streams_b.items():
        for mname in ("std1", "rev9"):
            digs = "".join(dmaps_b[mname][ch] for ch in sstr)
            for cname, zset in cum_sets.items():
                zstr = "".join(("0" + ch if i in zset else ch) for i, ch in enumerate(digs))
                for bname, val in [("b10", int(zstr, 10)), ("b9", digits_to_base9_int(zstr))]:
                    for bo in ("big", "little"):
                        record_bytes(int_to_min_bytes(val, bo), f"B_zpos_{sname}_{mname}_{cname}_{bname}_{bo}")

    print(f"  Part (B) 2-adic tail hits: {b_tail_total} | Archimedean head hits: {b_head_total} | Combos: {b_combo_total}")

    # =========================================================================
    # PART (C): Option C - Triangular T_13 = 91 & 7! Row-Permutation
    # =========================================================================
    print("\n=== (C) OPTION C: TRIANGULAR T_13=91 & 7! ROW PERMUTATIONS ===")
    t13_best_ioc = (0.0, "")
    for tname, tstr in build_t13_readings(dbbi):
        tpairs = [tstr[i : i + 2] for i in range(0, 90, 2)]
        ic = ioc(tpairs)
        if ic > t13_best_ioc[0]:
            t13_best_ioc = (ic, tname)
        for mname in ("std1", "rev9"):
            digs = "".join(dmaps_b[mname][ch] for ch in tstr)
            for bname, val in [("b10", int(digs, 10)), ("b9", digits_to_base9_int(digs))]:
                for bo in ("big", "little"):
                    record_bytes(int_to_min_bytes(val, bo), f"C_t13_{tname}_{mname}_{bname}_{bo}")

    # 7! = 5040 row permutations on raw, msl_l2r & msl_r2l (Base-10 and Base-9)
    perm_best_pr = (0.0, "", b"")
    perm_best_tz = (0, "", b"")
    perm_best_run = (0, "")
    for sname in ("raw", "msl_l2r", "msl_r2l"):
        rows7 = [streams_b[sname][r * 13 : (r + 1) * 13] for r in range(7)]
        for perm in itertools.permutations(range(7)):
            cand_s = "".join(rows7[p] for p in perm)
            # C04, C06, C10 vertical run continuity
            run_score = sum(
                1 for r in range(6) for c in (4, 6, 10) if rows7[perm[r]][c] == rows7[perm[r + 1]][c]
            )
            if run_score > perm_best_run[0]:
                perm_best_run = (run_score, f"{sname}_{perm}")
            digs = "".join(dmaps_b["std1"][ch] for ch in cand_s)
            v10 = int(digs, 10)
            v9 = digits_to_base9_int(digs)
            for bname, val in (("b10", v10), ("b9", v9)):
                tz = (val & -val).bit_length() - 1
                bs = int_to_min_bytes(val, "big")
                pr = printable_ratio(bs)
                if pr > perm_best_pr[0]:
                    perm_best_pr = (pr, f"{sname}_{bname}_{perm}", bs)
                if tz > perm_best_tz[0]:
                    perm_best_tz = (tz, f"{sname}_{bname}_{perm}", bs)
                if pr >= 0.65 or tz >= 10 or run_score >= 12:
                    record_bytes(bs, f"C_7fact_{sname}_{''.join(map(str,perm))}_{bname}")

    print(f"  Part (C) T_13 best pair IoC: {t13_best_ioc[0]:.6f} @ {t13_best_ioc[1]}")
    print(f"  Part (C) 7! best printable: {perm_best_pr[0]*100:.2f}% @ {perm_best_pr[1]} | max tz={perm_best_tz[0]} bits | max C04/06/10 run={perm_best_run[0]}/18")

    # =========================================================================
    # PART (D): gsmg_oracle.py AES SWEEP
    # =========================================================================
    print("\n=== (D) GSMG_ORACLE.PY AES SWEEP ===")
    best_ascii.sort(key=lambda x: (x[0], x[1]), reverse=True)
    print(f"  High-signal decodes (>=63% printable or racha>=8): {len(best_ascii)} | SECP256K1 hits: {len(secp_hits)}")
    for pr, racha, blen, lbl, bs in best_ascii[:8]:
        print(f"    pr={pr*100:.2f}% racha={racha} len={blen} | {lbl} | {bs[:44]!r}")

    passphrases: dict[bytes, str] = {}
    for raw_b, lbl in list(cands.items())[:250]:
        passphrases.setdefault(raw_b, f"{lbl}_raw")
        passphrases.setdefault(raw_b.hex().encode(), f"{lbl}_hex")
        passphrases.setdefault(hashlib.sha256(raw_b).hexdigest().encode(), f"{lbl}_sha256")
        passphrases.setdefault(hashlib.sha256(hashlib.sha256(raw_b).digest()).hexdigest().encode(), f"{lbl}_dsha256")

    cts = {
        "ct_salphaseion": load_ct("ct_salphaseion.txt"),
        "ct_p32_trailing": load_ct("ct_p32_trailing.txt"),
        "ct_cosmic": load_ct("ct_cosmic.txt"),
    }
    aes_evals = 0
    aes_hits = []
    for pw, lbl in passphrases.items():
        for cname, ct_bytes in cts.items():
            for md in ("sha256", "md5"):
                aes_evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, pw, md=md)
                if res is not None and res.get("racha", 0) >= 24:
                    aes_hits.append((cname, md, lbl, res))

    print(f"  Unique passphrases: {len(passphrases)} | Total AES evals: {aes_evals} | Hits: {len(aes_hits)}")
    for h in aes_hits[:10]:
        print("  [AES HIT]", h)
    print(f"  Elapsed: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
