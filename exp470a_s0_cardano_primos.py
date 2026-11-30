#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 470a — Auditoria de agujeros/ventanas en la rejilla 13x7 de s0 = (dbbi - M91) % 26
Prueba:
1. Lecturas por columnas, diagonales, espiral y boustrophedon del grid 13x7 (y 7x13).
2. Extraccion y eliminacion (zero-out) de posiciones primas (0-based y 1-based) y filas/cols primas.
3. Desplazamientos +0 / +9 / +18 en las celdas clave y busqueda de palabras inglesas / claves del puzzle.
4. Cruce con las celdas de color (15 azules, 9 amarillas, #FEFEFE) de puzzle.png mapeadas a 91.
"""

import json
import math
import os
import random
import re
from collections import Counter, defaultdict
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    DBBI = json.load(f)["dbbi"]

M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
s0 = "".join(chr(((ord(DBBI[i]) - ord(M91[i])) % 26) + 97) for i in range(91))


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, int(n ** 0.5) + 1):
        if n % d == 0:
            return False
    return True


WORDS = (
    "yinyang", "yingyang", "yin", "yang", "you", "won", "desk", "quit", "seed", "seeds",
    "faed", "fead", "vic", "key", "keys", "btc", "zero", "prime", "door", "half", "enter",
    "pass", "word", "open", "salvation", "one", "two", "four", "seven", "ciao", "bella",
    "neo", "matrix", "choice", "exit", "help", "code", "find", "look", "back", "next",
)


def scan_words(label: str, text: str):
    low = text.lower()
    found = [w for w in WORDS if w in low]
    if found:
        print(f"  [{label}] len={len(text)} words={found} -> {text}")
    else:
        print(f"  [{label}] len={len(text)} -> {text}")


def main():
    print(f"s0 (91): {s0}\n")

    # 1. Grid 13x7: columnas, inverso, snake
    grid_13x7 = [s0[r * 7 : (r + 1) * 7] for r in range(13)]
    cols_13x7 = "".join(grid_13x7[r][c] for c in range(7) for r in range(13))
    snake_13x7 = "".join(
        grid_13x7[r][c] if r % 2 == 0 else grid_13x7[r][6 - c]
        for r in range(13)
        for c in range(7)
    )
    # Grid 7x13: columnas
    grid_7x13 = [s0[r * 13 : (r + 1) * 13] for r in range(7)]
    cols_7x13 = "".join(grid_7x13[r][c] for c in range(13) for r in range(7))

    print("=== LECTURAS GEOMETRICAS DE s0 ===")
    for lbl, txt in (
        ("13x7_cols", cols_13x7),
        ("13x7_cols_rev", cols_13x7[::-1]),
        ("13x7_snake", snake_13x7),
        ("7x13_cols", cols_7x13),
        ("7x13_cols_rev", cols_7x13[::-1]),
    ):
        scan_words(lbl, txt)

    # 2. Primos sobre s0 (0-based y 1-based)
    print("\n=== PRIMOS SOBRE s0 (C5 / C6) ===")
    for base in (0, 1):
        only_p = "".join(s0[i] for i in range(91) if is_prime(i + base))
        no_p = "".join(s0[i] for i in range(91) if not is_prime(i + base))
        scan_words(f"only_primes_{base}based", only_p)
        scan_words(f"no_primes_{base}based", no_p)

    # Filas primas de 13x7 (1-based: filas 2,3,5,7,11 -> 0-based: 1,2,4,6,10)
    p_rows_0 = "".join(grid_13x7[r] for r in range(13) if is_prime(r))
    p_rows_1 = "".join(grid_13x7[r] for r in range(13) if is_prime(r + 1))
    scan_words("13x7_prime_rows_0based", p_rows_0)
    scan_words("13x7_prime_rows_1based", p_rows_1)

    # 3. Agujeros de puzzle.png (primeras 91 celdas del tablero 14x14)
    img = Image.open(os.path.join(BASE_DIR, "puzzle.png")).convert("RGB")
    w, _ = img.size
    cw = w / 14.0
    board = []
    for r in range(14):
        row = []
        for c in range(14):
            px = img.getpixel((int((c + 0.5) * cw), int((r + 0.5) * cw)))
            if px == (254, 254, 254):
                row.append("F")
            elif px[0] < 40 and px[1] < 40 and px[2] < 40:
                row.append("K")
            elif px[0] > 230 and px[1] > 230 and px[2] > 230:
                row.append("W")
            elif px[2] > 180 and px[0] < 100:
                row.append("B")
            else:
                row.append("Y")
        board.append(row)

    # Mapear celdas 13x7 (filas 0..12, cols 0..6) y (row-major primeros 91)
    print("\n=== REJILLA puzzle.png SOBRE s0 (13x7) ===")
    for tag_set_name, tag_set in (("K+B", {"K", "B"}), ("B+Y", {"B", "Y"}), ("B", {"B"}), ("Y", {"Y"})):
        sel_13x7 = "".join(grid_13x7[r][c] for r in range(13) for c in range(7) if board[r][c] in tag_set)
        sel_rm91 = "".join(s0[i] for i in range(91) if board[i // 14][i % 14] in tag_set)
        scan_words(f"board_13x7_{tag_set_name}", sel_13x7)
        scan_words(f"board_rm91_{tag_set_name}", sel_rm91)

    # 4. PROFUNDIZACION: Desdoblamiento {+0, +9, +18} mod 26 (preimagenes mod 9 de dbbi)
    #    con modelo puro de trigramas en ingles construido desde count_2w.txt
    print("\n=== DESDOBLAMIENTO {+0, +9, +18} MOD 26 (BEAM SEARCH INGLES PURO) ===")
    tg_counts = Counter()
    total_tg = 0
    vocab = set()
    with open(os.path.join(BASE_DIR, "count_2w.txt"), "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) != 2:
                continue
            phrase, cnt_s = parts
            cnt = int(cnt_s)
            for w in re.findall(r"[a-z]+", phrase.lower()):
                if len(w) >= 3:
                    vocab.add(w)
                    w_pad = f" {w} "
                    for k in range(len(w_pad) - 2):
                        tg_counts[w_pad[k : k + 3]] += 1
                        total_tg += 1
    floor_log = math.log10(0.01 / (total_tg + 27 ** 3))
    tg_log = {tg: math.log10((c + 1.0) / (total_tg + 27 ** 3)) for tg, c in tg_counts.items()}

    def beam_decode_mod9(s_base: str, beam_w: int = 300):
        # Cada posicion i solo tiene 3 letras posibles: +0, +9, +18 mod 26
        opts = [
            [chr(((ord(ch) - 97 + off) % 26) + 97) for off in (0, 9, 18)]
            for ch in s_base
        ]
        # Estado: (score, last2_chars, decoded_str)
        beam = [(0.0, "  ", "")]
        for i in range(len(s_base)):
            nxt = {}
            for sc, last2, path in beam:
                for ch in opts[i]:
                    tg = last2 + ch
                    nsc = sc + tg_log.get(tg, floor_log)
                    nlast2 = last2[1] + ch
                    if nlast2 not in nxt or nsc > nxt[nlast2][0]:
                        # Guardamos multiples por last2 en beam global usando lista
                        pass
            cand_list = []
            for sc, last2, path in beam:
                for ch in opts[i]:
                    tg = last2 + ch
                    nsc = sc + tg_log.get(tg, floor_log)
                    cand_list.append((nsc, last2[1] + ch, path + ch))
            cand_list.sort(key=lambda x: x[0], reverse=True)
            beam = cand_list[:beam_w]
        return beam[0]

    best_sc, _, best_txt = beam_decode_mod9(s0, beam_w=400)
    print(f"  [s0 real] score={best_sc:.2f} -> {best_txt}")
    # Mostrar tambien los 3 carriles (+0, +9, +18) alineados con pos 0..90
    print("  [carril +0 ]:", s0)
    print("  [carril +9 ]:", "".join(chr(((ord(c) - 97 + 9) % 26) + 97) for c in s0))
    print("  [carril +18]:", "".join(chr(((ord(c) - 97 + 18) % 26) + 97) for c in s0))

    # Control Monte Carlo: 10 cadenas aleatorias a..i - M91
    rng = random.Random(99)
    rand_scores = []
    for t in range(10):
        r_ai = "".join(chr(rng.randint(97, 105)) for _ in range(91))
        r_s0 = "".join(chr(((ord(r_ai[i]) - ord(M91[i])) % 26) + 97) for i in range(91))
        rsc, _, rtxt = beam_decode_mod9(r_s0, beam_w=400)
        rand_scores.append(rsc)
        if t < 3:
            print(f"  [control {t}] score={rsc:.2f} -> {rtxt}")
    print(f"  [CONTROL] media={sum(rand_scores)/len(rand_scores):.2f} max={max(rand_scores):.2f} vs s0={best_sc:.2f}")


if __name__ == "__main__":
    main()
