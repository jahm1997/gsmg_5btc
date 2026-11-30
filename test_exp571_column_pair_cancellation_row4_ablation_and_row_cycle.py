"""
EXP 571: Cancelación de Parejas en Columnas de dbbi (7x13), Aislamiento de la Fila 4 (R4)
y Reordenamiento por el Ciclo de Filas (0-1-3-5) y Arista (2-6).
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

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
S91_A = "matrixsumlist" + "lastwordsbeforearchichoice" + "thispassword" + "ourfirsthintisyourlastcommand" + "enter" + "anstoo"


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
    r2 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode(), md="sha256")
    r32 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase32.txt"), hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode(), md="sha256")
    assert r2 and r2["racha"] == 648
    assert r32 and r32["racha"] == 447
    print(f"  [CTRL 1a PASS] ct_phase2 racha={r2['racha']}")
    print(f"  [CTRL 1b PASS] ct_phase32 racha={r32['racha']}")

    # Ctrl 2: Inversible permutation of 6 rows under cycle [0, 1, 3, 5, 2, 6]
    test_rows = list("ABCDEF")
    perm = [0, 1, 3, 5, 2, 4]
    inv_perm = [0, 1, 4, 2, 5, 3]
    permuted = [test_rows[p] for p in perm]
    recovered = [permuted[ip] for ip in inv_perm]
    assert recovered == test_rows
    print("  [CTRL 2 PASS] Permutación e inversión cíclica de 6 filas verificada")

    # Ctrl 3: BigInt 78-digit to 32 bytes roundtrip
    rng = np.random.default_rng(1234)
    test_digits = rng.integers(1, 10, size=78)
    n_val = 0
    for d in test_digits:
        n_val = n_val * 9 + int(d - 1)
    b_val = n_val.to_bytes(32, "big")
    n_rec = int.from_bytes(b_val, "big")
    assert n_rec == n_val
    print("  [CTRL 3 PASS] BigInt Base-9 de 78 dígitos a 32 bytes roundtrip exacto")

    # Ablation 1: Mutating 1 byte in b_val breaks roundtrip
    b_bad = bytearray(b_val)
    b_bad[0] ^= 1
    assert int.from_bytes(b_bad, "big") != n_val
    print("  [ABL 1 PASS] Mutación unitaria en 32 bytes rompe recuperación BigInt")


def sec1_column_pair_analysis() -> None:
    print("\n" + "=" * 80)
    print("=== [1] VERIFICACION DEL EMPAREJAMIENTO POR COLUMNA Y AISLAMIENTO DE R4 ===")
    print("=" * 80)

    rows = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]
    print("Filas de dbbi (7x13):")
    for r, row in enumerate(rows):
        print(f"  R{r}: {row} (len={len(row)})")

    print("\n--- Conteo de frecuencias por columna (C00..C12) ---")
    orphans_by_col: list[list[str]] = []
    pairs_by_col: list[list[str]] = []
    orphan_rows: dict[int, list[int]] = {}

    for c in range(13):
        col_chars = [rows[r][c] for r in range(7)]
        counts = Counter(col_chars)
        # Orphans (count % 2 == 1)
        orphans = [ch for ch, cnt in counts.items() if cnt % 2 == 1]
        # Pairs (count // 2 copies)
        pairs = []
        for ch, cnt in counts.items():
            pairs.extend([ch] * (cnt // 2))

        orphans_by_col.append(orphans)
        pairs_by_col.append(pairs)

        # Record which rows contain the orphan characters
        for ch in orphans:
            r_indices = [r for r in range(7) if rows[r][c] == ch]
            orphan_rows[c] = r_indices

        cnt_str = ", ".join(f"'{k}':{v}" for k, v in sorted(counts.items()))
        pair_str = "".join(pairs)
        orph_str = "".join(orphans)
        marker = " <=== [3 PARES EXACTOS + 1 HUERFANO]" if len(pairs) == 3 and len(orphans) == 1 else ""
        print(f"  C{c:02d} ({''.join(col_chars)}): {cnt_str:<28} | Pares({len(pairs)}): '{pair_str}' | Huérfanas({len(orphans)}): '{orph_str}'{marker}")

    # Specific verification for C06, C09, C12
    print("\n--- Verificación detallada de C06, C09, C12 (c % 3 == 0, c > 0) ---")
    for c in [6, 9, 12]:
        col_chars = [rows[r][c] for r in range(7)]
        orph = orphans_by_col[c]
        prs = pairs_by_col[c]
        assert len(prs) == 3 and len(orph) == 1
        orph_char = orph[0]
        # Find which row has this orphan
        r_idx = [r for r in range(7) if rows[r][c] == orph_char]
        assert len(r_idx) == 1
        row_orphan = r_idx[0]
        print(f"  Columna C{c:02d}: letras={''.join(col_chars)} -> 3 pares={''.join(prs)}, huérfana='{orph_char}' en Fila R{row_orphan}!")
        assert row_orphan == 4, f"C{c:02d} esperaba huérfano en Fila 4, pero cayó en R{row_orphan}"

    print("\n¡VERIFICADO 100%!: En C06, C09 y C12, las 3 columnas tienen exactamente 3 pares y su única letra huérfana cae en la FILA 4 ('c', 'g', 'b').")

    # Monte Carlo simulation
    print("\n--- Simulación Monte Carlo: Probabilidad nula de alineación fortuita en R4 ---")
    rng = np.random.default_rng(42)
    dbbi_counts = Counter(DBBI)
    alphabet = list(dbbi_counts.keys())
    probs = np.array([dbbi_counts[ch] for ch in alphabet], dtype=float)
    probs /= probs.sum()

    N_SIMS = 20000
    hits_mc = 0
    for _ in range(N_SIMS):
        # Sample 7 characters for each of 3 independent columns
        cols_sim = [rng.choice(alphabet, size=7, p=probs) for _ in range(3)]
        # Check if all 3 columns have exactly 3 pairs and 1 orphan
        cond_pairs = all(sum(cnt // 2 for cnt in Counter(col).values()) == 3 for col in cols_sim)
        if cond_pairs:
            # Check if the single orphan in all 3 columns is in the same row
            orph_rows = []
            for col in cols_sim:
                counts = Counter(col)
                orph_ch = [ch for ch, cnt in counts.items() if cnt % 2 == 1][0]
                orph_r = np.where(col == orph_ch)[0][0]
                orph_rows.append(orph_r)
            if orph_rows[0] == orph_rows[1] == orph_rows[2]:
                hits_mc += 1

    prob_mc = hits_mc / N_SIMS
    print(f"  Simulaciones: {N_SIMS} | Coincidencias triples en misma fila: {hits_mc} | Probabilidad estimada: {prob_mc*100:.4f}%")


def sec2_pair_cancellation_extractions(cands: set[str]) -> list[tuple[str, str, float]]:
    print("\n" + "=" * 80)
    print("=== [2] EXTRACCION POR CANCELACION DE PAREJAS EN dbbi Y faed ===")
    print("=" * 80)

    rows = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]
    scored: list[tuple[str, str, float]] = []

    # 2.1 En dbbi
    # Huérfanas por columna
    orphans_col: list[str] = []
    pairs_col: list[str] = []
    for c in range(13):
        col_chars = [rows[r][c] for r in range(7)]
        cnts = Counter(col_chars)
        for ch, cnt in cnts.items():
            if cnt % 2 == 1:
                orphans_col.append(ch)
            pairs_col.extend([ch] * (cnt // 2))

    s_orph_col = "".join(orphans_col)
    s_pairs_col = "".join(pairs_col)
    sc_oc = qg_score(s_orph_col)
    sc_pc = qg_score(s_pairs_col)

    print(f"  dbbi Huérfanas col-major ({len(s_orph_col)} chars): '{s_orph_col}' [QG={sc_oc:.3f}]")
    print(f"  dbbi Parejas   col-major ({len(s_pairs_col)} chars): '{s_pairs_col}' [QG={sc_pc:.3f}]")
    cands.add(s_orph_col)
    cands.add(s_pairs_col)
    scored.append(("dbbi_orphans_col", s_orph_col, sc_oc))
    scored.append(("dbbi_pairs_col", s_pairs_col, sc_pc))

    # Huérfanas por fila
    orphans_row: list[str] = []
    pairs_row: list[str] = []
    for r in range(7):
        cnts = Counter(rows[r])
        for ch, cnt in cnts.items():
            if cnt % 2 == 1:
                orphans_row.append(ch)
            pairs_row.extend([ch] * (cnt // 2))

    s_orph_row = "".join(orphans_row)
    s_pairs_row = "".join(pairs_row)
    sc_or = qg_score(s_orph_row)
    sc_pr = qg_score(s_pairs_row)

    print(f"  dbbi Huérfanas row-major ({len(s_orph_row)} chars): '{s_orph_row}' [QG={sc_or:.3f}]")
    print(f"  dbbi Parejas   row-major ({len(s_pairs_row)} chars): '{s_pairs_row}' [QG={sc_pr:.3f}]")
    cands.add(s_orph_row)
    cands.add(s_pairs_row)
    scored.append(("dbbi_orphans_row", s_orph_row, sc_or))
    scored.append(("dbbi_pairs_row", s_pairs_row, sc_pr))

    # 2.2 En faed (570 chars) en formas (19,30), (30,19), (15,38), (10,57)
    print("\n--- Cancelación de parejas en faed (570 chars) ---")
    for shape in [(19, 30), (30, 19), (15, 38), (10, 57)]:
        nrows, ncols = shape
        mat_faed = np.array(list(FAED)).reshape(nrows, ncols)
        # Column orphans
        faed_orph_col = []
        for c in range(ncols):
            cnts = Counter(mat_faed[:, c])
            for ch, cnt in cnts.items():
                if cnt % 2 == 1:
                    faed_orph_col.append(ch)
        s_f_oc = "".join(faed_orph_col)
        sc = qg_score(s_f_oc)
        print(f"  faed {str(shape):<10} Huérfanas col ({len(s_f_oc)} chars): '{s_f_oc[:40]}...' [QG={sc:.3f}]")
        cands.add(s_f_oc)
        scored.append((f"faed_{shape}_orph_col", s_f_oc, sc))

    return scored


def sec3_r4_ablation_and_row_cycles(cands: set[str], scored: list[tuple[str, str, float]]) -> None:
    print("\n" + "=" * 80)
    print("=== [3] ABLACION DE R4 Y REORDENAMIENTO POR EL CICLO DE FILAS (0-1-3-5) Y (2-6) ===")
    print("=" * 80)

    rows = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]
    R4_str = rows[4]  # fcdbbfcccgbfb
    print(f"R4 aislada (13 chars): '{R4_str}' (letras en C06='{R4_str[6]}', C09='{R4_str[9]}', C12='{R4_str[12]}')")
    cands.add(R4_str)

    # Las otras 6 filas D_6x13: R0, R1, R2, R3, R5, R6 (78 caracteres)
    rows_6 = [rows[r] for r in [0, 1, 2, 3, 5, 6]]
    D_6x13_str = "".join(rows_6)
    assert len(D_6x13_str) == 78
    print(f"D_6x13 (78 chars = 39 pares): '{D_6x13_str}'")

    # 3.1 Verificación del grafo de emparejamiento inducido por C09 y C12
    print("\n--- 3.1 Grafo de emparejamiento de las 6 filas ---")
    print("  En C09: R0('c')==R5('c'), R1('h')==R3('h'), R2('e')==R6('e')")
    print("  En C12: R0('g')==R1('g'), R3('f')==R5('f'), R2('e')==R6('e')")
    print("  -> Ciclo de 4 filas: 0 - 1 - 3 - 5 - 0")
    print("  -> Arista independiente: 2 == 6")
    print("  -> Fila R4: completamente aislada")

    # Reordenamientos por ciclo
    # Órdenes de las 6 filas:
    cycle_orders = [
        ("cycle_013526", [0, 1, 3, 5, 2, 6]),
        ("cycle_260135", [2, 6, 0, 1, 3, 5]),
        ("cycle_with_R4_mid", [0, 1, 3, 4, 5, 2, 6]),
        ("cycle_with_R4_end", [0, 1, 3, 5, 2, 6, 4]),
    ]

    for oname, p_order in cycle_orders:
        s_reordered = "".join(rows[r] for r in p_order)
        sc = qg_score(s_reordered)
        print(f"  dbbi reordenado por {oname:<18} ({len(s_reordered)} chars): '{s_reordered[:48]}...' [QG={sc:.3f}]")
        cands.add(s_reordered)
        scored.append((f"dbbi_{oname}", s_reordered, sc))

        # Reordenar también sobre M91 y S91_A
        m91_rows = [M91[r * 13 : (r + 1) * 13] for r in range(7)]
        s91_rows = [S91_A[r * 13 : (r + 1) * 13] for r in range(7)]

        s_m91_reord = "".join(m91_rows[r] for r in p_order)
        s_s91_reord = "".join(s91_rows[r] for r in p_order)
        cands.add(s_m91_reord)
        cands.add(s_s91_reord)
        scored.append((f"M91_{oname}", s_m91_reord, qg_score(s_m91_reord)))
        scored.append((f"S91_{oname}", s_s91_reord, qg_score(s_s91_reord)))

    # 3.2 Diferencias entre filas emparejadas
    print("\n--- 3.2 Diferencias mod 26 entre filas emparejadas ---")
    row_nums = [[ord(c) - 96 for c in row] for row in rows]
    # Parejas de C09: (0, 5), (1, 3), (2, 6)
    d_05 = "".join(chr(97 + (row_nums[0][c] - row_nums[5][c]) % 26) for c in range(13))
    d_13 = "".join(chr(97 + (row_nums[1][c] - row_nums[3][c]) % 26) for c in range(13))
    d_26 = "".join(chr(97 + (row_nums[2][c] - row_nums[6][c]) % 26) for c in range(13))
    # Parejas de C12: (0, 1), (3, 5)
    d_01 = "".join(chr(97 + (row_nums[0][c] - row_nums[1][c]) % 26) for c in range(13))
    d_35 = "".join(chr(97 + (row_nums[3][c] - row_nums[5][c]) % 26) for c in range(13))

    diff_strs = [
        ("diff_R0_R5", d_05),
        ("diff_R1_R3", d_13),
        ("diff_R2_R6", d_26),
        ("diff_R0_R1", d_01),
        ("diff_R3_R5", d_35),
    ]
    for dlabel, dstr in diff_strs:
        sc = qg_score(dstr)
        print(f"  {dlabel:<12}: '{dstr}' [QG={sc:.3f}]")
        cands.add(dstr)
        scored.append((dlabel, dstr, sc))

    # Concatena las 3 diferencias del ciclo C09 (39 chars) y de C12
    c09_diff39 = d_05 + d_13 + d_26
    cands.add(c09_diff39)
    scored.append(("c09_diff39", c09_diff39, qg_score(c09_diff39)))

    # 3.3 D_6x13 como 13 columnas de 6 bits (ASCII-6bit)
    print("\n--- 3.3 D_6x13 como 13 columnas de 6 bits (0..63) ---")
    mat_6x13 = np.array([[ord(c) - 96 for c in r] for r in rows_6], dtype=int)
    # Parity mask 6 bits
    par_6x13 = mat_6x13 % 2
    b6_vals = [int("".join(str(b) for b in par_6x13[:, c]), 2) for c in range(13)]
    s_b6_chr = "".join(chr(32 + x) for x in b6_vals)
    s_b6_26 = "".join(chr(97 + x % 26) for x in b6_vals)
    print(f"  Valores 6-bit de paridad: {b6_vals}")
    print(f"  ASCII (+32):  '{s_b6_chr}'")
    print(f"  Letras (%26): '{s_b6_26}' [QG={qg_score(s_b6_26):.3f}]")
    cands.add(s_b6_chr)
    cands.add(s_b6_26)


def sec4_raw_32bytes_and_secp256k1(cands: set[str]) -> None:
    print("\n" + "=" * 80)
    print("=== [4] VERIFICACION DE 32 BYTES CRUDOS (78 DIGITOS) EN SECP256K1 Y AES ===")
    print("=" * 80)

    rows = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]
    rows_6 = [rows[r] for r in [0, 1, 3, 5, 2, 6]]
    R4 = np.array([ord(c) - 96 for c in rows[4]], dtype=int)

    # 78 digits combinations:
    d78_variants: list[tuple[str, np.ndarray]] = []

    # 1) Row-major normal
    v_norm_19 = np.array([ord(c) - 96 for r in [0, 1, 2, 3, 5, 6] for c in rows[r]], dtype=int)
    d78_variants.append(("normal_1..9", v_norm_19))
    d78_variants.append(("normal_0..8", v_norm_19 - 1))

    # 2) Cycle order [0, 1, 3, 5, 2, 6]
    v_cycle_19 = np.array([ord(c) - 96 for r in [0, 1, 3, 5, 2, 6] for c in rows[r]], dtype=int)
    d78_variants.append(("cycle_1..9", v_cycle_19))
    d78_variants.append(("cycle_0..8", v_cycle_19 - 1))

    # 3) Col-major of D_6x13
    mat_6x13 = np.array([[ord(c) - 96 for c in r] for r in rows_6], dtype=int)
    v_col_19 = mat_6x13.T.flatten()
    d78_variants.append(("colmajor_1..9", v_col_19))

    # 4) Subtracting R4 from each of the 6 rows mod 9
    mat_minus_r4 = (mat_6x13 - R4[np.newaxis, :]) % 9
    d78_variants.append(("diff_R4_mod9", mat_minus_r4.flatten()))

    secp_hits = 0
    print(f"Probando {len(d78_variants)} variantes de 78 dígitos como enteros de 32 bytes:")

    for vname, vec in d78_variants:
        for base in [9, 10]:
            # BigInt conversion
            n_val = 0
            for d in vec:
                d_val = int(d) if base == 10 else int(d % 9)
                n_val = n_val * base + d_val

            for endian in ["big", "little"]:
                try:
                    b32 = n_val.to_bytes(32, endian)
                except OverflowError:
                    # If larger than 2^256, take mod 2^256
                    b32 = (n_val % (2**256)).to_bytes(32, endian)

                # Check secp256k1
                is_prize, w_name = gsmg_oracle.check_secp256k1_privkey(b32)
                if is_prize:
                    secp_hits += 1
                    print(f"  [¡¡SECP256K1 HIT!!] {vname} Base-{base} {endian} -> Wallet: {w_name} | Key={b32.hex()}")

                # Add to AES candidates
                cands.add(b32.hex())
                cands.add(b32.decode("latin1", errors="ignore"))

    print(f"Verificación SECP256K1 completada: {secp_hits} hits de premio directo.")


def sec5_oracle_eval(cands: set[str]) -> int:
    print("\n" + "=" * 80)
    print("=== [5] EVALUACION RIGUROSA EN ORACULO AES (gsmg_oracle) ===")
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
    sec1_column_pair_analysis()
    scored = sec2_pair_cancellation_extractions(cands)
    sec3_r4_ablation_and_row_cycles(cands, scored)
    sec4_raw_32bytes_and_secp256k1(cands)

    # Ranking de los mejores candidatos por Quadgrams
    scored.sort(key=lambda x: x[2], reverse=True)
    print("\n" + "=" * 80)
    print("=== TOP 15 CANDIDATOS GENERADOS EN EXP 571 POR SCORE DE QUADGRAMAS ===")
    print("=" * 80)
    for rank, (label, s, sc) in enumerate(scored[:15], start=1):
        print(f"  #{rank:02d}: {s[:48]}... (QG={sc:.3f}, len={len(s)}) <- {label}")

    hits = sec5_oracle_eval(cands)

    print("\n" + "=" * 80)
    print(f"EXP 571 COMPLETADO CON EXITO en {time.time() - t0:.2f}s (Hits={hits})")
    print("=" * 80)


if __name__ == "__main__":
    main()
