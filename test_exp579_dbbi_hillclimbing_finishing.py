"""
EXP 579: Refinamiento Léxico Local por Hill-Climbing Exhaustivo de Precisión,
Filtro de Penalización de Vocales y Cruce Posicional de dbbi contra Palabras Clave de Terminal.
Protocolo estricto de ingeniería /strict-compliance con controles positivos y de ablación.
"""

import base64
import hashlib
import itertools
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

FREQ_ENGLISH_25 = "ETAOINSHRDLCUMWFGYPBVKXQZ"
VOWELS = set("AEIOUY")

# Palabras clave históricas descubiertas en la sesión de terminal (Exp 361 y M91)
TERMINAL_KEYWORDS = [
    "YOU WON", "YOUWON",
    "QUIT",
    "DESK",
    "SEEDS QUICK", "SEEDSQUICK",
    "PRIVATE KEYS BELONG TO HALF",
    "IN CASE YOU MANAGE TO CRACK THIS",
    "OUR FIRST HINT IS YOUR LAST COMMAND",
    "LAST WORDS BEFORE ARCHI CHOICE",
    "ENTER", "MATRIXSUMLIST"
]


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
        "FARM", "HOOD", "NUT", "HIP", "LEG", "ALL", "NEW", "ARM", "SEED", "SEEDS", "DESK",
        "QUIT", "WON", "ONE", "TWO", "THREE", "TERM", "FEED", "RENT", "HAIR", "HAT", "AIR"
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


def vowel_penalty(text: str) -> float:
    pen = 0.0
    cons_streak = 0
    vow_streak = 0
    for c in text.upper():
        if c in VOWELS:
            cons_streak = 0
            vow_streak += 1
            if vow_streak >= 4:
                pen += 1.0
        else:
            vow_streak = 0
            cons_streak += 1
            if cons_streak >= 4:
                pen += 1.0
    return pen


def levenshtein_distance(s1: str, s2: str) -> int:
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr = [i + 1] * (len(s2) + 1)
        for j, c2 in enumerate(s2):
            curr[j + 1] = prev[j] if c1 == c2 else 1 + min(prev[j + 1], curr[j], prev[j])
        prev = curr
    return prev[-1]


def min_sliding_levenshtein(target: str, text: str) -> tuple[int, str]:
    t_clean = "".join(c for c in target.upper() if "A" <= c <= "Z")
    txt_clean = "".join(c for c in text.upper() if "A" <= c <= "Z")
    if len(t_clean) == 0 or len(txt_clean) < len(t_clean):
        return 999, ""
    L = len(t_clean)
    min_dist = 999
    best_sub = ""
    for i in range(len(txt_clean) - L + 1):
        sub = txt_clean[i : i + L]
        dist = levenshtein_distance(t_clean, sub)
        if dist < min_dist:
            min_dist = dist
            best_sub = sub
    return min_dist, best_sub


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


def score_precision_key(key_arr: list[str], seq_idx: list[int]) -> tuple[float, float, str, list[str]]:
    txt = "".join(key_arr[idx] for idx in seq_idx)
    q = qg_score(txt)
    w_cnt, words = count_dictionary_words(txt)
    v_pen = vowel_penalty(txt)
    # Composite objective: Quadgrams + 0.10 * word_count - 0.20 * vowel_penalty
    composite = q + (w_cnt * 0.10) - (v_pen * 0.20)
    return composite, q, txt, words


def refine_key_hillclimbing(token_seq: list[str], seed_key_map: dict[str, str] = None, max_cycles: int = 50) -> tuple[float, str, dict[str, str], list[str]]:
    uniq = sorted(list(set(token_seq)))
    tok2idx = {tok: i for i, tok in enumerate(uniq)}
    seq_idx = [tok2idx[tok] for tok in token_seq]
    n_tokens = len(uniq)

    if seed_key_map:
        curr_key_arr = [seed_key_map.get(t, FREQ_ENGLISH_25[i % len(FREQ_ENGLISH_25)]) for i, t in enumerate(uniq)]
    else:
        cnt = Counter(token_seq)
        sorted_toks = [t for t, _ in cnt.most_common()]
        init_map = {tok: FREQ_ENGLISH_25[i] for i, tok in enumerate(sorted_toks)}
        curr_key_arr = [init_map[tok] for tok in uniq]

    best_comp, best_q, best_txt, best_w = score_precision_key(curr_key_arr, seq_idx)

    # 1. Deterministic Exhaustive Pairwise Swap Hill-Climbing
    improved = True
    cycle = 0
    while improved and cycle < max_cycles:
        cycle += 1
        improved = False
        best_swap = None

        for i, j in itertools.combinations(range(n_tokens), 2):
            curr_key_arr[i], curr_key_arr[j] = curr_key_arr[j], curr_key_arr[i]
            comp, q, txt, wds = score_precision_key(curr_key_arr, seq_idx)
            if comp > best_comp:
                best_comp = comp
                best_q = q
                best_txt = txt
                best_w = wds
                best_swap = (i, j)
                improved = True
            curr_key_arr[i], curr_key_arr[j] = curr_key_arr[j], curr_key_arr[i]

        if improved and best_swap:
            i, j = best_swap
            curr_key_arr[i], curr_key_arr[j] = curr_key_arr[j], curr_key_arr[i]

    # 2. 3-Cycle Swap local escape test
    for _ in range(5):
        best_cycle_swap = None
        for i, j, k in itertools.permutations(range(min(n_tokens, 10)), 3):
            orig_i, orig_j, orig_k = curr_key_arr[i], curr_key_arr[j], curr_key_arr[k]
            curr_key_arr[i], curr_key_arr[j], curr_key_arr[k] = orig_j, orig_k, orig_i
            comp, q, txt, wds = score_precision_key(curr_key_arr, seq_idx)
            if comp > best_comp:
                best_comp = comp
                best_q = q
                best_txt = txt
                best_w = wds
                best_cycle_swap = (i, j, k, orig_j, orig_k, orig_i)
            curr_key_arr[i], curr_key_arr[j], curr_key_arr[k] = orig_i, orig_j, orig_k

        if best_cycle_swap:
            i, j, k, ni, nj, nk = best_cycle_swap
            curr_key_arr[i], curr_key_arr[j], curr_key_arr[k] = ni, nj, nk

    refined_key = {tok: curr_key_arr[tok2idx[tok]] for tok in uniq}
    return best_q, best_txt, refined_key, best_w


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

    # Control 2: Tokenization verification
    tok_d = tokenize_dbbi(DBBI)
    assert len(tok_d) == 63
    print(f"  [CTRL 2 PASS] Tokenización de dbbi verificada: 63 tokens exactos")

    # Control 3: Mask partition verification (50 + 41 == 91)
    _, mp, mo = get_dbbi_masks()
    assert mp.sum() == 50 and mo.sum() == 41
    print(f"  [CTRL 3 PASS] Partición exacta verificada: 50 celdas emparejadas + 41 huérfanas = 91")

    # Ablation 1: Mutating one token alters quadgrams
    tok_bad = tok_d.copy()
    tok_bad[10] = "z"
    k_dummy = {t: chr(65 + i) for i, t in enumerate(sorted(set(tok_d + ["z"])))}
    t_orig = "".join(k_dummy[t] for t in tok_d)
    t_bad = "".join(k_dummy[t] for t in tok_bad)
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
    print("=== [1] CARGA DE SEMILLAS Y SECUENCIAS BASE DE dbbi ===")
    print("=" * 80)

    tok_d = tokenize_dbbi(DBBI)
    d_grid, mask_pair, mask_orph = get_dbbi_masks()
    mp_flat = mask_pair.flatten()
    mo_flat = mask_orph.flatten()
    d_flat = np.array(list(DBBI))

    # Secuencia 1: 08_dbbi_tokens_cardano_pairs_first
    dbbi_cardano_pairs = "".join(d_flat[mp_flat == 1]) + "".join(d_flat[mo_flat == 1])
    tok_cardano_pairs = tokenize_dbbi(dbbi_cardano_pairs)

    # Seed 1 Key from EXP 578
    seed_key_cardano = {
        "a": "G", "bb": "O", "bc": "U", "be": "E", "bf": "H", "bh": "M",
        "c": "T", "d": "N", "eb": "D", "ec": "L", "ee": "W", "ef": "C",
        "eg": "F", "f": "A", "g": "R", "h": "S", "i": "I"
    }

    # Secuencia 2: 04_dbbi_tokens_9x7_cols
    grid_9x7 = np.array(tok_d).reshape(9, 7)
    tok_9x7_cols = list(grid_9x7.flatten(order="F"))

    # Seed 2 Key from EXP 578
    seed_key_9x7 = {
        "a": "D", "ba": "F", "bb": "L", "be": "A", "bf": "E", "bg": "Y",
        "bh": "U", "bi": "P", "c": "R", "d": "S", "eb": "C", "ec": "H",
        "ee": "W", "eg": "N", "eh": "G", "f": "O", "g": "I", "h": "T", "i": "M"
    }

    # Secuencia 3: dbbi tokens raw
    tok_raw = tok_d

    # Secuencia 4: 07_dbbi_tokens_cardano_orphs_first
    dbbi_cardano_orphs = "".join(d_flat[mo_flat == 1]) + "".join(d_flat[mp_flat == 1])
    tok_cardano_orphs = tokenize_dbbi(dbbi_cardano_orphs)

    # Secuencia 5: 03_dbbi_tokens_7x9_cols
    grid_7x9 = np.array(tok_d).reshape(7, 9)
    tok_7x9_cols = list(grid_7x9.flatten(order="F"))

    # Secuencia 6: dbbi col-major 7x13
    dbbi_col_major = "".join(d_grid.flatten(order="F"))
    tok_col_major = tokenize_dbbi(dbbi_col_major)

    test_targets = [
        ("01_cardano_pairs_first_seeded", tok_cardano_pairs, seed_key_cardano),
        ("02_tokens_9x7_cols_seeded", tok_9x7_cols, seed_key_9x7),
        ("03_cardano_pairs_first_unseeded", tok_cardano_pairs, None),
        ("04_tokens_9x7_cols_unseeded", tok_9x7_cols, None),
        ("05_dbbi_tokens_raw_unseeded", tok_raw, None),
        ("06_cardano_orphs_first_unseeded", tok_cardano_orphs, None),
        ("07_tokens_7x9_cols_unseeded", tok_7x9_cols, None),
        ("08_tokens_col_major_unseeded", tok_col_major, None),
    ]

    print("\n" + "=" * 80)
    print("=== [2] HILL-CLIMBING DE PRECISION Y PENALIZACION DE VOCALES ===")
    print("=" * 80)

    refined_results = []
    for tname, tseq, tseed in test_targets:
        t0 = time.time()
        best_q, best_txt, refined_key, best_w = refine_key_hillclimbing(tseq, seed_key_map=tseed)
        dt = time.time() - t0
        print(f"\n--- [{tname}] ({len(tseq)} tokens) en {dt:.2f}s ---")
        print(f"  Score Quadgramas   : {best_q:.3f}")
        print(f"  Palabras detectadas: {len(best_w)} {best_w}")
        print(f"  Texto refinado     : '{best_txt}'")
        refined_results.append((best_q, tname, best_txt, refined_key, best_w))

    refined_results.sort(key=lambda x: x[0], reverse=True)

    print("\n" + "=" * 80)
    print("=== [3] CRUCE POSICIONAL CON PALABRAS CLAVE DE TERMINAL ===")
    print("=" * 80)

    print("Evaluación de distancia mínima de Levenshtein contra palabras clave históricas:")
    alignment_candidates = []
    for best_q, tname, best_txt, refined_key, best_w in refined_results[:5]:
        print(f"\nSecuencia: {tname} (QG={best_q:.3f})")
        print(f"Texto: '{best_txt}'")
        for kw in TERMINAL_KEYWORDS:
            min_dist, matched_sub = min_sliding_levenshtein(kw, best_txt)
            sim_pct = (1.0 - (min_dist / max(len(kw.replace(" ", "")), 1))) * 100
            if sim_pct >= 50.0 or min_dist <= 2:
                print(f"  -> Coincidencia con '{kw}': dist={min_dist} ({sim_pct:.1f}%) | Subcadena: '{matched_sub}'")
                alignment_candidates.append(matched_sub)

    print("\n" + "=" * 80)
    print("=== RANKING DE MEJORES TEXTOS PLANOS REFINADOS ===")
    print("=" * 80)
    for rank, (score, tname, txt_dec, kmap, wds) in enumerate(refined_results, start=1):
        print(f"  #{rank:02d}: '{txt_dec}' (QG={score:.3f}, words={wds[:5]}) <- {tname}")

    print("\n" + "=" * 80)
    print("=== [4] VERIFICACION CRIPTOGRAFICA Y ORACULO AES (gsmg_oracle) ===")
    print("=" * 80)

    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]

    pws: set[bytes] = set()
    for sc, tname, text_dec, kmap, wds in refined_results:
        candidates = [
            text_dec,
            text_dec.lower(),
            text_dec.upper(),
            text_dec[:16],
            text_dec[:24],
            text_dec[:32],
            text_dec[:48],
        ]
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

    for sub_match in alignment_candidates:
        if sub_match:
            b = sub_match.encode("utf-8")
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
            cb = ("479484matrixsumlistciaobellao" + sub_match).encode("utf-8")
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
    print(f"EXP 579 COMPLETADO CON EXITO en {time.time() - t_start_exp:.2f}s (Hits={hits_found})")
    print("=" * 80)


if __name__ == "__main__":
    main()
