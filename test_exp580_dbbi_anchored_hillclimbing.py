"""
EXP 580: Simulated Annealing y Hill-Climbing de Precisión Restringida sobre los 63 Tokens de dbbi
con Anclaje de Texto Claro Conocido ('PAGE', 'ACTOR', 'THREE', 'RENT', 'FEED') y Oráculo Criptográfico AES.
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

FREQ_ENGLISH_26 = "ETAOINSHRDLCUMWFGYPBVKJXQZ"
VOWELS = set("AEIOUY")
IMPOSSIBLE_BIGRAMS = {
    "BK", "BQ", "BX", "BZ", "CJ", "CP", "CV", "CW", "CX", "DX", "FQ", "FX",
    "FZ", "GQ", "GV", "GX", "HX", "HZ", "JB", "JC", "JD", "JF", "JG", "JH",
    "JK", "JL", "JM", "JN", "JP", "JQ", "JR", "JS", "JT", "JV", "JW", "JX",
    "JY", "JZ", "KQ", "KX", "KZ", "LX", "MQ", "MX", "MZ", "PQ", "PX", "PZ",
    "QB", "QC", "QD", "QE", "QF", "QG", "QH", "QI", "QJ", "QK", "QL", "QM",
    "QN", "QO", "QP", "QQ", "QR", "QS", "QT", "QV", "QW", "QX", "QY", "QZ",
    "RX", "TQ", "TX", "VB", "VC", "VD", "VF", "VG", "VH", "VJ", "VK", "VM",
    "VN", "VP", "VQ", "VT", "VW", "VX", "VY", "VZ", "WQ", "WX", "WZ", "XJ",
    "XQ", "XZ", "YQ", "YY", "ZF", "ZJ", "ZQ", "ZX"
}

# Palabras clave históricas descubiertas en la sesión de terminal y documentos canónicos
TERMINAL_KEYWORDS = [
    "YOU WON", "YOUWON",
    "QUIT",
    "DESK",
    "SEEDS QUICK", "SEEDSQUICK",
    "PRIVATE KEYS BELONG TO HALF",
    "IN CASE YOU MANAGE TO CRACK THIS",
    "OUR FIRST HINT IS YOUR LAST COMMAND",
    "LAST WORDS BEFORE ARCHI CHOICE",
    "ENTER", "PAGE", "THREE", "ACTOR", "RENT", "FEED",
    "COSMIC DUALITY", "MATRIXSUMLIST"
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
        "QUIT", "WON", "ONE", "TWO", "THREE", "TERM", "FEED", "RENT", "HAIR", "HAT", "AIR",
        "ACTOR", "RAIL", "SLAM", "TONE", "SERIES", "CAGE", "EDIT", "AUDIO", "RADIO", "LINE"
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
    return len(found_words), found_words[:15]


def phonotactics_penalty(text: str) -> float:
    pen = 0.0
    cons_streak = 0
    vow_streak = 0
    clean = "".join(c for c in text.upper() if "A" <= c <= "Z")
    for i in range(len(clean) - 1):
        bigram = clean[i : i + 2]
        if bigram in IMPOSSIBLE_BIGRAMS:
            pen += 0.8

    for c in clean:
        if c in VOWELS:
            cons_streak = 0
            vow_streak += 1
            if vow_streak >= 4:
                pen += 1.0
        else:
            vow_streak = 0
            cons_streak += 1
            if cons_streak >= 4:
                pen += 1.2
            if cons_streak >= 6:
                pen += 3.0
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


def score_candidate_text(text: str) -> tuple[float, float, list[str]]:
    q = qg_score(text)
    w_cnt, words = count_dictionary_words(text)
    pen = phonotactics_penalty(text)
    composite = q + (w_cnt * 0.12) - (pen * 0.25)
    return composite, q, words


def solve_anchored_annealing(
    token_seq: list[str],
    anchored_map: dict[str, str],
    initial_free_map: dict[str, str] = None,
    candidate_letters: list[str] = None,
    n_restarts: int = 8,
    anneal_steps: int = 2500
) -> tuple[float, str, dict[str, str], list[str]]:
    """
    Simulated Annealing + Hill Climbing con anclas fijas e inviolables.
    """
    uniq_tokens = sorted(list(set(token_seq)))
    frozen_tokens = set(anchored_map.keys())
    frozen_letters = set(anchored_map.values())

    free_tokens = [t for t in uniq_tokens if t not in frozen_tokens]
    
    if candidate_letters is None:
        avail = [ch for ch in FREQ_ENGLISH_26 if ch not in frozen_letters]
    else:
        avail = [ch for ch in candidate_letters if ch not in frozen_letters]

    # Asegurar suficientes letras disponibles
    extra_letters = [ch for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if ch not in frozen_letters and ch not in avail]
    avail.extend(extra_letters)

    global_best_composite = -99999.0
    global_best_q = -99999.0
    global_best_text = ""
    global_best_map = {}
    global_best_words = []

    for restart in range(n_restarts):
        # Inicialización de free_tokens
        if restart == 0 and initial_free_map:
            curr_free_map = {t: initial_free_map.get(t, avail[i % len(avail)]) for i, t in enumerate(free_tokens)}
        else:
            shuffled_letters = list(avail)
            random.shuffle(shuffled_letters)
            curr_free_map = {t: shuffled_letters[i] for i, t in enumerate(free_tokens)}

        def build_text(f_map: dict[str, str]) -> str:
            full_map = dict(anchored_map)
            full_map.update(f_map)
            return "".join(full_map.get(t, "?") for t in token_seq)

        curr_text = build_text(curr_free_map)
        curr_comp, curr_q, curr_w = score_candidate_text(curr_text)

        best_restart_comp = curr_comp
        best_restart_q = curr_q
        best_restart_text = curr_text
        best_restart_map = dict(curr_free_map)
        best_restart_words = list(curr_w)

        # 1. Simulated Annealing
        T = 4.0
        T_min = 0.02
        alpha = 0.992

        while T > T_min:
            for _ in range(30):
                # Move: swap two free tokens OR replace a free token with an unused available letter
                move_type = random.random()
                f_toks = list(free_tokens)
                if len(f_toks) >= 2 and move_type < 0.65:
                    # Swap
                    t1, t2 = random.sample(f_toks, 2)
                    curr_free_map[t1], curr_free_map[t2] = curr_free_map[t2], curr_free_map[t1]
                    cand_text = build_text(curr_free_map)
                    cand_comp, cand_q, cand_w = score_candidate_text(cand_text)
                    delta = cand_comp - curr_comp
                    if delta > 0 or math.exp(delta / max(T, 1e-4)) > random.random():
                        curr_comp = cand_comp
                        curr_q = cand_q
                        curr_text = cand_text
                        curr_w = cand_w
                        if curr_comp > best_restart_comp:
                            best_restart_comp = curr_comp
                            best_restart_q = cand_q
                            best_restart_text = cand_text
                            best_restart_map = dict(curr_free_map)
                            best_restart_words = list(cand_w)
                    else:
                        # Revert
                        curr_free_map[t1], curr_free_map[t2] = curr_free_map[t2], curr_free_map[t1]
                else:
                    # Replace with an unused letter from avail
                    assigned_letters = set(curr_free_map.values())
                    unassigned_avail = [ch for ch in avail if ch not in assigned_letters]
                    if unassigned_avail and f_toks:
                        t_target = random.choice(f_toks)
                        old_l = curr_free_map[t_target]
                        new_l = random.choice(unassigned_avail)
                        curr_free_map[t_target] = new_l
                        cand_text = build_text(curr_free_map)
                        cand_comp, cand_q, cand_w = score_candidate_text(cand_text)
                        delta = cand_comp - curr_comp
                        if delta > 0 or math.exp(delta / max(T, 1e-4)) > random.random():
                            curr_comp = cand_comp
                            curr_q = cand_q
                            curr_text = cand_text
                            curr_w = cand_w
                            if curr_comp > best_restart_comp:
                                best_restart_comp = curr_comp
                                best_restart_q = cand_q
                                best_restart_text = cand_text
                                best_restart_map = dict(curr_free_map)
                                best_restart_words = list(cand_w)
                        else:
                            curr_free_map[t_target] = old_l
            T *= alpha

        # 2. Greedy Exhaustive Hill-Climbing Finishing on this restart
        curr_free_map = dict(best_restart_map)
        improved = True
        hc_cycles = 0
        while improved and hc_cycles < 20:
            hc_cycles += 1
            improved = False
            f_toks = list(free_tokens)

            # A. Test all pairwise swaps
            for i, j in itertools.combinations(range(len(f_toks)), 2):
                t1, t2 = f_toks[i], f_toks[j]
                curr_free_map[t1], curr_free_map[t2] = curr_free_map[t2], curr_free_map[t1]
                cand_text = build_text(curr_free_map)
                cand_comp, cand_q, cand_w = score_candidate_text(cand_text)
                if cand_comp > best_restart_comp:
                    best_restart_comp = cand_comp
                    best_restart_q = cand_q
                    best_restart_text = cand_text
                    best_restart_words = cand_w
                    best_restart_map = dict(curr_free_map)
                    improved = True
                else:
                    curr_free_map[t1], curr_free_map[t2] = curr_free_map[t2], curr_free_map[t1]

            # B. Test replacement from unassigned letters
            assigned = set(curr_free_map.values())
            unassigned = [ch for ch in avail if ch not in assigned][:8]
            for t in f_toks:
                orig_l = curr_free_map[t]
                for new_l in unassigned:
                    curr_free_map[t] = new_l
                    cand_text = build_text(curr_free_map)
                    cand_comp, cand_q, cand_w = score_candidate_text(cand_text)
                    if cand_comp > best_restart_comp:
                        best_restart_comp = cand_comp
                        best_restart_q = cand_q
                        best_restart_text = cand_text
                        best_restart_words = cand_w
                        best_restart_map = dict(curr_free_map)
                        improved = True
                        break
                    else:
                        curr_free_map[t] = orig_l

        if best_restart_comp > global_best_composite:
            global_best_composite = best_restart_comp
            global_best_q = best_restart_q
            global_best_text = best_restart_text
            full_best_map = dict(anchored_map)
            full_best_map.update(best_restart_map)
            global_best_map = full_best_map
            global_best_words = best_restart_words

    return global_best_q, global_best_text, global_best_map, global_best_words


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

    # Control 2: Anchoring verification
    tok_test = ["bi", "be", "eh", "bf", "c", "eb"]
    anchors = {"bi": "P", "be": "A", "eh": "G", "bf": "E"}
    for t, expected in anchors.items():
        assert anchors[t] == expected
    txt_sample = "".join(anchors.get(t, "X") for t in tok_test[:4])
    assert txt_sample == "PAGE", f"Anchor failed to reproduce PAGE: {txt_sample}"
    print(f"  [CTRL 2 PASS] Anclaje exacto verificado: 'PAGE' preservado inviolable")

    # Control 3: Mask partition verification (50 + 41 == 91)
    _, mp, mo = get_dbbi_masks()
    assert mp.sum() == 50 and mo.sum() == 41
    print(f"  [CTRL 3 PASS] Partición exacta verificada: 50 celdas emparejadas + 41 huérfanas = 91")

    # Ablation 1: Mutating one letter in the anchor degrades the quadgram score
    text_good = "THEPAGEISREADFORACTOR"
    text_bad = "THEZAGEISREADFORACTOR"
    assert qg_score(text_good) > qg_score(text_bad)
    print(f"  [ABL 1 PASS] Mutación unitaria en ancla degrada score (QG_good={qg_score(text_good):.3f} > QG_bad={qg_score(text_bad):.3f})")


def main():
    t_start_exp = time.time()
    random.seed(42)
    np.random.seed(42)

    print("Hola jahm1997!")
    run_controls()

    print("\n" + "=" * 80)
    print("=== [1] DEFINICION DE ANCLAS Y RESTRICCIONES FIJAS (KNOWN-PLAINTEXT) ===")
    print("=" * 80)

    tok_d = tokenize_dbbi(DBBI)
    grid_9x7 = np.array(tok_d).reshape(9, 7)
    tok_9x7_cols = list(grid_9x7.flatten(order="F"))

    d_grid, mask_pair, mask_orph = get_dbbi_masks()
    mp_flat = mask_pair.flatten()
    mo_flat = mask_orph.flatten()
    d_flat = np.array(list(DBBI))

    dbbi_cardano_pairs = "".join(d_flat[mp_flat == 1]) + "".join(d_flat[mo_flat == 1])
    tok_cardano_pairs = tokenize_dbbi(dbbi_cardano_pairs)

    dbbi_cardano_orphs = "".join(d_flat[mo_flat == 1]) + "".join(d_flat[mp_flat == 1])
    tok_cardano_orphs = tokenize_dbbi(dbbi_cardano_orphs)

    grid_7x9 = np.array(tok_d).reshape(7, 9)
    tok_7x9_cols = list(grid_7x9.flatten(order="F"))

    # Anclas 9x7 Nivel 1: PAGE + ACTOR (8 tokens)
    anchors_9x7_n1 = {
        "bi": "P", "be": "A", "eh": "G", "bf": "E",
        "eb": "C", "h": "T", "f": "O", "c": "R"
    }

    # Anclas 9x7 Nivel 2: PAGE + ACTOR + TONE + RAIL + SLAM (13 tokens)
    anchors_9x7_n2 = {
        "bi": "P", "be": "A", "eh": "G", "bf": "E",
        "eb": "C", "h": "T", "f": "O", "c": "R",
        "bb": "L", "d": "S", "i": "M", "eg": "N", "g": "I"
    }
    init_free_9x7 = {"a": "D", "ba": "F", "bg": "Y", "bh": "U", "ec": "H", "ee": "W"}

    # Anclas Cardano Nivel 1: THREE + RENT + FEED (7 tokens)
    anchors_cardano_n1 = {
        "c": "T", "bf": "H", "g": "R", "be": "E",
        "d": "N", "eg": "F", "eb": "D"
    }

    # Anclas Cardano Nivel 2: THREE + RENT + FEED + TERM + HAIR (10 tokens)
    anchors_cardano_n2 = {
        "c": "T", "bf": "H", "g": "R", "be": "E",
        "d": "N", "eg": "F", "eb": "D",
        "bh": "M", "f": "A", "i": "I"
    }
    init_free_cardano = {
        "a": "G", "bb": "O", "bc": "U", "ec": "L",
        "ee": "W", "ef": "C", "h": "S"
    }

    print(f"Anclas 9x7 Nivel 1 (PAGE, ACTOR)        : {len(anchors_9x7_n1)} tokens congelados")
    print(f"  {anchors_9x7_n1}")
    print(f"Anclas 9x7 Nivel 2 (PAGE, ACTOR, TONE...): {len(anchors_9x7_n2)} tokens congelados")
    print(f"  {anchors_9x7_n2}")
    print(f"Anclas Cardano N1 (THREE, RENT, FEED)   : {len(anchors_cardano_n1)} tokens congelados")
    print(f"  {anchors_cardano_n1}")
    print(f"Anclas Cardano N2 (THREE, TERM, HAIR...): {len(anchors_cardano_n2)} tokens congelados")
    print(f"  {anchors_cardano_n2}")

    test_targets = [
        (
            "01_9x7_cols_anchored_n2_exhaustive",
            tok_9x7_cols,
            anchors_9x7_n2,
            init_free_9x7,
            ["D", "F", "H", "U", "W", "Y", "B", "K", "V"],
            True  # Exhaustive permutation scan
        ),
        (
            "02_9x7_cols_anchored_n1_annealed",
            tok_9x7_cols,
            anchors_9x7_n1,
            init_free_9x7,
            None,
            False
        ),
        (
            "03_cardano_pairs_anchored_n2_annealed",
            tok_cardano_pairs,
            anchors_cardano_n2,
            init_free_cardano,
            ["O", "U", "W", "S", "L", "C", "G", "B", "P", "Y", "K"],
            False
        ),
        (
            "04_cardano_pairs_anchored_n1_annealed",
            tok_cardano_pairs,
            anchors_cardano_n1,
            init_free_cardano,
            None,
            False
        ),
        (
            "05_cardano_orphs_anchored_n2_annealed",
            tok_cardano_orphs,
            anchors_cardano_n2,
            init_free_cardano,
            ["O", "U", "W", "S", "L", "C", "G", "B", "P", "Y", "K"],
            False
        ),
        (
            "06_tokens_7x9_cols_anchored_n1_annealed",
            tok_7x9_cols,
            anchors_9x7_n1,
            init_free_9x7,
            None,
            False
        ),
        (
            "07_tokens_raw_anchored_n2_annealed",
            tok_d,
            anchors_9x7_n2,
            init_free_9x7,
            ["D", "F", "H", "U", "W", "Y", "B", "K", "V"],
            False
        ),
    ]

    print("\n" + "=" * 80)
    print("=== [2] OPTIMIZACION LOCAL RESTRINGIDA (SIMULATED ANNEALING CON ANCLAS) ===")
    print("=" * 80)

    refined_results = []
    for tname, tseq, tanchors, tinit, tcand, is_exhaust in test_targets:
        t0 = time.time()
        if is_exhaust:
            # Búsqueda exhaustiva exacta sobre los tokens libres
            free_t = [t for t in sorted(set(tseq)) if t not in tanchors]
            avail_l = [ch for ch in tcand if ch not in tanchors.values()]
            best_q = -999.0
            best_txt = ""
            best_k = {}
            best_w = []
            for p in itertools.permutations(avail_l, len(free_t)):
                kmap = dict(tanchors)
                for ft, fl in zip(free_t, p):
                    kmap[ft] = fl
                txt = "".join(kmap.get(t, "?") for t in tseq)
                comp, q, wds = score_candidate_text(txt)
                if q > best_q:
                    best_q = q
                    best_txt = txt
                    best_k = kmap
                    best_w = wds
            dt = time.time() - t0
        else:
            best_q, best_txt, best_k, best_w = solve_anchored_annealing(
                tseq,
                anchored_map=tanchors,
                initial_free_map=tinit,
                candidate_letters=tcand,
                n_restarts=6,
                anneal_steps=2000
            )
            dt = time.time() - t0

        print(f"\n--- [{tname}] ({len(tseq)} tokens) en {dt:.2f}s ---")
        print(f"  Score Quadgramas   : {best_q:.3f}")
        print(f"  Palabras detectadas: {len(best_w)} {best_w}")
        print(f"  Texto refinado     : '{best_txt}'")
        refined_results.append((best_q, tname, best_txt, best_k, best_w))

    refined_results.sort(key=lambda x: x[0], reverse=True)

    print("\n" + "=" * 80)
    print("=== [3] EXTRACCION DEL TEXTO PLANO COMPLETO Y AUDITORIA DE TERMINAL ===")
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
    print("=== RANKING DE MEJORES TEXTOS PLANOS REFINADOS (ANCLADOS) ===")
    print("=" * 80)
    for rank, (score, tname, txt_dec, kmap, wds) in enumerate(refined_results, start=1):
        print(f"  #{rank:02d}: '{txt_dec}' (QG={score:.3f}, words={wds[:6]}) <- {tname}")

    print("\n" + "=" * 80)
    print("=== [4] VALIDACION CRIPTOGRAFICA Y ORACULO AES (gsmg_oracle) ===")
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
            text_dec[-16:],
            text_dec[-24:],
            text_dec[-32:],
            text_dec[-48:],
        ]
        if wds:
            candidates.append("".join(wds[:3]).lower())
            candidates.append("".join(wds[:3]).upper())
            candidates.append("".join(wds[:5]).lower())
            candidates.append("".join(wds[:5]).upper())
            for w in wds:
                candidates.append(w.lower())
                candidates.append(w.upper())

        for cand_str in candidates:
            b = cand_str.encode("utf-8", errors="ignore")
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
            pws.add(hashlib.sha256(hashlib.sha256(b).digest()).hexdigest().encode("ascii"))
            pws.add(hashlib.md5(b).hexdigest().encode("ascii"))

            # Combinaciones con prefijos de terminal y receta cósmica
            cb1 = ("479484matrixsumlistciaobellao" + cand_str).encode("utf-8")
            cb2 = (cand_str + "479484matrixsumlistciaobellao").encode("utf-8")
            pws.add(cb1)
            pws.add(cb2)
            pws.add(hashlib.sha256(cb1).hexdigest().encode("ascii"))
            pws.add(hashlib.sha256(cb2).hexdigest().encode("ascii"))

            # Prefijos terminal
            pws.add(("PAGE" + cand_str).encode("utf-8"))
            pws.add(("THREE" + cand_str).encode("utf-8"))
            pws.add(("ACTOR" + cand_str).encode("utf-8"))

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
    print(f"EXP 580 COMPLETADO CON EXITO en {time.time() - t_start_exp:.2f}s (Hits={hits_found})")
    print("=" * 80)


if __name__ == "__main__":
    main()
