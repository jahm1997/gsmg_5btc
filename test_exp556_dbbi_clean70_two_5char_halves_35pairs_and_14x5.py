"""
EXP 556: dbbi (91 chars, 100% dbbi only) — Structural clean70 (2x5-char halves per row):
Removing the 3 real wall insertions per row: (C04, C06, C10) in R0..R4 and (C04, C06, C11)
in R5..R6 (plus the 4 b-exact R4 variants with R2=(4,6,7) and R6=(0,6,11)).
- 'b' drops from 25/91 to 8/70 (11.43%, uniform 1/9 = 11.11%) in canonical clean70
  and 5/70 in the 4 b-exact variants.
- Part (A): 35 pairs (7x5), IoC, Quadgram SA, Polybius 3x3, Bifid, and Trifid (140 trits / 23 trigrams).
- Part (B): 14 blocks of 5 chars (70 = 14x5): 5-bit Bacon/Baudot (parity_0, primes {b,c,e,g},
  thresholds), sums/products/b9_blk vs GENESIS_14X14, and BigInt Base-9 / Base-10 (b9_0, b10_0,
  b10_1, b9_1_poly, per-half, per-row, per-block).
- Part (C): Full evaluation in gsmg_oracle.py against ct_salphaseion, ct_p32_trailing, ct_cosmic.
"""

import os
import sys
import time
import base64
import hashlib
import random
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle

ENGLISH_ALPHA = "ETAOINSHRDLCUMWFGYPBVKJXQZ"
SHORT_WORDS = {
    "A", "I", "IS", "IN", "IT", "OF", "TO", "ON", "AT", "BY", "OR", "AS", "AN",
    "BE", "NO", "SO", "UP", "DO", "GO", "HE", "WE", "ME", "MY",
    "THE", "AND", "FOR", "ARE", "BUT", "NOT", "YOU", "ALL", "CAN", "WAS", "ONE",
    "OUR", "OUT", "KEY", "NOW", "USE", "WAY", "WHO", "HEX", "BIT", "SUM",
}

GENESIS_14X14 = [
    [0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 0],
    [1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1],
    [1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1],
    [0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1],
    [0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0],
    [1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1],
    [1, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0],
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1],
    [1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1],
    [1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1],
    [1, 1, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0],
    [0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1],
]

ITA2_LTRS = {
    0b00000: " ", 0b00100: " ", 0b00011: "A", 0b11001: "B", 0b01110: "C",
    0b01001: "D", 0b00001: "E", 0b01101: "F", 0b11010: "G", 0b10100: "H",
    0b00110: "I", 0b01011: "J", 0b01111: "K", 0b10010: "L", 0b11100: "M",
    0b01100: "N", 0b11000: "O", 0b10110: "P", 0b10111: "Q", 0b01010: "R",
    0b00101: "S", 0b10000: "T", 0b00111: "U", 0b11110: "V", 0b10011: "W",
    0b11101: "X", 0b10101: "Y", 0b10001: "Z",
}


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        raw = f.read().strip()
        return raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))


def load_quadgrams(path: str) -> tuple[dict[str, float], float]:
    qg = {}
    min_val = 0.0
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) == 2:
                val = float(parts[1])
                qg[parts[0].upper()] = val
                if val < min_val:
                    min_val = val
    return qg, min_val - 1.5


def ioc(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    counts = Counter(seq)
    return sum(v * (v - 1) for v in counts.values()) / (n * (n - 1))


def score_quadgrams_plain(text: str, qg: dict[str, float], floor: float) -> float:
    clean = text.replace(" ", "")
    if len(clean) < 4:
        return -999.0
    return sum(qg.get(clean[i : i + 4], floor) for i in range(len(clean) - 3))


def score_quadgrams_with_spaces(text: str, qg: dict[str, float], floor: float) -> float:
    words = [w for w in text.split(" ") if w]
    if not words:
        return -999.0
    s = 0.0
    for w in words:
        if len(w) <= 3:
            s += 2.0 * len(w) if w in SHORT_WORDS else -2.5
        else:
            for i in range(len(w) - 3):
                s += qg.get(w[i : i + 4], floor)
    clean = text.replace(" ", "")
    for i in range(len(clean) - 3):
        s += 0.25 * qg.get(clean[i : i + 4], floor)
    return s


def solve_quadgram_sa(
    tokens: list[str],
    qg: dict[str, float],
    floor: float,
    space_token: str | None = None,
    seed: int = 42,
    steps: int = 10000,
) -> tuple[str, float]:
    rng = random.Random(seed)
    counts = Counter(t for t in tokens if t != space_token)
    uniq = [t for t, _ in counts.most_common()]
    if len(uniq) > len(ENGLISH_ALPHA):
        return "", -9999.0

    mapping: dict[str, str] = {}
    if space_token is not None and space_token in tokens:
        mapping[space_token] = " "

    avail = list(ENGLISH_ALPHA)
    for t, ch in zip(uniq, avail):
        mapping[t] = ch

    def render(mp: dict[str, str]) -> str:
        return "".join(mp[t] for t in tokens)

    def eval_txt(txt: str) -> float:
        return score_quadgrams_with_spaces(txt, qg, floor) if space_token else score_quadgrams_plain(txt, qg, floor)

    cur_txt = render(mapping)
    cur_sc = eval_txt(cur_txt)
    best_txt, best_sc = cur_txt, cur_sc

    pool = list(ENGLISH_ALPHA)
    for step in range(steps):
        temp = max(0.05, 4.0 * (1.0 - step / steps))
        if len(uniq) < 2:
            break
        t1 = rng.choice(uniq)
        if rng.random() < 0.65:
            t2 = rng.choice(uniq)
            if t1 == t2:
                continue
            mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
            cand_txt = render(mapping)
            cand_sc = eval_txt(cand_txt)
            if cand_sc >= cur_sc or rng.random() < pow(2.71828, (cand_sc - cur_sc) / temp):
                cur_sc = cand_sc
                if cand_sc > best_sc:
                    best_sc, best_txt = cand_sc, cand_txt
            else:
                mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
        else:
            old_ch = mapping[t1]
            new_ch = rng.choice(pool)
            if new_ch == old_ch:
                continue
            inv = {v: k for k, v in mapping.items() if k != space_token}
            other = inv.get(new_ch)
            mapping[t1] = new_ch
            if other is not None:
                mapping[other] = old_ch
            cand_txt = render(mapping)
            cand_sc = eval_txt(cand_txt)
            if cand_sc >= cur_sc or rng.random() < pow(2.71828, (cand_sc - cur_sc) / temp):
                cur_sc = cand_sc
                if cand_sc > best_sc:
                    best_sc, best_txt = cand_sc, cand_txt
            else:
                mapping[t1] = old_ch
                if other is not None:
                    mapping[other] = new_ch
    return best_txt, best_sc


def check_bytes_signal(bs: bytes, label: str, byte_hits: list, cands: set[str]):
    if not bs:
        return
    r = gsmg_oracle.racha_imprimible(bs)
    if r >= 24:
        byte_hits.append(("ASCII_RACHA>=24", label, r, bs[:64]))
        try:
            cands.add(bs.decode("ascii", errors="ignore").strip())
        except Exception:
            pass
    if len(bs) >= 32:
        for off in range(len(bs) - 31):
            ok, w = gsmg_oracle.check_secp256k1_privkey(bs[off : off + 32])
            if ok:
                byte_hits.append(("SECP256K1", label, off, w))
    if all(32 <= b <= 126 for b in bs) and len(bs) >= 5:
        cands.add(bs.decode("ascii"))


def extract_clean70(rows: list[str], walls_by_row: list[tuple[int, int, int]]) -> tuple[str, list[str]]:
    clean_rows = []
    for r, walls in zip(rows, walls_by_row):
        wset = set(walls)
        cr = "".join(ch for idx, ch in enumerate(r) if idx not in wset)
        assert len(cr) == 10, f"Expected 10 chars after removing {walls}, got {len(cr)}"
        clean_rows.append(cr)
    return "".join(clean_rows), clean_rows


def int_to_min_bytes(val: int, byteorder: str = "big") -> bytes:
    if val == 0:
        return b"\x00"
    nbytes = (val.bit_length() + 7) // 8
    return val.to_bytes(nbytes, byteorder)


def run_positive_controls(qg: dict[str, float], floor: float):
    print("[0] Verificando controles positivos...")
    # Ctrl 1a: ct_phase2.txt
    ct_p2 = load_ct("ct_phase2.txt")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        ct_p2, hashlib.sha256(b"causality").hexdigest().encode(), md="sha256"
    )
    assert res_p2 is not None and res_p2["racha"] == 648, f"Ctrl 1a failed: {res_p2}"
    print(f"  [CTRL 1a PASS] gsmg_oracle ct_phase2 -> racha={res_p2['racha']}")

    # Ctrl 1b: ct_phase32.txt
    ct_p32 = load_ct("ct_phase32.txt")
    pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        ct_p32, hashlib.sha256(pw_p32).hexdigest().encode(), md="sha256"
    )
    assert res_p32 is not None and res_p32["racha"] == 447, f"Ctrl 1b failed: {res_p32}"
    print(f"  [CTRL 1b PASS] gsmg_oracle ct_phase32 -> racha={res_p32['racha']}")

    # Ctrl 2: Quadgram SA on 35-char English phrase
    ctrl_35 = "THE PRIVATE KEY IS HIDDEN IN PYTHON"
    assert len(ctrl_35) == 35
    rng = random.Random(99)
    alpha = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    shuf = list(alpha)
    rng.shuffle(shuf)
    mp = dict(zip(alpha, shuf))
    mp[" "] = "be"
    toks = [mp[c] for c in ctrl_35]
    txt, sc = solve_quadgram_sa(toks, qg, floor, space_token="be", seed=11, steps=10000)
    matches = sum(1 for a, b in zip(txt, ctrl_35) if a == b)
    assert sc > -95.0 and matches >= 20, f"Ctrl 2 failed: sc={sc}, matches={matches}, txt={txt}"
    print(f"  [CTRL 2 PASS] Quadgram SA 35-char -> score={sc:.2f}, exact={matches}/35: {txt}")

    # Ctrl 3: 5-bit Bacon roundtrip (14 letters = 70 bits)
    ctrl_14 = "GSMGCRYPTOFIVE"
    bits_70 = "".join(f"{ord(c) - 65:05b}" for c in ctrl_14)
    assert len(bits_70) == 70
    rec_14 = "".join(chr(int(bits_70[i : i + 5], 2) + 65) for i in range(0, 70, 5))
    assert rec_14 == ctrl_14, f"Ctrl 3 failed: {rec_14}"
    print(f"  [CTRL 3 PASS] 5-bit Bacon 14x5=70 roundtrip -> {rec_14}")

    # Ctrl 4: Base-10 BigInt 70-digit -> 29B ASCII roundtrip
    ctrl_bs = b"GSMG_EXP556_BIGINT_CTRL_29B!!"
    assert len(ctrl_bs) == 29
    val = int.from_bytes(ctrl_bs, "big")
    dec_70 = str(val).zfill(70)
    assert len(dec_70) == 70
    rec_bs = int_to_min_bytes(int(dec_70, 10), "big")
    assert rec_bs == ctrl_bs, f"Ctrl 4 failed: {rec_bs!r}"
    print(f"  [CTRL 4 PASS] Base-10 BigInt 70-digit -> 29B ASCII roundtrip exact")


def main():
    t0 = time.time()
    print("=" * 80)
    print("EXP 556: dbbi (91) — clean70 (2x5-char halves/row, 35 pairs, 14x5) + ORACLE")
    print("=" * 80)

    qg_path = os.path.join(BASE_DIR, "quadgrams_generated.tsv")
    qg, floor = load_quadgrams(qg_path)
    run_positive_controls(qg, floor)

    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi = raw[:91]
    assert len(dbbi) == 91
    dbbi_cnt = Counter(dbbi)
    assert dict(sorted(dbbi_cnt.items())) == {
        "a": 3, "b": 25, "c": 8, "d": 4, "e": 18, "f": 10, "g": 10, "h": 8, "i": 5
    }
    assert [i for i, ch in enumerate(dbbi) if ch == "a"] == [16, 44, 88]
    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]

    # Build canonical + 4 b-exact R4 variants (with R2=(4,6,7), R6=(0,6,11))
    canon_walls = [
        (4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 11), (4, 6, 11)
    ]
    variants: dict[str, tuple[str, list[str]]] = {}
    variants["canonical"] = extract_clean70(rows, canon_walls)
    assert variants["canonical"][0] == "dbbifhccegbihaeeiheggegeebgehebhhfafdheffcdbfccgfbeeggcedcifbffggeeeae"
    assert Counter(variants["canonical"][0])["b"] == 8

    for r4w in ((3, 4, 10), (3, 4, 12), (3, 10, 12), (4, 10, 12)):
        w_cfg = [
            (4, 6, 10), (4, 6, 10), (4, 6, 7), (4, 6, 10), r4w, (4, 6, 11), (0, 6, 11)
        ]
        name = f"b_exact_R4_{''.join(map(str, r4w))}"
        s70, r7x10 = extract_clean70(rows, w_cfg)
        assert Counter(s70)["b"] == 5, f"{name} b count={Counter(s70)['b']}"
        variants[name] = (s70, r7x10)

    print("\n[STR] Verificación estructural clean70:")
    for vname, (s70, r7x10) in variants.items():
        cnt = Counter(s70)
        col_iocs = [ioc([r7x10[r][c] for r in range(7)]) for c in range(10)]
        row_iocs = [ioc(r7x10[r]) for r in range(7)]
        print(
            f"  {vname:18s}: IoC={ioc(s70):.5f}, col_IoC={sum(col_iocs)/10:.5f}, "
            f"row_IoC={sum(row_iocs)/7:.5f}, b={cnt['b']}, e={cnt['e']}"
        )

    cands: set[str] = set()
    byte_hits: list = []

    # =========================================================================
    # PARTE (A): 35 PARES (7x5), QUADGRAM SA, POLYBIUS / BIFID / TRIFID
    # =========================================================================
    print("\n[A] Analizando 35 pares (7x5), Quadgram SA, Polybius, Bifid y Trifid...")
    for vname, (s70, r7x10) in variants.items():
        cands.add(s70)
        cands.add(s70[::-1])
        left_halves = [r[:5] for r in r7x10]
        right_halves = [r[5:] for r in r7x10]
        cands.add("".join(left_halves))
        cands.add("".join(right_halves))

        p_row = [r7x10[r][c : c + 2] for r in range(7) for c in range(0, 10, 2)]
        p_col = [r7x10[r][c : c + 2] for c in range(0, 10, 2) for r in range(7)]
        p_halves28 = (
            [r[:2] for r in r7x10]
            + [r[2:4] for r in r7x10]
            + [r[5:7] for r in r7x10]
            + [r[7:9] for r in r7x10]
        )
        halves_cat = "".join(left_halves) + "".join(right_halves)
        p_halves35 = [halves_cat[i : i + 2] for i in range(0, 70, 2)]
        # Vertical pairs in 7x10 (3 rows of pairs + bottom)
        p_vert = [r7x10[r][c] + r7x10[r + 1][c] for r in range(0, 6, 2) for c in range(10)]

        if vname == "canonical":
            print(
                f"  canonical 35-pair IoCs: row={ioc(p_row):.5f} (uniq={len(set(p_row))}), "
                f"col={ioc(p_col):.5f}, halves35={ioc(p_halves35):.5f}, vert30={ioc(p_vert):.5f}"
            )

        best_sa_sc = -9999.0
        best_sa_txt = ""
        for rname, toks in [
            ("row", p_row),
            ("col", p_col),
            ("halves35", p_halves35),
            ("halves28", p_halves28),
            ("vert30", p_vert),
        ]:
            top_tok = Counter(toks).most_common(1)[0][0]
            for sp in (None, top_tok):
                txt, sc = solve_quadgram_sa(toks, qg, floor, space_token=sp, seed=42, steps=6000)
                if sc > best_sa_sc:
                    best_sa_sc, best_sa_txt = sc, f"{rname}(sp={sp}): {txt}"
                if sc > -120.0:
                    cands.add(txt)
        if vname == "canonical":
            print(f"  canonical SA best: score={best_sa_sc:.2f} -> {best_sa_txt}")

        # Polybius 3x3 -> 140 trits -> Trifid 3x3x3 (46 trigrams) & 70-char 23 trigrams
        trits_140 = []
        for ch in s70:
            idx = ord(ch) - 97
            trits_140.extend([idx // 3, idx % 3])
        # 46 trigrams from 140 trits (distinct tokens 0..26)
        trifid_46 = [f"{trits_140[i]}{trits_140[i + 1]}{trits_140[i + 2]}" for i in range(0, 138, 3)]
        top_t46 = Counter(trifid_46).most_common(1)[0][0]
        sp_t46 = None if len(set(trifid_46)) <= 26 else top_t46
        txt_t46, sc_t46 = solve_quadgram_sa(trifid_46, qg, floor, space_token=sp_t46, seed=7, steps=5000)
        # 23 trigrams from 70 chars (3-char blocks, <=23 unique tokens)
        trifid_23 = [s70[i : i + 3] for i in range(0, 69, 3)]
        txt_t23, sc_t23 = solve_quadgram_sa(trifid_23, qg, floor, seed=13, steps=4000)
        if txt_t46:
            cands.add(txt_t46)
        if txt_t23:
            cands.add(txt_t23)

        # Bifid on 70 chars (3x3 square) with periods 5, 7, 10
        for per in (5, 7, 10):
            out_bif = []
            for i in range(0, 70, per):
                blk = s70[i : i + per]
                rs = [(ord(c) - 97) // 3 for c in blk]
                cs = [(ord(c) - 97) % 3 for c in blk]
                comb = rs + cs
                for j in range(0, len(comb), 2):
                    out_bif.append(chr(97 + comb[j] * 3 + comb[j + 1]))
            bif_str = "".join(out_bif)
            cands.add(bif_str)
            # 35 pairs from bifid
            bif_p = [bif_str[k : k + 2] for k in range(0, 70, 2)]
            txt_b, sc_b = solve_quadgram_sa(bif_p, qg, floor, seed=21, steps=4000)
            if sc_b > -120.0:
                cands.add(txt_b)

        if vname == "canonical":
            print(f"  canonical Trifid 46={sc_t46:.2f} ({txt_t46[:28]}...), 23={sc_t23:.2f} ({txt_t23})")

    # =========================================================================
    # PARTE (B): 14 BLOQUES DE 5 CHARS (BACON/BAUDOT, GENESIS 14x14, BIGINT)
    # =========================================================================
    print("\n[B] Decodificando 14 bloques de 5 chars (Bacon/Baudot, Genesis 14x14, BigInt B9/B10)...")
    bit_rules = {
        "parity_0": lambda ch: (ord(ch) - 97) % 2,
        "parity_1": lambda ch: 1 - ((ord(ch) - 97) % 2),
        "primes_bceg": lambda ch: 1 if ch in {"b", "c", "e", "g"} else 0,
        "noprimes_bceg": lambda ch: 0 if ch in {"b", "c", "e", "g"} else 1,
        "thresh_ge4": lambda ch: 1 if (ord(ch) - 97) >= 4 else 0,
        "thresh_ge5": lambda ch: 1 if (ord(ch) - 97) >= 5 else 0,
    }

    for vname, (s70, r7x10) in variants.items():
        blocks_14 = [r[:5] for r in r7x10] + [r[5:] for r in r7x10]
        blocks_interleaved = [s70[i : i + 5] for i in range(0, 70, 5)]

        for bname, blks in [("interleaved", blocks_interleaved), ("halves", blocks_14)]:
            for rname, rule in bit_rules.items():
                vals = [int("".join(str(rule(c)) for c in blk), 2) for blk in blks]
                vals_rev = [int("".join(str(rule(c)) for c in blk[::-1]), 2) for blk in blks]
                for v_tag, vs in [("msb", vals), ("lsb", vals_rev)]:
                    bacon_az = "".join(chr(65 + (v % 26)) for v in vs)
                    bacon_1 = "".join(chr(64 + v) if 1 <= v <= 26 else "?" for v in vs)
                    baudot = "".join(ITA2_LTRS.get(v, "?") for v in vs)
                    cands.update([bacon_az, bacon_az.lower(), bacon_1, baudot, baudot.strip()])
                    if vname == "canonical" and bname == "interleaved" and rname in ("parity_0", "primes_bceg") and v_tag == "msb":
                        print(f"  [5-bit {rname}] bacon={bacon_az} | baudot={baudot}")

        # 14 blocks vs GENESIS_14X14
        gen_row_sums = [sum(row) for row in GENESIS_14X14]
        gen_col_sums = [sum(GENESIS_14X14[r][c] for r in range(14)) for c in range(14)]
        for bname, blks in [("interleaved", blocks_interleaved), ("halves", blocks_14)]:
            for base_off, d_tag in [(0, "a0"), (1, "a1")]:
                blk_sums = [sum((ord(c) - 97 + base_off) for c in blk) for blk in blks]
                blk_prods = []
                blk_b9 = []
                for blk in blks:
                    p = 1
                    v9 = 0
                    for c in blk:
                        d = ord(c) - 97 + base_off
                        p *= d
                        v9 = v9 * 9 + d
                    blk_prods.append(p)
                    blk_b9.append(v9)

                for g_tag, g_arr in [("gen_rsum", gen_row_sums), ("gen_csum", gen_col_sums)]:
                    xor_s = [a ^ b for a, b in zip(blk_sums, g_arr)]
                    add_s = [a + b for a, b in zip(blk_sums, g_arr)]
                    cands.add("".join(chr(65 + (x % 26)) for x in xor_s))
                    cands.add("".join(chr(65 + (x % 26)) for x in add_s))
                    check_bytes_signal(bytes(x % 256 for x in xor_s), f"{vname}_{bname}_{d_tag}_{g_tag}_xor", byte_hits, cands)
                    check_bytes_signal(bytes(x % 256 for x in blk_sums), f"{vname}_{bname}_{d_tag}_blksums", byte_hits, cands)
                    check_bytes_signal(bytes(x % 256 for x in blk_b9), f"{vname}_{bname}_{d_tag}_blkb9", byte_hits, cands)
                    check_bytes_signal(bytes(x % 256 for x in blk_prods), f"{vname}_{bname}_{d_tag}_blkprods", byte_hits, cands)

        # BigInt Base-9 / Base-10 (0-based, 1-based, and bijective b9_1_poly)
        digit_maps = {
            "a0": {chr(97 + i): i for i in range(9)},
            "a1": {chr(97 + i): i + 1 for i in range(9)},
            "i0": {chr(97 + i): 8 - i for i in range(9)},
            "i1": {chr(97 + i): 9 - i for i in range(9)},
        }
        for dname, dmap in digit_maps.items():
            for seq_tag, seq in [("fwd", s70), ("rev", s70[::-1])]:
                digs = [dmap[c] for c in seq]
                # Base-9 polynomial (works for both 0..8 and 1..9 bijective)
                v_b9 = 0
                v_b10 = 0
                for d in digs:
                    v_b9 = v_b9 * 9 + d
                    v_b10 = v_b10 * 10 + d
                for b_tag, val in [("b9", v_b9), ("b10", v_b10)]:
                    for bo in ("big", "little"):
                        bs = int_to_min_bytes(val, bo)
                        check_bytes_signal(bs, f"{vname}_{dname}_{seq_tag}_{b_tag}_{bo}", byte_hits, cands)
                        if vname == "canonical" and seq_tag == "fwd" and bo == "big" and dname in ("a0", "a1"):
                            print(f"  [BigInt {dname} {b_tag}] len={len(bs)}B, head=0x{bs[:4].hex()}")

            # Per-half (35 digits), per-row (10 digits), per-block (5 digits)
            for part_tag, parts in [
                ("half", ["".join(r[:5] for r in r7x10), "".join(r[5:] for r in r7x10)]),
                ("row", r7x10),
                ("blk", blocks_interleaved),
            ]:
                for base in (9, 10):
                    joined = bytearray()
                    for p_str in parts:
                        v = 0
                        for c in p_str:
                            v = v * base + dmap[c]
                        joined.extend(int_to_min_bytes(v, "big"))
                    check_bytes_signal(bytes(joined), f"{vname}_{dname}_{part_tag}_b{base}", byte_hits, cands)

    # =========================================================================
    # PARTE (C): EVALUACIÓN EN gsmg_oracle.py
    # =========================================================================
    print(f"\n[C] Evaluando en gsmg_oracle.py (byte_hits={len(byte_hits)}, cands_base={len(cands)})...")
    cts = {
        "salph_inner": load_ct("ct_salphaseion.txt"),
        "p32_trailing": load_ct("ct_p32_trailing.txt"),
        "cosmic": load_ct("ct_cosmic.txt"),
    }

    passphrases: set[bytes] = set()
    for c in cands:
        if not c:
            continue
        b_raw = c.encode("utf-8", errors="ignore")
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
    print(f"RESUMEN EXP 556 ({dt:.2f}s):")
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
