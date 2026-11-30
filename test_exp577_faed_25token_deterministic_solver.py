"""
EXP 577: Solver Determinista y Búsqueda Estocástica Guiada por Frecuencias y Diccionario
sobre el Alfabeto de 25 Tokens de faed (VIC) y la Plantilla de Cardano de dbbi.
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

# Alfabeto inglés estándar de 25 letras en orden de frecuencia decreciente (sin 'J')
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
        "GOLD", "DRY", "GAME", "SHAPE", "HOT", "HEAT", "FILL", "EAST", "EASTER", "COIN"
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
    # Sliding window search for 3..8 letter words
    for length in range(8, 2, -1):
        for i in range(len(upper_text) - length + 1):
            sub = upper_text[i : i + length]
            if sub in DICT_WORDS:
                found_words.append(sub)
    return len(found_words), found_words[:10]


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


def solve_mono_annealing(token_seq: list[str], restarts: int = 6, steps: int = 4000) -> tuple[float, str, dict[str, str], list[str]]:
    uniq = sorted(list(set(token_seq)))
    tok2idx = {tok: i for i, tok in enumerate(uniq)}
    seq_idx = [tok2idx[tok] for tok in token_seq]
    n_tokens = len(uniq)

    global_best_composite = -999.0
    global_best_qg = -999.0
    global_best_text = ""
    global_best_key = {}
    global_best_words = []

    # Frequency analysis
    cnt = Counter(token_seq)
    sorted_toks = [t for t, _ in cnt.most_common()]

    for r in range(restarts):
        if r == 0:
            # Deterministic frequency initialization
            init_map = {tok: FREQ_ENGLISH_25[i] for i, tok in enumerate(sorted_toks)}
            curr_key = [init_map[tok] for tok in uniq]
        else:
            # Perturbed frequency initialization
            letters = list(FREQ_ENGLISH_25[:n_tokens])
            # slight jitter on lower frequencies
            if r % 2 == 0:
                random.shuffle(letters[8:])
            else:
                random.shuffle(letters)
            curr_key = letters.copy()

        text = "".join(curr_key[idx] for idx in seq_idx)
        q_sc = qg_score(text)
        w_cnt, words = count_dictionary_words(text)
        composite = q_sc + (w_cnt * 0.05)

        curr_composite = composite
        best_composite = composite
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

            # Fast evaluation: check dictionary only if quadgrams are promising
            if cand_q > -7.2:
                cw_cnt, c_words = count_dictionary_words(cand_text)
                cand_comp = cand_q + (cw_cnt * 0.05)
            else:
                cand_comp = cand_q
                cw_cnt, c_words = 0, []

            delta = cand_comp - curr_composite

            if delta > 0 or math.exp(delta / t) > random.random():
                curr_composite = cand_comp
                if cand_comp > best_composite:
                    best_composite = cand_comp
                    best_q = cand_q
                    best_t = cand_text
                    best_k = curr_key.copy()
                    best_w = c_words
            else:
                curr_key[i], curr_key[j] = curr_key[j], curr_key[i]

            t *= decay

        if best_composite > global_best_composite:
            global_best_composite = best_composite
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

    # Ablation 1: Mutating one token in sequence changes quadgram score and key recovery
    tok_test = tok_f[:30]
    tok_bad = tok_test.copy()
    tok_bad[0] = "ii" if tok_bad[0] != "ii" else "a"
    key_d = {tok: chr(65 + i) for i, tok in enumerate(sorted(set(tok_test + tok_bad)))}
    t_orig = "".join(key_d[t] for t in tok_test)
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
    print("=== [1] RECONSTRUCCION DEL ALFABETO DE 25 TOKENS DE faed Y CARDANO ===")
    print("=" * 80)

    tok_d = tokenize_dbbi(DBBI)
    tok_f = tokenize_faed(FAED)
    d_grid, mask_pair, mask_orph = get_dbbi_masks()
    mp_flat = mask_pair.flatten()
    mo_flat = mask_orph.flatten()

    cnt_tokens = Counter(tok_f)
    sorted_unique = [t for t, _ in cnt_tokens.most_common()]
    print(f"Total tokens en faed: {len(tok_f)} | Tokens únicos: {len(sorted_unique)}")
    print("Tabla de frecuencias de los 25 tokens en faed:")
    for rank, (tok, count) in enumerate(cnt_tokens.most_common(), start=1):
        freq_pct = (count / len(tok_f)) * 100
        print(f"  #{rank:02d}: token='{tok:<2}' | cuenta={count:2d} ({freq_pct:.1f}%) -> Freq sugerida: '{FREQ_ENGLISH_25[rank-1]}'")

    # Variantes de ordenamiento basadas en Cardano y EXP 576
    sequences_to_solve = {}

    # 1. 07_faed_cardano_orphs_first (236 tokens: huérfanas de los 4 bloques + tail)
    tok_cardano_orphs = []
    for k in range(4):
        b = np.array(tok_f[k * 91 : (k + 1) * 91])
        tok_cardano_orphs.extend(list(b[mo_flat == 1]))
    tok_cardano_orphs.extend(tok_f[364:])
    sequences_to_solve["01_faed_cardano_orphs_only_236"] = tok_cardano_orphs

    # 2. faed_cardano_orphs_then_pairs_full (436 tokens: huérfanas primero, luego parejas en cada bloque)
    tok_orphs_then_pairs = []
    for k in range(4):
        b = np.array(tok_f[k * 91 : (k + 1) * 91])
        tok_orphs_then_pairs.extend(list(b[mo_flat == 1]) + list(b[mp_flat == 1]))
    tok_orphs_then_pairs.extend(tok_f[364:])
    sequences_to_solve["02_faed_cardano_orphs_then_pairs_436"] = tok_orphs_then_pairs

    # 3. faed_cardano_pairs_then_orphs_full (436 tokens: parejas primero, luego huérfanas en cada bloque)
    tok_pairs_then_orphs = []
    for k in range(4):
        b = np.array(tok_f[k * 91 : (k + 1) * 91])
        tok_pairs_then_orphs.extend(list(b[mp_flat == 1]) + list(b[mo_flat == 1]))
    tok_pairs_then_orphs.extend(tok_f[364:])
    sequences_to_solve["03_faed_cardano_pairs_then_orphs_436"] = tok_pairs_then_orphs

    # 4. faed_r4_col_transposed (429 tokens: transposición columnar con clave R4)
    r4_str = "".join(d_grid[4])
    r4_argsort = np.argsort(list(r4_str), kind="stable")
    grid_13 = np.array(tok_f[:429]).reshape(33, 13)[:, r4_argsort]
    tok_r4_col = list(grid_13.flatten(order="F"))
    sequences_to_solve["04_faed_r4_col_transposed_429"] = tok_r4_col

    # 5. faed_tokens_raw (436 tokens crudos)
    sequences_to_solve["05_faed_tokens_raw_436"] = tok_f

    print("\n" + "=" * 80)
    print("=== [2] SOLVER DETERMINISTA Y SIMULATED ANNEALING CON DICCIONARIO ===")
    print("=" * 80)

    solved_candidates = []
    for sname, s_tokens in sequences_to_solve.items():
        t0_s = time.time()
        score_qg, decoded_txt, key_map, matched_words = solve_mono_annealing(s_tokens, restarts=6, steps=4000)
        dt_s = time.time() - t0_s
        print(f"\n--- [{sname}] ({len(s_tokens)} tokens) en {dt_s:.2f}s ---")
        print(f"  Score Quadgramas   : {score_qg:.3f}")
        print(f"  Palabras detectadas: {len(matched_words)} {matched_words[:8]}")
        print(f"  Mapeo de Clave     : {sorted(key_map.items())[:10]}...")
        print(f"  Texto decodificado : {decoded_txt[:75]}...")
        solved_candidates.append((score_qg, sname, decoded_txt, key_map, matched_words))

    solved_candidates.sort(key=lambda x: x[0], reverse=True)

    print("\n" + "=" * 80)
    print("=== [3] EXTRACCION Y CORRESPONDENCIA DE 63 TOKENS CONTRA dbbi ===")
    print("=" * 80)

    # Correspondencia de los 63 tokens
    best_top = solved_candidates[0]
    best_text = best_top[2]
    best_key = best_top[3]
    print(f"Mejor secuencia: {best_top[1]} (QG = {best_top[0]:.3f})")

    # Extraer los primeros 63 tokens decodificados
    faed_63_plain = best_text[:63]
    print(f"\nfaed (primeros 63 tokens decodificados) : '{faed_63_plain}'")
    print(f"dbbi (tokens crudos, 63 tokens)         : {tok_d[:12]}...")

    # Modular cross en base 25 / mod 26
    # Convertir caracteres de faed_63_plain y tokens de dbbi
    cross_diff_letters = []
    cross_xor_letters = []
    for i in range(min(len(faed_63_plain), len(tok_d))):
        c_f = ord(faed_63_plain[i]) - ord("A")
        # map dbbi token to number
        d_tok = tok_d[i]
        c_d = sum(ord(c) - ord("a") + 1 for c in d_tok)
        diff_val = (c_f - c_d) % 26
        xor_val = (c_f ^ c_d) % 26
        cross_diff_letters.append(chr(ord("a") + diff_val))
        cross_xor_letters.append(chr(ord("a") + xor_val))

    str_cross_diff = "".join(cross_diff_letters)
    str_cross_xor = "".join(cross_xor_letters)
    qg_cdiff = qg_score(str_cross_diff)
    qg_cxor = qg_score(str_cross_xor)

    print(f"Cruce modular (faed_63 - dbbi_63 mod 26): '{str_cross_diff}' [QG={qg_cdiff:.3f}]")
    print(f"Cruce modular (faed_63 ^ dbbi_63 mod 26): '{str_cross_xor}' [QG={qg_cxor:.3f}]")

    print("\n" + "=" * 80)
    print("=== [4] EVALUACION RIGUROSA EN ORACULO AES (gsmg_oracle) ===")
    print("=" * 80)

    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]

    pws: set[bytes] = set()
    # Add decoded plaintexts from all solver variants
    for sc, sname, text_dec, kmap, wds in solved_candidates:
        candidates_to_add = [
            text_dec,
            text_dec.lower(),
            text_dec[:16],
            text_dec[:24],
            text_dec[:32],
            text_dec[:64],
            text_dec[:63],
        ]
        # Also add matched words concatenated
        if wds:
            candidates_to_add.append("".join(wds[:5]).lower())
            candidates_to_add.append("".join(wds[:5]).upper())

        for cand_str in candidates_to_add:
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

    # Also add the cross 63 strings
    for s_cross in [str_cross_diff, str_cross_xor]:
        for cs in [s_cross, s_cross.lower(), s_cross.upper(), s_cross[:16], s_cross[:32]]:
            b = cs.encode("utf-8")
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
            cb = ("479484matrixsumlistciaobellao" + cs).encode("utf-8")
            pws.add(cb)
            pws.add(hashlib.sha256(cb).hexdigest().encode("ascii"))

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
    print(f"EXP 577 COMPLETADO CON EXITO en {time.time() - t_start_exp:.2f}s (Hits={hits_found})")
    print("=" * 80)


if __name__ == "__main__":
    main()
