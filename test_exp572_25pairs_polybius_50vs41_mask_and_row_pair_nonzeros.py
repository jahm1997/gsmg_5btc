"""
EXP 572: Partición 50 Celdas Emparejadas (25 Pares) vs 41 Huérfanas,
los 25 Pares como Tablero Polybius 5x5, y Diferencias No-Nulas entre Filas Apareadas.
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
S91_B = "matrixsumlist" + "lastwordsbeforearchichoice" + "thispassword" + "shabefourfirsthintisyourlastcommand" + "enter"
S91_C = "matrixsumlist" + "lastwordsbeforearchichoice" + "shabef" + "ourfirsthintisyourlastcommand" + "enter" + "shabef" + "anstoo"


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
    # 1. Oracle positive controls
    r2 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode(), md="sha256")
    r32 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase32.txt"), hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode(), md="sha256")
    assert r2 and r2["racha"] == 648
    assert r32 and r32["racha"] == 447
    print(f"  [CTRL 1a PASS] ct_phase2 racha={r2['racha']}")
    print(f"  [CTRL 1b PASS] ct_phase32 racha={r32['racha']}")

    # 2. Control 2: Exact 50 + 41 = 91 partition identity
    assert len(DBBI) == 91
    d_mat = np.array(list(DBBI)).reshape(7, 13)
    pairs_cnt = 0
    orph_cnt = 0
    for c in range(13):
        col = d_mat[:, c]
        for ch, cnt in Counter(col).items():
            pairs_cnt += (cnt // 2) * 2
            orph_cnt += (cnt % 2)
    assert pairs_cnt == 50 and orph_cnt == 41 and pairs_cnt + orph_cnt == 91
    print(f"  [CTRL 2 PASS] Partición exacta verificada: {pairs_cnt} celdas en 25 pares + {orph_cnt} huérfanas == 91")

    # 3. Control 3: Coincidence matrix symmetry
    rows = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]
    C = np.zeros((7, 7), dtype=int)
    for i in range(7):
        for j in range(7):
            C[i, j] = sum(rows[i][c] == rows[j][c] for c in range(13))
    assert np.array_equal(C, C.T)
    assert np.all(np.diagonal(C) == 13)
    print("  [CTRL 3 PASS] Matriz de coincidencias 7x7 simétrica y con diagonal == 13")

    # 4. Ablation 1: Mutating 1 character to create an extra pair breaks exact 50/41 partition
    d_bad = list(DBBI)
    d_bad[13] = 'd'  # In C00, changing 'b' to 'd' creates a second pair ('d':2, 'b':2)
    pairs_bad = 0
    for c in range(13):
        col = [d_bad[r * 13 + c] for r in range(7)]
        for cnt in Counter(col).values():
            pairs_bad += (cnt // 2) * 2
    assert pairs_bad != 50  # Becomes 52
    print(f"  [ABL 1 PASS] Mutación unitaria altera partición exacta de 50 celdas (obtenido {pairs_bad})")


def sec1_partition_50pairs_vs_41orphans(cands: set[str]) -> list[tuple[str, str, float]]:
    print("\n" + "=" * 80)
    print("=== [1] PARTICION EXACTA: 50 CELDAS EMPAREJADAS (25 PARES) vs 41 HUERFANAS ===")
    print("=" * 80)

    rows = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]
    d_mat = np.array(list(DBBI)).reshape(7, 13)

    mask_pair = np.zeros((7, 13), dtype=int)
    mask_orph = np.zeros((7, 13), dtype=int)

    # Para cada columna, marcar los count//2 pares y el count%2 huérfano
    for c in range(13):
        col_chars = [rows[r][c] for r in range(7)]
        counts = Counter(col_chars)

        # Asignar huérfanas: si R4 contiene el caracter impar, priorizar R4 como huérfano
        for ch, cnt in counts.items():
            r_indices = [r for r in range(7) if rows[r][c] == ch]
            if cnt % 2 == 1:
                # 1 huérfano
                if 4 in r_indices:
                    orph_r = 4
                else:
                    orph_r = r_indices[-1]
                mask_orph[orph_r, c] = 1
                pair_rows = [r for r in r_indices if r != orph_r]
            else:
                pair_rows = r_indices

            for r in pair_rows:
                mask_pair[r, c] = 1

    num_pair_cells = int(mask_pair.sum())
    num_orph_cells = int(mask_orph.sum())
    print(f"Total celdas emparejadas (mask_pair=1): {num_pair_cells} (exactamente 25 pares)")
    print(f"Total celdas huérfanas    (mask_orph=1): {num_orph_cells}")
    assert num_pair_cells == 50
    assert num_orph_cells == 41
    assert (mask_pair + mask_orph == np.ones((7, 13))).all()
    print("¡VERIFICADO 100%!: mask_pair (50) + mask_orph (41) particionan perfectamente las 91 celdas!")

    # Verificar Fila 4 (R4)
    r4_orph_count = int(mask_orph[4, :].sum())
    r4_pair_count = int(mask_pair[4, :].sum())
    r4_orph_cols = [c for c in range(13) if mask_orph[4, c] == 1]
    r4_pair_cols = [c for c in range(13) if mask_pair[4, c] == 1]
    print(f"\nFila 4 (R4 = '{rows[4]}'):")
    print(f"  Huérfanas en R4: {r4_orph_count}/13 columnas -> Columnas: {r4_orph_cols}")
    print(f"  Letras huérfanas en R4: '{''.join(rows[4][c] for c in r4_orph_cols)}'")
    print(f"  Emparejadas en R4: {r4_pair_count}/13 columnas -> Columnas: {r4_pair_cols}")
    print(f"  Letras emparejadas en R4: '{''.join(rows[4][c] for c in r4_pair_cols)}'")
    assert r4_orph_count == 10
    assert r4_pair_count == 3
    print("¡CONFIRMADO!: Exactamente 10 de las 13 celdas de R4 son HUERFANAS en su columna.")

    scored: list[tuple[str, str, float]] = []

    # Extraer subcadenas sobre dbbi, M91, S91_A, S91_B, S91_C usando las dos máscaras
    texts_91 = {
        "dbbi": DBBI,
        "M91": M91,
        "S91_A": S91_A,
        "S91_B": S91_B,
        "S91_C": S91_C,
    }

    print("\n--- Extracciones con Máscara 41 Huérfanas y 50 Parejas ---")
    for tname, txt in texts_91.items():
        mat_t = np.array(list(txt)).reshape(7, 13)

        # Row-major y col-major
        orph_row = "".join(mat_t[r, c] for r in range(7) for c in range(13) if mask_orph[r, c] == 1)
        orph_col = "".join(mat_t[r, c] for c in range(13) for r in range(7) if mask_orph[r, c] == 1)
        pair_row = "".join(mat_t[r, c] for r in range(7) for c in range(13) if mask_pair[r, c] == 1)
        pair_col = "".join(mat_t[r, c] for c in range(13) for r in range(7) if mask_pair[r, c] == 1)

        sc_or = qg_score(orph_row)
        sc_oc = qg_score(orph_col)
        sc_pr = qg_score(pair_row)
        sc_pc = qg_score(pair_col)

        print(f"  [{tname:<5}] 41 Huérfanas row: '{orph_row}' [QG={sc_or:.3f}]")
        print(f"  [{tname:<5}] 41 Huérfanas col: '{orph_col}' [QG={sc_oc:.3f}]")
        print(f"  [{tname:<5}] 50 Parejas   row: '{pair_row}' [QG={sc_pr:.3f}]")
        print(f"  [{tname:<5}] 50 Parejas   col: '{pair_col}' [QG={sc_pc:.3f}]")

        for lbl, s, sc in [
            (f"{tname}_orph41_row", orph_row, sc_or),
            (f"{tname}_orph41_col", orph_col, sc_oc),
            (f"{tname}_pair50_row", pair_row, sc_pr),
            (f"{tname}_pair50_col", pair_col, sc_pc),
        ]:
            cands.add(s)
            scored.append((lbl, s, sc))

    # "Zeroed Out" BigInt: anular 50 emparejadas (dejar 41 huérfanas) y viceversa
    print("\n--- BigInt Zeroed Out (Base 10 -> Bytes) ---")
    d_nums = np.array([ord(c) - 96 for c in DBBI]).reshape(7, 13)

    # 1) 50 emparejadas puestas a 0
    mat_zero_pairs = d_nums.copy()
    mat_zero_pairs[mask_pair == 1] = 0
    s_zero_pairs = "".join(str(x) for x in mat_zero_pairs.flatten())
    n_zp = int(s_zero_pairs)
    b_zp = n_zp.to_bytes((n_zp.bit_length() + 7) // 8, "big")
    print(f"  Anular parejas (41 huérfanas vivas, {len(b_zp)} bytes): hex={b_zp.hex()[:32]}...")
    cands.add(b_zp.hex())
    cands.add(s_zero_pairs)

    # 2) 41 huérfanas puestas a 0
    mat_zero_orphs = d_nums.copy()
    mat_zero_orphs[mask_orph == 1] = 0
    s_zero_orphs = "".join(str(x) for x in mat_zero_orphs.flatten())
    n_zo = int(s_zero_orphs)
    b_zo = n_zo.to_bytes((n_zo.bit_length() + 7) // 8, "big")
    print(f"  Anular huérfanas (50 parejas vivas, {len(b_zo)} bytes): hex={b_zo.hex()[:32]}...")
    cands.add(b_zo.hex())
    cands.add(s_zero_orphs)

    return scored


def sec2_polybius_25pairs_and_c06_c09_c12(cands: set[str], scored: list[tuple[str, str, float]]) -> None:
    print("\n" + "=" * 80)
    print("=== [2] LOS 25 PARES EXACTOS COMO TABLERO POLYBIUS 5x5 Y CRUCE CON 25 'b' ===")
    print("=" * 80)

    rows = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]

    # Construir la cadena de 25 pares por columna exactamente
    pairs_list = []
    pairs_by_col_dict = {}
    for c in range(13):
        col_chars = [rows[r][c] for r in range(7)]
        cnts = Counter(col_chars)
        col_prs = []
        for ch, cnt in sorted(cnts.items()):
            col_prs.extend([ch] * (cnt // 2))
        pairs_list.extend(col_prs)
        pairs_by_col_dict[c] = col_prs

    P25_col = "".join(pairs_list)
    print(f"Cadena de 25 Pares por columna P25_col: '{P25_col}' (len={len(P25_col)})")
    assert len(P25_col) == 25
    cands.add(P25_col)
    scored.append(("P25_col", P25_col, qg_score(P25_col)))

    # Tablero Polybius 5x5 a partir de P25_col
    poly_5x5 = np.array(list(P25_col)).reshape(5, 5)
    print("Tablero Polybius 5x5 de Parejas:")
    for r in range(5):
        print(f"  Fila {r}: {' '.join(poly_5x5[r])}")

    # Cruce 1-a-1 con las 25 posiciones donde dbbi == 'b'
    b_indices = [i for i, ch in enumerate(DBBI) if ch == 'b']
    assert len(b_indices) == 25
    print(f"\nTotal posiciones de 'b' en dbbi: {len(b_indices)}")

    for tname, txt in [("M91", M91), ("S91_A", S91_A), ("S91_B", S91_B), ("S91_C", S91_C)]:
        txt_at_b = "".join(txt[i] for i in b_indices)
        sc_b = qg_score(txt_at_b)
        print(f"  {tname} en las 25 'b': '{txt_at_b}' [QG={sc_b:.3f}]")
        cands.add(txt_at_b)
        scored.append((f"{tname}_at_b25", txt_at_b, sc_b))

        # Suma y resta mod 26 con P25_col
        p25_nums = [ord(c) - 97 for c in P25_col]
        txt_nums = [ord(c) - 97 for c in txt_at_b]

        sum_m26 = "".join(chr(97 + (txt_nums[i] + p25_nums[i]) % 26) for i in range(25))
        diff_m26 = "".join(chr(97 + (txt_nums[i] - p25_nums[i]) % 26) for i in range(25))
        beau_m26 = "".join(chr(97 + (p25_nums[i] - txt_nums[i]) % 26) for i in range(25))

        print(f"    {tname} + P25 (mod 26): '{sum_m26}' [QG={qg_score(sum_m26):.3f}]")
        print(f"    {tname} - P25 (mod 26): '{diff_m26}' [QG={qg_score(diff_m26):.3f}]")

        for lbl, s in [
            (f"{tname}+P25", sum_m26),
            (f"{tname}-P25", diff_m26),
            (f"P25-{tname}", beau_m26),
        ]:
            cands.add(s)
            scored.append((lbl, s, qg_score(s)))

    # Verificación de los pares en C00, C01, C03, C07 y C06, C09, C12
    print("\n--- Verificación de Primalidad en Pares y Huérfanas de R4 ---")
    primes = {2, 3, 5, 7}

    # Columnas con 1 solo par
    cols_1pair = [0, 1, 3, 7]
    pairs_1p = [pairs_by_col_dict[c][0] for c in cols_1pair]
    pairs_1p_nums = [ord(c) - 96 for c in pairs_1p]
    print(f"  Columnas con 1 solo par (C00, C01, C03, C07): pares={pairs_1p} (dígitos={pairs_1p_nums})")
    assert all(d in primes for d in pairs_1p_nums)
    print("  ¡CONFIRMADO!: Todos los pares de las columnas con 1 par son PRIMOS (b=2, e=5, g=7, e=5)!")

    # Columnas con 3 pares
    cols_3pairs = [6, 9, 12]
    r4_orphans_3p = [rows[4][c] for c in cols_3pairs]
    r4_orphans_nums = [ord(c) - 96 for c in r4_orphans_3p]
    print(f"  Columnas con 3 pares (C06, C09, C12): huérfanas en R4={r4_orphans_3p} (dígitos={r4_orphans_nums})")
    assert all(d in primes for d in r4_orphans_nums)
    print("  ¡CONFIRMADO!: Las 3 huérfanas de R4 en C06, C09, C12 son TODAS PRIMOS ({c=3, g=7, b=2})!")


def sec3_r0_r1_alignment_and_coincidence_matrix(cands: set[str], scored: list[tuple[str, str, float]]) -> None:
    print("\n" + "=" * 80)
    print("=== [3] ALINEACION R0 vs R1 vs R3 (SUFIJOS beg/beg/bef) Y DIFERENCIAS NO-NULAS ===")
    print("=" * 80)

    rows = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]

    # Sufijos de cada fila
    print("Sufijos de las 7 filas (últimas 3 columnas C10..C12):")
    for r in range(7):
        suf = rows[r][10:13]
        print(f"  R{r}: ... {suf}  (pos {r*13+10}..{r*13+12})")

    # Comparación detallada R0 vs R1
    r0 = rows[0]
    r1 = rows[1]
    same_cols_01 = [c for c in range(13) if r0[c] == r1[c]]
    diff_cols_01 = [c for c in range(13) if r0[c] != r1[c]]
    print(f"\nR0 y R1 coinciden en {len(same_cols_01)} columnas: {same_cols_01}")
    print(f"  Valores idénticos: {[(c, r0[c]) for c in same_cols_01]}")
    print(f"R0 y R1 difieren en {len(diff_cols_01)} columnas: {diff_cols_01}")
    assert len(same_cols_01) == 5
    assert len(diff_cols_01) == 8

    # Decodificación de las 8 columnas diferentes
    r0_diff_chars = "".join(r0[c] for c in diff_cols_01)
    r1_diff_chars = "".join(r1[c] for c in diff_cols_01)
    r0_diff_nums = [ord(r0[c]) - 96 for c in diff_cols_01]
    r1_diff_nums = [ord(r1[c]) - 96 for c in diff_cols_01]
    diff_signed = [r0_diff_nums[i] - r1_diff_nums[i] for i in range(8)]
    diff_mod9 = [(r0_diff_nums[i] - r1_diff_nums[i]) % 9 for i in range(8)]

    # Bit de comparación R0 > R1 (8 bits = 1 byte exacto)
    bits_01 = [1 if r0_diff_nums[i] > r1_diff_nums[i] else 0 for i in range(8)]
    byte_val = int("".join(str(b) for b in bits_01), 2)
    byte_inv = int("".join(str(1 - b) for b in bits_01), 2)

    print(f"\n  R0 en las 8 columnas diferentes: '{r0_diff_chars}' ({r0_diff_nums})")
    print(f"  R1 en las 8 columnas diferentes: '{r1_diff_chars}' ({r1_diff_nums})")
    print(f"  Diferencia con signo (R0 - R1): {diff_signed}")
    print(f"  Diferencia mod 9:               {diff_mod9}")
    print(f"  Bits de paridad (R0 > R1):      {bits_01} -> Byte = {byte_val} (0x{byte_val:02x}, ASCII='{chr(byte_val) if 32<=byte_val<=126 else '?' }')")
    print(f"  Bits invertidos (R0 < R1):      Byte = {byte_inv} (0x{byte_inv:02x}, ASCII='{chr(byte_inv) if 32<=byte_inv<=126 else '?' }')")

    cands.add(r0_diff_chars)
    cands.add(r1_diff_chars)
    cands.add("".join(str(d) for d in diff_mod9))
    cands.add(chr(byte_val))
    cands.add(chr(byte_inv))
    cands.add(bytes([byte_val]).hex())

    # Matriz de Coincidencias 7x7 C[i, j]
    print("\n--- Matriz de Coincidencias C[i, j] entre las 7 Filas (número de columnas idénticas) ---")
    C = np.zeros((7, 7), dtype=int)
    for i in range(7):
        for j in range(7):
            C[i, j] = sum(rows[i][c] == rows[j][c] for c in range(13))

    header = "     " + " ".join(f"R{j}" for j in range(7))
    print(header)
    print("    " + "-" * 29)
    for i in range(7):
        row_str = "  ".join(f"{C[i, j]:2d}" for j in range(7))
        print(f"  R{i}: {row_str}")

    # Análisis de coincidencias fuera de la diagonal
    C_no_diag = C.copy()
    np.fill_diagonal(C_no_diag, 0)
    print(f"\nMáxima coincidencia entre filas distintas: {C_no_diag.max()} columnas")
    max_pairs = [(i, j) for i in range(7) for j in range(i + 1, 7) if C[i, j] == C_no_diag.max()]
    print(f"  Pares de filas con máxima coincidencia ({C_no_diag.max()}): {max_pairs}")
    print(f"Total coincidencias de cada fila con las demás:")
    for r in range(7):
        print(f"  Fila R{r}: {C_no_diag[r].sum()} coincidencias totales con otras filas")

    # Evaluación de las diferencias para los pares del ciclo
    cycle_pairs = [(0, 1), (1, 3), (3, 5), (5, 0), (2, 6)]
    print("\n--- Diferencias para los 5 Pares del Ciclo ---")
    for r_a, r_b in cycle_pairs:
        diff_chars = "".join(chr(97 + (ord(rows[r_a][c]) - ord(rows[r_b][c])) % 26) for c in range(13))
        same_c = sum(rows[r_a][c] == rows[r_b][c] for c in range(13))
        sc = qg_score(diff_chars)
        print(f"  R{r_a} vs R{r_b} (coinciden en {same_c}): diff_mod26='{diff_chars}' [QG={sc:.3f}]")
        cands.add(diff_chars)
        scored.append((f"diff_R{r_a}R{r_b}", diff_chars, sc))


def sec4_oracle_and_secp256k1(cands: set[str]) -> int:
    print("\n" + "=" * 80)
    print("=== [4] EVALUACION RIGUROSA EN ORACULO AES (gsmg_oracle) Y SECP256K1 ===")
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

        # Cosmic combinations
        comb1 = ("479484matrixsumlistciaobellao" + c).encode("utf-8")
        comb2 = (c + "479484matrixsumlistciaobellao").encode("utf-8")
        for cb in (comb1, comb2):
            pws.add(cb)
            pws.add(hashlib.sha256(cb).hexdigest().encode("ascii"))

    print(f"Total passphrases únicas generadas: {len(pws)}")
    print(f"Total evaluaciones criptográficas: {len(pws) * len(cts) * 2} (3 CTs x 2 KDFs)")

    hits = 0
    t_start = time.time()
    for pw in sorted(pws):
        # SECP256K1 direct check if 32 bytes
        if len(pw) == 32:
            is_prize, w_name = gsmg_oracle.check_secp256k1_privkey(pw)
            if is_prize:
                print(f"  [¡¡SECP256K1 HIT DIRECTO!!] Wallet: {w_name} | Key={pw.hex()}")
                hits += 1

        # AES checks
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
    scored = sec1_partition_50pairs_vs_41orphans(cands)
    sec2_polybius_25pairs_and_c06_c09_c12(cands, scored)
    sec3_r0_r1_alignment_and_coincidence_matrix(cands, scored)

    # Top 15 candidatos por quadgramas
    scored.sort(key=lambda x: x[2], reverse=True)
    print("\n" + "=" * 80)
    print("=== TOP 15 CANDIDATOS GENERADOS EN EXP 572 POR SCORE DE QUADGRAMAS ===")
    print("=" * 80)
    for rank, (label, s, sc) in enumerate(scored[:15], start=1):
        print(f"  #{rank:02d}: {s[:48]}... (QG={sc:.3f}, len={len(s)}) <- {label}")

    hits = sec4_oracle_and_secp256k1(cands)

    print("\n" + "=" * 80)
    print(f"EXP 572 COMPLETADO CON EXITO en {time.time() - t0:.2f}s (Hits={hits})")
    print("=" * 80)


if __name__ == "__main__":
    main()
