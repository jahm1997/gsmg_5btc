"""
EXP 565: dbbi (91 chars, 100% dbbi + abba1="matrixsumlist", ZERO faed) —
(0) Mandatory Positive Controls (Ctrl 1a/1b gsmg_oracle, Ctrl 2 8!=40,320 Octal 88->33B + H8,
    Ctrl 3 DEL 127 Backspace on 'b' -> 42ch -> 18x7-bit) & Ablation Control (Abl 1).
(A) Exhaustive 8!=40,320 Octal Permutations on the 88=33B Invariant ('a'-stripped dbbi)
    across 7 readings x {raw, H8_rev8_fwd, H8_rev8_rev, xor_7f, bitrev, 7-bit 37ch}
    + ProcessPoolExecutor secp256k1 sweep of 161,280 32B windows on raw_88 & raw_88_rev.
(B) ASCII 127=DEL Backspace ('b' -> 42=6x7 & 44=4x11, 'e' -> 55): 8! octal 42ch->18x7-bit
    & 15B 8-bit, Quadgram SA (42ch/21p/44ch/22p), and Base-9/Base-10 BigInt with H8/0x7F.
(C) Deduplicated gsmg_oracle.py AES sweep (ct_salphaseion, ct_p32_trailing, ct_cosmic)
    & secp256k1 check.
"""

import os
import sys
import math
import time
import random
import hashlib
import itertools
from concurrent.futures import ProcessPoolExecutor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import GENESIS_14X14
from test_exp562_dbbi_zero_insertion_primes_spiral_and_field_decode import (
    load_ct,
    load_quadgrams,
    score_qg,
    printable_ratio,
    int_to_min_bytes,
    digits_to_base9_int,
)
from test_exp564_dbbi_h8_bitrev_ascii127_del_and_cli_octal_tr import (
    REV8,
    REV7,
    load_dbbi,
    h8_encode,
    apply_involutions,
    build_16_readings,
    apply_del_backspace,
    apply_del_forward,
)

SYM_8_A = "bcdefghi"
SYM_8_B = "acdefghi"
PRINT_LUT = bytes(1 if (32 <= b <= 126 or b in (9, 10, 13)) else 0 for b in range(256))
PRINT_H8 = bytes(PRINT_LUT[REV8[b]] for b in range(256))
PRINT_X7F = bytes(PRINT_LUT[b ^ 0x7F] for b in range(256))
PRINT7_LUT = bytes(1 if (32 <= b <= 126 or b in (9, 10, 13)) else 0 for b in range(128))
ALNUM_7_LUT = bytes(
    1 if (65 <= b <= 90 or 97 <= b <= 122 or 48 <= b <= 57 or b in (95, 32)) else 0
    for b in range(128)
)


def encode_bytes_to_octal_syms(data: bytes, perm_syms: str) -> str:
    bits = "".join(f"{b:08b}" for b in data)
    assert len(bits) % 3 == 0
    return "".join(perm_syms[int(bits[i : i + 3], 2)] for i in range(0, len(bits), 3))


def decode_octal_syms_to_bytes(s: str, sym_to_val: dict[str, int]) -> bytes:
    n = len(s)
    assert n % 8 == 0
    out = bytearray((n * 3) // 8)
    oi = 0
    for i in range(0, n, 8):
        v24 = (
            (sym_to_val[s[i]] << 21) | (sym_to_val[s[i + 1]] << 18) | (sym_to_val[s[i + 2]] << 15)
            | (sym_to_val[s[i + 3]] << 12) | (sym_to_val[s[i + 4]] << 9) | (sym_to_val[s[i + 5]] << 6)
            | (sym_to_val[s[i + 6]] << 3) | sym_to_val[s[i + 7]]
        )
        out[oi], out[oi + 1], out[oi + 2] = (v24 >> 16) & 0xFF, (v24 >> 8) & 0xFF, v24 & 0xFF
        oi += 3
    return bytes(out)


def encode_7bit_to_octal_syms(text: str, perm_syms: str) -> str:
    bits = "".join(f"{ord(c):07b}" for c in text)
    assert len(bits) % 3 == 0
    return "".join(perm_syms[int(bits[i : i + 3], 2)] for i in range(0, len(bits), 3))


def decode_42oct_to_18x7bit(s42: str, sym_to_val: dict[str, int]) -> bytes:
    out = bytearray(18)
    oi = 0
    for i in range(0, 42, 7):
        v21 = (
            (sym_to_val[s42[i]] << 18) | (sym_to_val[s42[i + 1]] << 15) | (sym_to_val[s42[i + 2]] << 12)
            | (sym_to_val[s42[i + 3]] << 9) | (sym_to_val[s42[i + 4]] << 6) | (sym_to_val[s42[i + 5]] << 3)
            | sym_to_val[s42[i + 6]]
        )
        out[oi], out[oi + 1], out[oi + 2] = (v21 >> 14) & 0x7F, (v21 >> 7) & 0x7F, v21 & 0x7F
        oi += 3
    return bytes(out)


def pack_264bits_to_37x7bit(bs33: bytes) -> bytes:
    val = int.from_bytes(bs33, "big")
    out = bytearray(37)
    shift = 264 - 7
    for i in range(37):
        out[i] = (val >> shift) & 0x7F
        shift -= 7
    return bytes(out)


def _eval_88_perm_worker(args: tuple[str, list[int], int, int]) -> dict:
    rname, idx_seq, start_i, end_i = args
    all_perms = list(itertools.permutations(range(8)))[start_i:end_i]
    lut_raw = PRINT_LUT
    lut_h8 = PRINT_H8
    lut_x7f = PRINT_X7F
    lut7 = PRINT7_LUT
    racha_fn = gsmg_oracle.racha_imprimible
    hits = []
    best_pr = (0.0, "", b"")
    best_racha = (0, "", b"")

    for perm in all_perms:
        # Pack 11 groups of 8 symbols (24 bits each) -> 33 bytes
        bs = bytearray(33)
        oi = 0
        pr_raw = pr_h8 = pr_x7f = 0
        for g in range(0, 88, 8):
            v24 = (
                (perm[idx_seq[g]] << 21) | (perm[idx_seq[g + 1]] << 18)
                | (perm[idx_seq[g + 2]] << 15) | (perm[idx_seq[g + 3]] << 12)
                | (perm[idx_seq[g + 4]] << 9) | (perm[idx_seq[g + 5]] << 6)
                | (perm[idx_seq[g + 6]] << 3) | perm[idx_seq[g + 7]]
            )
            b0, b1, b2 = (v24 >> 16) & 0xFF, (v24 >> 8) & 0xFF, v24 & 0xFF
            bs[oi], bs[oi + 1], bs[oi + 2] = b0, b1, b2
            oi += 3
            pr_raw += lut_raw[b0] + lut_raw[b1] + lut_raw[b2]
            pr_h8 += lut_h8[b0] + lut_h8[b1] + lut_h8[b2]
            pr_x7f += lut_x7f[b0] + lut_x7f[b1] + lut_x7f[b2]

        raw_b = bytes(bs)
        variants = []
        if pr_raw >= 10:
            variants.append(("raw", raw_b, pr_raw / 33.0))
        if pr_h8 >= 10:
            h8_fwd = bytes(REV8[b] for b in raw_b)
            variants.append(("H8_rev8_fwd", h8_fwd, pr_h8 / 33.0))
            variants.append(("H8_rev8_rev_bitrev", h8_fwd[::-1], pr_h8 / 33.0))
        if pr_x7f >= 10:
            variants.append(("xor_7f", bytes(b ^ 0x7F for b in raw_b), pr_x7f / 33.0))

        p_tag = "".join(str(x) for x in perm)
        for vtag, vbs, pr in variants:
            r = racha_fn(vbs)
            if pr > best_pr[0]:
                best_pr = (pr, f"{rname}_{p_tag}_{vtag}", vbs)
            if r > best_racha[0]:
                best_racha = (r, f"{rname}_{p_tag}_{vtag}", vbs)
            if pr >= 0.75 or r >= 10:
                hits.append((pr, r, 33, f"{rname}_{p_tag}_{vtag}", vbs))

        # Check 7-bit packed 37 chars (from raw_b)
        b37 = pack_264bits_to_37x7bit(raw_b)
        c7 = sum(lut7[x] for x in b37)
        if c7 >= 34:  # >= 91.89% (>= 90%)
            p_tag = "".join(str(x) for x in perm)
            hits.append((c7 / 37.0, racha_fn(b37), 37, f"{rname}_{p_tag}_7bit37", b37))

    return {"hits": hits, "best_pr": best_pr, "best_racha": best_racha}


def _secp_88_worker(args: tuple[str, list[int], int, int]) -> list[tuple[str, str, int, str]]:
    rname, idx_seq, start_i, end_i = args
    all_perms = list(itertools.permutations(range(8)))[start_i:end_i]
    chk = gsmg_oracle.check_secp256k1_privkey
    found = []
    for perm in all_perms:
        bs = bytearray(33)
        oi = 0
        for g in range(0, 88, 8):
            v24 = (
                (perm[idx_seq[g]] << 21) | (perm[idx_seq[g + 1]] << 18)
                | (perm[idx_seq[g + 2]] << 15) | (perm[idx_seq[g + 3]] << 12)
                | (perm[idx_seq[g + 4]] << 9) | (perm[idx_seq[g + 5]] << 6)
                | (perm[idx_seq[g + 6]] << 3) | perm[idx_seq[g + 7]]
            )
            bs[oi], bs[oi + 1], bs[oi + 2] = (v24 >> 16) & 0xFF, (v24 >> 8) & 0xFF, v24 & 0xFF
            oi += 3
        raw_b = bytes(bs)
        for off in (0, 1):
            ok, wallet = chk(raw_b[off : off + 32])
            if ok:
                found.append((rname, "".join(str(x) for x in perm), off, wallet))
    return found


def exhaustive_88_solve_all(s88: str, rev_h8: bool = False) -> list[tuple[bytes, tuple[int, ...]]]:
    idx_seq = [SYM_8_A.index(c) for c in s88]
    lut = PRINT_H8 if rev_h8 else PRINT_LUT
    found = []
    for perm in itertools.permutations(range(8)):
        bs = bytearray(33)
        oi = 0
        ok_all = True
        for g in range(0, 88, 8):
            v24 = (
                (perm[idx_seq[g]] << 21) | (perm[idx_seq[g + 1]] << 18) | (perm[idx_seq[g + 2]] << 15)
                | (perm[idx_seq[g + 3]] << 12) | (perm[idx_seq[g + 4]] << 9) | (perm[idx_seq[g + 5]] << 6)
                | (perm[idx_seq[g + 6]] << 3) | perm[idx_seq[g + 7]]
            )
            b0, b1, b2 = (v24 >> 16) & 0xFF, (v24 >> 8) & 0xFF, v24 & 0xFF
            if not (lut[b0] and lut[b1] and lut[b2]):
                ok_all = False
                break
            bs[oi], bs[oi + 1], bs[oi + 2] = b0, b1, b2
            oi += 3
        if ok_all:
            res = h8_encode(bytes(bs)) if rev_h8 else bytes(bs)
            found.append((res, perm))
    return found


def _eval_42_octal_worker(args: tuple[list[int], int, int]) -> dict:
    idx_seq, start_i, end_i = args
    all_perms = list(itertools.permutations(range(8)))[start_i:end_i]
    lut7 = PRINT7_LUT
    alnum7 = ALNUM_7_LUT
    lut8 = PRINT_LUT
    lut_h8 = PRINT_H8
    lut_x7f = PRINT_X7F
    racha_fn = gsmg_oracle.racha_imprimible
    hits_7b = []
    hits_8b = []
    best_7b = (0.0, "", b"")
    best_8b = (0.0, "", b"")

    for perm in all_perms:
        # 42 chars * 3 = 126 bits = 18 * 7-bit chars
        out7 = bytearray(18)
        oi = 0
        c7 = ca = 0
        for g in range(0, 42, 7):
            v21 = (
                (perm[idx_seq[g]] << 18)
                | (perm[idx_seq[g + 1]] << 15)
                | (perm[idx_seq[g + 2]] << 12)
                | (perm[idx_seq[g + 3]] << 9)
                | (perm[idx_seq[g + 4]] << 6)
                | (perm[idx_seq[g + 5]] << 3)
                | perm[idx_seq[g + 6]]
            )
            x0, x1, x2 = (v21 >> 14) & 0x7F, (v21 >> 7) & 0x7F, v21 & 0x7F
            out7[oi], out7[oi + 1], out7[oi + 2] = x0, x1, x2
            oi += 3
            c7 += lut7[x0] + lut7[x1] + lut7[x2]
            ca += alnum7[x0] + alnum7[x1] + alnum7[x2]
        if c7 >= 17 or ca == 18:
            p_tag = "".join(str(x) for x in perm)
            b7 = bytes(out7)
            hits_7b.append((c7 / 18.0, ca / 18.0, p_tag, b7))
            if c7 / 18.0 > best_7b[0]:
                best_7b = (c7 / 18.0, p_tag, b7)

        # 126 bits -> 15 bytes (120 bits) + 6 tail bits
        val126 = 0
        for idx in idx_seq:
            val126 = (val126 << 3) | perm[idx]
        bs15 = (val126 >> 6).to_bytes(15, "big")
        c_raw = sum(lut8[b] for b in bs15)
        c_h8 = sum(lut_h8[b] for b in bs15)
        c_x7f = sum(lut_x7f[b] for b in bs15)
        if max(c_raw, c_h8, c_x7f) >= 12:
            p_tag = "".join(str(x) for x in perm)
            for tag, vbs, cnt in [
                ("raw", bs15, c_raw),
                ("H8_rev8_fwd", bytes(REV8[b] for b in bs15), c_h8),
                ("H8_rev8_rev", h8_encode(bs15), c_h8),
                ("xor_7f", bytes(b ^ 0x7F for b in bs15), c_x7f),
            ]:
                if cnt >= 12:
                    pr = cnt / 15.0
                    r = racha_fn(vbs)
                    hits_8b.append((pr, r, 15, f"42del_{p_tag}_{tag}", vbs))
                    if pr > best_8b[0]:
                        best_8b = (pr, f"42del_{p_tag}_{tag}", vbs)

    return {"hits_7b": hits_7b, "hits_8b": hits_8b, "best_7b": best_7b, "best_8b": best_8b}


def _aes_sweep_worker(chunk: list[tuple[bytes, str]]) -> tuple[int, list]:
    cts = (
        ("ct_salphaseion", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic", load_ct("ct_cosmic.txt")),
    )
    evals = 0
    hits = []
    for pw, lbl in chunk:
        for cname, ct_bytes in cts:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, pw, md=md)
                if res is not None and (res.get("tipo") == "SECP256K1_HIT" or res.get("racha", 0) >= 24):
                    hits.append((cname, md, lbl, res))
    return evals, hits


def sa_quadgram_tokens(tokens: list[str], qg: dict[str, float], floor: float, steps: int = 2500, restarts: int = 4, seed: int = 565) -> tuple[float, str]:
    rng = random.Random(seed)
    uniq = sorted(set(tokens))
    if len(uniq) > 26 or len(tokens) < 6:
        return -9999.0, ""
    idx_toks = [uniq.index(t) for t in tokens]
    best_sc, best_txt = -9999.0, ""
    alpha = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")

    for _ in range(restarts):
        mapping = alpha[:]
        rng.shuffle(mapping)
        cur_chars = [mapping[i] for i in idx_toks]
        cur_sc = score_qg("".join(cur_chars), qg, floor)
        if cur_sc > best_sc:
            best_sc, best_txt = cur_sc, "".join(cur_chars)
        for st in range(steps):
            temp = 2.5 * ((0.02 / 2.5) ** (st / steps))
            a = rng.randrange(len(uniq))
            b = rng.randrange(26)
            if a == b:
                continue
            mapping[a], mapping[b] = mapping[b], mapping[a]
            cand_txt = "".join(mapping[i] for i in idx_toks)
            cand_sc = score_qg(cand_txt, qg, floor)
            diff = cand_sc - cur_sc
            if diff >= 0 or rng.random() < math.exp(diff / temp):
                cur_sc = cand_sc
                if cur_sc > best_sc:
                    best_sc, best_txt = cur_sc, cand_txt
            else:
                mapping[a], mapping[b] = mapping[b], mapping[a]
    return best_sc, best_txt


def run_controls() -> None:
    print("=== (0) MANDATORY POSITIVE CONTROLS & ABLATION CONTROLS ===")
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

    # Ctrl 2: 8! = 40,320 Octal 88->33B Recovery (raw + H8-masked)
    ctrl2_pt = b"GSMG_EXP565_OCTAL_33B_CTRL_PASS!!"
    assert len(ctrl2_pt) == 33
    scrambled_syms = "ihgfedcb"  # non-identity permutation of {b..i}
    enc_raw = encode_bytes_to_octal_syms(ctrl2_pt, scrambled_syms)
    assert len(enc_raw) == 88
    cands_raw = exhaustive_88_solve_all(enc_raw, rev_h8=False)
    rec_raw = next((c for c in cands_raw if c[0] == ctrl2_pt), None)
    assert rec_raw is not None
    ctrl2_h8 = h8_encode(ctrl2_pt)
    enc_h8 = encode_bytes_to_octal_syms(ctrl2_h8, "fcebighd")
    cands_h8 = exhaustive_88_solve_all(enc_h8, rev_h8=True)
    rec_h8 = next((c for c in cands_h8 if c[0] == ctrl2_pt), None)
    assert rec_h8 is not None
    print(
        f"  [CTRL 2 PASS] 8!=40,320 Octal 88->33B: raw recovered={rec_raw[0]!r} (perm={rec_raw[1]}, {len(cands_raw)} 100%-pr cands), "
        f"H8-masked recovered={rec_h8[0]!r} (perm={rec_h8[1]}, {len(cands_h8)} 100%-pr cands)"
    )

    # Ctrl 3: DEL 127 Backspace on 'b' -> 42ch -> 18x7-bit
    ctrl3_pt = "GSMG_DEL127_CTRL!!"
    assert len(ctrl3_pt) == 18
    oct_map_42 = "ihgfedca"  # scrambled {a,c,d,e,f,g,h,i}
    s42 = encode_7bit_to_octal_syms(ctrl3_pt, oct_map_42)
    assert len(s42) == 42
    # Inject 25 'b's: 1 at index 0 (empty stack) + 24 (dummy, 'b') pairs -> 42 + 49 = 91 chars
    injected = ["b"]
    for i, ch in enumerate(s42):
        injected.append(ch)
        if i < 24:
            injected.extend(["a", "b"])
    s91 = "".join(injected)
    assert len(s91) == 91 and s91.count("b") == 25
    after_del = apply_del_backspace(s91, "b")
    assert after_del == s42 and len(after_del) == 42
    sym_to_val = {c: i for i, c in enumerate(oct_map_42)}
    dec_ctrl3 = decode_42oct_to_18x7bit(after_del, sym_to_val).decode("ascii")
    assert dec_ctrl3 == ctrl3_pt
    print(f"  [CTRL 3 PASS] DEL 127 Backspace on 'b': 91ch -> 42ch -> 18x7-bit recovered {dec_ctrl3!r} 100%")

    # Abl 1: Scrambling 1 pair in Ctrl 2's recovered permutation drops printable ratio < 50%
    bad_perm = list(rec_raw[1])
    bad_perm[2], bad_perm[5] = bad_perm[5], bad_perm[2]
    bad_map = {SYM_8_A[i]: bad_perm[i] for i in range(8)}
    bad_bytes = decode_octal_syms_to_bytes(enc_raw, bad_map)
    bad_pr = printable_ratio(bad_bytes)
    assert bad_pr < 0.50, f"bad_pr={bad_pr}"
    print(f"  [ABL 1 PASS] Swapping 2 symbols in Ctrl 2 perm drops printable ratio 100.0% -> {bad_pr*100:.2f}% (<50%)")


def main() -> None:
    t0 = time.time()
    run_controls()

    dbbi = load_dbbi()
    assert len(dbbi) == 91 and len(GENESIS_14X14) == 14 and len(GENESIS_14X14[0]) == 14
    readings = build_16_readings(dbbi)
    qg, qg_floor = load_quadgrams(os.path.join(BASE_DIR, "quadgrams_generated.tsv"))

    # =========================================================================
    # PART (A): EXHAUSTIVE 8!=40,320 OCTAL PERMUTATIONS ON 88=33B ('a'-STRIPPED)
    # =========================================================================
    print("\n=== (A) EXHAUSTIVE 8!=40,320 OCTAL PERMUTATIONS ON 88=33B ('a'-STRIPPED) ===")
    target_rnames = ["row", "row_rev", "col", "msl_l2r", "msl_r2l", "boustro_row", "spiral_cw"]
    readings_88 = {f"{rn}_88": readings[rn].replace("a", "") for rn in target_rnames}
    for k, v in readings_88.items():
        assert len(v) == 88 and set(v) == set(SYM_8_A), f"{k} len={len(v)}"

    chunk_size = 5040  # 40320 / 8 chunks
    tasks_a = []
    for rname, s88 in readings_88.items():
        idx_seq = [SYM_8_A.index(c) for c in s88]
        for start in range(0, 40320, chunk_size):
            tasks_a.append((rname, idx_seq, start, start + chunk_size))

    part_a_hits = []
    best_a_pr = (0.0, "", b"")
    best_a_racha = (0, "", b"")
    with ProcessPoolExecutor() as ex:
        for res in ex.map(_eval_88_perm_worker, tasks_a):
            part_a_hits.extend(res["hits"])
            if res["best_pr"][0] > best_a_pr[0]:
                best_a_pr = res["best_pr"]
            if res["best_racha"][0] > best_a_racha[0]:
                best_a_racha = res["best_racha"]

    part_a_hits.sort(key=lambda x: (x[0], x[1]), reverse=True)
    print(
        f"  7 readings x 40,320 perms (282,240 base -> >1.1M streams) | "
        f"Hits (pr>=75% or racha>=10 or 7bit>=90%): {len(part_a_hits)}"
    )
    print(f"  Best 33B printable: {best_a_pr[0]*100:.2f}% @ {best_a_pr[1]} -> {best_a_pr[2]!r}")
    print(f"  Best 33B racha:     {best_a_racha[0]} @ {best_a_racha[1]} -> {best_a_racha[2]!r}")
    for h in part_a_hits[:8]:
        print(f"    [A HIT] pr={h[0]*100:.2f}% racha={h[1]} len={h[2]} | {h[3]} | {h[4]!r}")

    # 32-byte windows [0:32], [1:33] on raw_88 and raw_88_rev (161,280 keys)
    secp_tasks = []
    for rn in ("row_88", "row_rev_88"):
        idx_seq = [SYM_8_A.index(c) for c in readings_88[rn]]
        for start in range(0, 40320, chunk_size):
            secp_tasks.append((rn, idx_seq, start, start + chunk_size))
    secp_hits_a = []
    with ProcessPoolExecutor() as ex:
        for res in ex.map(_secp_88_worker, secp_tasks):
            secp_hits_a.extend(res)
    print(f"  SECP256K1 32B-window sweep (raw_88 & raw_88_rev, 161,280 keys): {len(secp_hits_a)} hits")

    # =========================================================================
    # PART (B): ASCII 127 = DEL BACKSPACE ('b' -> 42=6x7 & 44=4x11, 'e' -> 55)
    # =========================================================================
    print("\n=== (B) ASCII 127 = DEL BACKSPACE ('b' -> 42 & 44, 'e' -> 55) ===")
    del_bases = ["row", "col", "boustro_row", "msl_l2r", "msl_r2l"]
    del_readings = [b for b in del_bases] + [f"{b}_rev" for b in del_bases]

    raw_42 = apply_del_backspace(dbbi, "b")
    assert len(raw_42) == 42 and set(raw_42).issubset(set(SYM_8_B))
    idx_42 = [SYM_8_B.index(c) for c in raw_42]
    tasks_42 = [(idx_42, s, s + chunk_size) for s in range(0, 40320, chunk_size)]
    hits_42_7b, hits_42_8b, best_42_7b, best_42_8b = [], [], (0.0, "", b""), (0.0, "", b"")
    with ProcessPoolExecutor() as ex:
        for res in ex.map(_eval_42_octal_worker, tasks_42):
            hits_42_7b.extend(res["hits_7b"])
            hits_42_8b.extend(res["hits_8b"])
            if res["best_7b"][0] > best_42_7b[0]: best_42_7b = res["best_7b"]
            if res["best_8b"][0] > best_42_8b[0]: best_42_8b = res["best_8b"]

    hits_42_7b.sort(key=lambda x: (x[1], x[0]), reverse=True)
    hits_42_8b.sort(key=lambda x: (x[0], x[1]), reverse=True)
    print(f"  raw_del_prev ('b', 42ch) x 40,320 octal perms -> 7-bit 18ch hits (>=94% or alnum100%): {len(hits_42_7b)} | 15B hits (>=80%): {len(hits_42_8b)}")
    print(f"  Best 42ch 7-bit: {best_42_7b[0]*100:.2f}% @ perm={best_42_7b[1]} -> {best_42_7b[2]!r}")
    print(f"  Best 42ch 15B:   {best_42_8b[0]*100:.2f}% @ {best_42_8b[1]} -> {best_42_8b[2]!r}")

    del_cands: dict[bytes, str] = {}
    best_qg_del = (-9999.0, "", "")
    best_bigint_del = (0.0, 0, "", b"")
    del_lens = []
    for rn in del_readings:
        s = readings[rn]
        d_prev = apply_del_backspace(s, "b")
        d_next = apply_del_forward(s, "b")
        d_e = apply_del_backspace(s, "e")
        del_lens.append(f"{rn}:{len(d_prev)}/{len(d_next)}/{len(d_e)}")

        for dtag, dstr in [("del_prev_b", d_prev), ("del_next_b", d_next), ("del_prev_e", d_e)]:
            if len(dstr) >= 12:
                sc1, txt1 = sa_quadgram_tokens(list(dstr), qg, qg_floor, steps=1800, restarts=3)
                if sc1 > best_qg_del[0]:
                    best_qg_del = (sc1, f"{rn}_{dtag}_1ch", txt1)
                if len(dstr) % 2 == 0:
                    pairs = [dstr[i : i + 2] for i in range(0, len(dstr), 2)]
                    sc2, txt2 = sa_quadgram_tokens(pairs, qg, qg_floor, steps=1800, restarts=3)
                    if sc2 > best_qg_del[0]:
                        best_qg_del = (sc2, f"{rn}_{dtag}_2ch", txt2)

            d_0_8 = "".join(str(ord(c) - 97) for c in dstr)
            d_1_9 = "".join(str(ord(c) - 96) for c in dstr)
            for btag, val in [("b9", digits_to_base9_int(d_0_8)), ("b10", int(d_1_9, 10))]:
                bs = int_to_min_bytes(val, "big")
                del_cands.setdefault(bs, f"{rn}_{dtag}_{btag}")
                for itag, ibs, is7 in apply_involutions(bs):
                    if not is7:
                        pr = printable_ratio(ibs)
                        r = gsmg_oracle.racha_imprimible(ibs)
                        if pr > best_bigint_del[0] or (pr == best_bigint_del[0] and r > best_bigint_del[1]):
                            best_bigint_del = (pr, r, f"{rn}_{dtag}_{btag}_{itag}", ibs)
                        if pr >= 0.72 or r >= 9:
                            del_cands.setdefault(ibs, f"{rn}_{dtag}_{btag}_{itag}")

    print("  DEL lengths (del_prev_b/del_next_b/del_prev_e):", " | ".join(del_lens[:5]))
    print(f"  Best Quadgram SA (DEL): {best_qg_del[0]:.3f} @ {best_qg_del[1]} -> {best_qg_del[2]!r}")
    print(f"  Best DEL BigInt (17-18B): pr={best_bigint_del[0]*100:.2f}% racha={best_bigint_del[1]} @ {best_bigint_del[2]} -> {best_bigint_del[3]!r}")

    # =========================================================================
    # PART (C): GSMG_ORACLE.PY AES SWEEP & SECP256K1 CHECK
    # =========================================================================
    print("\n=== (C) GSMG_ORACLE.PY AES SWEEP & SECP256K1 CHECK ===")
    ordered: dict[bytes, str] = {}
    for _, _, sz, lbl, bs in part_a_hits:
        if sz == 33:
            ordered.setdefault(bs, lbl)
    if best_a_pr[2]:
        ordered.setdefault(best_a_pr[2], best_a_pr[1])
    if best_a_racha[2]:
        ordered.setdefault(best_a_racha[2], best_a_racha[1])
    for _, _, ptag, b7 in hits_42_7b:
        ordered.setdefault(b7, f"42_7b_{ptag}")
    for _, _, _, lbl, bs in hits_42_8b:
        ordered.setdefault(bs, lbl)
    if best_qg_del[2]:
        ordered.setdefault(best_qg_del[2].lower().encode(), best_qg_del[1])
    for bs, lbl in del_cands.items():
        ordered.setdefault(bs, lbl)
    for _, _, sz, lbl, bs in part_a_hits:
        if sz != 33:
            ordered.setdefault(bs, lbl)

    passphrases: dict[bytes, str] = {}
    for raw_b, lbl in ordered.items():
        passphrases.setdefault(raw_b, f"{lbl}_raw")
        passphrases.setdefault(raw_b.hex().encode(), f"{lbl}_hex")
        passphrases.setdefault(hashlib.sha256(raw_b).hexdigest().encode(), f"{lbl}_sha256")
        passphrases.setdefault(
            hashlib.sha256(hashlib.sha256(raw_b).digest()).hexdigest().encode(), f"{lbl}_dsha256"
        )

    secp_c_hits = []
    for raw_b, lbl in ordered.items():
        if len(raw_b) >= 32:
            for off in range(len(raw_b) - 31):
                ok, w = gsmg_oracle.check_secp256k1_privkey(raw_b[off : off + 32])
                if ok:
                    secp_c_hits.append((lbl, off, w))

    pw_items = list(passphrases.items())
    pw_step = max(1, (len(pw_items) + 15) // 16)
    pw_chunks = [pw_items[i : i + pw_step] for i in range(0, len(pw_items), pw_step)]
    aes_evals = 0
    aes_hits = []
    with ProcessPoolExecutor() as ex:
        for ev, h in ex.map(_aes_sweep_worker, pw_chunks):
            aes_evals += ev
            aes_hits.extend(h)

    print(
        f"  Unique base candidates={len(ordered)} | Unique passphrases={len(passphrases)} | "
        f"AES evals={aes_evals} | AES hits={len(aes_hits)} | SECP256K1 hits={len(secp_hits_a) + len(secp_c_hits)}"
    )
    for h in aes_hits[:10]:
        print("  [AES HIT]", h)
    print(f"  Elapsed: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
