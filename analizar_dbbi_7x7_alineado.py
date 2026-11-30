#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
analizar_dbbi_7x7_alineado.py
-----------------------------
Criptoanálisis analítico puro (CERO barridos AES) sobre la matriz 7x7 alineada de dbbi (49 tokens:
6 pares + 1 single por fila) y los 42 pares corregidos.
Genera ANALISIS_DBBI_7X7_ALINEADO.md e imprime en consola:
  1. Las 4 variantes exactas (F5_single in {C08, C10}) x (F6_single in {C08, C10}), los 7 singles y sus ICs.
  2. Traducción numérica bajo Caso A (a=1..i=9) y Caso B (a=0..i=8) en decimal, Base-9, mod 26/27 y EBCDIC cp1141.
  3. Búsqueda de sustitución monoalfabética por hill-climbing (filas, columnas y espiral) sobre 7x7 y 7x6.
"""

from __future__ import annotations

import collections
import math
import random
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

COMMON_WORDS = [
    "THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "BUT",
    "HIS", "FROM", "THEY", "SAY", "HER", "SHE", "WILL", "ONE", "ALL", "WOULD",
    "THERE", "THEIR", "WHAT", "OUT", "ABOUT", "WHO", "GET", "WHICH", "GO", "ME",
    "YIN", "YANG", "YING", "YELLOW", "BLUE", "PRIMES", "PRIME", "KEY", "DOOR",
    "PASSWORD", "MATRIX", "SOURCE", "HALF", "ZERO", "FIRST", "LAST", "HINT",
    "COMMAND", "ENTER", "SUM", "LIST", "CHOICE", "ANSWER", "CODE", "TRUE", "FALSE",
    "BITCOIN", "SECRET", "PRIVATE", "PUBLIC", "HASH", "SHA", "SALVATION", "LIGHT",
    "DARK", "BLACK", "RED", "WHITE", "DUALITY", "COSMIC", "SEVEN", "FOUR", "TWO",
]

# Frecuencias log de bigramas comunes del ingles para scoring rapido
TOP_BIGRAMS = {
    "TH": 3.5, "HE": 3.1, "IN": 2.4, "ER": 2.1, "AN": 2.0, "RE": 1.9, "ON": 1.8,
    "AT": 1.5, "EN": 1.5, "ND": 1.4, "TI": 1.4, "ES": 1.3, "OR": 1.3, "TE": 1.2,
    "OF": 1.2, "ED": 1.2, "IS": 1.1, "IT": 1.1, "AL": 1.1, "AR": 1.1, "ST": 1.1,
    "TO": 1.1, "NT": 1.0, "NG": 1.0, "SE": 1.0, "HA": 1.0, "AS": 0.9, "OU": 0.9,
    "IO": 0.9, "LE": 0.9, "VE": 0.8, "CO": 0.8, "ME": 0.8, "DE": 0.8, "HI": 0.8,
    "RI": 0.8, "RO": 0.8, "IC": 0.8, "NE": 0.7, "EA": 0.7, "RA": 0.7, "CE": 0.7,
    "LI": 0.7, "CH": 0.7, "LL": 0.6, "BE": 0.6, "MA": 0.6, "SI": 0.6, "OM": 0.6,
    "UR": 0.6, "CA": 0.6, "EL": 0.6, "TA": 0.6, "LA": 0.6, "NS": 0.5, "DI": 0.5,
    "FO": 0.5, "HO": 0.5, "PE": 0.5, "EC": 0.5, "PR": 0.5, "NO": 0.5, "CT": 0.5,
    "US": 0.5, "AC": 0.5, "OT": 0.5, "IL": 0.5, "TR": 0.5, "LY": 0.5, "NC": 0.5,
    "ET": 0.5, "UT": 0.5, "SS": 0.5, "SO": 0.5, "RS": 0.5, "UN": 0.5, "LO": 0.5,
    "WA": 0.5, "GE": 0.5, "IE": 0.5, "WH": 0.5, "EE": 0.5, "WI": 0.5, "EM": 0.5,
    "AD": 0.5, "OL": 0.5, "RT": 0.5, "PO": 0.5, "WE": 0.5, "NA": 0.5, "UL": 0.5,
    "NI": 0.5, "TS": 0.5, "MO": 0.5, "OW": 0.5, "PA": 0.5, "IM": 0.5, "MI": 0.5,
    "AI": 0.5, "SH": 0.5, "SU": 0.5, "ID": 0.5, "OS": 0.5, "KE": 0.5, "BL": 0.5,
    "PR": 0.5, "YE": 0.5, "DO": 0.5, "YI": 0.5, "YA": 0.5,
}
ENGLISH_FREQ_ORDER = "ETAOINSHRDLCUMWFGYPBVKJXQZ"


def load_dbbi_rows() -> list[str]:
    sopa = "".join((BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").split())
    dbbi = sopa[0:91]
    return [dbbi[r * 13:(r + 1) * 13] for r in range(7)]


def calc_ic(items: list[str]) -> float:
    n = len(items)
    if n < 2:
        return 0.0
    cnt = collections.Counter(items)
    return sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))


def build_variant(rows: list[str], f5_pos: int, f6_pos: int) -> tuple[list[list[str]], list[list[str]], list[str]]:
    """
    Construye:
      - mat_7x7: 7 filas x 7 tokens (donde el single se marca entre corchetes o se mantiene en su posicion)
      - pairs_7x6: 7 filas x 6 pares (42 pares corregidos)
      - singles: 7 singles (1 por fila)
    """
    mat_7x7 = []
    pairs_7x6 = []
    singles = []

    for r_idx, row in enumerate(rows):
        if r_idx < 5:
            # F0..F4: 6 pares en 0..11, single en 12
            p = [row[0:2], row[2:4], row[4:6], row[6:8], row[8:10], row[10:12]]
            s = row[12]
            t7 = p + [s]
        else:
            pos = f5_pos if r_idx == 5 else f6_pos
            p_head = [row[0:2], row[2:4], row[4:6], row[6:8]]
            if pos == 8:
                # Single en C08, par 5 en C09-C10, par 6 en C11-C12
                s = row[8]
                p5 = row[9:11]
                p6 = row[11:13]
                t7 = p_head + [s, p5, p6]
                p = p_head + [p5, p6]
            else:
                # pos == 10: par 5 en C08-C09, single en C10, par 6 en C11-C12
                p5 = row[8:10]
                s = row[10]
                p6 = row[11:13]
                t7 = p_head + [p5, s, p6]
                p = p_head + [p5, p6]
        mat_7x7.append(t7)
        pairs_7x6.append(p)
        singles.append(s)

    return mat_7x7, pairs_7x6, singles


def spiral_indices(rows: int, cols: int) -> list[tuple[int, int]]:
    """Espiral horaria desde (0,0) hacia adentro."""
    seen = [[False] * cols for _ in range(rows)]
    dr = [0, 1, 0, -1]
    dc = [1, 0, -1, 0]
    r = c = d = 0
    out = []
    for _ in range(rows * cols):
        out.append((r, c))
        seen[r][c] = True
        nr, nc = r + dr[d], c + dc[d]
        if 0 <= nr < rows and 0 <= nc < cols and not seen[nr][nc]:
            r, c = nr, nc
        else:
            d = (d + 1) % 4
            r, c = r + dr[d], c + dc[d]
    return out


def score_english(text: str) -> float:
    sc = 0.0
    for i in range(len(text) - 1):
        bg = text[i:i + 2]
        sc += TOP_BIGRAMS.get(bg, -0.3)
    for w in COMMON_WORDS:
        if w in text:
            sc += len(w) * 2.5
    return sc


def hill_climb_mono(tokens: list[str], restarts: int = 40, steps: int = 600, seed: int = 123) -> tuple[float, str, dict[str, str]]:
    rng = random.Random(seed)
    uniq = [t for t, _ in collections.Counter(tokens).most_common()]
    k = len(uniq)
    if k > 26:
        # Si hay >26 tokens, mapear los 26 mas frecuentes a A..Z y el resto a '?'
        pass
    alpha = list(ENGLISH_FREQ_ORDER)

    best_score = -1e9
    best_text = ""
    best_map = {}

    for _ in range(restarts):
        pool = list(alpha)
        # Inicializar por frecuencia con ligera perturbacion
        if k <= 26:
            assigned = pool[:k]
        else:
            assigned = pool + ["?"] * (k - 26)
        rng.shuffle(assigned)
        cur_map = dict(zip(uniq, assigned))
        cur_text = "".join(cur_map[t] for t in tokens)
        cur_sc = score_english(cur_text)

        for _ in range(steps):
            i, j = rng.sample(range(len(uniq)), 2)
            a, b = uniq[i], uniq[j]
            cur_map[a], cur_map[b] = cur_map[b], cur_map[a]
            nt = "".join(cur_map[t] for t in tokens)
            ns = score_english(nt)
            if ns >= cur_sc:
                cur_sc = ns
                cur_text = nt
            else:
                cur_map[a], cur_map[b] = cur_map[b], cur_map[a]

        if cur_sc > best_score:
            best_score = cur_sc
            best_text = cur_text
            best_map = dict(cur_map)

    return best_score, best_text, best_map


def main() -> None:
    t0 = time.time()
    rows = load_dbbi_rows()
    out = []
    out.append("# ANÁLISIS `dbbi` MATRIZ `7 × 7` ALINEADA (49 TOKENS Y 42 PARES CORREGIDOS)\n")
    out.append("Regla aplicada: **CERO barridos AES**. Reconstrucción exacta del desplazamiento en filas `F5` y `F6`.\n")

    # Comparativa con corte antiguo (C00..C11)
    old_pairs = [r[c:c + 2] for r in rows for c in range(0, 12, 2)]
    old_ic = calc_ic(old_pairs)
    out.append(f"- **Corte antiguo (tirando `C12` en las 7 filas, 42 pares):** `IC = {old_ic:.5f}`, únicos = `{len(set(old_pairs))}`\n")

    out.append("## 1. LAS 4 VARIANTES EXACTAS DE LA MATRIZ `7 × 7` Y LOS 7 SINGLES\n")

    variants = []
    for f5_pos in (8, 10):
        for f6_pos in (8, 10):
            mat7x7, pairs7x6, singles = build_variant(rows, f5_pos, f6_pos)
            flat49 = [x for r in mat7x7 for x in r]
            flat42 = [x for r in pairs7x6 for x in r]
            ic42 = calc_ic(flat42)
            ic49 = calc_ic(flat49)
            variants.append((f5_pos, f6_pos, mat7x7, pairs7x6, singles, flat49, flat42, ic42, ic49))

            s_str = "".join(singles)
            s_1_9 = "".join(str(ord(c) - ord("a") + 1) for c in singles)
            s_0_8 = "".join(str(ord(c) - ord("a")) for c in singles)

            out.append(f"### 1.{len(variants)} Variante `(F5_single=C{f5_pos:02d}, F6_single=C{f6_pos:02d})`")
            out.append(f"- **7 Singles:** `{s_str}` | `a=1..9`: `{s_1_9}` | `a=0..8`: `{s_0_8}`")
            out.append(f"- **42 pares corregidos:** `IC = {ic42:.5f}` (vs antiguo `{old_ic:.5f}`), únicos = `{len(set(flat42))}`")
            out.append(f"- **49 tokens (`7 × 7`):** `IC = {ic49:.5f}`, únicos = `{len(set(flat49))}`\n")
            out.append("| Fila | T0 | T1 | T2 | T3 | T4 | T5 | T6 |")
            out.append("|---|---|---|---|---|---|---|---|")
            for ri, t7 in enumerate(mat7x7):
                cells = [f"**`{tok}`**" if len(tok) == 1 else f"`{tok}`" for tok in t7]
                out.append(f"| F{ri} | " + " | ".join(cells) + " |")
            out.append("")

            # Top frecuencias de los 42 pares
            top_p = collections.Counter(flat42).most_common(10)
            out.append("- **Top 10 pares en 42:** " + ", ".join(f"`{k}`:{v}" for k, v in top_p))
            out.append("")

    # Elegir variante con mayor IC42 (y tambien reportar la mejor)
    best_var = max(variants, key=lambda v: v[7])
    out.append("\n---\n")
    out.append("## 2. TRADUCCIÓN NUMÉRICA (CASO A `a=1..9` Y CASO B `a=0..8`)\n")

    for f5_pos, f6_pos, mat7x7, pairs7x6, singles, flat49, flat42, ic42, ic49 in variants:
        out.append(f"### 2.x Variante `(F5=C{f5_pos:02d}, F6=C{f6_pos:02d})`\n")

        # Caso A: a=1..i=9 sobre 42 pares
        dec_A = [10 * (ord(p[0]) - ord("a") + 1) + (ord(p[1]) - ord("a") + 1) for p in flat42]
        b9_A = [9 * (ord(p[0]) - ord("a")) + (ord(p[1]) - ord("a")) for p in flat42]
        sum_A = [(ord(p[0]) - ord("a") + 1) + (ord(p[1]) - ord("a") + 1) for p in flat42]

        # Caso B: a=0..i=8 sobre 42 pares
        dec_B = [10 * (ord(p[0]) - ord("a")) + (ord(p[1]) - ord("a")) for p in flat42]
        b9_B = b9_A  # (X)*9 + Y en 0..8 es identico a (X-1)*9 + (Y-1) en 1..9!

        def to_az0(vals: list[int], mod: int = 26) -> str:
            if mod == 26:
                return "".join(chr(ord("A") + (v % 26)) for v in vals)
            return "".join("_" if (v % 27) == 0 else chr(ord("A") + (v % 27) - 1) for v in vals)

        out.append(f"- **Caso A (`a=1..9`) `dec mod 26`:** `{to_az0(dec_A, 26)}`")
        out.append(f"- **Caso A (`a=1..9`) `Base9 (0..80) mod 26`:** `{to_az0(b9_A, 26)}`")
        out.append(f"- **Caso A (`a=1..9`) `Base9 (0..80) mod 27` (`0=_`):** `{to_az0(b9_A, 27)}`")
        out.append(f"- **Caso A (`a=1..9`) `X+Y -> A=1..Z=26`:** `{''.join(chr(ord('A') + v - 1) for v in sum_A)}`")
        out.append(f"- **Caso B (`a=0..8`) `dec (10X+Y) mod 26`:** `{to_az0(dec_B, 26)}`")

        # Cuantos valores de dec_B y b9_B caen directos en 0..25?
        in_26_decB = sum(1 for v in dec_B if 0 <= v <= 25)
        in_26_b9B = sum(1 for v in b9_B if 0 <= v <= 25)
        out.append(f"- **Valores directos en `0..25` sin módulo:** `dec_B`: `{in_26_decB}/42`, `Base9`: `{in_26_b9B}/42`")

        # Imprimir matriz 7x7 de Caso B decimal (con singles como 0..8)
        out.append("\n**Matriz `7 × 7` en `Caso B` (`a=0..i=8`, pares `10X+Y`, singles `X`):**\n")
        out.append("| Fila | C0 | C1 | C2 | C3 | C4 | C5 | C6 |")
        out.append("|---|---:|---:|---:|---:|---:|---:|---:|")
        for ri, t7 in enumerate(mat7x7):
            vals = []
            for tok in t7:
                if len(tok) == 1:
                    vals.append(f"[{ord(tok)-ord('a')}]")
                else:
                    vals.append(str(10 * (ord(tok[0]) - ord("a")) + (ord(tok[1]) - ord("a"))))
            out.append(f"| F{ri} | " + " | ".join(vals) + " |")
        out.append("")

    out.append("\n---\n")
    out.append("## 3. CRIPTOANÁLISIS MONOALFABÉTICO DIRECTO (`7 × 7` Y `7 × 6`)\n")

    sp77 = spiral_indices(7, 7)
    sp76 = spiral_indices(7, 6)

    for f5_pos, f6_pos, mat7x7, pairs7x6, singles, flat49, flat42, ic42, ic49 in variants:
        out.append(f"### 3.x Variante `(F5=C{f5_pos:02d}, F6=C{f6_pos:02d})`\n")
        readings = {
            "7x6 filas": flat42,
            "7x6 columnas": [pairs7x6[r][c] for c in range(6) for r in range(7)],
            "7x6 espiral": [pairs7x6[r][c] for r, c in sp76],
            "7x7 filas": flat49,
            "7x7 columnas": [mat7x7[r][c] for c in range(7) for r in range(7)],
            "7x7 espiral": [mat7x7[r][c] for r, c in sp77],
        }
        out.append("| Lectura | Longitud | Únicos | Mejor Score | Texto decodificado (Hill-Climbing) |")
        out.append("|---|---:|---:|---:|---|")
        for rname, seq in readings.items():
            sc, txt, _ = hill_climb_mono(seq, restarts=35, steps=500, seed=77)
            out.append(f"| {rname} | {len(seq)} | {len(set(seq))} | {sc:.1f} | `{txt}` |")
        out.append("")

    out.append(f"\n*(Análisis completado en {time.time() - t0:.2f}s)*\n")
    text = "\n".join(out)
    out_path = BASE_DIR / "ANALISIS_DBBI_7X7_ALINEADO.md"
    out_path.write_text(text, encoding="utf-8")
    print(text)
    print(f"\n[OK] Escrito {out_path}")


if __name__ == "__main__":
    main()
