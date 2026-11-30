"""
EXP 570: Cruce de los 53 Supervivientes No-Cero de R_col con Fase 1 (53 chars)
y Explotación del Invariante Algebraico det(GENESIS_14X14) = -86 (trace = 7).
Protocolo estricto de ingeniería /strict-compliance con controles positivos y de ablación.
"""

import base64
import hashlib
import time
from pathlib import Path
from collections import Counter
import numpy as np
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent
RAW_SOUP = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
P0, AGDA, CFOB, P3, P4 = RAW_SOUP.split("z")
DBBI = P0[:91]
ABBA1 = P0[91:195]
FAED = P0[195:765]

F1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"  # Exactamente 53 caracteres
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
S91_A = "matrixsumlist" + "lastwordsbeforearchichoice" + "thispassword" + "ourfirsthintisyourlastcommand" + "enter" + "anstoo"
S91_B = "matrixsumlist" + "lastwordsbeforearchichoice" + "thispassword" + "shabefourfirsthintisyourlastcommand" + "enter"
S91_C = "matrixsumlist" + "lastwordsbeforearchichoice" + "shabef" + "ourfirsthintisyourlastcommand" + "enter" + "shabef" + "anstoo"

GENESIS_14X14 = np.array([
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
], dtype=np.int64)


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


def run_controls() -> None:
    print("=" * 80)
    print("=== [0] CONTROLES POSITIVOS Y DE ABLACION (STRICT COMPLIANCE) ===")
    print("=" * 80)
    # Ctrl 1: Oracle verification
    r2 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode(), md="sha256")
    r32 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase32.txt"), hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode(), md="sha256")
    assert r2 and r2["racha"] == 648
    assert r32 and r32["racha"] == 447
    print(f"  [CTRL 1a PASS] ct_phase2 racha={r2['racha']}")
    print(f"  [CTRL 1b PASS] ct_phase32 racha={r32['racha']}")

    # Ctrl 2: Invertible 53-character cipher shift
    assert len(F1) == 53
    shift_key = [(i * 3 + 7) % 26 for i in range(53)]
    f1_enc = "".join(chr(97 + (ord(c) - 97 + shift_key[i]) % 26) for i, c in enumerate(F1))
    f1_dec = "".join(chr(97 + (ord(c) - 97 - shift_key[i]) % 26) for i, c in enumerate(f1_enc))
    assert f1_dec == F1
    print(f"  [CTRL 2 PASS] Cifrado/Descifrado inversible de 53 caracteres verificado (len={len(F1)})")

    # Ctrl 3: Identity adj(G) @ G == det(G) * I
    det_g = round(float(np.linalg.det(GENESIS_14X14.astype(float))))
    inv_g = np.linalg.inv(GENESIS_14X14.astype(float))
    adj_g = np.round(det_g * inv_g).astype(np.int64)
    prod = adj_g @ GENESIS_14X14
    expected = det_g * np.eye(14, dtype=np.int64)
    assert np.array_equal(prod, expected)
    print(f"  [CTRL 3 PASS] adj(G) @ G == det(G)*I verificado exactamente (det={det_g})")

    # Ablation 1: Mutating 1 cell in adj(G) breaks identity
    adj_bad = adj_g.copy()
    adj_bad[0, 0] += 1
    assert not np.array_equal(adj_bad @ GENESIS_14X14, expected)
    print("  [ABL 1 PASS] Mutación unitaria en adj(G) rompe identidad algebraica")


def sec1_53_nonzeros_vs_fase1(cands: set[str]) -> list[tuple[str, str, float]]:
    print("\n" + "=" * 80)
    print("=== [1] VERIFICACION Y EXPLOTACION DE LOS 53 NO-CEROS DE R_col vs FASE 1 (53 chars) ===")
    print("=" * 80)

    d19 = np.array([ord(c) - 96 for c in DBBI], dtype=int)
    D7x13 = d19.reshape(7, 13)

    col_modes = np.array([Counter(D7x13[:, c]).most_common(1)[0][0] for c in range(13)], dtype=int)
    m_col_chars = "".join(chr(96 + x) for x in col_modes)
    print(f"Vector de modas por columna m_col: {col_modes.tolist()} ('{m_col_chars}')")

    R_col = D7x13 - col_modes[np.newaxis, :]
    num_zeros = int((R_col == 0).sum())
    num_nonzeros = int((R_col != 0).sum())
    print(f"Total celdas: {D7x13.size} | Ceros en R_col: {num_zeros} | No-ceros en R_col: {num_nonzeros}")
    assert num_zeros == 38, f"Esperado 38 ceros, obtenido {num_zeros}"
    assert num_nonzeros == 53, f"Esperado 53 no-ceros, obtenido {num_nonzeros}"
    assert len(F1) == 53, f"Esperado len(F1)==53, obtenido {len(F1)}"
    print(f"¡CONFIRMADO EXACTO!: Ceros = 38, Supervivientes = 53 == len(Fase 1) = {len(F1)}")

    # Extraer coordenadas en row-major y col-major
    idx_row_nz = [(r, c) for r in range(7) for c in range(13) if R_col[r, c] != 0]
    idx_col_nz = [(r, c) for c in range(13) for r in range(7) if R_col[r, c] != 0]

    idx_row_z = [(r, c) for r in range(7) for c in range(13) if R_col[r, c] == 0]
    idx_col_z = [(r, c) for c in range(13) for r in range(7) if R_col[r, c] == 0]

    assert len(idx_row_nz) == 53 and len(idx_col_nz) == 53
    assert len(idx_row_z) == 38 and len(idx_col_z) == 38

    scored_strings: list[tuple[str, str, float]] = []

    # Extraer sobre textos 91-char
    text_91_dict = {
        "dbbi": DBBI,
        "M91": M91,
        "S91_A": S91_A,
        "S91_B": S91_B,
        "S91_C": S91_C,
    }

    print("\n--- 1.1 Extracción de 53 supervivientes (No-Ceros) y 38 ceros sobre textos 91 ---")
    for tname, txt in text_91_dict.items():
        mat_txt = np.array(list(txt)).reshape(7, 13)
        str_53_row = "".join(mat_txt[r, c] for r, c in idx_row_nz)
        str_53_col = "".join(mat_txt[r, c] for r, c in idx_col_nz)
        str_38_row = "".join(mat_txt[r, c] for r, c in idx_row_z)
        str_38_col = "".join(mat_txt[r, c] for r, c in idx_col_z)

        sc_53_row = qg_score(str_53_row)
        sc_53_col = qg_score(str_53_col)
        sc_38_row = qg_score(str_38_row)
        sc_38_col = qg_score(str_38_col)

        print(f"  [{tname}] 53 no-ceros (row-major): '{str_53_row}' [QG={sc_53_row:.3f}]")
        print(f"  [{tname}] 53 no-ceros (col-major): '{str_53_col}' [QG={sc_53_col:.3f}]")
        print(f"  [{tname}] 38 ceros    (row-major): '{str_38_row}' [QG={sc_38_row:.3f}]")
        print(f"  [{tname}] 38 ceros    (col-major): '{str_38_col}' [QG={sc_38_col:.3f}]")

        for label, s, sc in [
            (f"{tname}_53_row", str_53_row, sc_53_row),
            (f"{tname}_53_col", str_53_col, sc_53_col),
            (f"{tname}_38_row", str_38_row, sc_38_row),
            (f"{tname}_38_col", str_38_col, sc_38_col),
        ]:
            cands.add(s)
            scored_strings.append((label, s, sc))

    # Cruce 1-a-1 con Fase 1 (53 letras)
    print("\n--- 1.2 Cruce 1-a-1 entre Fase 1 (53 chars) y Supervivientes de R_col ---")
    f1_nums = [ord(c) - 97 for c in F1]

    for order_name, idx_list in [("row-major", idx_row_nz), ("col-major", idx_col_nz)]:
        d_53 = np.array([D7x13[r, c] for r, c in idx_list], dtype=int)
        r_53 = np.array([R_col[r, c] for r, c in idx_list], dtype=int)

        print(f"\n  Orden: {order_name}")
        print(f"  Valores originales dbbi d_53 (1..9): {d_53.tolist()[:16]}... (min={d_53.min()}, max={d_53.max()})")
        print(f"  Residuos R_col r_53 (-6..+7):         {r_53.tolist()[:16]}... (min={r_53.min()}, max={r_53.max()})")

        # Operaciones mod 26 con Fase 1
        # 1) F1 + r_53 mod 26 y F1 - r_53 mod 26
        s_f1_plus_r = "".join(chr(97 + (f1_nums[i] + r_53[i]) % 26) for i in range(53))
        s_f1_minus_r = "".join(chr(97 + (f1_nums[i] - r_53[i]) % 26) for i in range(53))
        sc_pr = qg_score(s_f1_plus_r)
        sc_mr = qg_score(s_f1_minus_r)
        print(f"    F1 + r_53 (mod 26): '{s_f1_plus_r}' [QG={sc_pr:.3f}]")
        print(f"    F1 - r_53 (mod 26): '{s_f1_minus_r}' [QG={sc_mr:.3f}]")

        # 2) F1 + d_53 (1..9 y 0..8) mod 26 y F1 - d_53
        s_f1_plus_d19 = "".join(chr(97 + (f1_nums[i] + d_53[i]) % 26) for i in range(53))
        s_f1_minus_d19 = "".join(chr(97 + (f1_nums[i] - d_53[i]) % 26) for i in range(53))
        s_f1_plus_d08 = "".join(chr(97 + (f1_nums[i] + (d_53[i] - 1)) % 26) for i in range(53))
        s_f1_minus_d08 = "".join(chr(97 + (f1_nums[i] - (d_53[i] - 1)) % 26) for i in range(53))
        s_beaufort_d = "".join(chr(97 + (d_53[i] - f1_nums[i]) % 26) for i in range(53))

        for label, s in [
            (f"F1+r53_{order_name}", s_f1_plus_r),
            (f"F1-r53_{order_name}", s_f1_minus_r),
            (f"F1+d19_{order_name}", s_f1_plus_d19),
            (f"F1-d19_{order_name}", s_f1_minus_d19),
            (f"F1+d08_{order_name}", s_f1_plus_d08),
            (f"F1-d08_{order_name}", s_f1_minus_d08),
            (f"Beaufort_d_{order_name}", s_beaufort_d),
        ]:
            sc = qg_score(s)
            cands.add(s)
            scored_strings.append((label, s, sc))

        # Cruce con M91 y S91_A en las 53 posiciones
        m91_mat = np.array(list(M91)).reshape(7, 13)
        s91_mat = np.array(list(S91_A)).reshape(7, 13)
        m91_53 = [ord(m91_mat[r, c]) - 97 for r, c in idx_list]
        s91_53 = [ord(s91_mat[r, c]) - 97 for r, c in idx_list]

        s_f1_plus_m91 = "".join(chr(97 + (f1_nums[i] + m91_53[i]) % 26) for i in range(53))
        s_f1_minus_m91 = "".join(chr(97 + (f1_nums[i] - m91_53[i]) % 26) for i in range(53))
        s_f1_plus_s91 = "".join(chr(97 + (f1_nums[i] + s91_53[i]) % 26) for i in range(53))
        s_f1_minus_s91 = "".join(chr(97 + (f1_nums[i] - s91_53[i]) % 26) for i in range(53))

        for label, s in [
            (f"F1+M91_{order_name}", s_f1_plus_m91),
            (f"F1-M91_{order_name}", s_f1_minus_m91),
            (f"F1+S91_{order_name}", s_f1_plus_s91),
            (f"F1-S91_{order_name}", s_f1_minus_s91),
        ]:
            sc = qg_score(s)
            cands.add(s)
            scored_strings.append((label, s, sc))

        # 3) Filtros sobre F1 según signo, paridad y primalidad de r_53
        f1_pos = "".join(F1[i] for i in range(53) if r_53[i] > 0)
        f1_neg = "".join(F1[i] for i in range(53) if r_53[i] < 0)
        f1_even = "".join(F1[i] for i in range(53) if r_53[i] % 2 == 0)
        f1_odd = "".join(F1[i] for i in range(53) if r_53[i] % 2 != 0)
        f1_primes = "".join(F1[i] for i in range(53) if abs(r_53[i]) in (2, 3, 5, 7))

        print(f"    F1 filtrado r > 0 ({len(f1_pos)} chars): '{f1_pos}' [QG={qg_score(f1_pos):.3f}]")
        print(f"    F1 filtrado r < 0 ({len(f1_neg)} chars): '{f1_neg}' [QG={qg_score(f1_neg):.3f}]")
        print(f"    F1 filtrado |r| primo ({len(f1_primes)} chars): '{f1_primes}' [QG={qg_score(f1_primes):.3f}]")

        for label, s in [
            (f"F1_pos_{order_name}", f1_pos),
            (f"F1_neg_{order_name}", f1_neg),
            (f"F1_even_{order_name}", f1_even),
            (f"F1_odd_{order_name}", f1_odd),
            (f"F1_primes_{order_name}", f1_primes),
        ]:
            sc = qg_score(s)
            cands.add(s)
            scored_strings.append((label, s, sc))

        # 4) Permutaciones de F1 por argsort de r_53 y d_53
        order_by_r = np.argsort(r_53)
        order_by_d = np.argsort(d_53)
        f1_sort_r = "".join(F1[i] for i in order_by_r)
        f1_sort_d = "".join(F1[i] for i in order_by_d)
        print(f"    F1 ordenado por r_53: '{f1_sort_r}' [QG={qg_score(f1_sort_r):.3f}]")
        print(f"    F1 ordenado por d_53: '{f1_sort_d}' [QG={qg_score(f1_sort_d):.3f}]")
        cands.add(f1_sort_r)
        cands.add(f1_sort_d)
        scored_strings.append((f"F1_sort_r_{order_name}", f1_sort_r, qg_score(f1_sort_r)))
        scored_strings.append((f"F1_sort_d_{order_name}", f1_sort_d, qg_score(f1_sort_d)))

    return scored_strings


def sec2_row_subtractions(cands: set[str]) -> None:
    print("\n" + "=" * 80)
    print("=== [2] RESTA DE CADA FILA R_i COMO VECTOR BASE Y ANALISIS FILA 0 vs m_col ===")
    print("=" * 80)

    d19 = np.array([ord(c) - 96 for c in DBBI], dtype=int)
    D7x13 = d19.reshape(7, 13)
    col_modes = np.array([Counter(D7x13[:, c]).most_common(1)[0][0] for c in range(13)], dtype=int)

    # 2.1 Resta de cada fila i de D7x13
    print("\n--- 2.1 Resta D7x13 - D7x13[i] para cada fila i in 0..6 ---")
    for i in range(7):
        R_i = D7x13 - D7x13[i : i + 1, :]
        # Ceros fuera de la fila i (la fila i trivialmente tiene 13 ceros)
        mask_outside = np.ones((7, 13), dtype=bool)
        mask_outside[i, :] = False
        zeros_outside = int((R_i[mask_outside] == 0).sum())
        nonzeros_outside = int((R_i[mask_outside] != 0).sum())

        zero_coords = [(r, c) for r in range(7) if r != i for c in range(13) if R_i[r, c] == 0]
        nonzero_coords = [(r, c) for r in range(7) if r != i for c in range(13) if R_i[r, c] != 0]

        str_z_dbbi = "".join(DBBI[r * 13 + c] for r, c in zero_coords)
        str_z_m91 = "".join(M91[r * 13 + c] for r, c in zero_coords)
        str_nz_dbbi = "".join(DBBI[r * 13 + c] for r, c in nonzero_coords)

        print(f"  Fila {i} base: {D7x13[i].tolist()} ('{''.join(chr(96+x) for x in D7x13[i])}')")
        print(f"    Ceros fuera de fila {i}: {zeros_outside}/78 | No-ceros: {nonzeros_outside}/78")
        print(f"    Celdas anuladas en dbbi: '{str_z_dbbi}' | en M91: '{str_z_m91}'")

        cands.add(str_z_dbbi)
        cands.add(str_z_m91)
        cands.add(str_nz_dbbi)

    # 2.2 Comparación Fila 0 vs m_col
    print("\n--- 2.2 Comparación Detallada: Fila 0 vs m_col ---")
    row0 = D7x13[0]
    delta_r0_mcol = row0 - col_modes
    print(f"  Fila 0 dbbi:      {row0.tolist()} ('{''.join(chr(96+x) for x in row0)}')")
    print(f"  Modas col m_col:  {col_modes.tolist()} ('{''.join(chr(96+x) for x in col_modes)}')")
    print(f"  Delta (R0 - m):   {delta_r0_mcol.tolist()}")

    diff_cols = [c for c in range(13) if delta_r0_mcol[c] != 0]
    same_cols = [c for c in range(13) if delta_r0_mcol[c] == 0]
    print(f"  Columnas idénticas ({len(same_cols)}): {same_cols}")
    print(f"  Columnas que difieren ({len(diff_cols)}): {diff_cols}")
    print(f"  Valores en columnas diferentes: R0={[row0[c] for c in diff_cols]} vs m={[col_modes[c] for c in diff_cols]}")
    delta_diff = [delta_r0_mcol[c] for c in diff_cols]
    print(f"  Diferencias exactas en C00, C01, C02, C03, C07: {delta_diff}")
    cands.add("".join(str(abs(x)) for x in delta_diff))
    cands.add("".join(chr(97 + (x % 26)) for x in delta_diff))


def sec3_det86_algebraic_invariants(cands: set[str]) -> None:
    print("\n" + "=" * 80)
    print("=== [3] EXPLOTACION DEL INVARIANTE det(GENESIS_14X14) = -86 Y TRACE = 7 ===")
    print("=" * 80)

    det_g = round(float(np.linalg.det(GENESIS_14X14.astype(float))))
    tr_g = int(np.trace(GENESIS_14X14))
    print(f"GENESIS_14X14: det = {det_g}, trace = {tr_g}")
    assert det_g == -86, f"det esperado -86, obtenido {det_g}"
    assert tr_g == 7, f"trace esperado 7, obtenido {tr_g}"

    # Conteo de Yin-Yang en el tablero
    total_ones = int(GENESIS_14X14.sum())
    total_zeros = int(GENESIS_14X14.size - total_ones)
    print(f"Conteo celdas en GENESIS_14X14: unos = {total_ones}, ceros = {total_zeros}")

    # 3.1 Matriz adjunta / cofactores
    inv_g = np.linalg.inv(GENESIS_14X14.astype(float))
    adj_g = np.round(det_g * inv_g).astype(np.int64)

    tr_adj = int(np.trace(adj_g))
    print(f"\nMatriz Adjunta adj(G) 14x14: traza = {tr_adj}, min = {adj_g.min()}, max = {adj_g.max()}")

    # Reducciones de adj(G)
    adj_m2 = (adj_g % 2).tolist()
    adj_m9 = (adj_g % 9).tolist()
    adj_m10 = (adj_g % 10).tolist()
    adj_m26 = (adj_g % 26).tolist()

    r_sum_adj26 = "".join(chr(97 + int(x) % 26) for x in adj_g.sum(axis=1))
    c_sum_adj26 = "".join(chr(97 + int(x) % 26) for x in adj_g.sum(axis=0))
    diag_adj26 = "".join(chr(97 + int(x) % 26) for x in np.diagonal(adj_g))
    print(f"  adj(G) sum(axis=1) mod 26: '{r_sum_adj26}' [QG={qg_score(r_sum_adj26):.3f}]")
    print(f"  adj(G) sum(axis=0) mod 26: '{c_sum_adj26}' [QG={qg_score(c_sum_adj26):.3f}]")
    print(f"  adj(G) diagonal    mod 26: '{diag_adj26}' [QG={qg_score(diag_adj26):.3f}]")

    cands.add(r_sum_adj26)
    cands.add(c_sum_adj26)
    cands.add(diag_adj26)

    # 3.2 Submatrices de GENESIS_14X14 (4 cuadrantes 7x7)
    print("\n--- 3.2 Submatrices 7x7 de GENESIS_14X14 ---")
    Q1 = GENESIS_14X14[:7, :7]
    Q2 = GENESIS_14X14[:7, 7:]
    Q3 = GENESIS_14X14[7:, :7]
    Q4 = GENESIS_14X14[7:, 7:]

    for qname, Q in [("Q1 (NW)", Q1), ("Q2 (NE)", Q2), ("Q3 (SW)", Q3), ("Q4 (SE)", Q4)]:
        det_q = round(float(np.linalg.det(Q.astype(float))))
        tr_q = int(np.trace(Q))
        ones_q = int(Q.sum())
        print(f"  {qname}: det = {det_q:+4d}, trace = {tr_q}, unos = {ones_q}/49")
        cands.add(str(det_q))

    # Submatriz de las 49 celdas (r - c) % 4 == 3
    coords_mod4 = [(r, c) for r in range(14) for c in range(14) if (r - c) % 4 == 3]
    print(f"  Celdas con (r - c) % 4 == 3: {len(coords_mod4)} celdas encontradas")

    # 3.3 Variantes de 'yinyang' en la Receta Cósmica
    print("\n--- 3.3 Variantes YinYang inspiradas en det(G)=-86 y trace=7 ---")
    yy_variants = [
        "-86", "86", "-8686", "8686", "7", "-867", "7-86", "867", "786",
        r_sum_adj26, c_sum_adj26, diag_adj26
    ]
    for yy in yy_variants:
        rec_cand = f"479484matrixsumlistciaobellao{yy}"
        cands.add(yy)
        cands.add(rec_cand)
        cands.add(f"{yy}479484matrixsumlistciaobellao")


def sec4_eval_oracle(cands: set[str]) -> int:
    print("\n" + "=" * 80)
    print("=== [4] EVALUACION RIGUROSA EN ORACULO AES (gsmg_oracle) ===")
    print("=" * 80)

    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]

    pws: set[bytes] = set()
    for c in cands:
        if not c or len(c) > 200:
            continue
        b = c.encode("utf-8", errors="ignore")
        pws.add(b)
        pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    print(f"Total passphrases únicas generadas: {len(pws)}")
    print(f"Total evaluaciones criptográficas: {len(pws) * len(cts) * 2} (3 CTs x 2 KDFs)")

    hits = 0
    t_start = time.time()
    for pw in sorted(pws):
        for cname, ct in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if res:
                    hits += 1
                    print(f"\n  [¡¡ORACLE HIT!!] {cname} | KDF={md} | pw={pw[:48]}...")
                    print(f"    Racha imprimible: {res.get('racha', 0)}")
                    print(f"    Resultado: {res}")

    print(f"\nEvaluación en Oráculo completada en {time.time() - t_start:.2f}s | Hits encontrados: {hits}")
    return hits


def main() -> None:
    t0 = time.time()
    print("Hola jahm1997!")
    run_controls()

    cands: set[str] = set()
    scored = sec1_53_nonzeros_vs_fase1(cands)
    sec2_row_subtractions(cands)
    sec3_det86_algebraic_invariants(cands)

    # Mostrar ranking de mejores candidatos por Quadgrams
    scored.sort(key=lambda x: x[2], reverse=True)
    print("\n" + "=" * 80)
    print("=== TOP 15 CADENAS GENERADAS EN EXP 570 POR SCORE DE QUADGRAMAS ===")
    print("=" * 80)
    for rank, (label, s, sc) in enumerate(scored[:15], start=1):
        print(f"  #{rank:02d}: {s} (QG={sc:.3f}, len={len(s)}) <- {label}")

    hits = sec4_eval_oracle(cands)

    print("\n" + "=" * 80)
    print(f"EXP 570 COMPLETADO CON EXITO en {time.time() - t0:.2f}s (Hits={hits})")
    print("=" * 80)


if __name__ == "__main__":
    main()
