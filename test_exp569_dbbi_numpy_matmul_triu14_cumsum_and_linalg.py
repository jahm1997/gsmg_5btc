"""
EXP 569: Efecto NumPy sobre dbbi (91 = 7x13) + abba1 (104 = 13x8 / 8x13) + GENESIS_14X14
  A. Multiplicacion Matricial (@): dbbi_7x13 @ abba1_13x8 (7x8=56), abba1_8x13 @ dbbi_13x7 (8x7),
     clean70_7x10 / 14x5 con GENESIS_14X14, y dbbi_7x13 @ dbbi_13x7 (7x7).
  B. Triangulo superior np.triu_indices(14, k=1) == 91: Matriz_dbbi_14x14 @ GENESIS_14X14 (y viceversa) + diagonales.
  C. np.cumsum y np.diff por axis=0 y axis=1 (mod 9, mod 26, mod 95, mod 256).
  D. np.trace, np.linalg.det y diagonales de las matrices 14x14 y 7x7.
"""

import base64
import hashlib
import time
from pathlib import Path
import numpy as np
import gsmg_oracle
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import GENESIS_14X14, extract_clean70

BASE_DIR = Path(__file__).resolve().parent
RAW_SOUP = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
P0, _, _, _, _ = RAW_SOUP.split("z")
DBBI = P0[:91]
ABBA1 = P0[91:195]
S91_A = "matrixsumlist" + "lastwordsbeforearchichoice" + "thispassword" + "ourfirsthintisyourlastcommand" + "enter" + "anstoo"
G14 = np.array(GENESIS_14X14, dtype=np.int64)


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def load_quadgrams() -> tuple[dict[str, float], float]:
    qg: dict[str, float] = {}
    with open(BASE_DIR / "quadgrams_generated.tsv", "r", encoding="utf-8") as f:
        for line in f:
            p = line.strip().split("\t")
            if len(p) == 2:
                qg[p[0].upper()] = float(p[1])
    return qg, min(qg.values()) - 1.0


QG, QG_FLOOR = load_quadgrams()


def qg_score(text: str) -> float:
    letters = "".join(c for c in text.upper() if "A" <= c <= "Z")
    if len(letters) < 4:
        return QG_FLOOR * 4
    return sum(QG.get(letters[i : i + 4], QG_FLOOR) for i in range(len(letters) - 3)) / (len(letters) - 3)


def run_controls() -> None:
    print("=== [0] CONTROLES POSITIVOS Y ABLACION ===")
    r2 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode(), md="sha256")
    r32 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase32.txt"), hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode(), md="sha256")
    assert r2 and r2["racha"] == 648 and r32 and r32["racha"] == 447
    print(f"  [CTRL 1a/1b PASS] ct_phase2 racha={r2['racha']} | ct_phase32 racha={r32['racha']}")

    # Ctrl 2: np.matmul invertible 7x7 recovery
    rng = np.random.default_rng(7)
    key_m = np.eye(7, dtype=np.int64)
    key_m[0, 1] = 2
    plain_m = rng.integers(0, 9, size=(7, 8), dtype=np.int64)
    prod = (key_m @ plain_m) % 9
    inv_m = np.eye(7, dtype=np.int64)
    inv_m[0, 1] = (-2) % 9
    assert np.array_equal((inv_m @ prod) % 9, plain_m)
    print("  [CTRL 2 PASS] np.matmul (7x7 @ 7x8) mod 9 exact inverse recovery")

    # Ctrl 3: triu_indices(14, k=1) == 91 exact packing/unpacking
    iu = np.triu_indices(14, k=1)
    assert len(iu[0]) == 91
    mat = np.zeros((14, 14), dtype=np.int64)
    vec = np.arange(1, 92, dtype=np.int64)
    mat[iu] = vec
    assert np.array_equal(mat[iu], vec)
    print("  [CTRL 3 PASS] np.triu_indices(14, k=1) exact 91-element pack/unpack")

    # Ctrl 4: np.diff -> np.cumsum recovery mod 26
    arr = np.array([[ord(c) - 97 for c in "salphas"], [ord(c) - 97 for c in "matrixs"]], dtype=np.int64)
    diffs = np.column_stack([arr[:, 0], np.diff(arr, axis=1) % 26])
    rec = np.cumsum(diffs, axis=1) % 26
    assert np.array_equal(rec, arr)
    print("  [CTRL 4 PASS] np.diff -> np.cumsum (axis=1) mod 26 exact recovery")

    # Abl 1: Mutating 1 element in diffs breaks cumsum recovery
    diffs_bad = diffs.copy()
    diffs_bad[0, 2] = (diffs_bad[0, 2] + 1) % 26
    assert not np.array_equal(np.cumsum(diffs_bad, axis=1) % 26, arr)
    print("  [ABL 1 PASS] Mutar 1 elemento en np.diff rompe np.cumsum recovery")


def bits_from_mat(m: np.ndarray, cands: set[str], label: str) -> None:
    flat = m.flatten()
    for mod in (2, 9, 26, 95, 128, 256):
        arr = flat % mod
        if mod == 2 and len(arr) % 8 == 0:
            bs = bytes(int("".join(str(int(b)) for b in arr[i : i + 8]), 2) for i in range(0, len(arr), 8))
            pr = sum(32 <= x <= 126 for x in bs) / len(bs)
            print(f"    [{label} %2 -> {len(bs)}B] pr={pr*100:.1f}% bytes={bs} vals={arr.tolist()[:16]}...")
            cands.add(bs.hex())
            if pr >= 0.7:
                cands.add(bs.decode("latin1"))
        elif mod == 26:
            s_a = "".join(chr(97 + int(x)) for x in arr)
            sc = qg_score(s_a)
            print(f"    [{label} %26] QG={sc:.3f} -> {s_a}")
            cands.add(s_a)
        elif mod == 95:
            s_95 = "".join(chr(32 + int(x)) for x in arr)
            print(f"    [{label} %95] -> {s_95}")
            cands.add(s_95)
        elif mod == 128:
            bs = bytes(int(x) for x in arr)
            pr = sum(32 <= x <= 126 for x in bs) / len(bs)
            if pr >= 0.7 or len(arr) <= 56:
                print(f"    [{label} %128] pr={pr*100:.1f}% -> {bs}")
                cands.add(bs.hex())


def part_a_matmul(cands: set[str]) -> None:
    print("\n=== [A] PRODUCTO MATRICIAL (@) dbbi_7x13 @ abba1_13x8 / abba1_8x13 @ dbbi_13x7 / clean70 ===")
    d19 = np.array([ord(c) - 96 for c in DBBI], dtype=np.int64)
    d08 = np.array([ord(c) - 97 for c in DBBI], dtype=np.int64)
    ab_01 = np.array([0 if c == "a" else 1 for c in ABBA1], dtype=np.int64)
    ab_10 = 1 - ab_01

    for dname, dvec in [("1..9", d19), ("0..8", d08)]:
        for aname, avec in [("a=0,b=1", ab_01), ("a=1,b=0", ab_10)]:
            D7x13 = dvec.reshape(7, 13)
            D13x7 = dvec.reshape(13, 7)
            A13x8 = avec.reshape(13, 8)
            A8x13 = avec.reshape(8, 13)

            M7x8 = D7x13 @ A13x8
            M8x7 = A8x13 @ D13x7
            print(f"  -- dbbi({dname})_7x13 @ abba1({aname})_13x8 -> shape={M7x8.shape}, min={M7x8.min()}, max={M7x8.max()} --")
            print(f"     M7x8 raw:\n{M7x8}")
            bits_from_mat(M7x8, cands, f"M7x8({dname},{aname})")
            print(f"  -- abba1({aname})_8x13 @ dbbi({dname})_13x7 -> shape={M8x7.shape}, min={M8x7.min()}, max={M8x7.max()} --")
            bits_from_mat(M8x7, cands, f"M8x7({dname},{aname})")

            # ASCII bytes of 56-element M7x8 directly as decimal/hex/bytes if in range
            cands.add("".join(str(int(x)) for x in M7x8.flatten()))
            cands.add("".join(str(int(x)) for x in M8x7.flatten()))

    # dbbi_7x13 @ dbbi_13x7 -> 7x7 and clean70 (14x5 / 7x10) with GENESIS_14X14
    D7x7_19 = d19.reshape(7, 13) @ d19.reshape(13, 7)
    print(f"  -- dbbi(1..9)_7x13 @ dbbi(1..9)_13x7 -> 7x7 det={round(float(np.linalg.det(D7x7_19)))}, trace={np.trace(D7x7_19)} --")
    print(D7x7_19)
    bits_from_mat(D7x7_19, cands, "D7x7_19")

    rows_7 = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]
    clean70 = extract_clean70(rows_7, [(4, 6, 10)] * 5 + [(4, 6, 11)] * 2)[0]
    c70_19 = np.array([ord(c) - 96 for c in clean70], dtype=np.int64)
    G_c70 = G14 @ c70_19.reshape(14, 5)
    print(f"  -- GENESIS_14X14 @ clean70_14x5 -> shape={G_c70.shape}, min={G_c70.min()}, max={G_c70.max()} --")
    print(G_c70)
    bits_from_mat(G_c70, cands, "G_c70_14x5")


def part_b_d_triu14_and_linalg(cands: set[str]) -> None:
    print("\n=== [B & D] np.triu_indices(14, k=1)==91 + GENESIS_14X14 @ Matriz_14x14 + LINALG ===")
    iu = np.triu_indices(14, k=1)
    il = np.tril_indices(14, k=-1)
    d19 = np.array([ord(c) - 96 for c in DBBI], dtype=np.int64)
    d08 = np.array([ord(c) - 97 for c in DBBI], dtype=np.int64)
    s91_nums = np.array([ord(c) - 97 for c in S91_A], dtype=np.int64)

    mats = []
    for name, vec in [("dbbi_1..9", d19), ("dbbi_0..8", d08)]:
        m_sym = np.zeros((14, 14), dtype=np.int64)
        m_sym[iu] = vec
        m_sym = m_sym + m_sym.T
        mats.append((f"{name}_sym", m_sym))

        m_anti = np.zeros((14, 14), dtype=np.int64)
        m_anti[iu] = vec
        m_anti = m_anti - m_anti.T
        mats.append((f"{name}_antisym", m_anti))

        m_s91 = np.zeros((14, 14), dtype=np.int64)
        m_s91[iu] = vec
        m_s91[il] = s91_nums
        mats.append((f"{name}_tril_S91", m_s91))

    print(f"  [GENESIS_14X14] trace={np.trace(G14)}, det={round(float(np.linalg.det(G14)))}, diag={np.diagonal(G14).tolist()}")
    for mname, M in mats:
        tr = int(np.trace(M))
        det_m = round(float(np.linalg.det(M)))
        GM = G14 @ M
        MG = M @ G14
        print(f"  [{mname}] trace={tr}, det={det_m} | (G14@M) trace={np.trace(GM)}, det={round(float(np.linalg.det(GM)))}")
        print(f"    (G14@M).diag(0)={np.diagonal(GM, 0).tolist()} | .diag(1)={np.diagonal(GM, 1).tolist()}")
        # Check triu(GM) mod 26 and mod 95
        g_triu = GM[iu]
        s26 = "".join(chr(97 + int(x) % 26) for x in g_triu)
        print(f"    triu(G14@M)%26 [QG={qg_score(s26):.3f}]: {s26}")
        cands.add(s26)
        s26_mg = "".join(chr(97 + int(x) % 26) for x in MG[iu])
        cands.add(s26_mg)
        cands.add(str(det_m))


def part_c_cumsum_diff(cands: set[str]) -> None:
    print("\n=== [C] np.cumsum & np.diff POR EJE (axis=0 y axis=1) EN 7x13 ===")
    d19 = np.array([ord(c) - 96 for c in DBBI], dtype=np.int64).reshape(7, 13)
    d08 = np.array([ord(c) - 97 for c in DBBI], dtype=np.int64).reshape(7, 13)
    for name, mat in [("1..9", d19), ("0..8", d08)]:
        for ax in (0, 1):
            cs = np.cumsum(mat, axis=ax)
            df = np.diff(mat, axis=ax)
            for mod in (9, 26):
                cs_m = cs % mod
                s_cs = "".join(chr((97 if mod == 26 else 48) + int(x)) for x in cs_m.flatten())
                sc_cs = qg_score(s_cs) if mod == 26 else 0.0
                print(f"  [cumsum {name} ax={ax} %{mod}] QG={sc_cs:.3f} -> {s_cs}")
                cands.add(s_cs)
            df_m26 = df % 26
            s_df = "".join(chr(97 + int(x)) for x in df_m26.flatten())
            print(f"  [diff   {name} ax={ax} %26] QG={qg_score(s_df):.3f} -> {s_df}")
            cands.add(s_df)


def eval_oracle(cands: set[str]) -> int:
    cts = [(n, load_ct(n)) for n in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt")]
    pws: set[bytes] = set()
    for c in cands:
        if not c:
            continue
        b = c.encode("utf-8", errors="ignore")
        pws.add(b)
        pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
    hits = 0
    for pw in sorted(pws):
        for cname, ct in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if res:
                    hits += 1
                    print(f"  [ORACLE HIT!] {cname} {md} pw={pw[:48]} -> {res}")
    print(f"\n=== [ORACLE] Passphrases={len(pws)} | Evals={len(pws)*len(cts)*2} | Hits={hits} ===")
    return hits


def main() -> None:
    t0 = time.time()
    print("Hola jahm1997!")
    run_controls()
    cands: set[str] = set()
    part_a_matmul(cands)
    part_b_d_triu14_and_linalg(cands)
    part_c_cumsum_diff(cands)
    eval_oracle(cands)
    print(f"Elapsed: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
