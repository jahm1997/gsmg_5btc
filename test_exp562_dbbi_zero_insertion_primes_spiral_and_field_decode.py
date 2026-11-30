"""
EXP 562: dbbi (91 chars, 100% dbbi only, ZERO faed) — Zero-INSERTION at Prime-Indexed
Positions, Spiral/Matrixsumlist Grid Re-indexings, GENESIS_14X14 Masks & Field Decode.
Core Hypothesis (hj_docs_WALKTHROUGH.md #6 & RECONOCIMIENTO_DBBI_LO_QUE_YA_TIENES.md):
dbbi lacks '0' ('o') completely; instead of zeroing-out characters, INSERT '0' (or '00')
at indexed positions (extending 91 -> 91+k) before Base-10 / Base-9 BigInt & pair decode.
"""

import os
import sys
import time
import base64
import hashlib
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import GENESIS_14X14

MATRIXSUMLIST = "matrixsumlist"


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
    clean = "".join(ch for ch in text.upper() if "A" <= ch <= "Z")
    if len(clean) < 4:
        return -9999.0
    return sum(qg.get(clean[i : i + 4], floor) for i in range(len(clean) - 3)) / (len(clean) - 3)


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0:
            return False
    return True


def ioc(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    counts = Counter(seq)
    return sum(v * (v - 1) for v in counts.values()) / (n * (n - 1))


def printable_ratio(bs: bytes) -> float:
    if not bs:
        return 0.0
    return sum(1 for b in bs if 32 <= b <= 126 or b in (9, 10, 13)) / len(bs)


def int_to_min_bytes(val: int, byteorder: str = "big") -> bytes:
    if val == 0:
        return b"\x00"
    return val.to_bytes((val.bit_length() + 7) // 8, byteorder)


def digits_to_base9_int(digits: str) -> int:
    v = 0
    for ch in digits:
        v = v * 9 + (ord(ch) - 48)
    return v


def spiral_indices(R: int, C: int, cw: bool = True) -> list[tuple[int, int]]:
    grid = [[False] * C for _ in range(R)]
    res = []
    dirs = [(0, 1), (1, 0), (-1, 0), (0, -1)]
    if cw:
        dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    else:
        dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    r = c = d = 0
    for _ in range(R * C):
        res.append((r, c))
        grid[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if 0 <= nr < R and 0 <= nc < C and not grid[nr][nc]:
            r, c = nr, nc
        else:
            d = (d + 1) % 4
            r, c = r + dirs[d][0], c + dirs[d][1]
    return res


def rank_perm_l2r(seq) -> list[int]:
    return [idx for _, idx in sorted((v, i) for i, v in enumerate(seq))]


def rank_perm_r2l(seq) -> list[int]:
    return [idx for _, _, idx in sorted((v, -i, i) for i, v in enumerate(seq))]


def invert_perm(perm: list[int]) -> list[int]:
    inv = [0] * len(perm)
    for i, p in enumerate(perm):
        inv[p] = i
    return inv


def build_reindexings(dbbi: str) -> dict[str, str]:
    assert len(dbbi) == 91
    base = {}
    g7 = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    base["raw_7x13"] = dbbi
    base["col_7x13"] = "".join(g7[r][c] for c in range(13) for r in range(7))
    base["bous_row_7x13"] = "".join(g7[r] if r % 2 == 0 else g7[r][::-1] for r in range(7))
    base["bous_col_7x13"] = "".join(
        "".join(g7[r][c] for r in (range(7) if c % 2 == 0 else range(6, -1, -1)))
        for c in range(13)
    )
    base["spiral_cw_7x13"] = "".join(g7[r][c] for r, c in spiral_indices(7, 13, True))
    base["spiral_ccw_7x13"] = "".join(g7[r][c] for r, c in spiral_indices(7, 13, False))

    g13 = [dbbi[r * 7 : (r + 1) * 7] for r in range(13)]
    base["spiral_cw_13x7"] = "".join(g13[r][c] for r, c in spiral_indices(13, 7, True))
    base["spiral_ccw_13x7"] = "".join(g13[r][c] for r, c in spiral_indices(13, 7, False))

    p_l2r = rank_perm_l2r(MATRIXSUMLIST)
    p_r2l = rank_perm_r2l(MATRIXSUMLIST)
    for pname, perm in [
        ("msl_l2r", p_l2r),
        ("msl_r2l", p_r2l),
        ("msl_l2r_inv", invert_perm(p_l2r)),
        ("msl_r2l_inv", invert_perm(p_r2l)),
    ]:
        unp = ["".join(g7[r][perm[c]] for c in range(13)) for r in range(7)]
        base[f"{pname}_row"] = "".join(unp)
        base[f"{pname}_col"] = "".join(unp[r][c] for c in range(13) for r in range(7))
        base[f"{pname}_spiral_cw"] = "".join(unp[r][c] for r, c in spiral_indices(7, 13, True))
        base[f"{pname}_spiral_ccw"] = "".join(unp[r][c] for r, c in spiral_indices(7, 13, False))

    out = {}
    for k, v in base.items():
        out[k] = v
        out[k + "_rev"] = v[::-1]
    return out


def insert_zero_at_indices(s: str, idxs: set[int], pos: str = "before", z: str = "0") -> str:
    parts = []
    for i, ch in enumerate(s):
        if i in idxs and pos == "before":
            parts.append(z)
        parts.append(ch)
        if i in idxs and pos == "after":
            parts.append(z)
    return "".join(parts)


def insert_zero_output_primes(s: str, one_based: bool, max_len: int, z: str = "0") -> str:
    buf = list(s)
    idx = 0
    while idx < len(buf) and len(buf) < max_len:
        check_n = idx + 1 if one_based else idx
        if is_prime(check_n):
            buf.insert(idx, z)
            if len(z) > 1:
                buf[idx : idx + 1] = list(z)
                idx += len(z) - 1
        idx += 1
    return "".join(buf[:max_len])


def build_zero_insertion_variants(s: str, gen_masks: dict[str, set[int]]) -> list[tuple[str, str]]:
    out = []
    p0 = {i for i in range(len(s)) if is_prime(i)}
    p1 = {i for i in range(len(s)) if is_prime(i + 1)}
    p0_1 = p0 | {1}
    p1_1 = p1 | {0}

    for name, idxs in [("p0", p0), ("p1", p1), ("p0_inc1", p0_1), ("p1_inc1", p1_1)]:
        for pos in ("before", "after"):
            out.append((f"ins_{name}_{pos}_z1", insert_zero_at_indices(s, idxs, pos, "0")))
            out.append((f"ins_{name}_{pos}_z2", insert_zero_at_indices(s, idxs, pos, "00")))

    for mlen in (115, 120, 130):
        out.append((f"out_p0_len{mlen}", insert_zero_output_primes(s, False, mlen, "0")))
        out.append((f"out_p1_len{mlen}", insert_zero_output_primes(s, True, mlen, "0")))

    for cname, target in [("bceg", set("bceg")), ("b", {"b"}), ("e", {"e"}), ("be", {"b", "e"})]:
        idxs = {i for i, ch in enumerate(s) if ch in target}
        for pos in ("before", "after"):
            out.append((f"char_{cname}_{pos}_z1", insert_zero_at_indices(s, idxs, pos, "0")))

    wall_std = {r * 13 + c for r in range(7) for c in (4, 6, 10)}
    wall_r56 = {r * 13 + c for r in range(7) for c in ((4, 6, 10) if r < 5 else (4, 6, 11))}
    row_bnd = {r * 13 for r in range(1, 7)}
    for wname, idxs in [("wall_4610", wall_std), ("wall_r56", wall_r56), ("row_bnd", row_bnd)]:
        for pos in ("before", "after"):
            out.append((f"{wname}_{pos}_z1", insert_zero_at_indices(s, idxs, pos, "0")))

    for gname, idxs in gen_masks.items():
        for pos in ("before", "after"):
            out.append((f"{gname}_{pos}_z1", insert_zero_at_indices(s, idxs, pos, "0")))
    return out


def build_genesis_masks() -> dict[str, set[int]]:
    cw_coords = spiral_indices(14, 14, True)[:91]
    ccw_coords = spiral_indices(14, 14, False)[:91]
    row_coords = [(i // 14, i % 14) for i in range(91)]
    masks = {}
    for sname, coords in [("gen_cw", cw_coords), ("gen_ccw", ccw_coords), ("gen_row", row_coords)]:
        masks[f"{sname}_0"] = {i for i, (r, c) in enumerate(coords) if GENESIS_14X14[r][c] == 0}
        masks[f"{sname}_1"] = {i for i, (r, c) in enumerate(coords) if GENESIS_14X14[r][c] == 1}
        masks[f"{sname}_p1_and1"] = {
            i for i, (r, c) in enumerate(coords) if is_prime(i + 1) and GENESIS_14X14[r][c] == 1
        }
        masks[f"{sname}_diag3"] = {i for i, (r, c) in enumerate(coords) if (r - c) % 4 == 3}
        masks[f"{sname}_yy0"] = {i for i, (r, c) in enumerate(coords) if (r + c) % 2 == 0}
    return masks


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

    ctrl2_pt = b"GSMG_EXP562_ZERO_INS_PRIME_CTRL_PASS_46BYTES!!"
    ctrl2_dec = str(int.from_bytes(ctrl2_pt, "big"))
    z_positions = [i for i, ch in enumerate(ctrl2_dec) if ch == "0"]
    stripped = [ch for ch in ctrl2_dec if ch != "0"]
    assert len(z_positions) >= 12, len(z_positions)
    rebuilt = list(stripped)
    for zp in z_positions:
        rebuilt.insert(zp, "0")
    rec_val = int("".join(rebuilt), 10)
    assert int_to_min_bytes(rec_val, "big") == ctrl2_pt
    assert printable_ratio(int_to_min_bytes(rec_val, "big")) == 1.0

    # Prime-indexed insertion roundtrip
    no_zero_letters = "".join(chr(ord("a") + (int(ch) - 1)) for ch in stripped[:91])
    p_idxs = {i for i in range(len(no_zero_letters)) if is_prime(i + 1)}
    ins_str = insert_zero_at_indices(no_zero_letters, p_idxs, "before", "0")
    dmap = {chr(ord("a") + k): str(k + 1) for k in range(9)}
    dmap["0"] = "0"
    ins_digits = "".join(dmap[ch] for ch in ins_str)
    expected_digits = insert_zero_at_indices("".join(dmap[ch] for ch in no_zero_letters), p_idxs, "before", "0")
    assert int(ins_digits, 10) == int(expected_digits, 10)
    print(f"  [CTRL 2 PASS] Exact zero-insertion ({len(z_positions)} zeros) & prime-index roundtrip 100% OK")

    # Ctrl 3: Array-indexed (7x13 spiral + msl) + zero-insertion
    ctrl3_pt = b"EXP562_ARRAY_SPIRAL_MSL_ZERO_INS_CTRL!"
    ctrl3_dec = str(int.from_bytes(ctrl3_pt, "big"))
    c3_zpos = [i for i, ch in enumerate(ctrl3_dec) if ch == "0"]
    c3_nz = [ch for ch in ctrl3_dec if ch != "0"]
    while len(c3_nz) < 91:
        c3_nz.append("1")
    c3_91 = "".join(c3_nz[:91])
    sp_idx = spiral_indices(7, 13, True)
    p_l2r = rank_perm_l2r(MATRIXSUMLIST)
    grid7 = [["1"] * 13 for _ in range(7)]
    for k, (r, c) in enumerate(sp_idx):
        grid7[r][c] = c3_91[k]
    permed = "".join(grid7[r][p_l2r[c]] for r in range(7) for c in range(13))
    inv_p = invert_perm(p_l2r)
    g_rec = [permed[r * 13 : (r + 1) * 13] for r in range(7)]
    unpermed = [[g_rec[r][inv_p[c]] for c in range(13)] for r in range(7)]
    rec_91 = "".join(unpermed[r][c] for r, c in sp_idx)
    assert rec_91 == c3_91
    rec_c3_list = list(rec_91[: len(ctrl3_dec) - len(c3_zpos)])
    for zp in c3_zpos:
        rec_c3_list.insert(zp, "0")
    assert int_to_min_bytes(int("".join(rec_c3_list), 10), "big") == ctrl3_pt
    print(f"  [CTRL 3 PASS] Spiral 7x13 + matrixsumlist col-perm + zero-insertion -> exact {len(ctrl3_pt)}B ASCII")

    # Abl 1: Shift zero-insertion indices by +1 on Ctrl 2 -> destroys ASCII printable ratio
    shifted = list(stripped)
    for zp in z_positions:
        shifted.insert(min(zp + 1, len(shifted)), "0")
    abl_bytes = int_to_min_bytes(int("".join(shifted), 10), "big")
    abl_ratio = printable_ratio(abl_bytes)
    assert abl_ratio < 0.60, f"Ablation ratio unexpectedly high: {abl_ratio:.3f}"
    print(f"  [ABL 1 PASS] +1 index shift destroyed ASCII printable ratio: 100.0% -> {abl_ratio*100:.2f}%")


def main():
    t0 = time.time()
    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi = raw[:91]
    assert len(dbbi) == 91 and "o" not in dbbi

    run_controls()
    qg, qg_floor = load_quadgrams(os.path.join(BASE_DIR, "quadgrams_generated.tsv"))
    gen_masks = build_genesis_masks()
    reidx = build_reindexings(dbbi)
    print(f"\n=== (A) ZERO-INSERTION SWEEP ON dbbi ({len(reidx)} re-indexings) ===")

    dmaps = {
        "std1": {chr(ord("a") + k): str(k + 1) for k in range(9)} | {"0": "0"},
        "rev9": {chr(ord("a") + k): str(9 - k) for k in range(9)} | {"0": "0"},
        "b9_0": {chr(ord("a") + k): str(k) for k in range(9)} | {"0": "0"},
        "sh_p1_m10": {chr(ord("a") + k): str((k + 2) % 10) for k in range(9)} | {"0": "0"},
        "sh_p1_m9": {chr(ord("a") + k): str(((k + 1) % 9) + 1) for k in range(9)} | {"0": "0"},
        "sh_m1_m9": {chr(ord("a") + k): str(((k - 1) % 9) + 1) for k in range(9)} | {"0": "0"},
    }

    total_zins = 0
    total_zout = 0
    top_ascii = []
    secp_hits = []
    best_tz = (0, "", 0)
    best_pair_ascii = (-1.0, "", "")
    best_pair_ioc = (0.0, "", 0)
    oracle_cands: dict[bytes, str] = {}

    def eval_bytes(label: str, bs: bytes, val_tz: int):
        nonlocal best_tz
        if val_tz > best_tz[0]:
            best_tz = (val_tz, label, len(bs))
        pr = printable_ratio(bs)
        racha = gsmg_oracle.racha_imprimible(bs)
        if pr >= 0.75 or racha >= 10 or (len(bs) == 32 and pr >= 0.55):
            top_ascii.append((pr, racha, len(bs), val_tz, label, bs))
            oracle_cands.setdefault(bs, label)
        if len(bs) >= 32:
            for off in range(len(bs) - 31):
                w = bs[off : off + 32]
                ok, who = gsmg_oracle.check_secp256k1_privkey(w)
                if ok:
                    secp_hits.append((f"{label}@off{off}", who, w.hex()))
                if len(bs) == 32:
                    oracle_cands.setdefault(w, f"{label}_32B")

    for rname, s in reidx.items():
        variants = build_zero_insertion_variants(s, gen_masks)
        for vname, zstr in variants:
            for mname, dmap in dmaps.items():
                digs = "".join(dmap[ch] for ch in zstr)
                total_zins += 1
                v10 = int(digs, 10)
                if v10 > 0:
                    tz10 = (v10 & -v10).bit_length() - 1
                    for bo in ("big", "little"):
                        eval_bytes(f"{rname}|{vname}|{mname}|b10_{bo}", int_to_min_bytes(v10, bo), tz10)
                v9 = digits_to_base9_int(digs)
                if v9 > 0:
                    tz9 = (v9 & -v9).bit_length() - 1
                    for bo in ("big", "little"):
                        eval_bytes(f"{rname}|{vname}|{mname}|b9_{bo}", int_to_min_bytes(v9, bo), tz9)

                # Pair straddling check on std1 / b9_0
                if mname in ("std1", "b9_0") and len(digs) >= 60:
                    pairs = [digs[i : i + 2] for i in range(0, len(digs) - 1, 2)]
                    ic = ioc(pairs)
                    if ic > best_pair_ioc[0]:
                        best_pair_ioc = (ic, f"{rname}|{vname}|{mname}", len(set(pairs)))
                    ascii_p = bytes(int(p) for p in pairs if 32 <= int(p) <= 99)
                    if len(ascii_p) >= 24:
                        sc = score_qg(ascii_p.decode("ascii", "ignore"), qg, qg_floor)
                        if sc > best_pair_ascii[0]:
                            best_pair_ascii = (sc, f"{rname}|{vname}|{mname}", ascii_p.decode("ascii", "ignore"))
                        if sc > -4.8:
                            oracle_cands.setdefault(ascii_p, f"pair_{rname}_{vname}_{mname}")

        # Zero-out on msl/spiral combinations not covered by EXP 551
        if "msl_" in rname or "spiral" in rname:
            for zname, zfn in [
                ("zout_p0", lambda i: is_prime(i)),
                ("zout_p1", lambda i: is_prime(i + 1)),
            ]:
                for mname in ("std1", "rev9", "b9_0"):
                    dmap = dmaps[mname]
                    digs = "".join("0" if zfn(i) else dmap[ch] for i, ch in enumerate(s))
                    total_zout += 1
                    for bname, val in [("b10", int(digs, 10)), ("b9", digits_to_base9_int(digs))]:
                        if val > 0:
                            tz = (val & -val).bit_length() - 1
                            for bo in ("big", "little"):
                                eval_bytes(f"{rname}|{zname}|{mname}|{bname}_{bo}", int_to_min_bytes(val, bo), tz)

    top_ascii.sort(key=lambda x: (x[0], x[1]), reverse=True)
    print(f"  Zero-insertion evals: {total_zins} | Zero-out (msl/spiral) evals: {total_zout}")
    print(f"  High-signal decodes (>=75% printable or racha>=10): {len(top_ascii)}")
    print(f"  SECP256K1 hits: {len(secp_hits)}")
    for pr, racha, blen, tz, lbl, bs in top_ascii[:10]:
        print(f"    pr={pr*100:.2f}% racha={racha} len={blen} tz={tz} | {lbl} | {bs[:48]!r}")
    print(f"  Max 2-adic tail (tz): {best_tz[0]} bits @ {best_tz[1]} (len={best_tz[2]})")
    print(f"  Best pair IoC: {best_pair_ioc[0]:.6f} (uniq={best_pair_ioc[2]}) @ {best_pair_ioc[1]}")
    print(f"  Best pair ASCII QG: {best_pair_ascii[0]:.3f} @ {best_pair_ascii[1]} -> {best_pair_ascii[2][:60]!r}")

    print("\n=== (B) GSMG_ORACLE.PY AES SWEEP ===")
    passphrases: dict[bytes, str] = {}
    for pr, racha, blen, tz, lbl, bs in top_ascii[:150]:
        passphrases.setdefault(bs, f"{lbl}_raw")
        passphrases.setdefault(bs.hex().encode(), f"{lbl}_hex")
        passphrases.setdefault(hashlib.sha256(bs).hexdigest().encode(), f"{lbl}_sha256")
        passphrases.setdefault(hashlib.sha256(hashlib.sha256(bs).digest()).hexdigest().encode(), f"{lbl}_dsha256")
    for raw_b, lbl in oracle_cands.items():
        passphrases.setdefault(raw_b, f"{lbl}_cand")
        passphrases.setdefault(hashlib.sha256(raw_b).hexdigest().encode(), f"{lbl}_cand_sha256")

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
