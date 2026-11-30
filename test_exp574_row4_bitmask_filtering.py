"""
EXP 574: Filtrado Booleano y Proyecciones Matriciales Usando la Fila 4 de dbbi
como Máscara de Bits de 13 Bits sobre faed y el Tablero Génesis 14x14.
Protocolo estricto de ingeniería /strict-compliance con controles positivos y de ablación.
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


def bits_to_bytes(bits: str) -> bytes:
    pad = (8 - len(bits) % 8) % 8
    bits_padded = bits + "0" * pad
    return bytes(int(bits_padded[i : i + 8], 2) for i in range(0, len(bits_padded), 8))


def bits_to_ascii7(bits: str) -> str:
    res = []
    for i in range(0, len(bits) - 6, 7):
        val = int(bits[i : i + 7], 2)
        res.append(chr(val) if 32 <= val <= 126 else ".")
    return "".join(res)


def run_controls():
    print("=" * 80)
    print("=== [0] CONTROLES POSITIVOS Y DE ABLACION (STRICT COMPLIANCE) ===")
    print("=" * 80)

    # Positive controls
    r2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"),
        hashlib.sha256(b"causality").hexdigest().encode(),
        md="sha256"
    )
    r32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"),
        hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode(),
        md="sha256"
    )
    assert r2 and r2["racha"] == 648, f"ct_phase2 fail {r2}"
    assert r32 and r32["racha"] == 447, f"ct_phase32 fail {r32}"
    print(f"  [CTRL 1a PASS] ct_phase2 racha={r2['racha']}")
    print(f"  [CTRL 1b PASS] ct_phase32 racha={r32['racha']}")

    # Control 2: Bitmask filtering verification on synthetic matrix
    syn_mat = np.arange(12).reshape(3, 4)
    syn_mask = np.array([1, 0, 1, 0], dtype=bool)
    filtered = syn_mat[:, syn_mask]
    assert filtered.shape == (3, 2)
    assert np.array_equal(filtered[:, 0], syn_mat[:, 0])
    assert np.array_equal(filtered[:, 1], syn_mat[:, 2])
    print("  [CTRL 2 PASS] Filtrado booleano sobre matriz sintética verificado")

    # Ablation 1: Mutating R4 bitmask flips extraction
    r4_test = "fcdbbfcccgbfb"
    mask_test = np.array([1 if c == "b" else 0 for c in r4_test])
    bad_mask = mask_test.copy()
    bad_mask[0] = 1 - bad_mask[0]  # Flip bit at 0
    assert not np.array_equal(mask_test, bad_mask)
    syn_13 = np.eye(13, dtype=int)
    f_orig = syn_13[:, mask_test == 1]
    f_bad = syn_13[:, bad_mask == 1]
    assert f_orig.shape != f_bad.shape
    print("  [ABL 1 PASS] Mutación unitaria en máscara de R4 altera dimensionalidad y contenido")


def main():
    run_controls()

    print("\n" + "=" * 80)
    print("=== [1] DEFINICION DE LAS MASCARAS DE BITS DERIVADAS DE R4 ===")
    print("=" * 80)

    # R4 extraction
    d_grid = np.array([list(DBBI[i * 13 : (i + 1) * 13]) for i in range(7)])
    r4_str = "".join(d_grid[4])
    assert r4_str == "fcdbbfcccgbfb", f"Unexpected R4: {r4_str}"
    print(f"R4 de dbbi (Fila 4, 13 chars): '{r4_str}'")

    # Mask 1: 'b' == 1
    mask_1 = np.array([1 if c == "b" else 0 for c in r4_str], dtype=np.int64)
    inv_mask_1 = 1 - mask_1
    print(f"mask_1 (R4 == 'b')         : {mask_1.tolist()} (ones={mask_1.sum()}, zeros={inv_mask_1.sum()})")
    print(f"  Columnas activas (1s)    : {[i for i, b in enumerate(mask_1) if b == 1]}")

    # Mask 2: Orphan columns in dbbi R4
    orphan_cols = []
    for c in range(13):
        col_chars = d_grid[:, c]
        cnt = Counter(col_chars)
        char_in_r4 = d_grid[4, c]
        # odd frequency in column -> orphan
        orphan_cols.append(1 if cnt[char_in_r4] % 2 == 1 else 0)
    mask_2_orphan_cols = np.array(orphan_cols, dtype=np.int64)
    inv_mask_2 = 1 - mask_2_orphan_cols
    print(f"mask_2 (Orphans en R4)     : {mask_2_orphan_cols.tolist()} (ones={mask_2_orphan_cols.sum()}, zeros={inv_mask_2.sum()})")
    print(f"  Columnas activas (1s)    : {[i for i, b in enumerate(mask_2_orphan_cols) if b == 1]}")
    print(f"  Columnas pares (0s)      : {[i for i, b in enumerate(mask_2_orphan_cols) if b == 0]}")

    # Mask 3: Odd frequency within R4 itself
    cnt_r4 = Counter(r4_str)
    mask_3_odd_in_r4 = np.array([1 if cnt_r4[c] % 2 == 1 else 0 for c in r4_str], dtype=np.int64)
    inv_mask_3 = 1 - mask_3_odd_in_r4
    print(f"mask_3 (Frec. impar en R4) : {mask_3_odd_in_r4.tolist()} (ones={mask_3_odd_in_r4.sum()}, zeros={inv_mask_3.sum()})")
    print(f"  Columnas activas (1s)    : {[i for i, b in enumerate(mask_3_odd_in_r4) if b == 1]}")

    all_masks = {
        "mask_1_b": mask_1,
        "mask_1_inv": inv_mask_1,
        "mask_2_orphan": mask_2_orphan_cols,
        "mask_2_inv": inv_mask_2,
        "mask_3_odd": mask_3_odd_in_r4,
        "mask_3_inv": inv_mask_3,
    }

    print("\n" + "=" * 80)
    print("=== [2] FILTRADO Y MATMUL DE GENESIS 14x14 CON MASCARAS DE R4 ===")
    print("=" * 80)

    G14 = np.array(GENESIS_14X14, dtype=np.int64)
    print(f"GENESIS_14X14: shape={G14.shape}, trace={np.trace(G14)}, det={round(float(np.linalg.det(G14)))}")

    extracted_strings = []

    # Apply to G14 submatrices of width 13 (offset 0 and offset 1)
    for off_name, G_sub in [("cols_0..12", G14[:, :13]), ("cols_1..13", G14[:, 1:14])]:
        print(f"\n--- Submatriz Genesis {off_name} (14x13) ---")
        for m_name, m_vec in all_masks.items():
            # Boolean column filtering
            filt_cols = G_sub[:, m_vec == 1]
            bits_row = "".join(str(b) for b in filt_cols.flatten(order="C"))
            bits_col = "".join(str(b) for b in filt_cols.flatten(order="F"))

            ascii7_row = bits_to_ascii7(bits_row)
            ascii7_col = bits_to_ascii7(bits_col)
            bytes_row = bits_to_bytes(bits_row)
            bytes_col = bits_to_bytes(bits_col)

            # Dot products (MatMul)
            dot_v = G_sub @ m_vec  # shape (14,)
            dot_v_cumsum = np.cumsum(dot_v)
            # Convert dot_v to letters mod 26 and digits mod 10
            letters_mod26 = "".join(chr(ord("a") + (x % 26)) for x in dot_v)
            digits_mod10 = "".join(str(x % 10) for x in dot_v)
            cumsum_letters = "".join(chr(ord("a") + (x % 26)) for x in dot_v_cumsum)

            print(f"  [{m_name}] filt_shape={filt_cols.shape} (total_bits={filt_cols.size})")
            print(f"    Dot product (14,)    : {dot_v.tolist()} -> mod26: '{letters_mod26}', mod10: '{digits_mod10}'")
            print(f"    CumSum mod26 (14,)   : '{cumsum_letters}'")
            print(f"    ASCII-7 (row-major)  : '{ascii7_row}'")
            print(f"    Hex bytes (row-major): {bytes_row.hex()}")

            # Store candidates
            extracted_strings.append((f"G14_{off_name}_{m_name}_letters", letters_mod26))
            extracted_strings.append((f"G14_{off_name}_{m_name}_digits", digits_mod10))
            extracted_strings.append((f"G14_{off_name}_{m_name}_cumsum", cumsum_letters))
            extracted_strings.append((f"G14_{off_name}_{m_name}_hex", bytes_row.hex()))
            extracted_strings.append((f"G14_{off_name}_{m_name}_ascii7", ascii7_row))

    # Along rows of Genesis
    for off_name, G_sub in [("rows_0..12", G14[:13, :]), ("rows_1..13", G14[1:14, :])]:
        for m_name, m_vec in all_masks.items():
            dot_u = m_vec @ G_sub  # shape (14,)
            letters_u = "".join(chr(ord("a") + (x % 26)) for x in dot_u)
            digits_u = "".join(str(x % 10) for x in dot_u)
            cumsum_u = "".join(chr(ord("a") + (x % 26)) for x in np.cumsum(dot_u))
            extracted_strings.append((f"G14_{off_name}_{m_name}_u_letters", letters_u))
            extracted_strings.append((f"G14_{off_name}_{m_name}_u_cumsum", cumsum_u))

    print("\n" + "=" * 80)
    print("=== [3] FILTRADO BOOLEANO Y MATMUL SOBRE dbbi (7x13) Y faed (43x13) ===")
    print("=" * 80)

    # dbbi filtering
    print("\n--- Filtrado sobre dbbi (7x13) ---")
    for m_name, m_vec in all_masks.items():
        filt_d = d_grid[:, m_vec == 1]
        str_d_row = "".join("".join(row) for row in filt_d)
        str_d_col = "".join("".join(filt_d[:, c]) for c in range(filt_d.shape[1]))
        qg_row = qg_score(str_d_row)
        qg_col = qg_score(str_d_col)
        print(f"  dbbi [{m_name}] shape={filt_d.shape} ({filt_d.size} chars):")
        print(f"    row-major: '{str_d_row}' [QG={qg_row:.3f}]")
        print(f"    col-major: '{str_d_col}' [QG={qg_col:.3f}]")
        extracted_strings.append((f"dbbi_{m_name}_row", str_d_row))
        extracted_strings.append((f"dbbi_{m_name}_col", str_d_col))

        # Dot product with dbbi numerical (1..9)
        d_num = np.array([[ord(c) - ord("a") + 1 for c in row] for row in d_grid])
        d_dot = d_num @ m_vec  # (7,)
        d_letters = "".join(chr(ord("a") + (x % 26)) for x in d_dot)
        d_cumsum = "".join(chr(ord("a") + (x % 26)) for x in np.cumsum(d_dot))
        extracted_strings.append((f"dbbi_{m_name}_dot_letters", d_letters))
        extracted_strings.append((f"dbbi_{m_name}_dot_cumsum", d_cumsum))
        print(f"    d_dot (7,)          : {d_dot.tolist()} -> letters: '{d_letters}', cumsum: '{d_cumsum}'")

    # faed filtering
    print("\n--- Filtrado sobre faed (43x13 = 559 chars, descartando 11 tail chars) ---")
    f559 = FAED[:559]
    f_grid = np.array([list(f559[i * 13 : (i + 1) * 13]) for i in range(43)])

    for m_name, m_vec in all_masks.items():
        filt_f = f_grid[:, m_vec == 1]
        str_f_row = "".join("".join(row) for row in filt_f)
        str_f_col = "".join("".join(filt_f[:, c]) for c in range(filt_f.shape[1]))
        qg_f_row = qg_score(str_f_row)
        qg_f_col = qg_score(str_f_col)
        print(f"  faed [{m_name}] shape={filt_f.shape} ({filt_f.size} chars):")
        print(f"    row-major: '{str_f_row[:40]}...' [QG={qg_f_row:.3f}]")
        print(f"    col-major: '{str_f_col[:40]}...' [QG={qg_f_col:.3f}]")
        extracted_strings.append((f"faed_{m_name}_row", str_f_row))
        extracted_strings.append((f"faed_{m_name}_col", str_f_col))

        # Dot product with faed numerical (1..9)
        f_num = np.array([[ord(c) - ord("a") + 1 for c in row] for row in f_grid])
        f_dot = f_num @ m_vec  # (43,)
        f_letters = "".join(chr(ord("a") + (x % 26)) for x in f_dot)
        f_cumsum = "".join(chr(ord("a") + (x % 26)) for x in np.cumsum(f_dot))
        qg_f_let = qg_score(f_letters)
        qg_f_cum = qg_score(f_cumsum)
        print(f"    f_dot (43,) letters : '{f_letters[:40]}...' [QG={qg_f_let:.3f}]")
        print(f"    f_dot (43,) cumsum  : '{f_cumsum[:40]}...' [QG={qg_f_cum:.3f}]")
        extracted_strings.append((f"faed_{m_name}_dot_letters", f_letters))
        extracted_strings.append((f"faed_{m_name}_dot_cumsum", f_cumsum))

    # Also faed trailing alignment: faed[11:] (559 chars)
    f559_tail = FAED[11:]
    f_grid_tail = np.array([list(f559_tail[i * 13 : (i + 1) * 13]) for i in range(43)])
    filt_tail_m2 = f_grid_tail[:, mask_2_orphan_cols == 1]
    str_tail_m2 = "".join("".join(row) for row in filt_tail_m2)
    qg_tail_m2 = qg_score(str_tail_m2)
    extracted_strings.append(("faed_tail11_mask2_row", str_tail_m2))
    print(f"  faed (tail alignment 11..) [mask_2]: '{str_tail_m2[:40]}...' [QG={qg_tail_m2:.3f}]")

    print("\n" + "=" * 80)
    print("=== [4] RANKING DE CADENAS GENERADAS POR SCORE DE QUADGRAMAS ===")
    print("=" * 80)

    scored_candidates = []
    for tag, s in extracted_strings:
        if len(s) >= 4:
            q_score = qg_score(s)
            scored_candidates.append((q_score, tag, s))

    scored_candidates.sort(key=lambda x: x[0], reverse=True)
    for rank, (score, tag, cand) in enumerate(scored_candidates[:20], 1):
        preview = cand if len(cand) <= 50 else cand[:47] + "..."
        print(f"  #{rank:02d}: {preview:<50} (QG={score:.3f}, len={len(cand)}) <- {tag}")

    print("\n" + "=" * 80)
    print("=== [5] EVALUACION RIGUROSA EN ORACULO AES (gsmg_oracle) ===")
    print("=" * 80)

    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]

    # Build unique passphrases
    pws: set[bytes] = set()
    for tag, s in extracted_strings:
        if not s or len(s) > 300:
            continue
        b = s.encode("utf-8", errors="ignore")
        pws.add(b)
        pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
        pws.add(hashlib.md5(b).hexdigest().encode("ascii"))

        # Raw hex bytes if hex string
        try:
            raw_hex = bytes.fromhex(s)
            pws.add(raw_hex)
            pws.add(hashlib.sha256(raw_hex).hexdigest().encode("ascii"))
        except ValueError:
            pass

        # Cosmic recipe
        cb1 = ("479484matrixsumlistciaobellao" + s).encode("utf-8")
        cb2 = (s + "479484matrixsumlistciaobellao").encode("utf-8")
        pws.add(cb1)
        pws.add(cb2)
        pws.add(hashlib.sha256(cb1).hexdigest().encode("ascii"))
        pws.add(hashlib.sha256(cb2).hexdigest().encode("ascii"))

    print(f"Total passphrases únicas generadas: {len(pws)}")
    print(f"Total evaluaciones criptográficas: {len(pws) * len(cts) * 2} (3 CTs x 2 KDFs)")

    hits_found = 0
    t0 = time.time()
    for pw in sorted(pws):
        for cname, ct in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if res:
                    hits_found += 1
                    print(f"\n  [¡¡ORACLE HIT!!] {cname} | KDF={md} | pw={pw[:48]}...")
                    print(f"    Resultado: {res}")

    t_eval = time.time() - t0
    print(f"\nEvaluación en Oráculo completada en {t_eval:.2f}s | Hits encontrados: {hits_found}")

    print("\n" + "=" * 80)
    print(f"EXP 574 COMPLETADO CON EXITO en {t_eval:.2f}s (Hits={hits_found})")
    print("=" * 80)


if __name__ == "__main__":
    main()
