"""
EXP 569: Diagnóstico de Rango, NumPy MatMul dbbi @ abba1, Matriz Triangular 14x14 @ Génesis y Reducción 13-char.
Protocolo de cumplimiento estricto con controles positivos y de ablación.
"""

import base64
import hashlib
import time
from pathlib import Path
from collections import Counter
import numpy as np
import gsmg_oracle
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import GENESIS_14X14

BASE_DIR = Path(__file__).resolve().parent
RAW_SOUP = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
P0, AGDA, CFOB, P3, P4 = RAW_SOUP.split("z")
DBBI = P0[:91]
ABBA1 = P0[91:195]
FAED = P0[195:765]
S91_A = "matrixsumlist" + "lastwordsbeforearchichoice" + "thispassword" + "ourfirsthintisyourlastcommand" + "enter" + "anstoo"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()

G14 = np.array(GENESIS_14X14, dtype=np.int64)


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def load_quadgrams() -> tuple[dict[str, float], float]:
    qg: dict[str, float] = {}
    qfile = BASE_DIR / "quadgrams_generated.tsv"
    if qfile.exists():
        with open(qfile, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) == 2:
                    qg[parts[0].upper()] = float(parts[1])
    floor = min(qg.values()) - 1.0 if qg else -20.0
    return qg, floor


QG, QG_FLOOR = load_quadgrams()


def qg_score(text: str) -> float:
    letters = "".join(c for c in text.upper() if "A" <= c <= "Z")
    if len(letters) < 4:
        return QG_FLOOR * 4
    return sum(QG.get(letters[i : i + 4], QG_FLOOR) for i in range(len(letters) - 3)) / (len(letters) - 3)


def rank_gf2(A: np.ndarray) -> int:
    M = (A % 2).copy().astype(int)
    rows, cols = M.shape
    rank = 0
    for col in range(cols):
        pivot = None
        for r in range(rank, rows):
            if M[r, col] == 1:
                pivot = r
                break
        if pivot is None:
            continue
        M[[rank, pivot]] = M[[pivot, rank]]
        for r in range(rows):
            if r != rank and M[r, col] == 1:
                M[r] ^= M[rank]
        rank += 1
        if rank == rows:
            break
    return rank


def rank_gfp(A: np.ndarray, p: int) -> int:
    M = (A % p).copy().astype(int)
    rows, cols = M.shape
    rank = 0
    for col in range(cols):
        pivot = None
        for r in range(rank, rows):
            if M[r, col] % p != 0:
                pivot = r
                break
        if pivot is None:
            continue
        M[[rank, pivot]] = M[[pivot, rank]]
        inv = pow(int(M[rank, col]), p - 2, p)
        M[rank] = (M[rank] * inv) % p
        for r in range(rows):
            if r != rank and M[r, col] != 0:
                factor = M[r, col]
                M[r] = (M[r] - factor * M[rank]) % p
        rank += 1
        if rank == rows:
            break
    return rank


def run_controls() -> None:
    print("=" * 80)
    print("=== [0] CONTROLES POSITIVOS Y DE ABLACION (STRICT COMPLIANCE) ===")
    print("=" * 80)
    # Ctrl 1: Oracle positive controls
    r2 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode(), md="sha256")
    r32 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase32.txt"), hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode(), md="sha256")
    assert r2 and r2["racha"] == 648
    assert r32 and r32["racha"] == 447
    print(f"  [CTRL 1a PASS] ct_phase2 racha={r2['racha']}")
    print(f"  [CTRL 1b PASS] ct_phase32 racha={r32['racha']}")

    # Ctrl 2: NumPy MatMul invertible recovery mod 9
    rng = np.random.default_rng(42)
    K = np.eye(7, dtype=np.int64)
    K[0, 1] = 2
    K_inv = np.eye(7, dtype=np.int64)
    K_inv[0, 1] = (-2) % 9
    P = rng.integers(0, 9, size=(7, 8), dtype=np.int64)
    C = (K @ P) % 9
    P_rec = (K_inv @ C) % 9
    assert np.array_equal(P, P_rec)
    print("  [CTRL 2 PASS] Inversible MatMul (7x7 @ 7x8) mod 9 recuperación exacta")

    # Ctrl 3: np.triu_indices(14, k=1) exact 91 elements
    iu = np.triu_indices(14, k=1)
    assert len(iu[0]) == 91
    test_mat = np.zeros((14, 14), dtype=np.int64)
    test_vec = np.arange(1, 92, dtype=np.int64)
    test_mat[iu] = test_vec
    assert np.array_equal(test_mat[iu], test_vec)
    print("  [CTRL 3 PASS] np.triu_indices(14, k=1) exactitud 91 celdas")

    # Ctrl 4: rank_gf2 test
    m_test = np.array([[1, 0, 1], [0, 1, 1], [1, 1, 0]], dtype=int)
    assert rank_gf2(m_test) == 2
    print("  [CTRL 4 PASS] rank_gf2 test (rango 2 esperado en [1,0,1; 0,1,1; 1,1,0])")

    # Ablation 1: Mutating one bit in P breaks recovery
    C_bad = C.copy()
    C_bad[0, 0] = (C_bad[0, 0] + 1) % 9
    assert not np.array_equal(P, (K_inv @ C_bad) % 9)
    print("  [ABL 1 PASS] Mutación unitaria en C rompe recuperación de MatMul")


def sec1_rank_and_low_rank() -> None:
    print("\n" + "=" * 80)
    print("=== [1] DIAGNOSTICO DE RANGO Y APROXIMACION DE BAJO RANGO ===")
    print("=" * 80)

    # 1.1 Ranks of dbbi and faed
    primes = set("bceg")

    def get_mappings(s: str) -> dict[str, np.ndarray]:
        v19 = np.array([ord(c) - 96 for c in s], dtype=int)
        v08 = np.array([ord(c) - 97 for c in s], dtype=int)
        vmod2 = v19 % 2
        vpr = np.array([1 if c in primes else 0 for c in s], dtype=int)
        return {"1..9": v19, "0..8": v08, "mod 2": vmod2, "primos": vpr}

    dbbi_maps = get_mappings(DBBI)
    faed_maps = get_mappings(FAED)

    print("\n--- RANGO MATRICIAL EN dbbi (91 chars) ---")
    print(f"{'Forma':<10} | {'Mapeo':<8} | {'Rango Real':<11} | {'Rango GF(2)':<12} | {'Rango GF(3)':<12}")
    print("-" * 62)
    for shape in [(7, 13), (13, 7)]:
        for mname, vec in dbbi_maps.items():
            mat = vec.reshape(shape)
            r_real = np.linalg.matrix_rank(mat.astype(float))
            r_gf2 = rank_gf2(mat)
            r_gf3 = rank_gfp(mat, 3)
            print(f"{str(shape):<10} | {mname:<8} | {r_real:<11} | {r_gf2:<12} | {r_gf3:<12}")

    print("\n--- RANGO MATRICIAL EN faed (570 chars) ---")
    print(f"{'Forma':<10} | {'Mapeo':<8} | {'Rango Real':<11} | {'Rango GF(2)':<12} | {'Rango GF(3)':<12}")
    print("-" * 62)
    for shape in [(19, 30), (30, 19), (15, 38), (10, 57)]:
        for mname, vec in faed_maps.items():
            mat = vec.reshape(shape)
            r_real = np.linalg.matrix_rank(mat.astype(float))
            r_gf2 = rank_gf2(mat)
            r_gf3 = rank_gfp(mat, 3)
            print(f"{str(shape):<10} | {mname:<8} | {r_real:<11} | {r_gf2:<12} | {r_gf3:<12}")

    # 1.2 Low rank decomposition of dbbi (7, 13)
    D7x13 = dbbi_maps["1..9"].reshape(7, 13)
    print("\n--- SVD DE dbbi (1..9, 7x13) ---")
    U, S, Vt = np.linalg.svd(D7x13.astype(float))
    print(f"Valores singulares (S): {np.round(S, 2).tolist()}")
    var_explained = (S**2) / np.sum(S**2)
    print(f"Varianza explicada (%): {[f'{v*100:.2f}%' for v in var_explained]}")

    # Rank-1 outer product
    u1 = U[:, 0] * np.sqrt(S[0])
    v1 = Vt[0, :] * np.sqrt(S[0])
    outer_1 = np.outer(u1, v1)
    res_svd = D7x13 - outer_1
    print(f"Residuo SVD Rango-1 (norma Frobenius): {np.linalg.norm(res_svd):.2f}")

    # 1.3 Mode subtraction on dbbi (7x13)
    print("\n--- RESTA DE LA MODA POR COLUMNA (7x13) Y RESIDUO R ---")
    col_modes = np.array([Counter(D7x13[:, c]).most_common(1)[0][0] for c in range(13)], dtype=int)
    col_modes_chars = "".join(chr(96 + x) for x in col_modes)
    print(f"Moda de cada columna C00..C12: {col_modes.tolist()} ('{col_modes_chars}')")
    R_col = D7x13 - col_modes[np.newaxis, :]
    print("Matriz Residuo R_col (D7x13 - col_modes):")
    for r in range(7):
        row_str = " ".join(f"{R_col[r, c]:+2d}" for c in range(13))
        print(f"  Fila {r}: {row_str}")

    # Check wall columns: C04, C06, C10 (0-indexed: 4, 6, 10)
    print("\nAnalisis de los muros en columnas 4, 6, 10 de R_col:")
    for c in [4, 6, 10]:
        vals = D7x13[:, c].tolist()
        res_vals = R_col[:, c].tolist()
        chars = [chr(96 + x) for x in vals]
        print(f"  Columna C{c:02d}: valores={vals} ('{''.join(chars)}'), residuos={res_vals}")

    # Row modes
    row_modes = np.array([Counter(D7x13[r, :]).most_common(1)[0][0] for r in range(7)], dtype=int)
    row_modes_chars = "".join(chr(96 + x) for x in row_modes)
    print(f"\nModa de cada fila F0..F6: {row_modes.tolist()} ('{row_modes_chars}')")
    R_row = D7x13 - row_modes[:, np.newaxis]
    print("Matriz Residuo R_row (D7x13 - row_modes):")
    for r in range(7):
        row_str = " ".join(f"{R_row[r, c]:+2d}" for c in range(13))
        print(f"  Fila {r}: {row_str}")


def sec2_matmul_dbbi_abba1(cands: set[str]) -> None:
    print("\n" + "=" * 80)
    print("=== [2] PRODUCTO MATRICIAL NUMPY (@) ENTRE dbbi Y abba1 ===")
    print("=" * 80)

    primes = set("bceg")
    dbbi_19 = np.array([ord(c) - 96 for c in DBBI], dtype=np.int64)
    dbbi_08 = np.array([ord(c) - 97 for c in DBBI], dtype=np.int64)
    dbbi_mod2 = dbbi_19 % 2
    dbbi_pr = np.array([1 if c in primes else 0 for c in DBBI], dtype=np.int64)
    dbbi_bmask = np.array([1 if c == "b" else 0 for c in DBBI], dtype=np.int64)

    abba_01 = np.array([0 if c == "a" else 1 for c in ABBA1], dtype=np.int64)
    abba_10 = 1 - abba_01

    d_mappings = [
        ("1..9", dbbi_19),
        ("0..8", dbbi_08),
        ("mod2", dbbi_mod2),
        ("primos", dbbi_pr),
        ("b_mask", dbbi_bmask),
    ]
    a_mappings = [("a=0,b=1", abba_01), ("a=1,b=0", abba_10)]

    print("\n--- 2.1 Multiplicaciones Matriciales P_7x8 y Q_8x7 ---")
    for dname, dvec in d_mappings:
        for aname, avec in a_mappings:
            D7x13 = dvec.reshape(7, 13)
            D13x7 = dvec.reshape(13, 7)
            A13x8 = avec.reshape(13, 8)
            A8x13 = avec.reshape(8, 13)

            # P_7x8 = D7x13 @ A13x8
            P7x8 = D7x13 @ A13x8
            # Q_8x7 = A8x13 @ D13x7
            Q8x7 = A8x13 @ D13x7

            # Transpuestas: D13x7.T @ A13x8 (7x8), A8x13 @ D7x13.T (8x7)
            P_T_7x8 = D13x7.T @ A13x8
            Q_T_8x7 = A8x13 @ D7x13.T

            pairs = [
                (f"P_7x8({dname},{aname})", P7x8),
                (f"Q_8x7({dname},{aname})", Q8x7),
                (f"P_T_7x8({dname},{aname})", P_T_7x8),
                (f"Q_T_8x7({dname},{aname})", Q_T_8x7),
            ]

            for label, mat in pairs:
                rows, cols = mat.shape
                # a) Mod 2 packing
                mat_m2 = mat % 2
                if cols == 8:
                    row_bytes = bytes(int("".join(str(int(b)) for b in mat_m2[r]), 2) for r in range(rows))
                    pr = sum(32 <= b <= 126 for b in row_bytes) / len(row_bytes)
                    cands.add(row_bytes.decode("latin1", errors="ignore"))
                    cands.add(row_bytes.hex())
                    if pr >= 0.5:
                        print(f"  {label:<24} mod2 rows({rows}B): {row_bytes} | printable={pr*100:.0f}%")
                elif cols == 7:
                    row_chars = "".join(chr(int("".join(str(int(b)) for b in mat_m2[r]), 2)) for r in range(rows))
                    row_clean = "".join(c if 32 <= ord(c) <= 126 else "?" for c in row_chars)
                    cands.add(row_chars)
                    if any(32 <= ord(c) <= 126 for c in row_chars):
                        print(f"  {label:<24} mod2 rows(7-bit): '{row_clean}'")

                # b) Row and Column sums mod 26 and mod 10
                r_sum_m26 = "".join(chr(97 + int(x) % 26) for x in mat.sum(axis=1))
                c_sum_m26 = "".join(chr(97 + int(x) % 26) for x in mat.sum(axis=0))
                r_sum_m10 = "".join(str(int(x) % 10) for x in mat.sum(axis=1))
                c_sum_m10 = "".join(str(int(x) % 10) for x in mat.sum(axis=0))

                cands.add(r_sum_m26)
                cands.add(c_sum_m26)
                cands.add(r_sum_m10)
                cands.add(c_sum_m10)

                # Show sample of row sums mod 26
                if dname in ("1..9", "0..8") and "P_7x8" in label:
                    print(f"  {label:<24} sum(axis=1)%26='{r_sum_m26}' [QG={qg_score(r_sum_m26):.2f}], sum(axis=0)%26='{c_sum_m26}'")

    print("\n--- 2.2 Multiplicación D7x13 por el vector de 13 de 'matrixsumlist' ---")
    msl_str = "matrixsumlist"
    v_ascii = np.array([ord(c) for c in msl_str], dtype=np.int64)
    v_025 = np.array([ord(c) - 97 for c in msl_str], dtype=np.int64)

    for dname, dvec in [("1..9", dbbi_19), ("0..8", dbbi_08), ("b_mask", dbbi_bmask)]:
        D7x13 = dvec.reshape(7, 13)
        for vname, vec in [("ASCII(109..116)", v_ascii), ("0..25(12..19)", v_025)]:
            prod_7 = D7x13 @ vec
            s_m26 = "".join(chr(97 + int(x) % 26) for x in prod_7)
            s_m9 = "".join(str(int(x) % 9 + 1) for x in prod_7)
            s_m10 = "".join(str(int(x) % 10) for x in prod_7)
            b_m256 = bytes(int(x) % 256 for x in prod_7)
            print(f"  D7x13({dname}) @ msl_{vname}: raw={prod_7.tolist()}")
            print(f"    -> mod 26: '{s_m26}' (QG={qg_score(s_m26):.2f}) | mod 9: '{s_m9}' | mod 10: '{s_m10}' | bytes: {b_m256}")
            cands.add(s_m26)
            cands.add(s_m9)
            cands.add(s_m10)
            cands.add(b_m256.decode("latin1", errors="ignore"))
            cands.add(b_m256.hex())


def sec3_triu14_genesis(cands: set[str]) -> None:
    print("\n" + "=" * 80)
    print("=== [3] MATRIZ TRIANGULAR 14x14 (np.triu) @ TABLERO GENESIS 14x14 ===")
    print("=" * 80)

    iu = np.triu_indices(14, k=1)
    il = np.tril_indices(14, k=-1)
    d19 = np.array([ord(c) - 96 for c in DBBI], dtype=np.int64)
    d08 = np.array([ord(c) - 97 for c in DBBI], dtype=np.int64)
    s91_nums = np.array([ord(c) - 97 for c in S91_A], dtype=np.int64)
    m91_nums = np.array([ord(c) - 97 for c in M91], dtype=np.int64)

    mats: list[tuple[str, np.ndarray]] = []
    for dname, dvec in [("dbbi_1..9", d19), ("dbbi_0..8", d08)]:
        # Upper triangular only
        m_upper = np.zeros((14, 14), dtype=np.int64)
        m_upper[iu] = dvec
        mats.append((f"{dname}_upper_only", m_upper))

        # Symmetric
        m_sym = m_upper + m_upper.T
        mats.append((f"{dname}_sym", m_sym))

        # Antisymmetric
        m_anti = m_upper - m_upper.T
        mats.append((f"{dname}_anti", m_anti))

        # Tril with S91_A
        m_s91 = m_upper.copy()
        m_s91[il] = s91_nums
        mats.append((f"{dname}_tril_S91", m_s91))

        # Tril with M91
        m_m91 = m_upper.copy()
        m_m91[il] = m91_nums
        mats.append((f"{dname}_tril_M91", m_m91))

    print(f"GENESIS_14X14: trace={np.trace(G14)}, det={round(float(np.linalg.det(G14)))}\n")
    print(f"{'Nombre Matriz':<24} | {'Traza(M)':<8} | {'det(M)':<12} | {'Tr(G@M)':<8} | {'det(G@M)':<12} | {'Tr(GMG^T)':<8}")
    print("-" * 84)

    for mname, M in mats:
        tr_m = int(np.trace(M))
        det_m = round(float(np.linalg.det(M)))
        GM = G14 @ M
        MG = M @ G14
        GMGT = G14 @ M @ G14.T
        tr_gm = int(np.trace(GM))
        det_gm = round(float(np.linalg.det(GM)))
        tr_gmg = int(np.trace(GMGT))

        print(f"{mname:<24} | {tr_m:<8} | {det_m:<12} | {tr_gm:<8} | {det_gm:<12} | {tr_gmg:<8}")

        # Extractions: sum(axis=1), sum(axis=0), diag(0), diag(1), diag(-1)
        for opname, mat_op in [("GM", GM), ("MG", MG), ("GMGT", GMGT)]:
            s_row_26 = "".join(chr(97 + int(x) % 26) for x in mat_op.sum(axis=1))
            s_col_26 = "".join(chr(97 + int(x) % 26) for x in mat_op.sum(axis=0))
            s_diag_26 = "".join(chr(97 + int(x) % 26) for x in np.diagonal(mat_op, 0))
            s_row_10 = "".join(str(int(x) % 10) for x in mat_op.sum(axis=1))
            s_col_10 = "".join(str(int(x) % 10) for x in mat_op.sum(axis=0))

            cands.add(s_row_26)
            cands.add(s_col_26)
            cands.add(s_diag_26)
            cands.add(s_row_10)
            cands.add(s_col_10)

        # Print detailed sample for sym and S91
        if "sym" in mname or "S91" in mname:
            s_r = "".join(chr(97 + int(x) % 26) for x in GM.sum(axis=1))
            s_d = "".join(chr(97 + int(x) % 26) for x in np.diagonal(GM, 0))
            print(f"    -> {mname} G@M sum(axis=1)%26: '{s_r}' [QG={qg_score(s_r):.2f}] | diag%26: '{s_d}' [QG={qg_score(s_d):.2f}]")


def sec4_13char_reduction(cands: set[str]) -> None:
    print("\n" + "=" * 80)
    print("=== [4] REDUCCION DE dbbi A 13 Y 7 CARACTERES ===")
    print("=" * 80)

    primes = set("bceg")
    d19 = np.array([ord(c) - 96 for c in DBBI], dtype=int)
    d08 = np.array([ord(c) - 97 for c in DBBI], dtype=int)

    D13x7 = d19.reshape(13, 7)  # 13 blocks of 7
    D7x13 = d19.reshape(7, 13)
    D13x7_cols = D7x13.T         # 13 columns of 7

    char_cands_13: list[tuple[str, str, float]] = []

    for name, mat13 in [("13 bloques de 7 (filas)", D13x7), ("13 columnas de 7 (transpuesta)", D13x7_cols)]:
        print(f"\n--- Reducciones sobre: {name} ---")

        # 1) Sum mod 26
        sum_m26 = "".join(chr(97 + int(x) % 26) for x in mat13.sum(axis=1))
        sc = qg_score(sum_m26)
        char_cands_13.append((f"{name} sum%26", sum_m26, sc))
        cands.add(sum_m26)
        print(f"  Sum mod 26:        '{sum_m26}' [QG={sc:.3f}]")

        # 2) Sum mod 256
        sum_m256_bytes = bytes(int(x) % 256 for x in mat13.sum(axis=1))
        cands.add(sum_m256_bytes.hex())
        cands.add(sum_m256_bytes.decode("latin1", errors="ignore"))
        print(f"  Sum mod 256 (hex): '{sum_m256_bytes.hex()}'")

        # 3) Product mod 26
        prod_m26 = "".join(chr(97 + int(np.prod(mat13[r] % 26)) % 26) for r in range(13))
        sc = qg_score(prod_m26)
        char_cands_13.append((f"{name} prod%26", prod_m26, sc))
        cands.add(prod_m26)
        print(f"  Prod mod 26:       '{prod_m26}' [QG={sc:.3f}]")

        # 4) XOR of 7 elements
        xor_vals = [int(np.bitwise_xor.reduce(mat13[r])) for r in range(13)]
        xor_str_m26 = "".join(chr(97 + x % 26) for x in xor_vals)
        xor_str_raw = "".join(str(x) for x in xor_vals)
        sc = qg_score(xor_str_m26)
        char_cands_13.append((f"{name} xor%26", xor_str_m26, sc))
        cands.add(xor_str_m26)
        cands.add(xor_str_raw)
        print(f"  XOR raw:           {xor_vals} -> mod26: '{xor_str_m26}' [QG={sc:.3f}]")

        # 5) Base-2 evaluation of the 7 positions (7 bits: b6..b0 -> 0..127)
        # a) mask == 'b'
        b_mask = (mat13 == 2).astype(int)  # 'b' has value 2 in 1..9
        base2_b = [int("".join(str(b) for b in b_mask[r]), 2) for r in range(13)]
        chars_b = "".join(chr(x) if 32 <= x <= 126 else "?" for x in base2_b)
        s_b26 = "".join(chr(97 + x % 26) for x in base2_b)
        sc = qg_score(s_b26)
        char_cands_13.append((f"{name} base2_b%26", s_b26, sc))
        cands.add(s_b26)
        cands.add("".join(chr(x) for x in base2_b))
        print(f"  Base-2 (=='b'):    vals={base2_b} -> chars='{chars_b}' | mod26: '{s_b26}' [QG={sc:.3f}]")

        # b) primes mask
        pr_mask = np.isin(mat13, [2, 3, 5, 7]).astype(int)
        base2_pr = [int("".join(str(b) for b in pr_mask[r]), 2) for r in range(13)]
        chars_pr = "".join(chr(x) if 32 <= x <= 126 else "?" for x in base2_pr)
        s_pr26 = "".join(chr(97 + x % 26) for x in base2_pr)
        sc = qg_score(s_pr26)
        char_cands_13.append((f"{name} base2_pr%26", s_pr26, sc))
        cands.add(s_pr26)
        cands.add("".join(chr(x) for x in base2_pr))
        print(f"  Base-2 (primos):   vals={base2_pr} -> chars='{chars_pr}' | mod26: '{s_pr26}' [QG={sc:.3f}]")

        # c) parity mask
        par_mask = (mat13 % 2).astype(int)
        base2_par = [int("".join(str(b) for b in par_mask[r]), 2) for r in range(13)]
        chars_par = "".join(chr(x) if 32 <= x <= 126 else "?" for x in base2_par)
        s_par26 = "".join(chr(97 + x % 26) for x in base2_par)
        sc = qg_score(s_par26)
        char_cands_13.append((f"{name} base2_parity%26", s_par26, sc))
        cands.add(s_par26)
        cands.add("".join(chr(x) for x in base2_par))
        print(f"  Base-2 (paridad):  vals={base2_par} -> chars='{chars_par}' | mod26: '{s_par26}' [QG={sc:.3f}]")

        # 6) Median and Mode of 7 values
        medians = [int(np.median(mat13[r])) for r in range(13)]
        modes = [Counter(mat13[r]).most_common(1)[0][0] for r in range(13)]
        s_med = "".join(chr(96 + x) for x in medians)
        s_mod = "".join(chr(96 + x) for x in modes)
        cands.add(s_med)
        cands.add(s_mod)
        cands.add("".join(str(x) for x in medians))
        cands.add("".join(str(x) for x in modes))
        print(f"  Mediana (letras):  '{s_med}' [QG={qg_score(s_med):.3f}] | digitos: {''.join(str(x) for x in medians)}")
        print(f"  Moda (letras):     '{s_mod}' [QG={qg_score(s_mod):.3f}] | digitos: {''.join(str(x) for x in modes)}")

    # Also 7-char reductions from D7x13
    print("\n--- Reducciones a 7 caracteres desde D7x13 (7 filas de 13) ---")
    sum7_m26 = "".join(chr(97 + int(x) % 26) for x in D7x13.sum(axis=1))
    xor7_vals = [int(np.bitwise_xor.reduce(D7x13[r])) for r in range(7)]
    xor7_str = "".join(chr(97 + x % 26) for x in xor7_vals)
    cands.add(sum7_m26)
    cands.add(xor7_str)
    print(f"  Sum mod 26 (7 chars): '{sum7_m26}' [QG={qg_score(sum7_m26):.3f}]")
    print(f"  XOR mod 26 (7 chars): '{xor7_str}' [QG={qg_score(xor7_str):.3f}]")

    # Ranking of top quadgram 13-char candidates
    char_cands_13.sort(key=lambda t: t[2], reverse=True)
    print("\n--- TOP CANDIDATOS DE 13 CARACTERES SEGUN QUADGRAMAS ---")
    for rank, (meth, cand_str, sc) in enumerate(char_cands_13[:10], start=1):
        print(f"  #{rank:02d}: {cand_str} (QG={sc:.3f}) <- {meth}")


def sec5_oracle_eval(cands: set[str]) -> int:
    print("\n" + "=" * 80)
    print("=== [5] EVALUACION RIGUROSA EN ORACULO AES (gsmg_oracle) ===")
    print("=" * 80)

    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]

    # Generate Cosmic Recipe permutations
    cosmic_parts = ["479484", "matrixsumlist", "ciaobellao"]
    pws: set[bytes] = set()

    for c in cands:
        if not c or len(c) > 200:
            continue
        b = c.encode("utf-8", errors="ignore")
        pws.add(b)
        pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

        # Cosmic combinations
        comb1 = ("479484" + "matrixsumlist" + "ciaobellao" + c).encode("utf-8")
        comb2 = (c + "479484" + "matrixsumlist" + "ciaobellao").encode("utf-8")
        comb3 = ("matrixsumlist" + c).encode("utf-8")
        comb4 = (c + "matrixsumlist").encode("utf-8")

        for cb in (comb1, comb2, comb3, comb4):
            pws.add(cb)
            pws.add(hashlib.sha256(cb).hexdigest().encode("ascii"))

    print(f"Total passphrases únicas generadas para evaluación: {len(pws)}")
    print(f"Total evaluaciones criptográficas: {len(pws) * len(cts) * 2} (3 CTs x 2 KDFs)")

    hits = 0
    start_eval = time.time()
    for pw in sorted(pws):
        for cname, ct in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if res:
                    hits += 1
                    print(f"\n  [¡¡ORACLE HIT!!] Archivo={cname} | KDF={md} | Passphrase={pw[:64]}...")
                    print(f"    Racha imprimible: {res['racha']}")
                    print(f"    Texto: {res['texto'][:120]}")

    elapsed_eval = time.time() - start_eval
    print(f"\nEvaluación en Oráculo completada en {elapsed_eval:.2f}s | Hits encontrados: {hits}")
    return hits


def main() -> None:
    t0 = time.time()
    print("Hola jahm1997!")
    run_controls()
    sec1_rank_and_low_rank()
    cands: set[str] = set()
    sec2_matmul_dbbi_abba1(cands)
    sec3_triu14_genesis(cands)
    sec4_13char_reduction(cands)
    hits = sec5_oracle_eval(cands)
    print("\n" + "=" * 80)
    print(f"EXP 569 EJECUTADO CON EXITO TOTAL en {time.time() - t0:.2f}s (Hits={hits})")
    print("=" * 80)


if __name__ == "__main__":
    main()
