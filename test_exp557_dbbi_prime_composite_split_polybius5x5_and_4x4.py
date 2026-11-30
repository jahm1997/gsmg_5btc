"""
EXP 557: dbbi (91 chars, 100% dbbi only) — Prime/Composite Split ({b,c,e,g} vs {a,d,f,h,i}),
5x5 Polybius & Bifid (composites 30 / clean70 28), 4x4 / Bit-packed (primes 61->60 / clean70 42),
RLE (31 prime runs / 62 composite runs), IoC ablation (0.068525 vs 0.021849),
Morse / Ternary / Lag-2 Palindromes / Row-Reverses, and gsmg_oracle.py sweep.
"""

import os
import sys
import math
import time
import base64
import hashlib
import random
import itertools
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle

PRIMES = set("bceg")
COMPS = set("adfhi")
COMP_LIST = ["a", "d", "f", "h", "i"]
PRIME_LIST = ["b", "c", "e", "g"]
ALPHA_25 = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
ALPHA_25_Q = "ABCDEFGHIJKLMNOPRSTUVWXYZ"
HEX_16 = "0123456789abcdef"
B64_ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

KEYWORDS_17 = [
    "SALPHASEION", "CAUSALITY", "HEISENBERG", "JACQUEFRESCO", "THEMATRIX",
    "CHRONOS", "ABRAXAS", "LUCY", "HALF", "COSMIC", "DUALITY", "GENESIS",
    "SATOSHI", "BITCOIN", "FIVEBTC", "GSMG", "UNCERTAINTY",
]

MORSE_TBL = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F", "--.": "G", "....": "H", "..": "I",
    ".---": "J", "-.-": "K", ".-..": "L", "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R",
    "...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W", "-..-": "X", "-.--": "Y", "--..": "Z",
    "-----": "0", ".----": "1", "..---": "2", "...--": "3", "....-": "4", ".....": "5", "-....": "6", "--...": "7",
    "---..": "8", "----.": "9",
}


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
    if len(text) < 4:
        return -999.0
    return sum(qg.get(text[i : i + 4], floor) for i in range(len(text) - 3))


def ioc(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    cnt = Counter(seq)
    return sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))


def build_keyed_5x5(keyword: str, omit: str = "J") -> str:
    base = ALPHA_25 if omit == "J" else ALPHA_25_Q
    kw = keyword.upper().replace("J", "I") if omit == "J" else keyword.upper().replace("Q", "K")
    seen, out = set(), []
    for ch in kw + base:
        if ch in base and ch not in seen:
            seen.add(ch)
            out.append(ch)
    return "".join(out)


def bifid_deinterleave(coords: list[int], period: int) -> list[tuple[int, int]]:
    out = []
    step = 2 * period
    for i in range(0, len(coords), step):
        blk = coords[i : i + step]
        half = len(blk) // 2
        for j in range(half):
            out.append((blk[j], blk[half + j]))
    return out


def polybius_5x5_encode(pt: str, sq: str, labels: list[str], period: int = 1) -> str:
    pos = {ch: (idx // 5, idx % 5) for idx, ch in enumerate(sq)}
    pt_u = pt.upper().replace("J", "I")
    if period == 1:
        return "".join(labels[pos[c][0]] + labels[pos[c][1]] for c in pt_u)
    out = []
    for i in range(0, len(pt_u), period):
        blk = pt_u[i : i + period]
        rs = [labels[pos[c][0]] for c in blk]
        cs = [labels[pos[c][1]] for c in blk]
        out.extend(rs + cs)
    return "".join(out)


def grid_readings_8(seq: str, rows: int, cols: int) -> list[tuple[str, str]]:
    assert len(seq) == rows * cols
    g = [seq[r * cols : (r + 1) * cols] for r in range(rows)]
    s_row = seq
    s_col = "".join(g[r][c] for c in range(cols) for r in range(rows))
    s_bou = "".join(g[r] if r % 2 == 0 else g[r][::-1] for r in range(rows))
    # Spiral clockwise
    top, bot, left, right = 0, rows - 1, 0, cols - 1
    sp = []
    while top <= bot and left <= right:
        for c in range(left, right + 1):
            sp.append(g[top][c])
        top += 1
        for r in range(top, bot + 1):
            sp.append(g[r][right])
        right -= 1
        if top <= bot:
            for c in range(right, left - 1, -1):
                sp.append(g[bot][c])
            bot -= 1
        if left <= right:
            for r in range(bot, top - 1, -1):
                sp.append(g[r][left])
            left += 1
    s_spi = "".join(sp)
    return [
        ("row", s_row), ("row_rev", s_row[::-1]),
        ("col", s_col), ("col_rev", s_col[::-1]),
        ("boustro", s_bou), ("boustro_rev", s_bou[::-1]),
        ("spiral", s_spi), ("spiral_rev", s_spi[::-1]),
    ]


def sa_5x5_constrained(
    pair_syms: list[tuple[str, str]], qg: dict[str, float], floor: float, seed: int = 42, steps: int = 2500
) -> tuple[str, float]:
    rng = random.Random(seed)
    sq = list(ALPHA_25)
    rng.shuffle(sq)
    lbl = list(COMP_LIST)
    rng.shuffle(lbl)
    lmap = {ch: i for i, ch in enumerate(lbl)}

    def render() -> str:
        return "".join(sq[lmap[r] * 5 + lmap[c]] for r, c in pair_syms)

    cur_txt = render()
    cur_sc = score_qg(cur_txt, qg, floor)
    best_txt, best_sc = cur_txt, cur_sc

    for step in range(steps):
        temp = max(0.05, 3.0 * (1.0 - step / steps))
        if rng.random() < 0.8:
            i, j = rng.sample(range(25), 2)
            sq[i], sq[j] = sq[j], sq[i]
            cand = render()
            sc = score_qg(cand, qg, floor)
            if sc >= cur_sc or rng.random() < math.exp((sc - cur_sc) / temp):
                cur_sc = sc
                if sc > best_sc:
                    best_sc, best_txt = sc, cand
            else:
                sq[i], sq[j] = sq[j], sq[i]
        else:
            a, b = rng.sample(lbl, 2)
            lmap[a], lmap[b] = lmap[b], lmap[a]
            cand = render()
            sc = score_qg(cand, qg, floor)
            if sc >= cur_sc or rng.random() < math.exp((sc - cur_sc) / temp):
                cur_sc = sc
                if sc > best_sc:
                    best_sc, best_txt = sc, cand
            else:
                lmap[a], lmap[b] = lmap[b], lmap[a]
    return best_txt, best_sc


def sa_4x4_constrained(
    tokens: list[int], qg: dict[str, float], floor: float, seed: int = 42, steps: int = 2000
) -> tuple[str, float]:
    rng = random.Random(seed)
    pool = list("ETAOINSHRDLCUMWFGYPBVKJXQZ")
    rng.shuffle(pool)
    sq = pool[:16]
    unused = pool[16:]

    def render() -> str:
        return "".join(sq[t] for t in tokens)

    cur_txt = render()
    cur_sc = score_qg(cur_txt, qg, floor)
    best_txt, best_sc = cur_txt, cur_sc

    for step in range(steps):
        temp = max(0.05, 3.0 * (1.0 - step / steps))
        if rng.random() < 0.7:
            i, j = rng.sample(range(16), 2)
            sq[i], sq[j] = sq[j], sq[i]
            cand = render()
            sc = score_qg(cand, qg, floor)
            if sc >= cur_sc or rng.random() < math.exp((sc - cur_sc) / temp):
                cur_sc = sc
                if sc > best_sc:
                    best_sc, best_txt = sc, cand
            else:
                sq[i], sq[j] = sq[j], sq[i]
        else:
            i = rng.randrange(16)
            u = rng.randrange(len(unused))
            sq[i], unused[u] = unused[u], sq[i]
            cand = render()
            sc = score_qg(cand, qg, floor)
            if sc >= cur_sc or rng.random() < math.exp((sc - cur_sc) / temp):
                cur_sc = sc
                if sc > best_sc:
                    best_sc, best_txt = sc, cand
            else:
                sq[i], unused[u] = unused[u], sq[i]
    return best_txt, best_sc


def check_bytes_signal(bs: bytes, label: str, byte_hits: list, cands: set[str]):
    if not bs:
        return
    r = gsmg_oracle.racha_imprimible(bs)
    if r >= 24:
        byte_hits.append(("ASCII_RACHA>=24", label, r, bs[:64]))
        cands.add(bs.decode("ascii", errors="ignore").strip())
    if len(bs) >= 32:
        for off in range(len(bs) - 31):
            ok, w = gsmg_oracle.check_secp256k1_privkey(bs[off : off + 32])
            if ok:
                byte_hits.append(("SECP256K1", label, off, w))
    if all(32 <= b <= 126 for b in bs) and len(bs) >= 5:
        cands.add(bs.decode("ascii"))


def run_positive_controls(qg: dict[str, float], floor: float):
    print("[0] Verificando controles positivos...")
    ct_p2 = load_ct("ct_phase2.txt")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        ct_p2, hashlib.sha256(b"causality").hexdigest().encode(), md="sha256"
    )
    assert res_p2 is not None and res_p2["racha"] == 648, f"Ctrl 1a failed: {res_p2}"
    print(f"  [CTRL 1a PASS] gsmg_oracle ct_phase2 -> racha={res_p2['racha']}")

    ct_p32 = load_ct("ct_phase32.txt")
    pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        ct_p32, hashlib.sha256(pw_p32).hexdigest().encode(), md="sha256"
    )
    assert res_p32 is not None and res_p32["racha"] == 447, f"Ctrl 1b failed: {res_p32}"
    print(f"  [CTRL 1b PASS] gsmg_oracle ct_phase32 -> racha={res_p32['racha']}")

    # Ctrl 2: Synthetic 5x5 Polybius (p=1) and Bifid (p=5) recovering "SALPHASEIONKEYX"
    sq_ctrl = build_keyed_5x5("SALPHASEION", omit="J")
    lmap_c = {ch: i for i, ch in enumerate(COMP_LIST)}
    pt15 = "SALPHASEIONKEYX"
    for per in (1, 5):
        enc = polybius_5x5_encode(pt15, sq_ctrl, COMP_LIST, period=per)
        pairs = bifid_deinterleave([lmap_c[c] for c in enc], period=per)
        dec = "".join(sq_ctrl[r * 5 + c] for r, c in pairs)
        assert dec == pt15, f"Ctrl 2 (p={per}) failed: {dec}"
    print(f"  [CTRL 2 PASS] 5x5 Polybius (p=1) & Bifid (p=5) roundtrip -> {pt15}")

    # Ctrl 3: Synthetic 4x4 prime-encoded {b,c,e,g} recovering 15B ASCII & 12-char 7-bit ASCII
    pmap = {"b": 0, "c": 1, "e": 2, "g": 3}
    inv_p = {v: k for k, v in pmap.items()}
    k15 = b"GSMG_PRIME_KEY!"
    bits120 = "".join(f"{b:08b}" for b in k15)
    enc60 = "".join(inv_p[int(bits120[i : i + 2], 2)] for i in range(0, 120, 2))
    dec120 = "".join(f"{pmap[c]:02b}" for c in enc60)
    rec15 = bytes(int(dec120[i : i + 8], 2) for i in range(0, 120, 8))
    assert rec15 == k15, f"Ctrl 3a failed: {rec15!r}"

    k12 = "PRIME84BITS!"
    bits84 = "".join(f"{ord(c):07b}" for c in k12)
    enc42 = "".join(inv_p[int(bits84[i : i + 2], 2)] for i in range(0, 84, 2))
    dec84 = "".join(f"{pmap[c]:02b}" for c in enc42)
    rec12 = "".join(chr(int(dec84[i : i + 7], 2)) for i in range(0, 84, 7))
    assert rec12 == k12, f"Ctrl 3b failed: {rec12!r}"
    print(f"  [CTRL 3 PASS] 4x4 prime roundtrip -> 15B={k15.decode()} | 12c7b={k12}")

    # Ctrl 4: Synthetic RLE roundtrip recovering 31-element prime-run vector
    vec31 = [i % 5 for i in range(31)]
    syn_seq = "0".join("1" * v for v in vec31)
    rec31 = [len(s) for s in syn_seq.split("0")]
    assert len(rec31) == 31 and rec31 == vec31, f"Ctrl 4 failed: {rec31}"
    print(f"  [CTRL 4 PASS] RLE 31-element prime-run roundtrip exact (sum={sum(rec31)})")


def main():
    t0 = time.time()
    print("=" * 80)
    print("EXP 557: dbbi (91) — Prime/Composite Split, 5x5 Polybius/Bifid & 4x4 + ORACLE")
    print("=" * 80)

    qg, floor = load_quadgrams(os.path.join(BASE_DIR, "quadgrams_generated.tsv"))
    run_positive_controls(qg, floor)

    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi = raw[:91]
    assert len(dbbi) == 91
    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    canon_walls = [(4, 6, 10)] * 5 + [(4, 6, 11)] * 2
    clean70 = "".join("".join(ch for i, ch in enumerate(r) if i not in set(w)) for r, w in zip(rows, canon_walls))
    assert len(clean70) == 70

    p_dbbi = "".join(c for c in dbbi if c in PRIMES)
    c_dbbi = "".join(c for c in dbbi if c in COMPS)
    p_c70 = "".join(c for c in clean70 if c in PRIMES)
    c_c70 = "".join(c for c in clean70 if c in COMPS)
    assert (len(p_dbbi), len(c_dbbi)) == (61, 30)
    assert (len(p_c70), len(c_c70)) == (42, 28)

    b_exact_variants: list[tuple[str, str, str]] = []
    for r4w in ((3, 4, 10), (3, 4, 12), (3, 10, 12), (4, 10, 12)):
        w_cfg = [(4, 6, 10), (4, 6, 10), (4, 6, 7), (4, 6, 10), r4w, (4, 6, 11), (0, 6, 11)]
        s70 = "".join("".join(ch for i, ch in enumerate(r) if i not in set(w)) for r, w in zip(rows, w_cfg))
        pv = "".join(c for c in s70 if c in PRIMES)
        cv = "".join(c for c in s70 if c in COMPS)
        assert (len(pv), len(cv)) == (40, 30)
        b_exact_variants.append((f"b_exact_R4_{''.join(map(str, r4w))}", pv, cv))

    cands: set[str] = set()
    byte_hits: list = []

    # PARTE (A): COMPOSITES {a,d,f,h,i} 5x5 POLYBIUS & BIFID
    print("\n[A] Composites {a,d,f,h,i} 5x5 Polybius & Bifid (dbbi 30 + clean70 28 + 4x b_exact 30)...")
    squares_34 = [(kw, om, build_keyed_5x5(kw, om)) for kw in KEYWORDS_17 for om in ("J", "Q")]
    coord_perms = list(itertools.permutations(range(5)))
    comp_idx = {ch: i for i, ch in enumerate(COMP_LIST)}
    qg_get = qg.get

    comp_datasets = [("dbbi30", c_dbbi, 5, 6, 15), ("clean70_28", c_c70, 4, 7, 14)]
    row_rev_all = "".join(r[::-1] for r in rows)
    c_row_rev = "".join(c for c in row_rev_all if c in COMPS)
    if c_row_rev not in {c_dbbi, c_dbbi[::-1]}:
        comp_datasets.append(("row_rev_30", c_row_rev, 5, 6, 15))
    seen_comp = {c_dbbi, c_c70, c_row_rev}
    for vn, _, cv in b_exact_variants:
        if cv not in seen_comp:
            comp_datasets.append((f"{vn}_30", cv, 5, 6, 15))
            seen_comp.add(cv)
    print(f"  (4x b_exact_R4_* composites identical to dbbi30; unique comp datasets={len(comp_datasets)})")
    for dname, seq, r_dim, c_dim, max_p in comp_datasets:
        top_keyed = []
        best_sa = (-999.0, "")
        readings = grid_readings_8(seq, r_dim, c_dim)
        n_pairs = len(seq) // 2
        rng_4 = range(n_pairs - 3)
        for rname, rseq in readings:
            r_nums = [comp_idx[c] for c in rseq]
            for per in range(1, max_p + 1):
                raw_pairs = bifid_deinterleave(r_nums, per)
                for p_perm in coord_perms:
                    idxs = [p_perm[a] * 5 + p_perm[b] for a, b in raw_pairs]
                    for kw, om, sq in squares_34:
                        pt = "".join(sq[x] for x in idxs)
                        sc = sum(qg_get(pt[i : i + 4], floor) for i in rng_4)
                        if len(top_keyed) < 12 or sc > top_keyed[-1][0]:
                            top_keyed.append((sc, pt, f"{dname}/{rname}/p={per}/{kw}({om})"))
                            top_keyed.sort(key=lambda x: -x[0])
                            if len(top_keyed) > 12:
                                top_keyed.pop()
                if per in (1, 3, 5, max_p):
                    sym_pairs = [(COMP_LIST[a], COMP_LIST[b]) for a, b in raw_pairs]
                    sa_txt, sa_sc = sa_5x5_constrained(sym_pairs, qg, floor, seed=42 + per, steps=1500)
                    cands.add(sa_txt)
                    if sa_sc > best_sa[0]:
                        best_sa = (sa_sc, f"{dname}/{rname}/p={per}: {sa_txt}")

        for _, pt, _ in top_keyed:
            cands.add(pt)
        print(f"  [{dname}] top keyed 5x5: {top_keyed[0][0]:.2f} ({top_keyed[0][2]}) -> {top_keyed[0][1]}")
        print(f"  [{dname}] best SA 5x5  : {best_sa[0]:.2f} ({best_sa[1]})")

    # PARTE (B): PRIMES {b,c,e,g} 4x4 / BIT-PACKED (dbbi 61->60 + clean70 42)
    print("\n[B] Primes {b,c,e,g} 4x4 / Bit-packed (dbbi 61->60 + clean70 42)...")
    drop1_40 = sorted({p_dbbi[:i] + p_dbbi[i + 1 :] for i in range(len(p_dbbi))})
    assert len(drop1_40) == 40
    prime_perms = list(itertools.permutations(range(4)))

    ascii15_hits, ascii12_hits, b64_hits, bacon_exact_hits = [], [], [], []
    top_bacon: list[tuple[float, str]] = []
    best_4x4_60 = (-999.0, "")
    best_4x4_42 = (-999.0, "")

    for s_idx, s60 in enumerate(drop1_40):
        for p_idx, perm in enumerate(prime_perms):
            pmap = dict(zip(PRIME_LIST, perm))
            bits = "".join(f"{pmap[c]:02b}" for c in s60)
            # 15 x 8-bit ASCII
            bs15 = bytes(int(bits[i : i + 8], 2) for i in range(0, 120, 8))
            if all(32 <= b <= 126 for b in bs15):
                txt15 = bs15.decode("ascii")
                ascii15_hits.append(txt15)
                cands.add(txt15)
            # 24 x 5-bit Bacon (all 40 x 24)
            vals5 = [int(bits[i : i + 5], 2) for i in range(0, 120, 5)]
            bacon24 = "".join(chr(65 + (v % 26)) for v in vals5)
            if all(v < 26 for v in vals5):
                bacon_exact_hits.append(bacon24)
                cands.add(bacon24)
            b_sc = score_qg(bacon24, qg, floor)
            if len(top_bacon) < 12 or b_sc > top_bacon[-1][0]:
                top_bacon.append((b_sc, bacon24))
                top_bacon.sort(key=lambda x: -x[0])
                if len(top_bacon) > 12:
                    top_bacon.pop()
            # 20 x 6-bit Base64 -> 15B
            b64_str = "".join(B64_ALPHA[int(bits[i : i + 6], 2)] for i in range(0, 120, 6))
            try:
                dec_b64 = base64.b64decode(b64_str)
                if all(32 <= b <= 126 for b in dec_b64):
                    b64_hits.append((b64_str, dec_b64.decode("ascii")))
                    cands.update([b64_str, dec_b64.decode("ascii")])
            except Exception:
                pass
            # 30 x 4x4 pairs (hex + SA on all 40 drop-1 strings)
            pairs30 = [int(bits[i : i + 4], 2) for i in range(0, 120, 4)]
            if p_idx == 0:
                cands.add("".join(HEX_16[x] for x in pairs30))
                sa_txt, sa_sc = sa_4x4_constrained(pairs30, qg, floor, seed=100 + s_idx, steps=1200)
                cands.add(sa_txt)
                if sa_sc > best_4x4_60[0]:
                    best_4x4_60 = (sa_sc, f"drop1[{s_idx}]: {sa_txt}")
    for _, bt in top_bacon:
        cands.add(bt)

    for dir_tag, s42 in [("fwd", p_c70), ("rev", p_c70[::-1])]:
        for p_idx, perm in enumerate(prime_perms):
            pmap = dict(zip(PRIME_LIST, perm))
            bits = "".join(f"{pmap[c]:02b}" for c in s42)
            # 12 x 7-bit ASCII
            vals7 = [int(bits[i : i + 7], 2) for i in range(0, 84, 7)]
            if all(32 <= v <= 126 for v in vals7):
                txt12 = "".join(chr(v) for v in vals7)
                ascii12_hits.append((dir_tag, txt12))
                cands.add(txt12)
            # 21 x 4x4 pairs
            pairs21 = [int(bits[i : i + 4], 2) for i in range(0, 84, 4)]
            if p_idx == 0:
                cands.add("".join(HEX_16[x] for x in pairs21))
                sa_txt, sa_sc = sa_4x4_constrained(pairs21, qg, floor, seed=200, steps=1800)
                cands.add(sa_txt)
                if sa_sc > best_4x4_42[0]:
                    best_4x4_42 = (sa_sc, f"c70_{dir_tag}: {sa_txt}")

    ascii10_hits, best_4x4_40 = [], (-999.0, "")
    for vn, pv, _ in b_exact_variants:
        for dir_tag, s40 in [("fwd", pv), ("rev", pv[::-1])]:
            for p_idx, perm in enumerate(prime_perms):
                pmap = dict(zip(PRIME_LIST, perm))
                bits = "".join(f"{pmap[c]:02b}" for c in s40)
                bs10 = bytes(int(bits[i : i + 8], 2) for i in range(0, 80, 8))
                if all(32 <= b <= 126 for b in bs10):
                    txt10 = bs10.decode("ascii")
                    ascii10_hits.append((vn, dir_tag, txt10))
                    cands.add(txt10)
                if p_idx < 4:
                    cands.add("".join(chr(65 + (int(bits[i : i + 5], 2) % 26)) for i in range(0, 80, 5)))
                pairs20 = [int(bits[i : i + 4], 2) for i in range(0, 80, 4)]
                if p_idx == 0:
                    cands.add("".join(HEX_16[x] for x in pairs20))
                    sa_txt, sa_sc = sa_4x4_constrained(pairs20, qg, floor, seed=300, steps=1500)
                    cands.add(sa_txt)
                    if sa_sc > best_4x4_40[0]:
                        best_4x4_40 = (sa_sc, f"{vn}_{dir_tag}: {sa_txt}")

    print(f"  drop-1 (40x24): 15B_ASCII={len(ascii15_hits)}, Bacon24_exact={len(bacon_exact_hits)}, b64_ASCII={len(b64_hits)}, SA_4x4={best_4x4_60[0]:.2f} ({best_4x4_60[1]})")
    print(f"  c70_42 (2x24) : 12c_7bit={len(ascii12_hits)}, SA_4x4={best_4x4_42[0]:.2f} ({best_4x4_42[1]})")
    print(f"  b_exact_40 (4x2x24): 10B_ASCII={len(ascii10_hits)}, SA_4x4={best_4x4_40[0]:.2f} ({best_4x4_40[1]})")

    # PARTE (C): RLE, ABLACIÓN IoC, MORSE/TERNARY, PALÍNDROMOS, REVERSAS
    print("\n[C] RLE, Ablación IoC, Morse/Ternary, Palíndromos Lag-2 y Reversas...")
    pairs_42 = []
    for r_idx, r in enumerate(rows):
        pairs_42.extend([r[0:2], r[2:4], r[4:6], r[6:8], r[8:10], r[10:12] if r_idx < 5 else r[11:13]])
    p35 = [clean70[i : i + 2] for i in range(0, 70, 2)]
    ioc_42, ioc_35 = ioc(pairs_42), ioc(p35)
    assert round(ioc_42, 6) == 0.068525 and round(ioc_35, 6) == 0.021849
    print(f"  [ABLATION] EXP555_42_IoC={ioc_42:.6f} vs clean70_35_IoC={ioc_35:.6f}")

    # RLE: 31 prime runs (sum=61) & 62 composite runs (sum=30)
    runs_p31 = [len(s) for s in "".join("1" if c in PRIMES else "0" for c in dbbi).split("0")]
    runs_c62 = [len(s) for s in "".join("0" if c in PRIMES else "1" for c in dbbi).split("0")]
    assert len(runs_p31) == 31 and sum(runs_p31) == 61
    assert len(runs_c62) == 62 and sum(runs_c62) == 30
    for rname, vec in [("rle_p31", runs_p31), ("rle_c62", runs_c62)]:
        s_a0 = "".join(chr(65 + (v % 26)) for v in vec)
        s_a1 = "".join(chr(64 + v) if 1 <= v <= 26 else "_" for v in vec)
        s_dig = "".join(str(v) for v in vec)
        cands.update([s_a0, s_a1, s_dig])
        for big_v in (int(s_dig), sum(v * ((max(vec) + 1) ** i) for i, v in enumerate(reversed(vec)))):
            if big_v > 0:
                bs_rle = big_v.to_bytes((big_v.bit_length() + 7) // 8, "big")
                check_bytes_signal(bs_rle, f"{rname}_bigint", byte_hits, cands)
                cands.add(bs_rle.hex())
    print(f"  [RLE] p31(sum=61)={runs_p31[:10]}... | c62(sum=30)={runs_c62[:10]}...")

    # Morse (b=., e=- and e=., b=-, rest=sep) & Ternary
    for dot_ch, dash_ch in [("b", "e"), ("e", "b")]:
        toks = "".join("." if c == dot_ch else ("-" if c == dash_ch else " ") for c in dbbi).split()
        morse_dec = "".join(MORSE_TBL.get(t, "?") for t in toks)
        cands.update([morse_dec, "".join(t for t in morse_dec if t != "?")])
        print(f"  [MORSE {dot_ch}=.,{dash_ch}=-] {morse_dec}")

    for tmap in [
        {c: ("0" if c in "bc" else ("1" if c in "eg" else "2")) for c in "abcdefghi"},
        {c: ("0" if c == "b" else ("1" if c == "e" else "2")) for c in "abcdefghi"},
    ]:
        tstr = "".join(tmap[c] for c in dbbi)
        t_val = int(tstr, 3)
        bs_t = t_val.to_bytes((t_val.bit_length() + 7) // 8, "big")
        check_bytes_signal(bs_t, "ternary_dbbi", byte_hits, cands)

    # 15 Lag-2 X Y X palindromes
    pals = [(i, dbbi[i : i + 3]) for i in range(len(dbbi) - 2) if dbbi[i] == dbbi[i + 2]]
    assert len(pals) == 15
    centers = "".join(p[1][1] for p in pals)
    outers = "".join(p[1][0] for p in pals)
    cands.update([centers, outers, centers[::-1], outers[::-1]])
    print(f"  [LAG-2 PALINDROMES] count={len(pals)}, centers={centers}, outers={outers}")

    # dbbi[::-1] & 7x13 row-reversed splits
    dbbi_rev = dbbi[::-1]
    row_rev = "".join(r[::-1] for r in rows)
    pmap0 = dict(zip(PRIME_LIST, range(4)))
    for tag, seq in [("dbbi_rev", dbbi_rev), ("row_rev", row_rev)]:
        pv = "".join(c for c in seq if c in PRIMES)
        cv = "".join(c for c in seq if c in COMPS)
        cands.update([pv, cv])
        for s60 in (pv[:60], pv[1:]):
            bits = "".join(f"{pmap0[c]:02b}" for c in s60)
            p30 = [int(bits[i : i + 4], 2) for i in range(0, 120, 4)]
            sa_txt, _ = sa_4x4_constrained(p30, qg, floor, seed=400, steps=1000)
            cands.add(sa_txt)

    # PARTE (D): FULL gsmg_oracle.py SWEEP
    print(f"\n[D] Evaluando en gsmg_oracle.py (byte_hits={len(byte_hits)}, base_cands={len(cands)})...")
    cts = {
        "salph_inner": load_ct("ct_salphaseion.txt"),
        "p32_trailing": load_ct("ct_p32_trailing.txt"),
        "cosmic": load_ct("ct_cosmic.txt"),
    }

    passphrases: set[bytes] = set()
    for c in cands:
        if not c:
            continue
        for v in {c, c.lower(), c.upper()}:
            b_raw = v.encode("utf-8", errors="ignore")
            h1 = hashlib.sha256(b_raw).hexdigest().encode("ascii")
            h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
            passphrases.update([b_raw, h1, h2])

    aes_evals = 0
    aes_hits = []
    for ct_name, ct_bytes in cts.items():
        for pw in passphrases:
            for md in ("sha256", "md5"):
                aes_evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, pw, md=md)
                if res is not None:
                    aes_hits.append((ct_name, md, pw[:48], res))

    dt = time.time() - t0
    print("\n" + "=" * 80)
    print(f"RESUMEN EXP 557 ({dt:.2f}s):")
    print(f"  Passphrases únicas : {len(passphrases)}")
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
