#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 493 — Tres pruebas limpias de ingenieria inversa (Horizontes A-E):
1. Transposicion cruzada dbbi <-> M91 en 7x13 / 13x7 + Autokey retardo 7 y 13 + Muros 'b' (66 chars).
2. Des-fraccionamiento clasico (Bifido / Nihilista / Trifido) sobre dbbi (91) y faed (570) midiendo IC de pares/ternas.
3. Simetria semantica anstoo = ans two (Answer 1 / Answer 2 / ourfirsthint / lastcommand) en salph_inner y ct_cosmic.
"""

import base64
import hashlib
import json
import os
import re
from collections import Counter
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    BLOQUES = json.load(f)

DBBI = BLOQUES["dbbi"]
FAED = BLOQUES["faed"]
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"

COMMON_WORDS = (
    "the", "and", "that", "have", "for", "not", "with", "you", "this", "but", "his", "from",
    "they", "say", "her", "she", "will", "one", "all", "would", "there", "their", "what",
    "out", "about", "who", "get", "which", "when", "make", "can", "like", "time", "just",
    "know", "take", "into", "year", "your", "good", "some", "could", "them", "see", "other",
    "than", "then", "now", "look", "only", "come", "its", "over", "think", "also", "back",
    "after", "use", "two", "how", "our", "work", "first", "well", "way", "even", "new",
    "want", "because", "any", "these", "give", "day", "most", "find", "here", "key", "keys",
    "yin", "yang", "desk", "won", "youwon", "seed", "half", "fund", "enter", "exit", "pass",
    "word", "open", "zero", "prime", "door", "ciao", "bella", "matrix", "choice", "quit",
    "blue", "yellow", "red", "white", "roses", "piece", "first", "last", "hint", "command",
    "answer", "private", "belong", "better", "live", "need", "money", "coin", "bitcoin",
)
WORDS_4PLUS = [w for w in COMMON_WORDS if len(w) >= 4]


def ic_tokens(tokens) -> float:
    n = len(tokens)
    if n < 2:
        return 0.0
    c = Counter(tokens)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def read_modes_2d(s: str, rows: int, cols: int) -> dict:
    g = [s[r * cols : (r + 1) * cols] for r in range(rows)]
    out = {}
    out[f"{rows}x{cols}_row"] = s
    out[f"{rows}x{cols}_rev"] = s[::-1]
    out[f"{rows}x{cols}_col"] = "".join(g[r][c] for c in range(cols) for r in range(rows))
    out[f"{rows}x{cols}_col_rev"] = "".join(g[r][c] for c in range(cols - 1, -1, -1) for r in range(rows))
    out[f"{rows}x{cols}_col_bot"] = "".join(g[r][c] for c in range(cols) for r in range(rows - 1, -1, -1))
    out[f"{rows}x{cols}_snake_row"] = "".join(g[r] if r % 2 == 0 else g[r][::-1] for r in range(rows))
    out[f"{rows}x{cols}_snake_col"] = "".join(
        ("".join(g[r][c] for r in range(rows))) if c % 2 == 0 else ("".join(g[r][c] for r in range(rows - 1, -1, -1)))
        for c in range(cols)
    )
    return out


def score_words(txt: str):
    hits = [w for w in WORDS_4PLUS if w in txt]
    return len(hits), hits


def test_1_transposicion_cruzada():
    print("=== PRUEBA 1: TRANSPOSICION CRUZADA dbbi <-> M91 + AUTOKEY + MUROS 'b' ===")
    d_modes = {}
    m_modes = {}
    for (r, c) in ((7, 13), (13, 7)):
        d_modes.update(read_modes_2d(DBBI, r, c))
        m_modes.update(read_modes_2d(M91, r, c))

    best = []
    for dn, ds in d_modes.items():
        for mn, ms in m_modes.items():
            for op_name, fn in [
                ("d-m", lambda a, b: (a - b) % 26),
                ("m-d", lambda a, b: (b - a) % 26),
                ("d+m", lambda a, b: (a + b) % 26),
            ]:
                out = "".join(chr(fn(ord(ds[i]) - 97, ord(ms[i]) - 97) + 97) for i in range(91))
                cnt, hits = score_words(out)
                if cnt >= 2:
                    best.append((cnt, ic_tokens(out), f"{dn} | {mn} | {op_name}", hits, out))

    best.sort(key=lambda x: (-x[0], -x[1]))
    print(f"  Combinaciones con >=2 palabras (de {len(d_modes)*len(m_modes)*3}): {len(best)}")
    for cnt, icv, lbl, hits, out in best[:10]:
        print(f"    hits={cnt} IC={icv:.4f} [{lbl}] words={hits} -> {out}")

    # Autokey retardo 7 y 13 sobre dbbi y sobre s0
    print("\n  Autokey retardo 7 y 13 sobre dbbi:")
    for lag in (7, 13):
        for op_name, fn in [
            ("sub", lambda a, b: (a - b) % 26),
            ("add", lambda a, b: (a + b) % 26),
            ("rsub", lambda a, b: (b - a) % 26),
        ]:
            # cipher autokey: K[i] = C[i-lag]
            out_c = "".join(chr(fn(ord(DBBI[i]) - 97, ord(DBBI[i - lag]) - 97) + 97) for i in range(lag, 91))
            cnt, hits = score_words(out_c)
            if cnt >= 1:
                print(f"    [cipher-autokey lag={lag} {op_name}] hits={hits} -> {out_c}")

    # Muros 'b' (Cardano: 66 chars no-'b')
    no_b_row = "".join(ch for ch in DBBI if ch != "b")
    g7 = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]
    no_b_col = "".join(g7[r][c] for c in range(13) for r in range(7) if g7[r][c] != "b")
    print(f"\n  Muros 'b' (len={len(no_b_row)}): IC_row={ic_tokens(no_b_row):.4f}, IC_col={ic_tokens(no_b_col):.4f}")
    print(f"    no_b_row: {no_b_row}")
    print(f"    no_b_col: {no_b_col}")


def test_2_desfraccionamiento():
    print("\n=== PRUEBA 2: DES-FRACCIONAMIENTO CLASICO (BIFIDO / NIHILISTA / TRIFIDO) ===")
    # A) dbbi en pares y ternas (objetivo ingles ~ 0.066)
    g7 = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]
    col_stream = "".join(g7[r][c] for c in range(13) for r in range(7))

    pair_sets = {
        "dbbi_lin_pairs(45)": [DBBI[i : i + 2] for i in range(0, 90, 2)],
        "dbbi_col_pairs(45)": [col_stream[i : i + 2] for i in range(0, 90, 2)],
        "dbbi_half_45": [DBBI[i] + DBBI[i + 45] for i in range(45)],
        "dbbi_half_46": [DBBI[i] + DBBI[i + 46] for i in range(45)],
        "dbbi_rows_01_23_45": [g7[r][c] + g7[r + 1][c] for r in (0, 2, 4) for c in range(13)],
        "dbbi_7x13_col_halves(0..2 vs 3..5)": [g7[r][c] + g7[r + 3][c] for c in range(13) for r in range(3)],
    }
    # Tambien restando 2 ('b') en pares / Nihilista mod 9
    for name, pairs in pair_sets.items():
        print(f"  {name:36s}: n={len(pairs):3d} IC={ic_tokens(pairs):.5f} uniq={len(set(pairs))}")

    # Trifido (3x3x3 -> 27) sobre dbbi (90) y faed (570)
    # Reducir a..i (1..9) a base 3: (x-1)%3 o (x-1)//3
    for label, s in [("dbbi(90)", DBBI[:90]), ("dbbi_col(90)", col_stream[:90]), ("faed(570)", FAED)]:
        for red_name, fn in [
            ("mod3", lambda ch: str((ord(ch) - 97) % 3)),
            ("div3", lambda ch: str((ord(ch) - 97) // 3)),
        ]:
            s3 = "".join(fn(ch) for ch in s)
            tri_lin = [s3[i : i + 3] for i in range(0, len(s3), 3)]
            n3 = len(s3) // 3
            tri_split = [s3[i] + s3[i + n3] + s3[i + 2 * n3] for i in range(n3)]
            print(f"  Trifido {label:12s} {red_name:4s}: IC_lin={ic_tokens(tri_lin):.5f} | IC_split3={ic_tokens(tri_split):.5f}")

    # Pares en faed (570 = 2*285)
    faed_pairs_lin = [FAED[i : i + 2] for i in range(0, 570, 2)]
    faed_pairs_half = [FAED[i] + FAED[i + 285] for i in range(285)]
    print(f"  faed_lin_pairs(285): IC={ic_tokens(faed_pairs_lin):.5f} uniq={len(set(faed_pairs_lin))}")
    print(f"  faed_half_pairs(285): IC={ic_tokens(faed_pairs_half):.5f} uniq={len(set(faed_pairs_half))}")


def test_3_salph_anstoo_simetria():
    print("\n=== PRUEBA 3: SIMETRIA SEMANTICA anstoo = ans two EN salph_inner Y ct_cosmic ===")
    # Reconstruir salph_inner (con y sin 'enter') desde bloques_salphaseion.json o ct_salph
    # Busquemos los archivos de ciphertext disponibles
    salph_b64_raw = BLOQUES.get("salph_inner_raw") or BLOQUES.get("salph_b64")
    if not salph_b64_raw:
        with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8") as f:
            sopa = f.read().strip()
        # Extraer el bloque Base64 U2FsdGVkX1...
        m = re.search(r"U2FsdGVkX1[A-Za-z0-9+/=]+", sopa)
        salph_b64 = m.group(0) if m else ""
        # Nota: si abba2 ('enter') parte el base64, juntamos con lo que sigue si hace falta
        idx_enter = sopa.find("U2FsdGVkX1")
        chunk = sopa[idx_enter:]
        # Limpiar abba2 si esta incrustado
        abba2_b = "abbabaababbabaaabbabaaababbabbbabbbaaaab"
        chunk_clean = chunk.replace(abba2_b, "")
        m2 = re.match(r"[A-Za-z0-9+/=]+", chunk_clean)
        salph_b64 = m2.group(0) if m2 else salph_b64
    else:
        salph_b64 = salph_b64_raw

    # Probar contra ct_salph_inner (decodificado base64) y ct_cosmic.txt
    targets = []
    if salph_b64:
        # Asegurar multiplo de 4
        pad = (-len(salph_b64)) % 4
        try:
            targets.append(("salph_inner", base64.b64decode(salph_b64 + "=" * pad)))
        except Exception as e:
            print(f"  [Aviso] error b64 salph: {e}")

    cosmic_path = os.path.join(BASE_DIR, "ct_cosmic.txt")
    if os.path.exists(cosmic_path):
        with open(cosmic_path, "rb") as f:
            targets.append(("ct_cosmic", base64.b64decode(b"".join(f.read().split()))))

    print(f"  Targets cargados: {[(n, len(b)) for n, b in targets]}")

    a1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
    a2 = "causality"
    a3 = "causalitySafenetLunaHSM111100x736B6E61626E6F63656854"  # abreviado; usamos los reales
    f1_hash = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
    poem = "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado"
    poem_low = "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtherado"

    raw_cands = [
        f"{a1}{a2}",
        f"{a1}enter{a2}",
        f"{a1}\n{a2}",
        f"{a1}:{a2}",
        f"{a2}{a1}",
        f"{a2}enter{a1}",
        f"ourfirsthintisyourlastcommandenter{a2}",
        f"ourfirsthintisyourlastcommand{a2}",
        f"{f1_hash}{a2}",
        f"{f1_hash}enter{a2}",
        f"{f1_hash}HASHTHETEXT",
        f"{f1_hash}enterHASHTHETEXT",
        f"{poem}enter{a2}",
        f"{poem_low}enter{a2}",
        f"{poem_low}HASHTHETEXT",
        f"{poem_low}enterHASHTHETEXT",
        "ourfirsthintisyourlastcommand",
        "anstoo",
        "anstwo",
        "answertwo",
        f"{a1}anstoo",
        f"{a1}enteranstoo",
        f"{a1}anstwo",
        f"{a1}enteranstwo",
        f"{a2}enterHASHTHETEXT",
        f"HASHTHETEXTenter{a2}",
        f"{a1}HASHTHETEXT",
        f"{a1}enterHASHTHETEXT",
    ]
    # Expandir con sha256 hex y raw
    cands = []
    for c in raw_cands:
        cands.append((c[:40], c.encode()))
        cands.append((f"sha256({c[:30]})", hashlib.sha256(c.encode()).hexdigest().encode()))

    hits = 0
    for tname, ct in targets:
        for lbl, key in cands:
            res = evaluar_candidato_aes(ct, key)
            if res and res["tipo"] in ("ASCII_TEXT", "SECP256K1_PRIVKEY"):
                print(f"  [HIT!] target={tname} key={lbl} -> {res}")
                hits += 1
    print(f"  Total hits reales en Prueba 3 ({len(cands)} claves x {len(targets)} targets): {hits}")


if __name__ == "__main__":
    test_1_transposicion_cruzada()
    test_2_desfraccionamiento()
    test_3_salph_anstoo_simetria()
