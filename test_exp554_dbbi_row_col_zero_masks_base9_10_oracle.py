"""
EXP 554: dbbi (91 chars) 7x13 (R0..R6) & 13x7 (C0..C12) Exhaustive Zero-Replacement Masks,
1..3 Zero Insertions, and mod-10/mod-9 Uniform Shifts in Base-10 & Base-9 -> ASCII/Alnum
Detection + Cross-Row/Col Assembly + GSMG Oracle Verification.
100% dbbi only.
"""

import os
import sys
import time
import base64
import hashlib
from itertools import combinations_with_replacement, product

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle

PRIMES = {2, 3, 5, 7, 11}
KNOWN_WALLS = {4, 6, 10}


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        return base64.b64decode(b"".join(f.read().split()))


def is_lower_ascii(bs: bytes) -> bool:
    return len(bs) > 0 and all(97 <= b <= 122 for b in bs)


def is_alnum_ascii(bs: bytes) -> bool:
    return len(bs) > 0 and all(
        (48 <= b <= 57) or (65 <= b <= 90) or (97 <= b <= 122) for b in bs
    )


def int_to_ascii_candidates(val: int, min_len: int, max_len: int):
    if val <= 0:
        return []
    nbytes = (val.bit_length() + 7) // 8
    if nbytes < min_len or nbytes > max_len:
        return []
    bs_be = val.to_bytes(nbytes, "big")
    out = []
    for order, bs in (("big", bs_be), ("little", bs_be[::-1])):
        if is_lower_ascii(bs):
            out.append(("lower", order, bs))
        elif is_alnum_ascii(bs):
            out.append(("alnum", order, bs))
    return out


def describe_mask_indices(mask_indices: tuple[int, ...], orig_str: str, is_row: bool = True) -> list[str]:
    tags = []
    idx_set = set(mask_indices)
    if is_row and (idx_set & KNOWN_WALLS):
        tags.append(f"walls={sorted(idx_set & KNOWN_WALLS)}")
    b_pos = {i for i, ch in enumerate(orig_str) if ch == "b"}
    if idx_set == b_pos and b_pos:
        tags.append("EXACT_ALL_B")
    elif idx_set and idx_set.issubset(b_pos):
        tags.append(f"subset_of_b({sorted(b_pos)})")
    if idx_set and idx_set.issubset(PRIMES):
        tags.append("all_prime_idx")
    return tags


def generate_zero_insertions(dig_str: str, max_k: int = 3):
    n = len(dig_str)
    for k in range(1, max_k + 1):
        for gaps in combinations_with_replacement(range(n + 1), k):
            # Insert '0' at each gap index in sorted order
            parts = []
            prev = 0
            for g in gaps:
                parts.append(dig_str[prev:g])
                parts.append("0")
                prev = g
            parts.append(dig_str[prev:])
            yield k, gaps, "".join(parts)


def scan_unit_exhaustive(
    unit_name: str,
    orig_str: str,
    min_bytes: int,
    max_bytes: int,
    ins_max_bytes: int | None = None,
    include_shifts_with_masks: bool = True,
):
    """
    Scan a single 13-char row or 7-char column with:
    1) All 2^L zero-replacement masks (mod 10 shifts 0..9 and mod 9 shifts 0..8)
    2) All 1..3 zero insertions (mod 10 shifts 0..9 and mod 9 shifts 0..8)
    3) Unmasked uniform shifts 0..9 (mod 10 and mod 9)
    """
    if ins_max_bytes is None:
        ins_max_bytes = max_bytes
    L = len(orig_str)
    base_digits = [ord(c) - 97 for c in orig_str]
    hits = []

    shifts_10 = range(10) if include_shifts_with_masks else (0, 1)
    shifts_9 = range(9) if include_shifts_with_masks else (0,)

    # --- Base 10 ---
    for shift in shifts_10:
        digs = [str((d + shift) % 10) for d in base_digits]
        dig_str = "".join(digs)

        # Unmasked
        val = int(dig_str, 10)
        for kind, order, bs in int_to_ascii_candidates(val, min_bytes, max_bytes):
            hits.append((unit_name, "b10", f"shift+={shift}_mod10", "none", (), order, kind, bs))

        # 2^L zero-replacement masks
        for mask in range(1, 1 << L):
            chars = ["0" if (mask >> i) & 1 else digs[i] for i in range(L)]
            val = int("".join(chars), 10)
            cands = int_to_ascii_candidates(val, min_bytes, max_bytes)
            if cands:
                m_idx = tuple(i for i in range(L) if (mask >> i) & 1)
                for kind, order, bs in cands:
                    hits.append((unit_name, "b10", f"shift+={shift}_mod10", "zero_mask", m_idx, order, kind, bs))

        # 1..3 zero insertions
        for k, gaps, ins_str in generate_zero_insertions(dig_str, 3):
            val = int(ins_str, 10)
            for kind, order, bs in int_to_ascii_candidates(val, min_bytes, ins_max_bytes):
                hits.append((unit_name, "b10", f"shift+={shift}_mod10", f"zero_ins_{k}", gaps, order, kind, bs))

    # --- Base 9 ---
    for shift in shifts_9:
        digs = [str((d + shift) % 9) for d in base_digits]
        dig_str = "".join(digs)

        # Unmasked
        val = int(dig_str, 9)
        for kind, order, bs in int_to_ascii_candidates(val, min_bytes, max_bytes):
            hits.append((unit_name, "b9", f"shift+={shift}_mod9", "none", (), order, kind, bs))

        # 2^L zero-replacement masks
        for mask in range(1, 1 << L):
            chars = ["0" if (mask >> i) & 1 else digs[i] for i in range(L)]
            val = int("".join(chars), 9)
            cands = int_to_ascii_candidates(val, min_bytes, max_bytes)
            if cands:
                m_idx = tuple(i for i in range(L) if (mask >> i) & 1)
                for kind, order, bs in cands:
                    hits.append((unit_name, "b9", f"shift+={shift}_mod9", "zero_mask", m_idx, order, kind, bs))

        # 1..3 zero insertions
        for k, gaps, ins_str in generate_zero_insertions(dig_str, 3):
            val = int(ins_str, 9)
            for kind, order, bs in int_to_ascii_candidates(val, min_bytes, ins_max_bytes):
                hits.append((unit_name, "b9", f"shift+={shift}_mod9", f"zero_ins_{k}", gaps, order, kind, bs))

    return hits


def test_passphrase_candidates(candidates: list[tuple[str, bytes]], cts: dict, aes_hits: list) -> int:
    evals = 0
    seen = set()
    for label, raw_pw in candidates:
        variants = [
            (f"{label}|raw", raw_pw),
            (f"{label}|sha256hex", hashlib.sha256(raw_pw).hexdigest().encode()),
        ]
        for vlabel, pw_bytes in variants:
            if pw_bytes in seen:
                continue
            seen.add(pw_bytes)
            for ct_name, ct_raw in cts.items():
                for md in ("sha256", "md5"):
                    evals += 1
                    res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw_bytes, md=md)
                    if res is not None:
                        aes_hits.append((vlabel, ct_name, md, res["tipo"], res.get("racha")))
    return evals


def run_positive_controls():
    # Control 1: Real GSMG Oracle check on ct_phase2.txt
    ct_p2 = load_ct("ct_phase2.txt")
    pw_p2 = hashlib.sha256(b"causality").hexdigest().encode()
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, pw_p2)
    assert res_p2 is not None and res_p2["tipo"] == "ASCII_TEXT", f"Oracle ctrl failed: {res_p2}"

    # Control 2: Synthetic 13-char row with 1 zero-replacement mask -> 5-byte lowercase ASCII ("prime") in Base-9
    # "prime" = 482838236517 -> Base 9 = "1211628881421" (13 digits, all 0..8)
    # Replace index 4 ('6') with arbitrary char 'h' (7), so mask at index 4 -> '0' won't match '6',
    # instead pick a 5-byte word whose Base-9 representation has '0' at a known position:
    # Let's check b"light": int.from_bytes(b"light", "big") = 465595639924
    # Base 9: let's encode b"light" in base 9:
    def to_base9(n: int) -> str:
        ds = []
        while n:
            ds.append(str(n % 9))
            n //= 9
        return "".join(reversed(ds))

    # Find a 5-byte lowercase word with a '0' in its 13-digit base-9 representation
    # b"light" -> 465595639924 -> base9 = "1163414474864" (no 0)
    # b"delta" -> 431068705889 -> base9 = "1075101342655" (has '0' at idx 1 and 5!)
    b9_delta = to_base9(int.from_bytes(b"delta", "big"))
    assert len(b9_delta) == 13 and "0" in b9_delta
    zero_idx = b9_delta.index("0")
    corrupted = list(b9_delta)
    corrupted[zero_idx] = "5"
    synth_row = "".join(chr(97 + int(d)) for d in corrupted)
    row_hits = scan_unit_exhaustive("CTRL_ROW", synth_row, 5, 6, include_shifts_with_masks=False)
    assert any(h[7] == b"delta" and h[3] == "zero_mask" and h[4] == (zero_idx,) for h in row_hits), (
        f"Row mask control failed for {synth_row}"
    )

    # Control 3: Synthetic 7-char column -> 4-byte lowercase ASCII ("aauh") via 3 zero insertions in Base-10
    # int.from_bytes(b"aauh", "big") = 1633777000 -> removing 3 trailing zeros gives "1633777" ("bgddhhh", 7 chars)
    synth_col_7 = "".join(chr(97 + int(d)) for d in "1633777")
    col_hits = scan_unit_exhaustive("CTRL_COL", synth_col_7, 3, 3, ins_max_bytes=5, include_shifts_with_masks=False)
    assert any(h[7] == b"aauh" and h[3] == "zero_ins_3" and h[4] == (7, 7, 7) for h in col_hits), (
        f"Col zero-insertion control failed for {synth_col_7}"
    )

    print(
        f"[CTRL PASS] Oracle(Phase2)={res_p2['tipo']}(racha={res_p2['racha']}), "
        f"RowZeroMask(b9:'delta'@{synth_row})=OK, ColZeroIns3(b10:'aauh'@{synth_col_7})=OK"
    )


def main():
    t0 = time.time()
    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi = raw[:91]
    assert len(dbbi) == 91

    run_positive_controls()

    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    cols = ["".join(rows[r][c] for r in range(7)) for c in range(13)]

    print("\n=== DBBI 7x13 ROWS (R0..R6) ===")
    for r_idx, r_str in enumerate(rows):
        b_pos = [i for i, ch in enumerate(r_str) if ch == "b"]
        print(f"  R{r_idx}: {r_str}  (b_pos={b_pos})")

    # 1) Exhaustive scan on R0..R6 (5-6 bytes for unmasked/masked, 5-7 bytes for insertions;
    #    we keep 5-6 bytes strictly as requested, and also log 7-byte if any from insertions)
    all_row_hits = []
    rows_lower_by_r = {r: [] for r in range(7)}
    rows_alnum_by_r = {r: [] for r in range(7)}

    for r_idx, r_str in enumerate(rows):
        rhits = scan_unit_exhaustive(
            f"R{r_idx}", r_str, min_bytes=5, max_bytes=6, ins_max_bytes=7, include_shifts_with_masks=True
        )
        all_row_hits.extend(rhits)
        for h in rhits:
            if h[6] == "lower":
                rows_lower_by_r[r_idx].append(h)
            else:
                rows_alnum_by_r[r_idx].append(h)

    print(f"\n[ROW SCAN R0..R6] Total 5-6b mask / 5-7b ins hits: {len(all_row_hits)}")
    for r_idx in range(7):
        lows = rows_lower_by_r[r_idx]
        alns = rows_alnum_by_r[r_idx]
        print(f"  R{r_idx}: lower_a..z={len(lows)}, alnum_other={len(alns)}")
        for h in lows[:15]:
            _, base, sh, mode, m_idx, order, kind, bs = h
            tags = describe_mask_indices(m_idx, rows[r_idx]) if mode == "zero_mask" else []
            tag_s = f" TAGS={tags}" if tags else ""
            print(f"    [LOWER] {base} {sh} {mode}{m_idx} {order} -> {bs.decode()!r}{tag_s}")
        for h in alns[:5]:
            _, base, sh, mode, m_idx, order, kind, bs = h
            tags = describe_mask_indices(m_idx, rows[r_idx]) if mode == "zero_mask" else []
            tag_s = f" TAGS={tags}" if tags else ""
            print(f"    [ALNUM] {base} {sh} {mode}{m_idx} {order} -> {bs.decode()!r}{tag_s}")

    # 2) Exhaustive scan on C0..C12 (3 bytes)
    all_col_hits = []
    cols_lower_by_c = {c: [] for c in range(13)}
    cols_alnum_by_c = {c: [] for c in range(13)}

    for c_idx, c_str in enumerate(cols):
        chits = scan_unit_exhaustive(
            f"C{c_idx:02d}", c_str, min_bytes=3, max_bytes=3, ins_max_bytes=5, include_shifts_with_masks=True
        )
        all_col_hits.extend(chits)
        for h in chits:
            if h[6] == "lower":
                cols_lower_by_c[c_idx].append(h)
            else:
                cols_alnum_by_c[c_idx].append(h)

    print(f"\n[COL SCAN C0..C12] Total 3b mask / 3-5b ins hits: {len(all_col_hits)}")
    for c_idx in range(13):
        lows = cols_lower_by_c[c_idx]
        alns = cols_alnum_by_c[c_idx]
        print(f"  C{c_idx:02d} ({cols[c_idx]}): lower_a..z={len(lows)}, alnum_other={len(alns)}")
        for h in lows[:10]:
            _, base, sh, mode, m_idx, order, kind, bs = h
            tags = describe_mask_indices(m_idx, cols[c_idx], is_row=False) if mode == "zero_mask" else []
            tag_s = f" TAGS={tags}" if tags else ""
            print(f"    [LOWER] {base} {sh} {mode}{m_idx} {order} -> {bs.decode()!r}{tag_s}")

    # 3) Assemble candidates for gsmg_oracle.py
    pw_candidates = []
    seen_pw = set()

    def add_cand(label: str, bs: bytes):
        if bs not in seen_pw:
            seen_pw.add(bs)
            pw_candidates.append((label, bs))

    # Individual lowercase / alnum row & col hits
    for h in all_row_hits:
        unit, base, sh, mode, m_idx, order, kind, bs = h
        add_cand(f"{unit}_{base}_{sh}_{mode}_{order}", bs)
    for h in all_col_hits:
        unit, base, sh, mode, m_idx, order, kind, bs = h
        add_cand(f"{unit}_{base}_{sh}_{mode}_{order}", bs)

    # Cross-row combinations:
    # (a) same (base, shift, mode, m_idx, order)
    by_config_row = {}
    # (b) same (base, shift, order) allowing per-row mask differences (keep first hit per row)
    by_bso_row = {}
    for h in all_row_hits:
        unit, base, sh, mode, m_idx, order, kind, bs = h
        r_idx = int(unit[1:])
        cfg = (base, sh, mode, m_idx, order)
        by_config_row.setdefault(cfg, {})[r_idx] = bs
        bso = (base, sh, order)
        by_bso_row.setdefault(bso, {}).setdefault(r_idx, bs)

    full_row_cfg_count = 0
    for cfg, rmap in by_config_row.items():
        if len(rmap) >= 2:
            joined = b"".join(rmap[r] for r in sorted(rmap))
            add_cand(f"crossrow_cfg_{cfg[0]}_{cfg[1]}_{cfg[2]}_{len(rmap)}rows", joined)
            if len(rmap) == 7:
                full_row_cfg_count += 1

    for bso, rmap in by_bso_row.items():
        if len(rmap) >= 4:
            joined = b"".join(rmap[r] for r in sorted(rmap))
            add_cand(f"crossrow_bso_{bso[0]}_{bso[1]}_{bso[2]}_{len(rmap)}rows", joined)

    # Also cross-row product if all 7 rows have at least one lowercase hit (cap at 512 combos)
    nonempty_row_lows = [
        list(dict.fromkeys(h[7] for h in rows_lower_by_r[r]))[:3]
        for r in range(7)
    ]
    if all(nonempty_row_lows):
        prod_count = 0
        for combo in product(*nonempty_row_lows):
            add_cand(f"crossrow_lower_prod_{prod_count}", b"".join(combo))
            prod_count += 1
            if prod_count >= 512:
                break

    # Cross-col combinations by shared config
    by_config_col = {}
    for h in all_col_hits:
        unit, base, sh, mode, m_idx, order, kind, bs = h
        c_idx = int(unit[1:])
        cfg = (base, sh, mode, m_idx, order)
        by_config_col.setdefault(cfg, {})[c_idx] = bs

    for cfg, cmap in by_config_col.items():
        if len(cmap) >= 3:
            joined = b"".join(cmap[c] for c in sorted(cmap))
            add_cand(f"crosscol_cfg_{cfg[0]}_{cfg[1]}_{cfg[2]}_{len(cmap)}cols", joined)

    cts = {
        "salphaseion": load_ct("ct_salphaseion.txt"),
        "p32_trailing": load_ct("ct_p32_trailing.txt"),
        "cosmic": load_ct("ct_cosmic.txt"),
    }

    aes_hits = []
    aes_evals = test_passphrase_candidates(pw_candidates, cts, aes_hits)

    print(
        f"\n[EXP 554 SUMMARY] "
        f"row_hits={len(all_row_hits)} (full_7row_cfgs={full_row_cfg_count}), "
        f"col_hits={len(all_col_hits)}, "
        f"unique_pw_cands={len(pw_candidates)}, "
        f"aes_evals={aes_evals}, aes_hits={len(aes_hits)} "
        f"({time.time() - t0:.2f}s)"
    )
    if aes_hits:
        print("[AES HITS]", aes_hits)


if __name__ == "__main__":
    main()
