"""
EXP 575: Aplicación de la Máscara Geométrica de 50 Celdas Emparejadas y 41 Huérfanas
de dbbi (7x13) sobre faed (570 chars y 436 tokens) como Rejilla de Cardano y MatMul.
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


def tokenize_faed(s: str) -> list[str]:
    tokens = []
    i = 0
    while i < len(s):
        c = s[i]
        if c in ("g", "i") and i + 1 < len(s):
            tokens.append(s[i : i + 2])
            i += 2
        else:
            tokens.append(c)
            i += 1
    return tokens


def tokenize_dbbi(s: str) -> list[str]:
    tokens = []
    i = 0
    while i < len(s):
        c = s[i]
        if c in ("b", "e") and i + 1 < len(s):
            tokens.append(s[i : i + 2])
            i += 2
        else:
            tokens.append(c)
            i += 1
    return tokens


def get_dbbi_masks() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    d_grid = np.array([list(DBBI[i * 13 : (i + 1) * 13]) for i in range(7)])
    mask_pair = np.zeros((7, 13), dtype=int)
    mask_orph = np.zeros((7, 13), dtype=int)

    for c in range(13):
        col = d_grid[:, c]
        counts = Counter(col)
        for ch, cnt in counts.items():
            r_indices = [r for r in range(7) if col[r] == ch]
            if cnt % 2 == 1:
                orph_r = 4 if 4 in r_indices else r_indices[-1]
                mask_orph[orph_r, c] = 1
                pair_rows = [r for r in r_indices if r != orph_r]
            else:
                pair_rows = r_indices
            for r in pair_rows:
                mask_pair[r, c] = 1

    return d_grid, mask_pair, mask_orph


def run_controls():
    print("=" * 80)
    print("=== [0] CONTROLES POSITIVOS Y DE ABLACION (STRICT COMPLIANCE) ===")
    print("=" * 80)

    # Positive controls
    r2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"),
        hashlib.sha256(b"causality").hexdigest().encode(),
        md="sha256",
    )
    r32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"),
        hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode(),
        md="sha256",
    )
    assert r2 and r2["racha"] == 648, f"ct_phase2 fail {r2}"
    assert r32 and r32["racha"] == 447, f"ct_phase32 fail {r32}"
    print(f"  [CTRL 1a PASS] ct_phase2 racha={r2['racha']}")
    print(f"  [CTRL 1b PASS] ct_phase32 racha={r32['racha']}")

    # Control 2: Mask partition verification (50 + 41 == 91)
    _, mp, mo = get_dbbi_masks()
    assert mp.sum() == 50, f"Expected 50 pairs, got {mp.sum()}"
    assert mo.sum() == 41, f"Expected 41 orphans, got {mo.sum()}"
    assert (mp + mo == np.ones((7, 13))).all()
    print(f"  [CTRL 2 PASS] Partición exacta verificada: 50 celdas emparejadas + 41 huérfanas = 91")

    # Control 3: Tokenizer verification
    tok_d = tokenize_dbbi(DBBI)
    tok_f = tokenize_faed(FAED)
    assert len(tok_d) == 63, f"dbbi tokens fail {len(tok_d)}"
    assert len(tok_f) == 436, f"faed tokens fail {len(tok_f)}"
    print(f"  [CTRL 3 PASS] Tokenización verificada: dbbi = 63 tokens, faed = 436 tokens")

    # Ablation 1: Mutating one bit in mask_pair alters partition and extraction
    mp_bad = mp.copy()
    mp_bad[0, 0] = 1 - mp_bad[0, 0]
    assert mp_bad.sum() != 50
    print("  [ABL 1 PASS] Mutación unitaria altera partición exacta de 50 celdas")


def main():
    t_start_exp = time.time()
    print("Hola jahm1997!")
    run_controls()

    d_grid, mask_pair, mask_orph = get_dbbi_masks()
    mp_flat_row = mask_pair.flatten(order="C")
    mo_flat_row = mask_orph.flatten(order="C")
    mp_flat_col = mask_pair.flatten(order="F")
    mo_flat_col = mask_orph.flatten(order="F")

    print("\n" + "=" * 80)
    print("=== [1] RECONSTRUCCION DE MASCARAS dbbi (50 PARES vs 41 HUERFANAS) ===")
    print("=" * 80)
    print(f"dbbi shape: {d_grid.shape} (91 caracteres)")
    print(f"mask_pair: sum={mask_pair.sum()} (50 celdas, 25 pares verticales)")
    print(f"mask_orph: sum={mask_orph.sum()} (41 celdas huérfanas)")
    r4_str = "".join(d_grid[4])
    r4_orph = [c for c in range(13) if mask_orph[4, c] == 1]
    r4_pair = [c for c in range(13) if mask_pair[4, c] == 1]
    print(f"R4 de dbbi: '{r4_str}' -> Huérfanas: {len(r4_orph)}/13 {r4_orph}, Pares: {len(r4_pair)}/13 {r4_pair}")

    extracted_strings = []

    print("\n" + "=" * 80)
    print("=== [2] REJILLA DE CARDANO: FILTRADO BOOLEANO DE faed (570 CHARS Y 436 TOKENS) ===")
    print("=" * 80)

    # 1. Cíclico sobre los 570 caracteres de faed
    f_chars = np.array(list(FAED))
    mp_570_row = np.tile(mp_flat_row, 7)[:570]
    mo_570_row = np.tile(mo_flat_row, 7)[:570]
    mp_570_col = np.tile(mp_flat_col, 7)[:570]
    mo_570_col = np.tile(mo_flat_col, 7)[:570]

    faed_pair_row = "".join(f_chars[mp_570_row == 1])
    faed_orph_row = "".join(f_chars[mo_570_row == 1])
    faed_pair_col = "".join(f_chars[mp_570_col == 1])
    faed_orph_col = "".join(f_chars[mo_570_col == 1])

    qg_fpr = qg_score(faed_pair_row)
    qg_for = qg_score(faed_orph_row)
    qg_fpc = qg_score(faed_pair_col)
    qg_foc = qg_score(faed_orph_col)

    print(f"faed 570 chars bajo mask_pair (row-major, {len(faed_pair_row)} chars): '{faed_pair_row[:50]}...' [QG={qg_fpr:.3f}]")
    print(f"faed 570 chars bajo mask_orph (row-major, {len(faed_orph_row)} chars): '{faed_orph_row[:50]}...' [QG={qg_for:.3f}]")
    print(f"faed 570 chars bajo mask_pair (col-major, {len(faed_pair_col)} chars): '{faed_pair_col[:50]}...' [QG={qg_fpc:.3f}]")
    print(f"faed 570 chars bajo mask_orph (col-major, {len(faed_orph_col)} chars): '{faed_orph_col[:50]}...' [QG={qg_foc:.3f}]")

    extracted_strings.extend([
        ("faed_570_pair_row", faed_pair_row),
        ("faed_570_orph_row", faed_orph_row),
        ("faed_570_pair_col", faed_pair_col),
        ("faed_570_orph_col", faed_orph_col),
    ])

    # 2. Cíclico sobre los 436 tokens de faed
    tok_f = tokenize_faed(FAED)
    f_tokens_arr = np.array(tok_f)
    mp_436_row = np.tile(mp_flat_row, 5)[:436]
    mo_436_row = np.tile(mo_flat_row, 5)[:436]
    mp_436_col = np.tile(mp_flat_col, 5)[:436]
    mo_436_col = np.tile(mo_flat_col, 5)[:436]

    tok_pair_row = "".join(f_tokens_arr[mp_436_row == 1])
    tok_orph_row = "".join(f_tokens_arr[mo_436_row == 1])
    tok_pair_col = "".join(f_tokens_arr[mp_436_col == 1])
    tok_orph_col = "".join(f_tokens_arr[mo_436_col == 1])

    qg_tpr = qg_score(tok_pair_row)
    qg_tor = qg_score(tok_orph_row)
    qg_tpc = qg_score(tok_pair_col)
    qg_toc = qg_score(tok_orph_col)

    print(f"\nfaed 436 tokens bajo mask_pair (row-major, {len(tok_pair_row)} chars): '{tok_pair_row[:50]}...' [QG={qg_tpr:.3f}]")
    print(f"faed 436 tokens bajo mask_orph (row-major, {len(tok_orph_row)} chars): '{tok_orph_row[:50]}...' [QG={qg_tor:.3f}]")
    print(f"faed 436 tokens bajo mask_pair (col-major, {len(tok_pair_col)} chars): '{tok_pair_col[:50]}...' [QG={qg_tpc:.3f}]")
    print(f"faed 436 tokens bajo mask_orph (col-major, {len(tok_orph_col)} chars): '{tok_orph_col[:50]}...' [QG={qg_toc:.3f}]")

    extracted_strings.extend([
        ("faed_tokens_pair_row", tok_pair_row),
        ("faed_tokens_orph_row", tok_orph_row),
        ("faed_tokens_pair_col", tok_pair_col),
        ("faed_tokens_orph_col", tok_orph_col),
    ])

    # 3. Bloques independientes de 91 (6 bloques en 570)
    print("\n--- Extracciones por Bloques Individuales de 91 en faed ---")
    blocks_pair_concat = []
    blocks_orph_concat = []
    for k in range(6):
        b_k = FAED[k * 91 : (k + 1) * 91]
        b_arr = np.array(list(b_k))
        b_pair = "".join(b_arr[mp_flat_row == 1])
        b_orph = "".join(b_arr[mo_flat_row == 1])
        blocks_pair_concat.append(b_pair)
        blocks_orph_concat.append(b_orph)
        qg_bp = qg_score(b_pair)
        qg_bo = qg_score(b_orph)
        print(f"  Bloque {k} (91): pair (50)='{b_pair[:30]}...' [QG={qg_bp:.3f}] | orph (41)='{b_orph[:30]}...' [QG={qg_bo:.3f}]")
        extracted_strings.append((f"faed_b{k}_pair50", b_pair))
        extracted_strings.append((f"faed_b{k}_orph41", b_orph))

    all_pairs_concat = "".join(blocks_pair_concat)
    all_orphs_concat = "".join(blocks_orph_concat)
    print(f"Concatenación 6 bloques pair (300 chars): '{all_pairs_concat[:50]}...' [QG={qg_score(all_pairs_concat):.3f}]")
    print(f"Concatenación 6 bloques orph (246 chars): '{all_orphs_concat[:50]}...' [QG={qg_score(all_orphs_concat):.3f}]")
    extracted_strings.append(("faed_6b_pairs_concat", all_pairs_concat))
    extracted_strings.append(("faed_6b_orphs_concat", all_orphs_concat))

    print("\n" + "=" * 80)
    print("=== [3] INTERCALADO VECTORIAL: MODULO, XOR Y MATMUL ENTRE dbbi Y faed ===")
    print("=" * 80)

    d_nums = np.array([ord(c) - 96 for c in DBBI]).reshape(7, 13)

    for k in range(6):
        b_k = FAED[k * 91 : (k + 1) * 91]
        f_k_nums = np.array([ord(c) - 96 for c in b_k]).reshape(7, 13)

        # 1. Modulo 26 operations
        diff_26 = (f_k_nums - d_nums) % 26
        sum_26 = (f_k_nums + d_nums) % 26
        xor_26 = (f_k_nums ^ d_nums) % 26

        str_diff_26 = "".join(chr(97 + x) for x in diff_26.flatten())
        str_sum_26 = "".join(chr(97 + x) for x in sum_26.flatten())
        str_xor_26 = "".join(chr(97 + x) for x in xor_26.flatten())

        qg_d26 = qg_score(str_diff_26)
        qg_s26 = qg_score(str_sum_26)
        qg_x26 = qg_score(str_xor_26)

        print(f"Bloque {k} (faed - dbbi mod 26): '{str_diff_26[:40]}...' [QG={qg_d26:.3f}]")
        print(f"Bloque {k} (faed + dbbi mod 26): '{str_sum_26[:40]}...' [QG={qg_s26:.3f}]")
        print(f"Bloque {k} (faed ^ dbbi mod 26): '{str_xor_26[:40]}...' [QG={qg_x26:.3f}]")

        extracted_strings.extend([
            (f"faed_b{k}_minus_dbbi_mod26", str_diff_26),
            (f"faed_b{k}_plus_dbbi_mod26", str_sum_26),
            (f"faed_b{k}_xor_dbbi_mod26", str_xor_26),
        ])

        # 2. Modulo 9 operations (alphabet a..i)
        diff_9 = (f_k_nums - d_nums) % 9
        sum_9 = (f_k_nums + d_nums) % 9
        str_diff_9 = "".join(chr(97 + x) for x in diff_9.flatten())
        str_sum_9 = "".join(chr(97 + x) for x in sum_9.flatten())
        extracted_strings.append((f"faed_b{k}_diff_mod9", str_diff_9))
        extracted_strings.append((f"faed_b{k}_sum_mod9", str_sum_9))

        # 3. MatMul D @ F.T (7x7 = 49) and D.T @ F (13x13 = 169)
        m7 = (d_nums @ f_k_nums.T) % 26
        m13 = (d_nums.T @ f_k_nums) % 26
        str_m7 = "".join(chr(97 + x) for x in m7.flatten())
        str_m13 = "".join(chr(97 + x) for x in m13.flatten())
        qg_m7 = qg_score(str_m7)
        qg_m13 = qg_score(str_m13)

        print(f"  Bloque {k} MatMul 7x7 (49 chars)  : '{str_m7[:30]}...' [QG={qg_m7:.3f}]")
        print(f"  Bloque {k} MatMul 13x13 (169 chars): '{str_m13[:30]}...' [QG={qg_m13:.3f}]")

        extracted_strings.append((f"faed_b{k}_matmul_7x7", str_m7))
        extracted_strings.append((f"faed_b{k}_matmul_13x13", str_m13))

    # Sum of all 6 blocks mod 26
    f_all_blocks = np.array([[[ord(c) - 96 for c in FAED[k * 91 + i * 13 : k * 91 + (i + 1) * 13]] for i in range(7)] for k in range(6)])
    f_sum_blocks = f_all_blocks.sum(axis=0) % 26
    str_sum_blocks = "".join(chr(97 + x) for x in f_sum_blocks.flatten())
    diff_sum_d = (f_sum_blocks - d_nums) % 26
    str_diff_sum_d = "".join(chr(97 + x) for x in diff_sum_d.flatten())
    print(f"\nSuma de los 6 bloques de faed mod 26: '{str_sum_blocks[:50]}...' [QG={qg_score(str_sum_blocks):.3f}]")
    print(f"Diferencia (Suma6 - dbbi) mod 26    : '{str_diff_sum_d[:50]}...' [QG={qg_score(str_diff_sum_d):.3f}]")
    extracted_strings.append(("faed_sum6_mod26", str_sum_blocks))
    extracted_strings.append(("faed_diff_sum6_dbbi", str_diff_sum_d))

    print("\n" + "=" * 80)
    print("=== [4] FILTRADO CON FILA 4 (R4) Y MUROS DE 'b' (C04, C06, C10) SOBRE faed ===")
    print("=" * 80)

    # 1. Columnas de muros de 'b' en dbbi: C04, C06, C10
    wall_cols = [4, 6, 10]
    clean_cols = [c for c in range(13) if c not in wall_cols]
    print(f"Columnas Muros de 'b' (3)       : {wall_cols}")
    print(f"Columnas Limpias 'clean70' (10) : {clean_cols}")

    # 2. Columnas huérfanas y emparejadas en R4
    print(f"Columnas Huérfanas de R4 (10)   : {r4_orph}")
    print(f"Columnas Emparejadas de R4 (3)  : {r4_pair}")

    # Filtrar los 6 bloques de faed usando estas columnas
    faed_walls_chars = []
    faed_clean_chars = []
    faed_r4_orph_chars = []
    faed_r4_pair_chars = []

    for k in range(6):
        b_k = FAED[k * 91 : (k + 1) * 91]
        b_mat = np.array(list(b_k)).reshape(7, 13)

        w_str = "".join("".join(row) for row in b_mat[:, wall_cols])
        c_str = "".join("".join(row) for row in b_mat[:, clean_cols])
        ro_str = "".join("".join(row) for row in b_mat[:, r4_orph])
        rp_str = "".join("".join(row) for row in b_mat[:, r4_pair])

        faed_walls_chars.append(w_str)
        faed_clean_chars.append(c_str)
        faed_r4_orph_chars.append(ro_str)
        faed_r4_pair_chars.append(rp_str)

        extracted_strings.append((f"faed_b{k}_walls21", w_str))
        extracted_strings.append((f"faed_b{k}_clean70", c_str))
        extracted_strings.append((f"faed_b{k}_r4orph70", ro_str))
        extracted_strings.append((f"faed_b{k}_r4pair21", rp_str))

    concat_walls = "".join(faed_walls_chars)  # 6 * 21 = 126
    concat_clean = "".join(faed_clean_chars)  # 6 * 70 = 420
    concat_r4_orph = "".join(faed_r4_orph_chars)  # 6 * 70 = 420
    concat_r4_pair = "".join(faed_r4_pair_chars)  # 6 * 21 = 126

    qg_cw = qg_score(concat_walls)
    qg_cc = qg_score(concat_clean)
    qg_cro = qg_score(concat_r4_orph)
    qg_crp = qg_score(concat_r4_pair)

    print(f"faed filtrado Muros C04,C06,C10 (126 chars): '{concat_walls[:50]}...' [QG={qg_cw:.3f}]")
    print(f"faed filtrado Clean70 (420 chars)          : '{concat_clean[:50]}...' [QG={qg_cc:.3f}]")
    print(f"faed filtrado R4 Huérfanas (420 chars)     : '{concat_r4_orph[:50]}...' [QG={qg_cro:.3f}]")
    print(f"faed filtrado R4 Parejas (126 chars)       : '{concat_r4_pair[:50]}...' [QG={qg_crp:.3f}]")

    extracted_strings.extend([
        ("faed_concat_walls126", concat_walls),
        ("faed_concat_clean420", concat_clean),
        ("faed_concat_r4orph420", concat_r4_orph),
        ("faed_concat_r4pair126", concat_r4_pair),
    ])

    print("\n" + "=" * 80)
    print("=== [5] RANKING DE CADENAS GENERADAS POR SCORE DE QUADGRAMAS ===")
    print("=" * 80)

    scored_candidates = []
    for tag, s in extracted_strings:
        if len(s) >= 4:
            sc = qg_score(s)
            scored_candidates.append((sc, tag, s))

    scored_candidates.sort(key=lambda x: x[0], reverse=True)
    for rank, (score, tag, cand) in enumerate(scored_candidates[:25], 1):
        preview = cand if len(cand) <= 50 else cand[:47] + "..."
        print(f"  #{rank:02d}: {preview:<50} (QG={score:.3f}, len={len(cand)}) <- {tag}")

    print("\n" + "=" * 80)
    print("=== [6] EVALUACION RIGUROSA EN ORACULO AES (gsmg_oracle) ===")
    print("=" * 80)

    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]

    pws: set[bytes] = set()
    for tag, s in extracted_strings:
        if not s or len(s) > 300:
            continue
        b = s.encode("utf-8", errors="ignore")
        pws.add(b)
        pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
        pws.add(hashlib.md5(b).hexdigest().encode("ascii"))

        # Raw hex if applicable
        try:
            raw_hex = bytes.fromhex(s)
            pws.add(raw_hex)
            pws.add(hashlib.sha256(raw_hex).hexdigest().encode("ascii"))
        except ValueError:
            pass

        # BigInt numeric if digits
        if s.isdigit() and len(s) <= 78:
            n_val = int(s)
            try:
                n_bytes = n_val.to_bytes(32, "big")
                pws.add(n_bytes)
                pws.add(hashlib.sha256(n_bytes).hexdigest().encode("ascii"))
            except OverflowError:
                pass

        # Receta cósmica
        cb1 = ("479484matrixsumlistciaobellao" + s).encode("utf-8")
        cb2 = (s + "479484matrixsumlistciaobellao").encode("utf-8")
        pws.add(cb1)
        pws.add(cb2)
        pws.add(hashlib.sha256(cb1).hexdigest().encode("ascii"))
        pws.add(hashlib.sha256(cb2).hexdigest().encode("ascii"))

    print(f"Total passphrases únicas generadas: {len(pws)}")
    print(f"Total evaluaciones criptográficas: {len(pws) * len(cts) * 2} (3 CTs x 2 KDFs)")

    hits_found = 0
    t0_eval = time.time()
    for pw in sorted(pws):
        for cname, ct in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if res:
                    hits_found += 1
                    print(f"\n  [¡¡ORACLE HIT!!] {cname} | KDF={md} | pw={pw[:48]}...")
                    print(f"    Resultado: {res}")

    t_eval = time.time() - t0_eval
    print(f"\nEvaluación en Oráculo completada en {t_eval:.2f}s | Hits encontrados: {hits_found}")

    print("\n" + "=" * 80)
    print(f"EXP 575 COMPLETADO CON EXITO en {time.time() - t_start_exp:.2f}s (Hits={hits_found})")
    print("=" * 80)


if __name__ == "__main__":
    main()
