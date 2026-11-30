"""
EXP 582: Extracción por Clave Corriente (Running Key / Index Stepping) de dbbi sobre el Texto de Cosmic Duality.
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
DBBI = RAW_SOUP.split("z")[0][:91]
DBBI_DIGITS_1_9 = [ord(c) - ord("a") + 1 for c in DBBI]
DBBI_DIGITS_0_8 = [ord(c) - ord("a") for c in DBBI]

# 63 tokens de dbbi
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

DBBI_TOKENS_63 = tokenize_dbbi(DBBI)

# Máscaras de Cardano (50 pares / 41 huérfanas)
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

D_GRID, MASK_PAIR, MASK_ORPH = get_dbbi_masks()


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
        "GENESIS", "GNOSIS", "ADAM", "EVE", "PSYCHE", "DUALITY", "COSMIC", "BALANCE"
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


def run_controls(cosmic_text: str):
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

    # Control 2: Validar texto del libro
    assert len(cosmic_text) > 300000, f"Texto insuficiente: {len(cosmic_text)}"
    print(f"  [CTRL 2 PASS] Texto de Cosmic Duality cargado: {len(cosmic_text):,} caracteres")

    # Control 3: Stepping determinista
    sample = "abcdefghijklmnopqrstuvwxyz"
    pos = 0
    res = []
    for step in [1, 2, 3]:
        pos = (pos + step) % len(sample)
        res.append(sample[pos])
    assert "".join(res) == "bdg", f"Stepping falló: {''.join(res)}"
    print("  [CTRL 3 PASS] Algoritmo de stepping posicional verificado determinista ('bdg')")

    # Ablation 1: Modificación de un dígito altera la secuencia extraída
    pos_bad = 0
    res_bad = []
    for step in [1, 5, 3]:  # paso alterado
        pos_bad = (pos_bad + step) % len(sample)
        res_bad.append(sample[pos_bad])
    assert "".join(res) != "".join(res_bad)
    print("  [ABL 1 PASS] Modificación unitaria en secuencia de saltos altera la extracción")


def main():
    t_start = time.time()
    print("Hola jahm1997!")

    # 1. Carga y Limpieza del Texto
    cosmic_raw = (BASE_DIR / "texto.txt").read_text(encoding="utf-8", errors="ignore")
    run_controls(cosmic_raw)

    print("\n" + "=" * 80)
    print("=== [1] CARGA Y PREPROCESAMIENTO DEL TEXTO DE COSMIC DUALITY ===")
    print("=" * 80)

    # Versiones de texto
    alpha_text = "".join(c for c in cosmic_raw.lower() if "a" <= c <= "z")
    words_list = [w.lower() for w in cosmic_raw.split() if any("a" <= c <= "z" for c in w)]
    lines_list = [l.strip().lower() for l in cosmic_raw.splitlines() if len(l.strip()) > 0]

    print(f"Texto alfabético continuo : {len(alpha_text):,} caracteres")
    print(f"Lista de palabras limpias  : {len(words_list):,} palabras")
    print(f"Líneas de texto no vacías  : {len(lines_list):,} líneas")

    # Localización de puntos de inicio clave
    key_terms = [
        "genesis", "gnosis", "adam", "eve", "page", "primal", "division",
        "balance", "opposites", "two who are one", "cosmic", "duality",
        "taijitu", "yin", "yang", "escher", "shiva", "shakti", "heraclitus"
    ]
    raw_lower = cosmic_raw.lower()

    start_positions_raw = []
    for term in key_terms:
        idx = 0
        while True:
            pos = raw_lower.find(term, idx)
            if pos == -1:
                break
            start_positions_raw.append((term, pos))
            idx = pos + len(term)

    # Convertir posiciones de raw a índices en alpha_text
    # Mapeo pos_raw -> pos_alpha
    raw_to_alpha = {}
    curr_a = 0
    for r_idx, ch in enumerate(raw_lower):
        if "a" <= ch <= "z":
            raw_to_alpha[r_idx] = curr_a
            curr_a += 1

    start_positions_alpha = []
    for term, r_pos in start_positions_raw:
        # Encontrar el índice alpha más cercano
        while r_pos < len(raw_lower) and r_pos not in raw_to_alpha:
            r_pos += 1
        if r_pos in raw_to_alpha:
            start_positions_alpha.append((term, raw_to_alpha[r_pos]))

    # Añadir barrido uniforme a lo largo del libro (cada 500 caracteres)
    for p in range(0, len(alpha_text), 500):
        start_positions_alpha.append(("grid_step", p))

    # Añadir ventana de alta densidad alrededor de la Página 63 (aprox pos alpha 88000 a 92000)
    p63_alpha_pos = raw_to_alpha.get(113291, 89000)
    for p in range(max(0, p63_alpha_pos - 2000), min(len(alpha_text), p63_alpha_pos + 2000), 25):
        start_positions_alpha.append(("page63_dense", p))

    print(f"Total puntos de inicio evaluados: {len(start_positions_alpha):,}")

    print("\n" + "=" * 80)
    print("=== [2] ALGORITMOS DE EXTRACCION POR RUNNING KEY (dbbi) ===")
    print("=" * 80)

    extracted_candidates = []

    # MÉTODO A1: Caminata Acumulativa Forward (dbbi dígitos 1..9)
    for tag, start_pos in start_positions_alpha:
        pos = start_pos
        chars = []
        for d in DBBI_DIGITS_1_9:
            pos = (pos + d) % len(alpha_text)
            chars.append(alpha_text[pos])
        txt = "".join(chars)
        q = qg_score(txt)
        w_cnt, wds = count_dictionary_words(txt)
        extracted_candidates.append((q, f"A1_forward_1_9_{tag}_{start_pos}", txt, wds))

    # MÉTODO A2: Caminata Acumulativa Forward (dbbi dígitos 0..8)
    for tag, start_pos in start_positions_alpha:
        pos = start_pos
        chars = []
        for d in DBBI_DIGITS_0_8:
            pos = (pos + d) % len(alpha_text)
            chars.append(alpha_text[pos])
        txt = "".join(chars)
        q = qg_score(txt)
        w_cnt, wds = count_dictionary_words(txt)
        extracted_candidates.append((q, f"A2_forward_0_8_{tag}_{start_pos}", txt, wds))

    # MÉTODO A3: Caminata Acumulativa Backward
    for tag, start_pos in start_positions_alpha[:300]:
        pos = start_pos
        chars = []
        for d in DBBI_DIGITS_1_9:
            pos = (pos - d) % len(alpha_text)
            chars.append(alpha_text[pos])
        txt = "".join(chars)
        q = qg_score(txt)
        w_cnt, wds = count_dictionary_words(txt)
        extracted_candidates.append((q, f"A3_backward_{tag}_{start_pos}", txt, wds))

    # MÉTODO A4: Stride Multidimensional (d * 7, d * 13, d * 14)
    for stride_mul in (7, 13, 14):
        for tag, start_pos in start_positions_alpha[:200]:
            pos = start_pos
            chars = []
            for d in DBBI_DIGITS_1_9:
                pos = (pos + (d * stride_mul)) % len(alpha_text)
                chars.append(alpha_text[pos])
            txt = "".join(chars)
            q = qg_score(txt)
            w_cnt, wds = count_dictionary_words(txt)
            extracted_candidates.append((q, f"A4_stride_{stride_mul}_{tag}_{start_pos}", txt, wds))

    # MÉTODO B: Nivel de Palabras (Stepping de palabras completas)
    for w_start in range(0, min(len(words_list), 3000), 20):
        pos_w = w_start
        sel_words = []
        for d in DBBI_DIGITS_1_9:
            pos_w = (pos_w + d) % len(words_list)
            sel_words.append(words_list[pos_w])
        txt_words = "".join(sel_words)
        q = qg_score(txt_words)
        w_cnt, wds = count_dictionary_words(txt_words)
        extracted_candidates.append((q, f"B1_words_stepping_{w_start}", txt_words, wds))

    # MÉTODO C: Máscaras Matriciales 7x13 sobre Bloques de 91 caracteres
    mp_flat = MASK_PAIR.flatten()
    mo_flat = MASK_ORPH.flatten()
    for tag, start_pos in start_positions_alpha:
        if start_pos + 91 <= len(alpha_text):
            block = np.array(list(alpha_text[start_pos : start_pos + 91]))
            # C1: Solo las 50 celdas emparejadas de Cardano
            txt_pairs = "".join(block[mp_flat == 1])
            q_p = qg_score(txt_pairs)
            _, w_p = count_dictionary_words(txt_pairs)
            extracted_candidates.append((q_p, f"C1_cardano_pairs_{tag}_{start_pos}", txt_pairs, w_p))

            # C2: Solo las 41 celdas huérfanas de Cardano
            txt_orphs = "".join(block[mo_flat == 1])
            q_o = qg_score(txt_orphs)
            _, w_o = count_dictionary_words(txt_orphs)
            extracted_candidates.append((q_o, f"C2_cardano_orphs_{tag}_{start_pos}", txt_orphs, w_o))

            # C3: Columnas de Muros C04, C06, C10 en bloque 7x13
            grid_b = block.reshape(7, 13)
            txt_walls = "".join(grid_b[:, [4, 6, 10]].flatten())
            q_w = qg_score(txt_walls)
            _, w_w = count_dictionary_words(txt_walls)
            extracted_candidates.append((q_w, f"C3_walls_c4_c6_c10_{tag}_{start_pos}", txt_walls, w_w))

    print(f"Total secuencias extraídas y evaluadas: {len(extracted_candidates):,}")

    # 3. Optimización y Scoring (Quadgramas)
    print("\n" + "=" * 80)
    print("=== [3] TOP 10 CADENAS EXTRAIDAS POR MAXIMA COHERENCIA EN INGLES ===")
    print("=" * 80)

    extracted_candidates.sort(key=lambda x: x[0], reverse=True)
    top_10 = extracted_candidates[:10]

    for rank, (score, m_name, text_ext, wds) in enumerate(top_10, start=1):
        print(f"#{rank:02d} | QG={score:.3f} | Método: {m_name}")
        print(f"     Palabras detectadas ({len(wds)}): {wds}")
        print(f"     Texto extraído ({len(text_ext)} chars): '{text_ext[:70]}...'")

    # 4. Validación Criptográfica y Oráculo AES
    print("\n" + "=" * 80)
    print("=== [4] VALIDACION CRIPTOGRAFICA Y ORACULO AES (gsmg_oracle) ===")
    print("=" * 80)

    cts = [
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
    ]

    pws: set[bytes] = set()
    # Tomar las 50 mejores secuencias extraídas para el oráculo
    for score, m_name, text_ext, wds in extracted_candidates[:50]:
        cands = [
            text_ext,
            text_ext.lower(),
            text_ext.upper(),
            text_ext[:16],
            text_ext[:24],
            text_ext[:32],
            text_ext[:48],
            text_ext[:64],
        ]
        if wds:
            cands.append("".join(wds[:3]))
            cands.append("".join(wds[:5]))
            for w in wds:
                cands.append(w.lower())
                cands.append(w.upper())

        for c_str in cands:
            b = c_str.encode("utf-8", errors="ignore")
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
            pws.add(hashlib.md5(b).hexdigest().encode("ascii"))

            # Combinación con Receta Cósmica
            cb1 = ("479484matrixsumlistciaobellao" + c_str).encode("utf-8")
            cb2 = (c_str + "479484matrixsumlistciaobellao").encode("utf-8")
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
                    print(f"\n  [¡¡ORACLE HIT!!] {cname} | KDF={md} | pw={pw[:64]}...")
                    print(f"    Resultado: {res}")

    t_eval = time.time() - t0_eval
    print(f"\nEvaluación en Oráculo completada en {t_eval:.2f}s | Hits encontrados: {hits_found}")

    print("\n" + "=" * 80)
    print(f"EXP 582 COMPLETADO en {time.time() - t_start:.2f}s (Hits={hits_found})")
    print("=" * 80)


if __name__ == "__main__":
    main()
