"""
EXP 564: dbbi (91 chars, 100% dbbi + abba1="matrixsumlist", ZERO faed) —
(0) Mandatory Positive Controls (Ctrl 1a/1b, Ctrl 2 H8 rev8+rev, Ctrl 3 C15 ASCII 127 0x7F/sub_7f,
    Ctrl 4 CLI Octal+Delimiter & DEL Backspace) & Ablation Control (Abl 1).
(A) H8 Bit/Byte Reversal (rev8, rev7, bitstream_rev) & C15 ASCII 127 (xor_7f, sub_7f, xor_ff,
    h8_xor7f) across 16 dbbi readings + clean70 + prime zero-outs x Base-10/Base-9/Bijective-9.
(B) Offline CLI Pipeline (tr, rev, bc, octal 0..7 + delimiter, ASCII 127 DEL backspace, and
    the 91-3=88 'a'-strip -> 8 symbols {b..i} = 88*3 = 264 bits = 33 bytes exact octal stream).
(C) gsmg_oracle.py AES sweep (ct_salphaseion, ct_p32_trailing, ct_cosmic) & SECP256K1 check.
"""

import os
import sys
import time
import hashlib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import (
    GENESIS_14X14,
    extract_clean70,
)
from test_exp562_dbbi_zero_insertion_primes_spiral_and_field_decode import (
    MATRIXSUMLIST,
    load_ct,
    load_quadgrams,
    score_qg,
    is_prime,
    printable_ratio,
    int_to_min_bytes,
    digits_to_base9_int,
    spiral_indices,
    rank_perm_l2r,
    rank_perm_r2l,
)

REV8 = [int(f"{b:08b}"[::-1], 2) for b in range(256)]
REV7 = [int(f"{b:07b}"[::-1], 2) for b in range(128)]
LETTERS_9 = "abcdefghi"
CANON_WALLS = [(4, 6, 10)] * 5 + [(4, 6, 11)] * 2
ALNUM_SET = set(b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_ ")


def load_dbbi() -> str:
    with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8") as f:
        sopa = f.read().strip()
    assert len(sopa) == 1075
    return sopa[:91]


def digits_to_bij9_int(digits: str) -> int:
    v = 0
    for ch in digits:
        v = v * 9 + (ord(ch) - 48)
    return v


def int_to_base9_str(val: int) -> str:
    if val == 0:
        return "a"
    out = []
    while val > 0:
        val, rem = divmod(val, 9)
        out.append(chr(97 + rem))
    return "".join(reversed(out))


def int_to_bij9_str(val: int) -> str:
    out = []
    while val > 0:
        val, rem = divmod(val - 1, 9)
        out.append(chr(97 + rem))
    return "".join(reversed(out))


def h8_encode(bs: bytes) -> bytes:
    return bytes(REV8[b] for b in bs[::-1])


def apply_involutions(bs: bytes) -> list[tuple[str, bytes, bool]]:
    # Returns (tag, transformed_bytes, is_7bit_projection)
    if not bs:
        return []
    return [
        ("raw", bs, False),
        ("H8_rev8_fwd", bytes(REV8[b] for b in bs), False),
        ("H8_rev8_rev", bytes(REV8[b] for b in bs[::-1]), False),
        ("rev7", bytes(REV7[b & 0x7F] for b in bs), True),
        ("rev7_8b_fwd", bytes((b & 0x80) | REV7[b & 0x7F] for b in bs), False),
        ("rev7_8b_rev", bytes((b & 0x80) | REV7[b & 0x7F] for b in bs[::-1]), False),
        ("xor_7f", bytes(b ^ 0x7F for b in bs), False),
        ("sub_7f", bytes((127 - b) % 128 for b in bs), True),
        ("sub_7f_8b", bytes((b - 127) & 0xFF for b in bs), False),
        ("xor_ff", bytes(b ^ 0xFF for b in bs), False),
        ("h8_xor7f", bytes(REV8[b] ^ 0x7F for b in bs[::-1]), False),
    ]


def bitstream_rev_slices(val: int) -> list[tuple[str, bytes, bool]]:
    if val <= 0:
        return []
    rev_b = bin(val)[2:][::-1]
    out: list[tuple[str, bytes, bool]] = []
    n8 = len(rev_b) // 8
    if n8 >= 4:
        bs8 = bytes(int(rev_b[i * 8 : (i + 1) * 8], 2) for i in range(n8))
        out.append(("bitrev_8b", bs8, False))
        out.append(("bitrev_8b_rev", bs8[::-1], False))
        out.append(("bitrev_8b_x7f", bytes(b ^ 0x7F for b in bs8), False))
    n7 = len(rev_b) // 7
    if n7 >= 4:
        bs7 = bytes(int(rev_b[i * 7 : (i + 1) * 7], 2) for i in range(n7))
        out.append(("bitrev_7b", bs7, True))
        out.append(("bitrev_7b_x7f", bytes(b ^ 0x7F for b in bs7), True))
    return out


def build_16_readings(dbbi: str) -> dict[str, str]:
    assert len(dbbi) == 91
    g7 = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    p_l2r = rank_perm_l2r(MATRIXSUMLIST)
    p_r2l = rank_perm_r2l(MATRIXSUMLIST)
    base = {
        "row": dbbi,
        "col": "".join(g7[r][c] for c in range(13) for r in range(7)),
        "boustro_row": "".join(g7[r] if r % 2 == 0 else g7[r][::-1] for r in range(7)),
        "boustro_col": "".join(
            "".join(g7[r][c] for r in (range(7) if c % 2 == 0 else range(6, -1, -1)))
            for c in range(13)
        ),
        "spiral_cw": "".join(g7[r][c] for r, c in spiral_indices(7, 13, True)),
        "spiral_ccw": "".join(g7[r][c] for r, c in spiral_indices(7, 13, False)),
        "msl_l2r": "".join(g7[r][p_l2r[c]] for r in range(7) for c in range(13)),
        "msl_r2l": "".join(g7[r][p_r2l[c]] for r in range(7) for c in range(13)),
    }
    out = {}
    for k, v in base.items():
        out[k] = v
        out[f"{k}_rev"] = v[::-1]
    assert len(out) == 16
    return out


def cli_octal_encode(pt: bytes, delim: str = "b") -> str:
    rem = [ch for ch in LETTERS_9 if ch != delim]
    oct_map = {str(i): rem[i] for i in range(8)}
    tokens = ["".join(oct_map[d] for d in oct(b)[2:]) for b in pt]
    return delim.join(tokens)


def cli_octal_decode_tokens(s: str, delim: str, rev_digits: bool = False) -> bytes:
    rem = [ch for ch in LETTERS_9 if ch != delim]
    if rev_digits:
        rem = rem[::-1]
    dmap = {ch: str(i) for i, ch in enumerate(rem)}
    out = bytearray()
    for tok in s.split(delim):
        if not tok:
            continue
        val = int("".join(dmap[c] for c in tok), 8)
        out.append(val & 0xFF)
    return bytes(out)


def apply_del_backspace(s: str, del_ch: str) -> str:
    stack: list[str] = []
    for ch in s:
        if ch == del_ch:
            if stack:
                stack.pop()
        else:
            stack.append(ch)
    return "".join(stack)


def apply_del_forward(s: str, del_ch: str) -> str:
    out: list[str] = []
    skip = False
    for ch in s:
        if ch == del_ch:
            skip = True
        elif skip:
            skip = False
        else:
            out.append(ch)
    return "".join(out)


def pack_octal_3bit_bytes(oct_digits: str, rev_3bit: bool = False) -> bytes:
    bits = "".join((f"{ord(c)-48:03b}"[::-1] if rev_3bit else f"{ord(c)-48:03b}") for c in oct_digits)
    nbytes = len(bits) // 8
    return bytes(int(bits[i * 8 : (i + 1) * 8], 2) for i in range(nbytes))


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

    # Ctrl 2: H8 Bit/Byte Reversal + Base-9 / Bijective Base-9
    ctrl2_pt = b"gsmg_exp564_h8_bitrev_involution_ok!"
    assert len(ctrl2_pt) == 36
    ctrl2_h8 = h8_encode(ctrl2_pt)
    ctrl2_raw_pr = printable_ratio(ctrl2_h8)
    assert ctrl2_raw_pr < 0.50
    val_ctrl2 = int.from_bytes(ctrl2_h8, "big")
    b9_str = int_to_base9_str(val_ctrl2)
    bij9_str = int_to_bij9_str(val_ctrl2)
    dec_b9 = int_to_min_bytes(digits_to_base9_int("".join(str(ord(c) - 97) for c in b9_str)), "big")
    dec_bij9 = int_to_min_bytes(digits_to_bij9_int("".join(str(ord(c) - 96) for c in bij9_str)), "big")
    inv_b9 = {k: v for k, v, _ in apply_involutions(dec_b9)}["H8_rev8_rev"]
    inv_bij9 = {k: v for k, v, _ in apply_involutions(dec_bij9)}["H8_rev8_rev"]
    assert inv_b9 == ctrl2_pt and inv_bij9 == ctrl2_pt
    print(
        f"  [CTRL 2 PASS] H8 Bit/Byte Reversal 36B: raw printable={ctrl2_raw_pr*100:.2f}% (<50%), "
        f"Base-9 ({len(b9_str)}c) & Bijective Base-9 ({len(bij9_str)}c) H8 inverse -> 100.0% exact match"
    )

    # Ctrl 3: C15 ASCII 127 / 0x7F Mask
    ctrl3_pt = b"gsmgexpasciialllowcasebitmasktesting"
    assert len(ctrl3_pt) == 36
    ctrl3_masked = bytes(b ^ 0x7F for b in ctrl3_pt)
    ctrl3_raw_pr = printable_ratio(ctrl3_masked)
    assert ctrl3_raw_pr == 0.0
    val_ctrl3 = int.from_bytes(ctrl3_masked, "big")
    b9_c3 = int_to_base9_str(val_ctrl3)
    b10_c3 = str(val_ctrl3)
    dec_c3_b9 = int_to_min_bytes(digits_to_base9_int("".join(str(ord(c) - 97) for c in b9_c3)), "big")
    dec_c3_b10 = int_to_min_bytes(int(b10_c3, 10), "big")
    map_c3_b9 = {k: v for k, v, _ in apply_involutions(dec_c3_b9)}
    map_c3_b10 = {k: v for k, v, _ in apply_involutions(dec_c3_b10)}
    assert map_c3_b9["xor_7f"] == ctrl3_pt and map_c3_b10["xor_7f"] == ctrl3_pt
    assert map_c3_b9["sub_7f"] == ctrl3_pt and map_c3_b10["sub_7f"] == ctrl3_pt
    print(
        f"  [CTRL 3 PASS] C15 ASCII 127 (0x7F & sub_7f) 36B: raw printable={ctrl3_raw_pr*100:.2f}%, "
        f"Base-9 & Base-10 inverse -> 100.0% exact match"
    )

    # Ctrl 4: CLI Octal + Delimiter ('b') & DEL Backspace recovery
    ctrl4_pt = b"salphaseion"
    oct_enc = cli_octal_encode(ctrl4_pt, delim="b")
    oct_rec = cli_octal_decode_tokens(oct_enc, delim="b", rev_digits=False)
    assert oct_rec == ctrl4_pt
    noisy = "acbdfbehbigb"
    assert apply_del_backspace(noisy, "b") == "adei"
    print(
        f"  [CTRL 4 PASS] CLI Octal+Delimiter ('b') encoded len={len(oct_enc)} -> {oct_rec!r} exact "
        f"& DEL Backspace ('b') recovery verified"
    )

    # Abl 1: Without H8 / 0x7F unmasking, Ctrl 2 and Ctrl 3 fail standard printable checks
    racha_c2_raw = gsmg_oracle.racha_imprimible(ctrl2_h8)
    racha_c3_raw = gsmg_oracle.racha_imprimible(ctrl3_masked)
    assert ctrl2_raw_pr < 0.50 and racha_c2_raw < 8
    assert ctrl3_raw_pr == 0.0 and racha_c3_raw == 0
    print(
        f"  [ABL 1 PASS] Without H8/0x7F unmasking: Ctrl 2 pr={ctrl2_raw_pr*100:.2f}% (racha={racha_c2_raw}), "
        f"Ctrl 3 pr={ctrl3_raw_pr*100:.2f}% (racha={racha_c3_raw}) -> rejected by standard ASCII filters"
    )


def build_digit_streams(s: str) -> list[tuple[str, int]]:
    out: list[tuple[str, int]] = []
    d_1_9 = "".join(str(ord(c) - 96) for c in s)
    d_0_8 = "".join(str(ord(c) - 97) for c in s)
    out.append(("b10_1_9", int(d_1_9, 10)))
    out.append(("b9_0_8", digits_to_base9_int(d_0_8)))
    out.append(("bij9_1_9", digits_to_bij9_int(d_1_9)))

    r_9_1 = "".join(str(9 - (ord(c) - 97)) for c in s)
    r_8_0 = "".join(str(8 - (ord(c) - 97)) for c in s)
    out.append(("rev9_b10", int(r_9_1, 10)))
    out.append(("rev9_b9", digits_to_base9_int(r_8_0)))
    out.append(("rev9_bij9", digits_to_bij9_int(r_9_1)))

    for sh in range(1, 9):
        sh_0_8 = "".join(str((ord(c) - 97 + sh) % 9) for c in s)
        sh_1_9 = "".join(str((ord(c) - 97 + sh) % 9 + 1) for c in s)
        out.append((f"sh{sh}_b9", digits_to_base9_int(sh_0_8)))
        out.append((f"sh{sh}_b10", int(sh_1_9, 10)))
        out.append((f"sh{sh}_bij9", digits_to_bij9_int(sh_1_9)))

    for ch in LETTERS_9:
        z_std = "".join("0" if c == ch else str(ord(c) - 96) for c in s)
        z_rev = "".join("0" if c == ch else str(9 - (ord(c) - 97)) for c in s)
        out.append((f"zch_{ch}_b10", int(z_std, 10)))
        out.append((f"zch_{ch}_revb10", int(z_rev, 10)))
        rem8 = [c for c in LETTERS_9 if c != ch]
        m_b9_fwd = {c: str(i + 1) for i, c in enumerate(rem8)}
        m_b9_fwd_0 = {**m_b9_fwd, ch: "0"}
        m_b9_rev_0 = {**{c: str(8 - i) for i, c in enumerate(rem8)}, ch: "0"}
        out.append((f"zch_{ch}_b9", digits_to_base9_int("".join(m_b9_fwd_0[c] for c in s))))
        out.append((f"zch_{ch}_revb9", digits_to_base9_int("".join(m_b9_rev_0[c] for c in s))))

    zp0 = "".join("0" if is_prime(i) else str(ord(c) - 96) for i, c in enumerate(s))
    zp1 = "".join("0" if is_prime(i + 1) else str(ord(c) - 96) for i, c in enumerate(s))
    zpl = "".join("0" if c in "bceg" else str(ord(c) - 96) for c in s)
    out.append(("zprime_idx0_b10", int(zp0, 10)))
    out.append(("zprime_idx1_b10", int(zp1, 10)))
    out.append(("zprime_bceg_b10", int(zpl, 10)))
    if len(s) == 91:
        zwalls = "".join("0" if (i % 13) in (4, 6, 10) else str(ord(c) - 96) for i, c in enumerate(s))
        zgen = "".join(
            "0" if GENESIS_14X14[i // 13][i % 13] == 0 else str(ord(c) - 96) for i, c in enumerate(s)
        )
        out.append(("zwalls_4_6_10_b10", int(zwalls, 10)))
        out.append(("zgen14_0_b10", int(zgen, 10)))
    return out


def main() -> None:
    t0 = time.time()
    run_controls()

    dbbi = load_dbbi()
    qg, qg_floor = load_quadgrams(os.path.join(BASE_DIR, "quadgrams_generated.tsv"))
    readings = build_16_readings(dbbi)
    rows7 = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    clean70_str, _ = extract_clean70(rows7, CANON_WALLS)
    readings["clean70"] = clean70_str
    readings["clean70_rev"] = clean70_str[::-1]

    cands: dict[bytes, str] = {}
    secp_hits: list[tuple[str, str, str]] = []
    high_signal_8b: list[tuple[float, int, int, str, bytes]] = []
    high_signal_7b: list[tuple[float, int, int, str, bytes]] = []
    inv_best_pr: dict[str, tuple[float, int, str, bytes]] = {}
    qg_ranked: list[tuple[float, str, bytes]] = []

    def eval_byte_stream(bs: bytes, lbl: str, inv_tag: str, is_7bit: bool = False) -> None:
        if not bs:
            return
        pr = printable_ratio(bs)
        racha = gsmg_oracle.racha_imprimible(bs)
        prev = inv_best_pr.get(inv_tag)
        if prev is None or (pr, racha) > (prev[0], prev[1]):
            inv_best_pr[inv_tag] = (pr, racha, lbl, bs)
        if is_7bit:
            alnum_r = sum(1 for b in bs if b in ALNUM_SET) / len(bs)
            if len(bs) >= 12 and ((pr >= 0.85 and alnum_r >= 0.55) or racha >= 16):
                high_signal_7b.append((pr, racha, len(bs), lbl, bs))
                cands.setdefault(bs, lbl)
        else:
            if len(bs) >= 12 and (pr >= 0.72 or racha >= 9):
                high_signal_8b.append((pr, racha, len(bs), lbl, bs))
                cands.setdefault(bs, lbl)
        if len(bs) >= 32:
            for off in range(len(bs) - 31):
                w = bs[off : off + 32]
                ok, who = gsmg_oracle.check_secp256k1_privkey(w)
                if ok:
                    secp_hits.append((f"{lbl}@off{off}", who, w.hex()))

    # =========================================================================
    # PART (A): H8 Bit/Byte Reversal & C15 ASCII 127 (0x7F) Across BigInts & Bitstreams
    # =========================================================================
    print("\n=== (A) H8 BIT/BYTE REVERSAL & C15 ASCII 127 (0x7F) ACROSS DBBI BIGINTS ===")
    total_bigints = 0
    total_part_a_streams = 0
    for rname, rstr in readings.items():
        for dname, val in build_digit_streams(rstr):
            if val <= 0:
                continue
            total_bigints += 1
            for bo in ("big", "little"):
                bs = int_to_min_bytes(val, bo)
                for itag, ibs, is7 in apply_involutions(bs):
                    eval_byte_stream(ibs, f"A_{rname}_{dname}_{bo}_{itag}", itag, is_7bit=is7)
                    total_part_a_streams += 1
            for btag, bbs, is7 in bitstream_rev_slices(val):
                eval_byte_stream(bbs, f"A_{rname}_{dname}_{btag}", btag, is_7bit=is7)
                total_part_a_streams += 1

    print(
        f"  Part (A) readings={len(readings)} | BigInts={total_bigints} | "
        f"Evaluated byte streams={total_part_a_streams} | 8-bit high-signal (pr>=72% or racha>=9)={len(high_signal_8b)}"
    )
    for itag in (
        "raw", "H8_rev8_fwd", "H8_rev8_rev", "rev7", "rev7_8b_fwd", "rev7_8b_rev",
        "xor_7f", "sub_7f", "sub_7f_8b", "xor_ff", "h8_xor7f", "bitrev_8b", "bitrev_8b_x7f", "bitrev_7b",
    ):
        if itag in inv_best_pr:
            b_pr, b_ra, b_lbl, b_bs = inv_best_pr[itag]
            print(f"    [{itag:13s}] max pr={b_pr*100:5.2f}% racha={b_ra:2d} len={len(b_bs):2d} | {b_lbl} | {b_bs[:36]!r}")

    # =========================================================================
    # PART (B): Offline CLI (tr + rev + bc / Octal 0..7 + Delimiter & ASCII 127 DEL)
    # =========================================================================
    print("\n=== (B) OFFLINE CLI PIPELINE (OCTAL 0..7 + DELIMITER, DEL BACKSPACE, 88=33B OCTAL) ===")
    part_b_evals = 0
    best_b_qg = (-9999.0, "", "")
    del_len_summary: dict[str, tuple[int, int, int]] = {}

    # Special invariant: stripping the 3 'a's ([17,45,89]) across all 16 readings leaves 88 chars
    # over 8 symbols {b..i} -> 88 * 3 bits = 264 bits = 33 bytes EXACT (0 remainder bits)
    p8_l2r = rank_perm_l2r(MATRIXSUMLIST[:8])
    p8_r2l = rank_perm_r2l(MATRIXSUMLIST[:8])
    oct8_alphs = [
        ("oct07", "bcdefghi"),
        ("oct70", "ihgfedcb"),
        ("oct_msl_l2r", "".join("bcdefghi"[i] for i in p8_l2r)),
        ("oct_msl_r2l", "".join("bcdefghi"[i] for i in p8_r2l)),
    ]
    for rname, rstr in readings.items():
        if len(rstr) != 91:
            continue
        s88 = rstr.replace("a", "")
        assert len(s88) == 88
        for otag, rem8 in oct8_alphs:
            omap = {ch: str(i) for i, ch in enumerate(rem8)}
            odigs = "".join(omap[c] for c in s88)
            for rev3 in (False, True):
                bs33 = pack_octal_3bit_bytes(odigs, rev_3bit=rev3)
                assert len(bs33) == 33
                cands.setdefault(bs33, f"B_oct88_33B_{rname}_{otag}_r{int(rev3)}")
                for itag, ibs, is7 in apply_involutions(bs33):
                    eval_byte_stream(
                        ibs, f"B_oct88_33B_{rname}_{otag}_r{int(rev3)}_{itag}", f"B_oct88_{itag}", is_7bit=is7
                    )
                    part_b_evals += 1

    for delim in LETTERS_9:
        rem = [ch for ch in LETTERS_9 if ch != delim]
        oct_fwd = {ch: str(i) for i, ch in enumerate(rem)}
        oct_rev = {ch: str(7 - i) for i, ch in enumerate(rem)}

        for rname, rstr in readings.items():
            raw_parts = rstr.split(delim)
            non_empty = [t for t in raw_parts if t]
            if rname == "row":
                del_len_summary[delim] = (
                    len(rstr.replace(delim, "")),
                    len(apply_del_backspace(rstr, delim)),
                    len(apply_del_forward(rstr, delim)),
                )

            rle_lens = [len(t) for t in raw_parts]
            rle_a0 = "".join(chr(97 + (L % 26)) for L in rle_lens)
            rle_a1 = "".join(chr(97 + ((L - 1) % 26)) for L in rle_lens if L > 0)
            for tag_rle, s_rle in [("rle_a0", rle_a0), ("rle_a1", rle_a1)]:
                if len(s_rle) >= 12:
                    sc = score_qg(s_rle, qg, qg_floor)
                    lbl_rle = f"B_{rname}_delim_{delim}_{tag_rle}"
                    qg_ranked.append((sc, lbl_rle, s_rle.encode()))
                    if sc > best_b_qg[0]:
                        best_b_qg = (sc, lbl_rle, s_rle)
                cands.setdefault(s_rle.encode(), f"B_{rname}_delim_{delim}_{tag_rle}")
                part_b_evals += 1

            for otag, omap in [("oct07", oct_fwd), ("oct70", oct_rev)]:
                tok_bytes = bytearray()
                tok_a1z26 = []
                for t in non_empty:
                    v8 = int("".join(omap[c] for c in t), 8)
                    tok_bytes.append(v8 & 0xFF)
                    tok_a1z26.append(chr(97 + (v8 % 26)))
                s_tok = "".join(tok_a1z26)
                if len(s_tok) >= 12:
                    sc = score_qg(s_tok, qg, qg_floor)
                    lbl_tok = f"B_{rname}_delim_{delim}_{otag}_a26"
                    qg_ranked.append((sc, lbl_tok, s_tok.encode()))
                    if sc > best_b_qg[0]:
                        best_b_qg = (sc, lbl_tok, s_tok)
                if len(tok_bytes) >= 8:
                    cands.setdefault(bytes(tok_bytes), f"B_{rname}_delim_{delim}_{otag}_toks")
                for itag, ibs, is7 in apply_involutions(bytes(tok_bytes)):
                    eval_byte_stream(ibs, f"B_{rname}_delim_{delim}_{otag}_{itag}", f"B_{itag}", is_7bit=is7)
                    part_b_evals += 1

            for btag, base_n, off in [("b10", 10, 96), ("b9", 9, 97)]:
                tb = bytearray()
                ta26 = []
                for t in non_empty:
                    v = int("".join(str(ord(c) - off) for c in t), base_n)
                    tb.append(v & 0xFF)
                    ta26.append(chr(97 + ((v - 1) % 26)))
                s_ta = "".join(ta26)
                if len(s_ta) >= 12:
                    sc = score_qg(s_ta, qg, qg_floor)
                    lbl_ta = f"B_{rname}_delim_{delim}_{btag}_a26"
                    qg_ranked.append((sc, lbl_ta, s_ta.encode()))
                    if sc > best_b_qg[0]:
                        best_b_qg = (sc, lbl_ta, s_ta)
                for itag, ibs, is7 in apply_involutions(bytes(tb)):
                    eval_byte_stream(ibs, f"B_{rname}_delim_{delim}_{btag}_{itag}", f"B_{itag}", is_7bit=is7)
                    part_b_evals += 1

            del_modes = [
                ("del_prev", apply_del_backspace(rstr, delim)),
                ("del_next", apply_del_forward(rstr, delim)),
                ("strip", rstr.replace(delim, "")),
            ]
            for dmode, dstr in del_modes:
                if len(dstr) < 12:
                    continue
                for otag, omap in [("oct07", oct_fwd), ("oct70", oct_rev)]:
                    oct_digits = "".join(omap[c] for c in dstr)
                    val8 = int(oct_digits, 8)
                    for bo in ("big", "little"):
                        bs8 = int_to_min_bytes(val8, bo)
                        if dmode == "del_prev":
                            cands.setdefault(bs8, f"B_{rname}_{dmode}_{delim}_{otag}_{bo}")
                        for itag, ibs, is7 in apply_involutions(bs8):
                            eval_byte_stream(
                                ibs, f"B_{rname}_{dmode}_{delim}_{otag}_{bo}_{itag}", f"B_{itag}", is_7bit=is7
                            )
                            part_b_evals += 1

                d_1_9 = "".join(str(ord(c) - 96) for c in dstr)
                d_0_8 = "".join(str(ord(c) - 97) for c in dstr)
                for btag, bval in [
                    ("b10", int(d_1_9, 10)),
                    ("b9", digits_to_base9_int(d_0_8)),
                    ("bij9", digits_to_bij9_int(d_1_9)),
                ]:
                    for bo in ("big", "little"):
                        bs_b = int_to_min_bytes(bval, bo)
                        if dmode == "del_prev" and bo == "big":
                            cands.setdefault(bs_b, f"B_{rname}_{dmode}_{delim}_{btag}_{bo}")
                        for itag, ibs, is7 in apply_involutions(bs_b):
                            eval_byte_stream(
                                ibs, f"B_{rname}_{dmode}_{delim}_{btag}_{bo}_{itag}", f"B_{itag}", is_7bit=is7
                            )
                            part_b_evals += 1

                if len(dstr) >= 24:
                    p_b9 = [
                        (ord(dstr[i]) - 97) * 9 + (ord(dstr[i + 1]) - 97)
                        for i in range(0, len(dstr) - 1, 2)
                    ]
                    s_p26 = "".join(chr(97 + (v % 26)) for v in p_b9)
                    sc = score_qg(s_p26, qg, qg_floor)
                    lbl_p26 = f"B_{rname}_{dmode}_{delim}_pair26"
                    qg_ranked.append((sc, lbl_p26, s_p26.encode()))
                    if sc > best_b_qg[0]:
                        best_b_qg = (sc, lbl_p26, s_p26)

    print("  DEL / Strip lengths on raw dbbi (91 chars): letter -> (strip_len, del_prev_len, del_next_len)")
    print("   ", " | ".join(f"{ch}:{v[0]}/{v[1]}/{v[2]}" for ch, v in del_len_summary.items()))
    print(
        f"  Part (B) evals={part_b_evals} | Best QG/char (>=12c)={best_b_qg[0]:.3f} @ {best_b_qg[1]} -> {best_b_qg[2][:48]!r}"
    )

    # =========================================================================
    # PART (C): gsmg_oracle.py AES SWEEP & SECP256K1 CHECK
    # =========================================================================
    print("\n=== (C) GSMG_ORACLE.PY AES SWEEP & SECP256K1 CHECK ===")
    high_signal_8b.sort(key=lambda x: (x[0], x[1]), reverse=True)
    high_signal_7b.sort(key=lambda x: (x[0], x[1]), reverse=True)
    qg_ranked.sort(key=lambda x: x[0], reverse=True)
    print(
        f"  High-signal 8-bit decodes (pr>=72% or racha>=9): {len(high_signal_8b)} | "
        f"7-bit decodes: {len(high_signal_7b)} | SECP256K1 hits: {len(secp_hits)}"
    )
    for pr, racha, blen, lbl, bs in high_signal_8b[:12]:
        print(f"    [8b] pr={pr*100:5.2f}% racha={racha:2d} len={blen:2d} | {lbl} | {bs[:42]!r}")

    passphrases: dict[bytes, str] = {}
    ordered_cands: dict[bytes, str] = {}
    for _, _, _, lbl, bs in high_signal_8b:
        ordered_cands.setdefault(bs, lbl)
    for _, _, _, lbl, bs in high_signal_7b[:80]:
        ordered_cands.setdefault(bs, lbl)
    for _, (_, _, lbl, bs) in inv_best_pr.items():
        ordered_cands.setdefault(bs, lbl)
    for _, lbl, bs in qg_ranked[:60]:
        ordered_cands.setdefault(bs, lbl)
    for bs, lbl in cands.items():
        if len(ordered_cands) >= 550:
            break
        ordered_cands.setdefault(bs, lbl)

    for raw_b, lbl in ordered_cands.items():
        passphrases.setdefault(raw_b, f"{lbl}_raw")
        passphrases.setdefault(raw_b.hex().encode(), f"{lbl}_hex")
        passphrases.setdefault(hashlib.sha256(raw_b).hexdigest().encode(), f"{lbl}_sha256")
        passphrases.setdefault(
            hashlib.sha256(hashlib.sha256(raw_b).digest()).hexdigest().encode(), f"{lbl}_dsha256"
        )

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
                if res is not None and (
                    res.get("tipo") == "SECP256K1_HIT" or res.get("racha", 0) >= 24
                ):
                    aes_hits.append((cname, md, lbl, res))

    print(
        f"  Unique base candidates={len(ordered_cands)} (pool={len(cands)}) | Unique passphrases tested={len(passphrases)} | "
        f"Total AES evals={aes_evals} | AES hits={len(aes_hits)}"
    )
    for h in aes_hits[:10]:
        print("  [AES HIT]", h)
    print(f"  Elapsed: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
