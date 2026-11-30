"""
EXP 578: Simulated Annealing Léxico y Solver con Diccionario sobre los 63 Tokens de dbbi
usando Escapes Nativos ('b' y 'e') y Geometría de Rejilla 7x13.
Protocolo estricto de ingeniería /strict-compliance con controles positivos y de ablación.
"""

import base64
import hashlib
import math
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

# Frecuencia estándar del inglés para hasta 25 símbolos
FREQ_ENGLISH_25 = "ETAOINSHRDLCUMWFGYPBVKXQZ"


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


def load_dictionary() -> set[str]:
    words = set()
    bip_file = BASE_DIR / "wordlist_bip39.txt"
    if bip_file.exists():
        with open(bip_file, "r", encoding="utf-8") as f:
            for line in f:
                w = line.strip().upper()
                if 3 <= len(w) <= 8:
                    words.add(w)

    common_english = [
        "THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "BUT",
        "HIS", "FROM", "THEY", "WORD", "WHAT", "SOME", "WERE", "TIME", "EACH", "TELL",
        "DOES", "WANT", "WELL", "ALSO", "PLAY", "SMALL", "END", "PUT", "HOME", "READ",
        "HAND", "PORT", "LARGE", "SPELL", "ADD", "EVEN", "LAND", "HERE", "MUST", "BIG",
        "HIGH", "SUCH", "FOLLOW", "ACT", "WHY", "ASK", "MEN", "CHANGE", "WENT", "LIGHT",
        "KIND", "OFF", "NEED", "HOUSE", "TRY", "AGAIN", "POINT", "WORLD", "NEAR", "BUILD",
        "SELF", "EARTH", "HEAD", "STAND", "OWN", "PAGE", "FOUND", "ANSWER", "STILL", "LEARN",
        "COVER", "FOOD", "SUN", "FOUR", "BETWEEN", "STATE", "KEEP", "EYE", "NEVER", "LAST",
        "LET", "THOUGHT", "CITY", "TREE", "CROSS", "HARD", "START", "MIGHT", "STORY", "SAW",
        "FAR", "SEA", "DRAW", "LEFT", "LATE", "RUN", "WHILE", "PRESS", "CLOSE", "NIGHT",
        "REAL", "LIFE", "FEW", "NORTH", "OPEN", "SEEM", "NEXT", "WHITE", "BEGIN", "WALK",
        "CARE", "SECOND", "BOOK", "TOOK", "ROOM", "FRIEND", "IDEA", "STOP", "ONCE", "BASE",
        "HEAR", "SURE", "WATCH", "FACE", "MAIN", "ENOUGH", "PLAIN", "READY", "ABOVE", "EVER",
        "RED", "LIST", "THOUGH", "FEEL", "TALK", "SOON", "BODY", "LEAVE", "DOOR", "BLACK",
        "SHORT", "WIND", "QUESTION", "HALF", "ROCK", "ORDER", "FIRE", "SOUTH", "PASS", "SINCE",
        "TOP", "WHOLE", "SPACE", "HEARD", "BEST", "HOUR", "BETTER", "TRUE", "FIVE", "STEP",
        "EARLY", "HOLD", "WEST", "FAST", "SING", "LISTEN", "TABLE", "LESS", "TEN", "SIMPLE",
        "WAR", "LOVE", "PERSON", "MONEY", "ROAD", "RULE", "COLD", "NOTICE", "VOICE", "UNIT",
        "POWER", "TOWN", "FINE", "LEAD", "DARK", "NOTE", "WAIT", "PLAN", "STAR", "REST",
        "ABLE", "DONE", "DRIVE", "WEEK", "FINAL", "GREEN", "QUICK", "WARM", "FREE", "MIND",
        "CLEAR", "FACT", "STREET", "FULL", "FORCE", "BLUE", "DEEP", "MOON", "FOOT", "TEST",
        "GOLD", "DRY", "GAME", "SHAPE", "HOT", "HEAT", "FILL", "EAST", "EASTER", "COIN",
        "FARM", "HOOD", "NUT", "HIP", "LEG", "ALL", "NEW", "ARM"
    ]
    for w in common_english:
        words.add(w)
    return words


DICT_WORDS = load_dictionary()


def qg_score(text: str) -> float:
    letters = "".join(c for c in text.upper() if "A" <= c <= "Z")
    if len(letters) < 4:
        return QG_FLOOR * 4
    return sum(QG.get(letters[i : i + 4], QG_FLOOR) for i in range(len(letters) - 3)) / (len(letters) - 3)


def count_dictionary_words(text: str) -> tuple[int, list[str]]:
    upper_text = text.upper()
    found_words = []
    for length in range(8, 2, -1):
        for i in range(len(upper_text) - length + 1):
            sub = upper_text[i : i + length]
            if sub in DICT_WORDS:
                found_words.append(sub)
    return len(found_words), found_words[:12]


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


def solve_dbbi_annealing(token_seq: list[str], restarts: int = 8, steps: int = 3500) -> tuple[float, str, dict[str, str], list[str]]:
    uniq = sorted(list(set(token_seq)))
    tok2idx = {tok: i for i, tok in enumerate(uniq)}
    seq_idx = [tok2idx[tok] for tok in token_seq]
    n_tokens = len(uniq)

    global_best_composite = -999.0
    global_best_qg = -999.0
    global_best_text = ""
    global_best_key = {}
    global_best_words = []

    cnt = Counter(token_seq)
    sorted_toks = [t for t, _ in cnt.most_common()]

    for r in range(restarts):
        if r == 0:
            init_map = {tok: FREQ_ENGLISH_25[i] for i, tok in enumerate(sorted_toks)}
            curr_key = [init_map[tok] for tok in uniq]
        else:
            letters = list(FREQ_ENGLISH_25[:n_tokens])
            if r % 2 == 0:
                random.shuffle(letters[6:])
            else:
                random.shuffle(letters)
            curr_key = letters.copy()

        text = "".join(curr_key[idx] for idx in seq_idx)
        q_sc = qg_score(text)
        w_cnt, words = count_dictionary_words(text)
        composite = q_sc + (w_cnt * 0.05)

        curr_comp = composite
        best_comp = composite
        best_q = q_sc
        best_t = text
        best_k = curr_key.copy()
        best_w = words

        t_start = 0.4
        t_end = 0.005
        decay = math.exp(math.log(t_end / t_start) / steps)
        t = t_start

        for step in range(steps):
            i, j = random.sample(range(n_tokens), 2)
            curr_key[i], curr_key[j] = curr_key[j], curr_key[i]
            cand_text = "".join(curr_key[idx] for idx in seq_idx)
            cand_q = qg_score(cand_text)

            if cand_q > -7.0:
                cw_cnt, c_words = count_dictionary_words(cand_text)
                cand_comp = cand_q + (cw_cnt * 0.05)
            else:
                cand_comp = cand_q
                cw_cnt, c_words = 0, []

            delta = cand_comp - curr_comp

            if delta > 0 or math.exp(delta / t) > random.random():
                curr_comp = cand_comp
                if cand_comp > best_comp:
                    best_comp = cand_comp
                    best_q = cand_q
                    best_t = cand_text
                    best_k = curr_key.copy()
                    best_w = c_words
            else:
                curr_key[i], curr_key[j] = curr_key[j], curr_key[i]

            t *= decay

        if best_comp > global_best_composite:
            global_best_composite = best_comp
            global_best_qg = best_q
            global_best_text = best_t
            global_best_key = {tok: best_k[tok2idx[tok]] for tok in uniq}
            global_best_words = best_w

    return global_best_qg, global_best_text, global_best_key, global_best_words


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

    # Control 2: dbbi Tokenization verification
    tok_d = tokenize_dbbi(DBBI)
    assert len(tok_d) == 63, f"dbbi tokens fail {len(tok_d)}"
    assert len(set(tok_d)) == 19, f"Expected 19 unique tokens in dbbi, got {len(set(tok_d))}"
    print(f"  [CTRL 2 PASS] Tokenización de dbbi verificada: exactamente 63 tokens (19 tokens únicos)")

    # Control 3: Mask partition verification (50 + 41 == 91)
    _, mp, mo = get_dbbi_masks()
    assert mp.sum() == 50 and mo.sum() == 41
    print(f"  [CTRL 3 PASS] Partición exacta verificada: 50 celdas emparejadas + 41 huérfanas = 91")

    # Ablation 1: Mutating one token in dbbi sequence changes quadgram score and key mapping
    tok_bad = tok_d.copy()
    tok_bad[10] = "z"  # Unique mutation in token stream
    key_d = {tok: chr(65 + i) for i, tok in enumerate(sorted(set(tok_d + ["z"])))}
    t_orig = "".join(key_d[t] for t in tok_d)
    t_bad = "".join(key_d[t] for t in tok_bad)
    assert t_orig != t_bad
    assert qg_score(t_orig) != qg_score(t_bad)
    print("  [ABL 1 PASS] Mutación unitaria altera score de quadgramas y preserva sensibilidad")


def main():
    t_start_exp = time.time()
    random.seed(42)
    np.random.seed(42)

    print("Hola jahm1997!")
    run_controls()

    print("\n" + "=" * 80)
    print("=== [1] TOKENIZACION Y TABLA DE FRECUENCIAS DE dbbi ===")
    print("=" * 80)

    tok_d = tokenize_dbbi(DBBI)
    d_grid, mask_pair, mask_orph = get_dbbi_masks()
    r4_str = "".join(d_grid[4])
    r4_argsort = np.argsort(list(r4_str), kind="stable")
    wall_cols = [4, 6, 10]
    clean_cols = [c for c in range(13) if c not in wall_cols]

    cnt_tokens = Counter(tok_d)
    print(f"Total tokens en dbbi: {len(tok_d)} (exactamente 63 tokens = 7 x 9)")
    print(f"Tokens únicos en dbbi: {len(cnt_tokens)} tokens")
    print("Tabla de frecuencias de los 19 tokens de dbbi:")
    for rank, (tok, count) in enumerate(cnt_tokens.most_common(), start=1):
        freq_pct = (count / len(tok_d)) * 100
        print(f"  #{rank:02d}: token='{tok:<2}' | cuenta={count:2d} ({freq_pct:.1f}%) -> Freq sugerida: '{FREQ_ENGLISH_25[rank-1]}'")

    # Generación de permutaciones geométricas de dbbi
    dbbi_sequences = {}

    # 1. dbbi tokens en orden natural (row-major)
    dbbi_sequences["01_dbbi_tokens_raw"] = tok_d

    # 2. dbbi tokens leídos por columnas de la matriz 7x13
    dbbi_col_major_chars = "".join(d_grid.flatten(order="F"))
    tok_col_major = tokenize_dbbi(dbbi_col_major_chars)
    dbbi_sequences["02_dbbi_tokens_col_major_7x13"] = tok_col_major

    # 3. 63 tokens dispuestos en rejilla 7x9 y leídos por columnas
    grid_7x9 = np.array(tok_d).reshape(7, 9)
    tok_7x9_cols = list(grid_7x9.flatten(order="F"))
    dbbi_sequences["03_dbbi_tokens_7x9_cols"] = tok_7x9_cols

    # 4. 63 tokens dispuestos en rejilla 9x7 y leídos por columnas
    grid_9x7 = np.array(tok_d).reshape(9, 7)
    tok_9x7_cols = list(grid_9x7.flatten(order="F"))
    dbbi_sequences["04_dbbi_tokens_9x7_cols"] = tok_9x7_cols

    # 5. dbbi reordenado por columnas en orden de la clave R4 (argsort)
    dbbi_r4_reordered = "".join(d_grid[:, r4_argsort].flatten(order="C"))
    tok_r4_reord = tokenize_dbbi(dbbi_r4_reordered)
    dbbi_sequences["05_dbbi_tokens_r4_col_reordered"] = tok_r4_reord

    # 6. dbbi con columnas de muros al final (clean70 primero)
    dbbi_clean_first = "".join(d_grid[:, clean_cols + wall_cols].flatten(order="C"))
    tok_clean_first = tokenize_dbbi(dbbi_clean_first)
    dbbi_sequences["06_dbbi_tokens_clean_cols_first"] = tok_clean_first

    # 7. dbbi filtrado por máscara de Cardano (41 huérfanas primero, luego 50 pares)
    mp_flat = mask_pair.flatten()
    mo_flat = mask_orph.flatten()
    d_flat = np.array(list(DBBI))
    dbbi_cardano_orphs_first = "".join(d_flat[mo_flat == 1]) + "".join(d_flat[mp_flat == 1])
    tok_cardano_orphs = tokenize_dbbi(dbbi_cardano_orphs_first)
    dbbi_sequences["07_dbbi_tokens_cardano_orphs_first"] = tok_cardano_orphs

    # 8. dbbi filtrado por máscara de Cardano (50 pares primero, luego 41 huérfanas)
    dbbi_cardano_pairs_first = "".join(d_flat[mp_flat == 1]) + "".join(d_flat[mo_flat == 1])
    tok_cardano_pairs = tokenize_dbbi(dbbi_cardano_pairs_first)
    dbbi_sequences["08_dbbi_tokens_cardano_pairs_first"] = tok_cardano_pairs

    print("\n" + "=" * 80)
    print("=== [2] SIMULATED ANNEALING CON DICCIONARIO SOBRE dbbi ===")
    print("=" * 80)

    solved_dbbi = []
    for sname, s_tokens in dbbi_sequences.items():
        t0_s = time.time()
        score_qg, decoded_txt, key_map, matched_words = solve_dbbi_annealing(s_tokens, restarts=8, steps=3500)
        dt_s = time.time() - t0_s
        print(f"\n--- [{sname}] ({len(s_tokens)} tokens) en {dt_s:.2f}s ---")
        print(f"  Score Quadgramas   : {score_qg:.3f}")
        print(f"  Palabras detectadas: {len(matched_words)} {matched_words}")
        print(f"  Mapeo de Clave     : {sorted(key_map.items())[:8]}...")
        print(f"  Texto decodificado : '{decoded_txt}'")
        solved_dbbi.append((score_qg, sname, decoded_txt, key_map, matched_words))

    solved_dbbi.sort(key=lambda x: x[0], reverse=True)

    print("\n" + "=" * 80)
    print("=== RANKING DE MEJORES TEXTOS PLANOS RESULTANTES DE dbbi ===")
    print("=" * 80)
    for rank, (score, sname, txt_dec, kmap, wds) in enumerate(solved_dbbi, start=1):
        print(f"  #{rank:02d}: '{txt_dec}' (QG={score:.3f}, words={wds[:5]}) <- {sname}")

    print("\n" + "=" * 80)
    print("=== [3] VERIFICACION CRIPTOGRAFICA Y ORACULO AES (gsmg_oracle) ===")
    print("=" * 80)

    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]

    pws: set[bytes] = set()
    for sc, sname, text_dec, kmap, wds in solved_dbbi:
        candidates = [
            text_dec,
            text_dec.lower(),
            text_dec.upper(),
            text_dec[:16],
            text_dec[:24],
            text_dec[:32],
            text_dec[:48],
        ]
        # Palabras detectadas concatenadas
        if wds:
            candidates.append("".join(wds[:4]).lower())
            candidates.append("".join(wds[:4]).upper())
            for w in wds:
                candidates.append(w.lower())
                candidates.append(w.upper())

        for cand_str in candidates:
            b = cand_str.encode("utf-8", errors="ignore")
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
            pws.add(hashlib.md5(b).hexdigest().encode("ascii"))

            # Receta cósmica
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
    print(f"EXP 578 COMPLETADO CON EXITO en {time.time() - t_start_exp:.2f}s (Hits={hits_found})")
    print("=" * 80)


if __name__ == "__main__":
    main()
