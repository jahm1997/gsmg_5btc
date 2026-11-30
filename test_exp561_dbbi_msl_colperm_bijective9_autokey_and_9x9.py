"""
EXP 561: dbbi (91 chars) + abba1 (matrixsumlist) — 100% dbbi+abba1, ZERO faed.
Covers Ideas 1, 2, and 4:
(0) Mandatory Positive Controls & Ablation Control:
    - Ctrl 1a/1b: gsmg_oracle ct_phase2 (racha==648) & ct_phase32 (racha==447).
    - Ctrl 2 (Idea 1): 36B ASCII -> Bijective Base-9 (7x13) -> matrixsumlist col perm -> exact recovery.
    - Ctrl 3 (Idea 2): 42-char phrase -> keyed 9x9 table + Autokey mod 9 -> exact recovery.
    - Ctrl 4 (Idea 4): 32B key XOR sha256(matrixsumlist) -> Bijective Base-9 (7x13) col perm -> exact recovery.
    - Abl 1: Scrambling column permutation destroys Ctrl 2 Bijective Base-9 recovery.
(A) Idea 1: matrixsumlist & GENESIS_14X14 column permutations (7x13) + Bijective Base-9 (1..9)
    & Standard Base-9 (0..8) + Vigenere/Beaufort/Autokey mod 9 with puzzle keys.
(B) Idea 2: pairs42 (IoC=0.068525), pairs45 & un-permuted grids via keyed 9x9 (81-cell) tables
    & Autokey mod 9 (add/sub), scored with quadgrams_generated.tsv.
(C) Idea 4: Binary bytes (32-38B) from Part A XORed with sha256(puzzle_key) pads,
    secp256k1 32B window checks, and full gsmg_oracle.py sweep (ct_salphaseion, ct_p32_trailing, ct_cosmic).
"""

import os
import sys
import time
import base64
import hashlib
import random
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import GENESIS_14X14

PUZZLE_KEYS = [
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "thispassword",
    "salphaseion",
    "yellowblueprimes",
    "ciaobellao",
    "enter",
    "cosmicduality",
    "ourfirsthintisyourlastcommand",
]
XOR_KEYS = [
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "thispassword",
    "salphaseion",
    "yellowblueprimes",
    "ciaobellao",
    "enter",
    "cosmicduality",
    "479484",
    "963",
]

ALPHAS_81 = {
    "az_num_punct": "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,;:!?-_/'()[]{}+=*#@$%&~^<>|\\\"`abcdefghijkl",
    "AZ_az_num_punct": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,;:!?-_/'()[]{}+=",
}
for _k, _v in ALPHAS_81.items():
    assert len(_v) == 81 and len(set(_v)) == 81, (_k, len(_v), len(set(_v)))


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


def ioc(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    counts = Counter(seq)
    return sum(v * (v - 1) for v in counts.values()) / (n * (n - 1))


def int_to_bijective9(n: int) -> list[int]:
    assert n > 0
    digs = []
    while n > 0:
        n, r = divmod(n - 1, 9)
        digs.append(r + 1)
    return list(reversed(digs))


def bijective9_to_int(digs: list[int]) -> int:
    v = 0
    for d in digs:
        v = v * 9 + d
    return v


def digits0_to_int(digs: list[int]) -> int:
    v = 0
    for d in digs:
        v = v * 9 + d
    return v


def int_to_min_bytes(val: int, byteorder: str = "big") -> bytes:
    if val == 0:
        return b"\x00"
    return val.to_bytes((val.bit_length() + 7) // 8, byteorder)


def invert_perm(perm: list[int]) -> list[int]:
    inv = [0] * len(perm)
    for i, p in enumerate(perm):
        inv[p] = i
    return inv


def rank_perm_l2r(seq) -> list[int]:
    order = [idx for _, idx in sorted((v, i) for i, v in enumerate(seq))]
    return order


def rank_perm_r2l(seq) -> list[int]:
    order = [idx for _, _, idx in sorted((v, -i, i) for i, v in enumerate(seq))]
    return order


def apply_col_perm(grid: list[list[int]], perm: list[int]) -> list[list[int]]:
    return [[row[perm[c]] for c in range(len(perm))] for row in grid]


def build_keyed_9x9(keyword: str, base_alpha: str, mode: str = "std") -> tuple[list[list[str]], dict[str, tuple[int, int]]]:
    seen = set()
    ordered = []
    for ch in keyword.upper() + keyword + base_alpha:
        if ch in base_alpha and ch not in seen:
            seen.add(ch)
            ordered.append(ch)
    assert len(ordered) == 81
    table = []
    for r in range(9):
        row = ordered[r * 9 : (r + 1) * 9]
        if mode == "lat":
            sh = r % 9
            row = row[sh:] + row[:sh]
        elif mode == "box3":
            sh = (r // 3) * 3 + (r % 3)
            row = row[sh:] + row[:sh]
        table.append(row)
    inv = {table[r][c]: (r + 1, c + 1) for r in range(9) for c in range(9)}
    return table, inv


def autokey_mod9_enc(digs0: list[int], primer: list[int]) -> list[int]:
    ks = primer + digs0
    return [(digs0[i] + ks[i]) % 9 for i in range(len(digs0))]


def autokey_mod9_dec_pt(digs0: list[int], primer: list[int], sub: bool = True) -> list[int]:
    ks = list(primer)
    out = []
    for c in digs0:
        k = ks[len(out)]
        p = (c - k) % 9 if sub else (c + k) % 9
        out.append(p)
        ks.append(p)
    return out


def autokey_mod9_dec_ct(digs0: list[int], primer: list[int], sub: bool = True) -> list[int]:
    ks = primer + digs0
    return [((digs0[i] - ks[i]) % 9 if sub else (digs0[i] + ks[i]) % 9) for i in range(len(digs0))]


def check_bytes_signal(
    bs: bytes, label: str, byte_hits: list, cands: set[str], w32_map: dict[bytes, str], check_secp: bool = True
):
    if not bs:
        return
    r = gsmg_oracle.racha_imprimible(bs)
    pr = sum(32 <= b <= 126 for b in bs) / len(bs)
    if r >= 24 or pr >= 0.85:
        byte_hits.append(("ASCII", label, r, round(pr, 3), bs[:48]))
        cands.add(bs.decode("ascii", errors="ignore").strip())
        cands.add(bs.hex())
    if check_secp and len(bs) >= 32:
        for i in range(len(bs) - 31):
            w32 = bs[i : i + 32]
            if w32 not in w32_map:
                w32_map[w32] = f"{label}@{i}"


def _secp_worker(items: list[tuple[bytes, str]]) -> list[tuple]:
    hits = []
    for w32, lbl in items:
        ok, which = gsmg_oracle.check_secp256k1_privkey(w32)
        if ok:
            hits.append(("SECP256K1_MATCH", lbl, which, w32.hex()))
    return hits


def run_controls(grid_1_9: list[list[int]], msl: str):
    print("[0] Verificando controles positivos y ablación...")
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

    # Ctrl 2 (Idea 1): 36B ASCII -> Bijective Base-9 (7x13) -> matrixsumlist col perm -> exact recovery
    msg36 = b"GSMG_EXP561_BIJECTIVE9_36B_CTRL_OK!!"
    assert len(msg36) == 36
    b9_digs = int_to_bijective9(int.from_bytes(msg36, "big"))
    assert len(b9_digs) == 91 and 0 not in b9_digs
    g_plain = [b9_digs[r * 13 : (r + 1) * 13] for r in range(7)]
    msl_perm = rank_perm_l2r(msl)
    g_perm = apply_col_perm(g_plain, msl_perm)
    g_unperm = apply_col_perm(g_perm, invert_perm(msl_perm))
    rec_msg36 = int_to_min_bytes(bijective9_to_int([d for row in g_unperm for d in row]), "big")
    assert rec_msg36 == msg36
    print(f"  [CTRL 2 PASS] Idea 1 ColPerm + Bijective Base-9 (91d, no '0') -> {rec_msg36.decode()}")

    # Ctrl 3 (Idea 2): 42-char phrase -> keyed 9x9 table + Autokey mod 9 -> exact recovery
    phrase42 = "THE PRIVATE KEYS BELONG TO HALF AND BETTER"
    assert len(phrase42) == 42
    tbl, inv_tbl = build_keyed_9x9(msl, ALPHAS_81["az_num_punct"])
    p_digs0 = [d - 1 for ch in phrase42 for d in inv_tbl[ch]]
    primer = [ord(c) % 9 for c in msl]
    c_digs0 = autokey_mod9_enc(p_digs0, primer)
    rec_digs0 = autokey_mod9_dec_pt(c_digs0, primer, sub=True)
    rec_phrase42 = "".join(tbl[rec_digs0[i]][rec_digs0[i + 1]] for i in range(0, 84, 2))
    assert rec_phrase42 == phrase42
    print(f"  [CTRL 3 PASS] Idea 2 Keyed 9x9 + Autokey mod 9 (42ch) -> {rec_phrase42}")

    # Ctrl 4 (Idea 4): 32B key XOR sha256(matrixsumlist) -> Bijective Base-9 (7x13) col perm -> exact recovery
    k32 = hashlib.sha256(b"GSMG_EXP561_CTRL4_SECP_KEY").digest()
    pad32 = hashlib.sha256(b"matrixsumlist").digest()
    payload36 = b"K32:" + bytes(a ^ b for a, b in zip(k32, pad32))
    p_b9 = int_to_bijective9(int.from_bytes(payload36, "big"))
    assert len(p_b9) == 91
    gp4 = apply_col_perm([p_b9[r * 13 : (r + 1) * 13] for r in range(7)], msl_perm)
    gu4 = apply_col_perm(gp4, invert_perm(msl_perm))
    rec_p36 = int_to_min_bytes(bijective9_to_int([d for row in gu4 for d in row]), "big")
    rec_k32 = bytes(a ^ b for a, b in zip(rec_p36[4:], pad32))
    assert rec_p36[:4] == b"K32:" and rec_k32 == k32
    print(f"  [CTRL 4 PASS] Idea 4 32B XOR sha256(msl) + Bijective9 ColPerm -> {rec_k32.hex()[:24]}...")

    # Abl 1: Scrambling column permutation destroys Ctrl 2 Bijective Base-9 recovery
    bad_perm = msl_perm[:]
    random.Random(42).shuffle(bad_perm)
    g_bad = apply_col_perm(g_perm, invert_perm(bad_perm))
    bad_bytes = int_to_min_bytes(bijective9_to_int([d for row in g_bad for d in row]), "big")
    assert bad_bytes != msg36
    print(f"  [ABL 1 PASS] Scrambled colperm breaks Bijective9 recovery (len={len(bad_bytes)}B, match=False)")


def get_col_permutations(msl: str) -> dict[str, list[int]]:
    rsums13 = [sum(GENESIS_14X14[r]) for r in range(13)]
    csums13 = [sum(GENESIS_14X14[r][c] for r in range(14)) for c in range(13)]
    raw_perms = {
        "ident": list(range(13)),
        "msl_l2r_order": rank_perm_l2r(msl),
        "msl_l2r_rank": invert_perm(rank_perm_l2r(msl)),
        "msl_r2l_order": rank_perm_r2l(msl),
        "msl_r2l_rank": invert_perm(rank_perm_r2l(msl)),
        "msl_rev_order": rank_perm_l2r(msl)[::-1],
        "msl_rev_rank": invert_perm(rank_perm_l2r(msl)[::-1]),
        "gen_r13_l2r_order": rank_perm_l2r(rsums13),
        "gen_r13_l2r_rank": invert_perm(rank_perm_l2r(rsums13)),
        "gen_c13_l2r_order": rank_perm_l2r(csums13),
        "gen_c13_l2r_rank": invert_perm(rank_perm_l2r(csums13)),
        "gen_r13_r2l_order": rank_perm_r2l(rsums13),
        "gen_c13_r2l_order": rank_perm_r2l(csums13),
    }
    dedup: dict[str, list[int]] = {}
    seen = set()
    for name, perm in raw_perms.items():
        t = tuple(perm)
        if t not in seen:
            seen.add(t)
            dedup[name] = perm
    return dedup


def grid_readings(grid: list[list[int]]) -> dict[str, list[int]]:
    row = [grid[r][c] for r in range(7) for c in range(13)]
    col = [grid[r][c] for c in range(13) for r in range(7)]
    bou = [grid[r][c if r % 2 == 0 else 12 - c] for r in range(7) for c in range(13)]
    return {
        "row": row,
        "col": col,
        "boustro": bou,
        "row_rev": row[::-1],
        "col_rev": col[::-1],
        "boustro_rev": bou[::-1],
    }


def part_a_colperm_bijective9(
    grid_1_9: list[list[int]],
    perms: dict[str, list[int]],
    cands: set[str],
    raw_cands: set[bytes],
    byte_hits: list,
    w32_map: dict[bytes, str],
) -> dict[bytes, str]:
    print("\n[A] Idea 1: matrixsumlist ColPerms (7x13) + Bijective Base-9 / Base-9 + Vig/Beau/Autokey mod 9...")
    streams_32_38: dict[bytes, str] = {}
    best_pr = (0.0, "", b"")
    total_decodes = 0

    def record(bs: bytes, lbl: str, is_direct: bool = False):
        nonlocal best_pr, total_decodes
        total_decodes += 1
        pr = sum(32 <= b <= 126 for b in bs) / max(1, len(bs))
        if pr > best_pr[0]:
            best_pr = (pr, lbl, bs)
        if 32 <= len(bs) <= 38 and bs not in streams_32_38:
            streams_32_38[bs] = lbl
        if is_direct:
            raw_cands.add(bs)
        check_bytes_signal(bs, lbl, byte_hits, cands, w32_map, check_secp=True)

    key_streams = {}
    for k in PUZZLE_KEYS:
        key_streams[f"{k}_a0"] = [(ord(c) - 97) % 9 for c in k]
        key_streams[f"{k}_a1"] = [(ord(c) - 96) % 9 for c in k]

    for pname, perm in perms.items():
        ugrid = apply_col_perm(grid_1_9, perm)
        for rname, digs1 in grid_readings(ugrid).items():
            digs0 = [d - 1 for d in digs1]
            digs1m = [d % 9 for d in digs1]
            for endian in ("big", "little"):
                record(int_to_min_bytes(bijective9_to_int(digs1), endian), f"{pname}_{rname}_bij9_{endian}", True)
                record(int_to_min_bytes(digits0_to_int(digs0), endian), f"{pname}_{rname}_std9_{endian}", True)

            for kname, ks in key_streams.items():
                klen = len(ks)
                ciphers0 = {
                    "vig_sub": [(digs0[i] - ks[i % klen]) % 9 for i in range(91)],
                    "vig_add": [(digs0[i] + ks[i % klen]) % 9 for i in range(91)],
                    "beau": [(ks[i % klen] - digs0[i]) % 9 for i in range(91)],
                    "ak_pt_sub": autokey_mod9_dec_pt(digs0, ks, sub=True),
                    "ak_pt_add": autokey_mod9_dec_pt(digs0, ks, sub=False),
                    "ak_ct_sub": autokey_mod9_dec_ct(digs0, ks, sub=True),
                }
                for cname, dec0 in ciphers0.items():
                    dec1 = [d + 1 for d in dec0]
                    for endian in ("big", "little"):
                        record(int_to_min_bytes(bijective9_to_int(dec1), endian), f"{pname}_{rname}_{cname}_{kname}_bij9_{endian}")
                        record(int_to_min_bytes(digits0_to_int(dec0), endian), f"{pname}_{rname}_{cname}_{kname}_std9_{endian}")
                # 1..9 mod 9 (9 == 0 mod 9) for Autokey PT/CT
                for cname, dec_m9 in [
                    ("ak19_pt_sub", autokey_mod9_dec_pt(digs1m, ks, sub=True)),
                    ("ak19_ct_sub", autokey_mod9_dec_ct(digs1m, ks, sub=True)),
                ]:
                    dec1 = [9 if d == 0 else d for d in dec_m9]
                    for endian in ("big", "little"):
                        record(int_to_min_bytes(bijective9_to_int(dec1), endian), f"{pname}_{rname}_{cname}_{kname}_bij9_{endian}")

    print(f"  Perms: {len(perms)} | Decodes: {total_decodes} | Unique 32-38B streams: {len(streams_32_38)}")
    print(f"  Best ASCII printable: {best_pr[0]*100:.2f}% ({len(best_pr[2])}B) [{best_pr[1]}] -> {best_pr[2][:32]!r}")
    return streams_32_38


def part_b_9x9_and_autokey(
    dbbi: str,
    grid_1_9: list[list[int]],
    perms: dict[str, list[int]],
    qg: dict[str, float],
    floor: float,
    cands: set[str],
):
    print("\n[B] Idea 2: pairs42 & pairs45 Keyed 9x9 Tables + Autokey mod 9...")
    rows = [dbbi[i * 13 : (i + 1) * 13] for i in range(7)]
    pairs42 = []
    for r_idx, r in enumerate(rows):
        rp = [r[0:2], r[2:4], r[4:6], r[6:8], r[8:10], r[10:12]] if r_idx < 5 else [r[0:2], r[2:4], r[4:6], r[6:8], r[8:10], r[11:13]]
        pairs42.extend(rp)
    assert len(pairs42) == 42 and abs(ioc(pairs42) - 0.068525) < 1e-4

    pair_sources: dict[str, list[tuple[int, int]]] = {
        "pairs42": [(ord(p[0]) - 97, ord(p[1]) - 97) for p in pairs42],
        "pairs45_head": [(ord(dbbi[i]) - 97, ord(dbbi[i + 1]) - 97) for i in range(0, 90, 2)],
        "pairs45_tail": [(ord(dbbi[i]) - 97, ord(dbbi[i + 1]) - 97) for i in range(1, 91, 2)],
    }
    for pname in ("msl_l2r_order", "msl_l2r_rank", "msl_r2l_order"):
        if pname in perms:
            ug = apply_col_perm(grid_1_9, perms[pname])
            flat = [ug[r][c] - 1 for r in range(7) for c in range(13)]
            pair_sources[f"{pname}_row45"] = [(flat[i], flat[i + 1]) for i in range(0, 90, 2)]

    tables = {}
    for aname, alpha in ALPHAS_81.items():
        for kw in ["", "matrixsumlist", "salphaseion", "lastwordsbeforearchichoice", "thispassword", "yellowblueprimes", "ciaobellao"]:
            for tmode in ("std", "lat", "box3"):
                t, _ = build_keyed_9x9(kw, alpha, mode=tmode)
                tables[f"{aname}_{kw or 'none'}_{tmode}"] = t

    top_qg: list[tuple[float, str, str]] = []
    best_ak_ioc = (0.0, "", 0)
    evals = 0

    def push_qg(sc: float, lbl: str, txt: str):
        top_qg.append((sc, lbl, txt))
        if len(top_qg) > 40:
            top_qg.sort(key=lambda x: x[0], reverse=True)
            del top_qg[20:]

    for sname, plist in pair_sources.items():
        digs0 = [d for p in plist for d in p]
        # 1) Direct 9x9 table lookup (normal & transposed)
        for tname, tbl in tables.items():
            for trans in (False, True):
                evals += 1
                txt = "".join(tbl[c][r] if trans else tbl[r][c] for r, c in plist)
                push_qg(score_qg(txt, qg, floor), f"{sname}_{tname}_{'T' if trans else 'N'}", txt)

        # 2) Autokey mod 9 (add/sub, pt/ct) on digit stream -> 9x9 lookup & pair IoC
        for k in PUZZLE_KEYS:
            for kmode, primer in [("a0", [(ord(c) - 97) % 9 for c in k]), ("a1", [(ord(c) - 96) % 9 for c in k])]:
                for sub in (True, False):
                    for mode, dec0 in [
                        ("ak_pt", autokey_mod9_dec_pt(digs0, primer, sub=sub)),
                        ("ak_ct", autokey_mod9_dec_ct(digs0, primer, sub=sub)),
                    ]:
                        dec_pairs = [(dec0[i], dec0[i + 1]) for i in range(0, len(dec0) - 1, 2)]
                        cur_ioc = ioc(dec_pairs)
                        if cur_ioc > best_ak_ioc[0]:
                            best_ak_ioc = (cur_ioc, f"{sname}_{mode}_{'sub' if sub else 'add'}_{k}_{kmode}", len(set(dec_pairs)))
                        for tname in ("az_num_punct_none_std", "az_num_punct_matrixsumlist_std", "AZ_az_num_punct_matrixsumlist_std"):
                            evals += 1
                            tbl = tables[tname]
                            txt = "".join(tbl[r][c] for r, c in dec_pairs)
                            push_qg(score_qg(txt, qg, floor), f"{sname}_{mode}_{'sub' if sub else 'add'}_{k}_{kmode}_{tname}", txt)

    top_qg.sort(key=lambda x: x[0], reverse=True)
    for _, _, txt in top_qg[:20]:
        cands.add(txt)
    best_qg = top_qg[0]

    # Also Autokey mod 9 on 91-char dbbi digits
    dbbi0 = [ord(c) - 97 for c in dbbi]
    for k in PUZZLE_KEYS:
        primer = [(ord(c) - 97) % 9 for c in k]
        for sub in (True, False):
            cands.add("".join(chr(97 + d) for d in autokey_mod9_dec_pt(dbbi0, primer, sub=sub)))
            cands.add("".join(chr(97 + d) for d in autokey_mod9_dec_ct(dbbi0, primer, sub=sub)))

    print(f"  9x9/Autokey evals: {evals} | Best Autokey pair IoC: {best_ak_ioc[0]:.6f} (uniq={best_ak_ioc[2]}) [{best_ak_ioc[1]}]")
    print(f"  Best Quadgram/char: {best_qg[0]:.3f} [{best_qg[1]}] -> {best_qg[2]!r}")


def part_c_xor_and_oracle(
    streams_32_38: dict[bytes, str],
    cands: set[str],
    raw_cands: set[bytes],
    byte_hits: list,
    w32_map: dict[bytes, str],
):
    print(f"\n[C] Idea 4: XOR unmasking ({len(streams_32_38)} streams x {len(XOR_KEYS)} sha256 pads) + gsmg_oracle.py...")
    pads = {k: hashlib.sha256(k.encode("ascii")).digest() for k in XOR_KEYS}
    best_pr = (0.0, "", b"")
    xor_checked = 0

    for bs, lbl in streams_32_38.items():
        blen = len(bs)
        for kname, pad in pads.items():
            xor_checked += 1
            xbs = bytes(bs[i] ^ pad[i % 32] for i in range(blen))
            pr = sum(32 <= b <= 126 for b in xbs) / blen
            if pr > best_pr[0]:
                best_pr = (pr, f"{lbl}^sha256({kname})", xbs)
            if pr >= 0.72:
                cands.add(xbs.decode("ascii", errors="ignore").strip())
                cands.add(xbs.hex())
                raw_cands.add(xbs)
            check_bytes_signal(xbs, f"{lbl}^sha256({kname})", byte_hits, cands, w32_map, check_secp=True)

    items = list(w32_map.items())
    workers = min(12, os.cpu_count() or 4)
    chunk_sz = max(1, (len(items) + workers - 1) // workers)
    chunks = [items[i : i + chunk_sz] for i in range(0, len(items), chunk_sz)]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for res_hits in ex.map(_secp_worker, chunks):
            for h in res_hits:
                byte_hits.append(h)
                cands.add(h[3])

    print(f"  XOR streams checked: {xor_checked} | Unique 32B windows SECP-checked: {len(w32_map)}")
    print(f"  Best XOR ASCII printable: {best_pr[0]*100:.2f}% ({len(best_pr[2])}B) [{best_pr[1]}] -> {best_pr[2][:32]!r}")

    cts = {
        "salph_inner": load_ct("ct_salphaseion.txt"),
        "p32_trailing": load_ct("ct_p32_trailing.txt"),
        "cosmic": load_ct("ct_cosmic.txt"),
    }
    passphrases: set[bytes] = set()
    for b_raw in raw_cands:
        if b_raw:
            h1 = hashlib.sha256(b_raw).hexdigest().encode("ascii")
            h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
            passphrases.update([b_raw, b_raw.hex().encode("ascii"), h1, h2])
    for c in cands:
        if not c:
            continue
        for variant in (c, c.lower(), c[::-1]):
            b_raw = variant.encode("utf-8", errors="ignore")
            h1 = hashlib.sha256(b_raw).hexdigest().encode("ascii")
            h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
            passphrases.update([b_raw, h1, h2])

    aes_evals, aes_hits = 0, []
    for ct_name, ct_bytes in cts.items():
        for pw in passphrases:
            for md in ("sha256", "md5"):
                aes_evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, pw, md=md)
                if res is not None:
                    aes_hits.append((ct_name, md, pw[:48], res))
    return len(passphrases), aes_evals, aes_hits


def main():
    t0 = time.time()
    print("=" * 80)
    print("EXP 561: dbbi (91) + abba1 (matrixsumlist) — ColPerm Bijective9, 9x9/Autokey & XOR+Oracle")
    print("=" * 80)

    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi, abba1 = raw[:91], raw[91:195]
    assert len(dbbi) == 91 and len(abba1) == 104
    abba1_bits = "".join("1" if c == "b" else "0" for c in abba1)
    msl = "".join(chr(int(abba1_bits[i : i + 8], 2)) for i in range(0, 104, 8))
    assert msl == "matrixsumlist"

    grid_1_9 = [[ord(dbbi[r * 13 + c]) - 96 for c in range(13)] for r in range(7)]
    run_controls(grid_1_9, msl)

    qg, floor = load_quadgrams(os.path.join(BASE_DIR, "quadgrams_generated.tsv"))
    perms = get_col_permutations(msl)
    cands: set[str] = {msl, dbbi}
    raw_cands: set[bytes] = set()
    byte_hits: list = []
    w32_map: dict[bytes, str] = {}

    streams_32_38 = part_a_colperm_bijective9(grid_1_9, perms, cands, raw_cands, byte_hits, w32_map)
    part_b_9x9_and_autokey(dbbi, grid_1_9, perms, qg, floor, cands)
    n_pw, aes_evals, aes_hits = part_c_xor_and_oracle(streams_32_38, cands, raw_cands, byte_hits, w32_map)

    dt = time.time() - t0
    print("\n" + "=" * 80)
    print(f"RESUMEN EXP 561 ({dt:.2f}s):")
    print(f"  Passphrases únicas : {n_pw}")
    print(f"  Evaluaciones AES   : {aes_evals}")
    print(f"  Byte/SECP256K1 hits: {len(byte_hits)}")
    print(f"  AES Oracle hits    : {len(aes_hits)}")
    if byte_hits:
        print("  Detalle byte_hits:", byte_hits[:5])
    if aes_hits:
        print("  Detalle aes_hits:", aes_hits[:5])
    print("=" * 80)


if __name__ == "__main__":
    main()
