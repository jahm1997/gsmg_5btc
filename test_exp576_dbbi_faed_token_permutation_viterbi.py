"""
EXP 576: Permutación de Tokens de faed (436 tokens VIC) Guiada por la Estructura
Geométrica de dbbi (7x13) y Optimización Léxica por Hill-Climbing Monoalfabético.
Protocolo estricto de ingeniería /strict-compliance con controles positivos y de ablación.
"""

import base64
import hashlib
import random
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

# Alfabeto inglés de 25 letras (omitiendo J según convención estándar de Polybius/VIC)
ALPHABET_25 = "ETAOINSHRDLCUMWFGYPBVKXQZ"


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


def hill_climb_substitution(token_seq: list[str], restarts: int = 4, iters_per_restart: int = 2000) -> tuple[float, str, dict[str, str]]:
    uniq = sorted(list(set(token_seq)))
    tok2idx = {tok: i for i, tok in enumerate(uniq)}
    seq_idx = [tok2idx[tok] for tok in token_seq]
    n_tokens = len(uniq)

    global_best_score = -999.0
    global_best_text = ""
    global_best_key = {}

    for r in range(restarts):
        # Shuffled initial mapping
        letters = list(ALPHABET_25[:n_tokens])
        random.shuffle(letters)
        curr_key = letters.copy()
        text = "".join(curr_key[idx] for idx in seq_idx)
        best_score = qg_score(text)

        for step in range(iters_per_restart):
            i, j = random.sample(range(n_tokens), 2)
            curr_key[i], curr_key[j] = curr_key[j], curr_key[i]
            text = "".join(curr_key[idx] for idx in seq_idx)
            score = qg_score(text)
            if score > best_score:
                best_score = score
            else:
                curr_key[i], curr_key[j] = curr_key[j], curr_key[i]

        if best_score > global_best_score:
            global_best_score = best_score
            global_best_text = "".join(curr_key[idx] for idx in seq_idx)
            global_best_key = {tok: curr_key[tok2idx[tok]] for tok in uniq}

    return global_best_score, global_best_text, global_best_key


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

    # Control 2: Tokenizer verification
    tok_d = tokenize_dbbi(DBBI)
    tok_f = tokenize_faed(FAED)
    assert len(tok_d) == 63, f"dbbi tokens fail {len(tok_d)}"
    assert len(tok_f) == 436, f"faed tokens fail {len(tok_f)}"
    assert len(set(tok_f)) == 25, f"Expected 25 unique tokens in faed, got {len(set(tok_f))}"
    print(f"  [CTRL 2 PASS] Tokenización verificada: dbbi = 63 tokens, faed = 436 tokens (25 tokens únicos)")

    # Control 3: Mask partition verification (50 + 41 == 91)
    _, mp, mo = get_dbbi_masks()
    assert mp.sum() == 50 and mo.sum() == 41
    print(f"  [CTRL 3 PASS] Partición exacta verificada: 50 celdas emparejadas + 41 huérfanas = 91")

    # Ablation 1: Mutating one token in sequence breaks decoded output identity
    tok_test = tok_f[:20]
    tok_bad = tok_test.copy()
    tok_bad[0] = "ii" if tok_bad[0] != "ii" else "a"
    key_dummy = {tok: chr(65 + i) for i, tok in enumerate(sorted(set(tok_test + tok_bad)))}
    txt_orig = "".join(key_dummy[t] for t in tok_test)
    txt_bad = "".join(key_dummy[t] for t in tok_bad)
    assert txt_orig != txt_bad
    print("  [ABL 1 PASS] Mutación unitaria de token altera texto descifrado y preserva sensibilidad")


def main():
    t_start_exp = time.time()
    random.seed(42)  # Reproducibility
    np.random.seed(42)

    print("Hola jahm1997!")
    run_controls()

    print("\n" + "=" * 80)
    print("=== [1] EXTRACCION Y NORMALIZACION DE TOKENS ===")
    print("=" * 80)

    tok_d = tokenize_dbbi(DBBI)
    tok_f = tokenize_faed(FAED)
    d_grid, mask_pair, mask_orph = get_dbbi_masks()
    r4_str = "".join(d_grid[4])
    r4_argsort = np.argsort(list(r4_str), kind="stable")
    wall_cols = [4, 6, 10]
    clean_cols = [c for c in range(13) if c not in wall_cols]

    print(f"Tokens dbbi: {len(tok_d)} tokens (ej: {tok_d[:8]}...)")
    print(f"Tokens faed: {len(tok_f)} tokens (ej: {tok_f[:8]}...)")
    print(f"Tokens únicos en faed (25 tokens): {sorted(list(set(tok_f)))}")
    print(f"R4 de dbbi (13 chars): '{r4_str}' -> argsort (orden columnar): {r4_argsort.tolist()}")
    print(f"Columnas Muros C04, C06, C10: {wall_cols} | Columnas limpias (10): {clean_cols}")

    print("\n" + "=" * 80)
    print("=== [2] GENERACION DE PERMUTACIONES GEOMETRICAS DE TOKENS ===")
    print("=" * 80)

    permutations = {}

    # 1. Secuencia original de tokens
    permutations["01_faed_tokens_raw"] = tok_f

    # 2. Transposición columnar basada en R4 (ancho 13)
    n_rows_13 = len(tok_f) // 13  # 33 filas = 429 tokens
    grid_13 = np.array(tok_f[:429]).reshape(n_rows_13, 13)
    grid_r4_col = grid_13[:, r4_argsort]
    tok_r4_col = list(grid_r4_col.flatten(order="F"))  # Lectura por columnas en orden de R4
    tok_r4_row = list(grid_r4_col.flatten(order="C"))  # Lectura por filas en orden de R4
    permutations["02_faed_r4_col_transposed"] = tok_r4_col
    permutations["03_faed_r4_row_reordered"] = tok_r4_row

    # 3. Transposición columnar clásica de ancho 13 (sin permutar columnas)
    tok_w13_col = list(grid_13.flatten(order="F"))
    permutations["04_faed_w13_col_transposed"] = tok_w13_col

    # 4. Transposición columnar de ancho 7 (rejilla de 7 filas de dbbi)
    n_rows_7 = len(tok_f) // 7  # 62 filas = 434 tokens
    grid_7 = np.array(tok_f[:434]).reshape(n_rows_7, 7)
    # Col order por primera columna de dbbi
    col_order_7 = np.argsort([ord(c) for c in d_grid[:, 0]], kind="stable")
    tok_w7_col = list(grid_7[:, col_order_7].flatten(order="F"))
    permutations["05_faed_w7_col_transposed"] = tok_w7_col

    # 5. Enrutamiento Cardano bloque a bloque (50 parejas primero, luego 41 huérfanas)
    mp_flat = mask_pair.flatten()
    mo_flat = mask_orph.flatten()
    tok_cardano_pairs = []
    tok_cardano_orphs = []
    for k in range(4):  # 4 bloques de 91 = 364 tokens
        b = np.array(tok_f[k * 91 : (k + 1) * 91])
        tok_cardano_pairs.extend(list(b[mp_flat == 1]))
        tok_cardano_orphs.extend(list(b[mo_flat == 1]))
    tok_cardano_pairs.extend(tok_f[364:])
    tok_cardano_orphs.extend(tok_f[364:])
    permutations["06_faed_cardano_pairs_first"] = tok_cardano_pairs
    permutations["07_faed_cardano_orphs_first"] = tok_cardano_orphs

    # 6. Permutación por argsort numérico de dbbi (91 posiciones)
    d_nums = np.array([ord(c) - 96 for c in DBBI])
    d_argsort = np.argsort(d_nums, kind="stable")
    tok_dbbi_argsort = []
    for k in range(4):
        b = np.array(tok_f[k * 91 : (k + 1) * 91])
        tok_dbbi_argsort.extend(list(b[d_argsort]))
    tok_dbbi_argsort.extend(tok_f[364:])
    permutations["08_faed_dbbi_argsort_perm"] = tok_dbbi_argsort

    # 7. Separación de Muros (10 columnas limpias primero, luego 3 muros C04, C06, C10)
    tok_clean_first = []
    tok_walls_first = []
    for k in range(4):
        b_mat = np.array(tok_f[k * 91 : (k + 1) * 91]).reshape(7, 13)
        clean_part = list(b_mat[:, clean_cols].flatten())
        wall_part = list(b_mat[:, wall_cols].flatten())
        tok_clean_first.extend(clean_part + wall_part)
        tok_walls_first.extend(wall_part + clean_part)
    tok_clean_first.extend(tok_f[364:])
    tok_walls_first.extend(tok_f[364:])
    permutations["09_faed_clean70_cols_first"] = tok_clean_first
    permutations["10_faed_wall_cols_first"] = tok_walls_first

    for pname, pseq in permutations.items():
        print(f"  {pname:<30}: {len(pseq)} tokens | Muestra: {pseq[:8]}...")

    print("\n" + "=" * 80)
    print("=== [3] OPTIMIZACION LEXICA (HILL-CLIMBING MONOALFABETICO POR CUADRIGRAMAS) ===")
    print("=" * 80)

    results_hc = []
    for pname, pseq in permutations.items():
        t0_hc = time.time()
        score, text_decoded, best_key = hill_climb_substitution(pseq, restarts=5, iters_per_restart=2500)
        dt_hc = time.time() - t0_hc
        print(f"[{pname}] QG={score:.3f} ({dt_hc:.2f}s)")
        print(f"  Texto: {text_decoded[:70]}...")
        results_hc.append((score, pname, text_decoded, best_key))

    results_hc.sort(key=lambda x: x[0], reverse=True)

    print("\n" + "=" * 80)
    print("=== TOP 10 TEXTOS PLANOS RESULTANTES DE HILL-CLIMBING ===")
    print("=" * 80)
    for rank, (score, pname, text_dec, key_used) in enumerate(results_hc[:10], start=1):
        preview = text_dec[:65]
        print(f"  #{rank:02d}: {preview} (QG={score:.3f}) <- {pname}")

    print("\n" + "=" * 80)
    print("=== [4] EVALUACION RIGUROSA EN ORACULO AES (gsmg_oracle) ===")
    print("=" * 80)

    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]

    # Construir passphrases de los mejores candidatos
    pws: set[bytes] = set()
    for score, pname, text_dec, _ in results_hc:
        s = text_dec
        for cand_str in [s, s.lower(), s.upper(), s[:16], s[:24], s[:32], s[:64]]:
            b = cand_str.encode("utf-8", errors="ignore")
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
            pws.add(hashlib.md5(b).hexdigest().encode("ascii"))

            # Cosmic recipe
            cb1 = ("479484matrixsumlistciaobellao" + cand_str).encode("utf-8")
            cb2 = (cand_str + "479484matrixsumlistciaobellao").encode("utf-8")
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
    print(f"EXP 576 COMPLETADO CON EXITO en {time.time() - t_start_exp:.2f}s (Hits={hits_found})")
    print("=" * 80)


if __name__ == "__main__":
    main()
