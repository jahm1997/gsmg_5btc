#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 492 — Ingenieria inversa pura sobre la matriz 7x13 de dbbi:
1. Imprimir matriz 7x13, transpuesta 13x7, e IC exacto de cada una de las 13 columnas y 7 filas,
   junto con M91 y s0 = (dbbi - M91) mod 26.
2. Angulo 1: Bit fijo / 7-bit ASCII por columna (b/e -> 0/1, paridad, etc.).
3. Angulo 2: Acoplamiento 13 <-> 13 con matrixsumlist (abba1) y sumas del tablero Genesis 14x14 (sin #FEFEFE).
4. Angulo 3: Zero-out / borrado guiado por columnas de alto IC en el decodificador nativo SalPhaseIon
   (int(decimal) -> hex -> ascii).
"""

import json
import os
import string
from collections import Counter
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    DBBI = json.load(f)["dbbi"]

M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
ABBA1_TEXT = "matrixsumlist"
S0 = "".join(chr(((ord(DBBI[i]) - ord(M91[i])) % 26) + 97) for i in range(91))


def ic(s: str) -> float:
    n = len(s)
    if n < 2:
        return 0.0
    c = Counter(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def is_printable_ascii(bs: bytes) -> bool:
    return all(32 <= b <= 126 for b in bs)


def ascii_run(bs: bytes) -> int:
    best = cur = 0
    for b in bs:
        if 32 <= b <= 126:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


def decode_salph_decimal(digits_str: str):
    if not digits_str or any(ch not in "0123456789" for ch in digits_str):
        return None
    val = int(digits_str)
    hx = hex(val)[2:]
    if len(hx) % 2 == 1:
        hx = "0" + hx
    try:
        bs = bytes.fromhex(hx)
    except ValueError:
        return None
    return bs


def load_genesis_board_14x14():
    img = Image.open(os.path.join(BASE_DIR, "puzzle.png")).convert("RGB")
    w, h = img.size
    # Detectar dimensiones de celda (en MAPA_GSMG: reticula nativa 70x70 -> 14*70 = 980, margen o centrado)
    # Buscar pixel (254, 254, 254)
    pxs = img.load()
    fe_coords = [(x, y) for y in range(h) for x in range(w) if pxs[x, y] == (254, 254, 254)]
    if w == 980 and h == 980:
        cw, ch, ox, oy = 70, 70, 0, 0
    else:
        # Calcular offset si hay borde
        ox = (w - 14 * 70) // 2 if w >= 980 else 0
        oy = (h - 14 * 70) // 2 if h >= 980 else 0
        cw = 70 if w >= 980 else w // 14
        ch = 70 if h >= 980 else h // 14

    grid = []
    fefefe_pos = None
    for r in range(14):
        row = []
        for c in range(14):
            px = pxs[ox + c * cw + cw // 2, oy + r * ch + ch // 2]
            if px == (254, 254, 254):
                fefefe_pos = (r, c)
            if px == (0, 0, 0):
                val = 0
            elif px in ((255, 255, 255), (254, 254, 254)):
                val = 1
            else:
                val = 2 if px[2] > px[0] else 3
            row.append((px, val))
        grid.append(row)
    if fefefe_pos is None:
        print(f"  [Aviso] img size={w}x{h}, #FEFEFE pixels={len(fe_coords)}, sample={fe_coords[:3]}")
        fefefe_pos = (7, 4)
    return grid, fefefe_pos


def main():
    rows_7x13 = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]
    cols_13x7 = ["".join(rows_7x13[r][c] for r in range(7)) for c in range(13)]
    s0_rows = [S0[r * 13 : (r + 1) * 13] for r in range(7)]

    print("=== 1. MATRIZ 7x13 DE dbbi E IC POR FILA Y COLUMNA ===")
    print("Col:   " + " ".join(f"{c:2d}" for c in range(13)))
    for r in range(7):
        digs = "".join(str(ord(ch) - 96) for ch in rows_7x13[r])
        print(f"F{r}:    " + "  ".join(rows_7x13[r]) + f"   | A1Z9={digs} | IC={ic(rows_7x13[r]):.4f} | s0={s0_rows[r]}")

    print("\n--- Columnas (transpuesta 13x7) ---")
    for c in range(13):
        col = cols_13x7[c]
        digs = "".join(str(ord(ch) - 96) for ch in col)
        m_col = "".join(M91[r * 13 + c] for r in range(7))
        s0_col = "".join(s0_rows[r][c] for r in range(7))
        cnt = dict(sorted(Counter(col).items(), key=lambda kv: (-kv[1], kv[0])))
        flag = " <--- ALTO IC" if ic(col) > 0.30 else ""
        print(f"C{c:02d}: {col} (A1Z9={digs}) IC={ic(col):.4f} cnt={cnt} | M91={m_col} | s0={s0_col}{flag}")

    print("\n--- Posiciones de youwon y desk en s0 (7x13) ---")
    for word in ("youwon", "desk"):
        idx = S0.find(word)
        coords = [( (idx + k) // 13, (idx + k) % 13 ) for k in range(len(word))]
        print(f"  {word}: idx={idx}..{idx+len(word)-1} coords={coords}")

    print("\n=== 2. ANGULO 1: 7-BIT ASCII POR COLUMNAS (13x7) ===")
    rules = {
        "b->0,!=b->1": lambda ch: "0" if ch == "b" else "1",
        "b->1,!=b->0": lambda ch: "1" if ch == "b" else "0",
        "be->0,rest->1": lambda ch: "0" if ch in "be" else "1",
        "be->1,rest->0": lambda ch: "1" if ch in "be" else "0",
        "paridad(A1Z9%2)": lambda ch: str((ord(ch) - 96) % 2),
        "inv_paridad": lambda ch: str(1 - ((ord(ch) - 96) % 2)),
        "a..d->0,e..i->1": lambda ch: "0" if ch in "abcd" else "1",
    }
    for name, fn in rules.items():
        bits_per_col = ["".join(fn(ch) for ch in col) for col in cols_13x7]
        for rev in (False, True):
            vals = [int(b[::-1] if rev else b, 2) for b in bits_per_col]
            txt = "".join(chr(v) if 32 <= v <= 126 else "." for v in vals)
            pr = sum(32 <= v <= 126 for v in vals)
            if pr >= 9:
                print(f"  [{name} rev={rev}] print={pr}/13 -> {txt!r} vals={vals}")

    # Tambien leer como 91 bits planos (7x13 row-major o col-major) agrupados de 7 en 7 o 8 en 8
    for name, fn in rules.items():
        for order_name, stream in [("row", DBBI), ("col", "".join(cols_13x7))]:
            bits = "".join(fn(ch) for ch in stream)
            for width in (7, 8):
                vals = [int(bits[i : i + width], 2) for i in range(0, len(bits) - width + 1, width)]
                pr = sum(32 <= v <= 126 for v in vals)
                if pr >= len(vals) - 2:
                    txt = "".join(chr(v) if 32 <= v <= 126 else "." for v in vals)
                    print(f"  [flat {order_name} w={width} {name}] print={pr}/{len(vals)} -> {txt!r}")

    print("\n=== 3. ANGULO 2: ACOPLAMIENTO 13<->13 CON matrixsumlist Y TABLERO GENESIS 14x14 ===")
    msl_ord = [ord(c) for c in ABBA1_TEXT]
    msl_a0 = [ord(c) - 97 for c in ABBA1_TEXT]
    msl_a1 = [ord(c) - 96 for c in ABBA1_TEXT]

    grid14, fefefe_pos = load_genesis_board_14x14()
    print(f"  #FEFEFE en tablero 14x14: {fefefe_pos}")
    # Sumas binarias (no-negro=1 vs negro=0, o blanco=1 vs resto=0)
    row_sums_nz = [sum(1 for _, v in row if v != 0) for row in grid14]
    col_sums_nz = [sum(1 for r in range(14) if grid14[r][c][1] != 0) for c in range(14)]
    row_sums_13 = [row_sums_nz[r] for r in range(14) if r != fefefe_pos[0]]
    col_sums_13 = [col_sums_nz[c] for c in range(14) if c != fefefe_pos[1]]
    print(f"  Sumas filas 14 (no-negro): {row_sums_nz} -> sin fila FEFEFE: {row_sums_13}")
    print(f"  Sumas cols  14 (no-negro): {col_sums_nz} -> sin col  FEFEFE: {col_sums_13}")

    # Probar desplazamiento por columna j in 0..12 mod 9 y mod 10 y mod 26
    shifts_13 = {
        "msl_ord": msl_ord,
        "msl_a0": msl_a0,
        "msl_a1": msl_a1,
        "gen_row13": row_sums_13,
        "gen_col13": col_sums_13,
    }
    for sname, vec in shifts_13.items():
        for sign in (-1, 1):
            # mod 10 (digitos 0..9 -> oabcdefghi)
            cols_mod10 = ["".join(str((ord(ch) - 96 + sign * vec[j]) % 10) for ch in cols_13x7[j]) for j in range(13)]
            mean_ic10 = sum(ic(c) for c in cols_mod10) / 13.0
            row_digits_10 = "".join(cols_mod10[c][r] for r in range(7) for c in range(13))
            col_digits_10 = "".join(cols_mod10)
            for lbl, dstr in [("row", row_digits_10), ("col", col_digits_10)]:
                bs = decode_salph_decimal(dstr)
                if bs:
                    run = ascii_run(bs)
                    if run >= 6 or is_printable_ascii(bs):
                        print(f"  [HIT? {sname} sign={sign} mod10 {lbl}] run={run} bs={bs}")

            # mod 9 (1..9)
            cols_mod9 = ["".join(str(((ord(ch) - 97 + sign * vec[j]) % 9) + 1) for ch in cols_13x7[j]) for j in range(13)]
            mean_ic9 = sum(ic(c) for c in cols_mod9) / 13.0
            # mod 26
            cols_mod26 = ["".join(chr(((ord(ch) - 97 + sign * vec[j]) % 26) + 97) for ch in cols_13x7[j]) for j in range(13)]
            row_26 = "".join(cols_mod26[c][r] for r in range(7) for c in range(13))
            col_26 = "".join(cols_mod26)
            for lbl, txt in [("row", row_26), ("col", col_26)]:
                if any(w in txt for w in ("the", "and", "you", "key", "yin", "yang", "pass", "half", "seed")):
                    print(f"  [WORD {sname} sign={sign} mod26 {lbl}] -> {txt}")

    print("\n=== 4. ANGULO 3: ZERO-OUT / BORRADO GUIADO POR COLUMNAS DE ALTO IC (C04, C06) EN DECODIFICADOR SALPHASEION ===")
    high_ic_cols = [c for c in range(13) if ic(cols_13x7[c]) > 0.30]
    print(f"  Columnas con IC > 0.30: {high_ic_cols}")

    def to_digits(s: str, zero_chars: str = "") -> str:
        return "".join("0" if ch in zero_chars else str(ord(ch) - 96) for ch in s)

    # Probar sustitucion a '0' o borrado en columnas de alto IC (todas o solo la letra 'b' en ellas)
    variants = []
    # 1) Reemplazar toda la col C06 o C04 o ambas por '0', o borrarlas
    for mask_cols in ([6], [4], [4, 6]):
        # reemplazar todo por '0'
        g1 = ["".join("0" if c in mask_cols else str(ord(rows_7x13[r][c]) - 96) for c in range(13)) for r in range(7)]
        variants.append((f"cols{mask_cols}->0_row", "".join(g1)))
        variants.append((f"cols{mask_cols}->0_col", "".join(g1[r][c] for c in range(13) for r in range(7))))
        # reemplazar solo 'b' en esas cols por '0'
        g2 = ["".join("0" if (c in mask_cols and rows_7x13[r][c] == "b") else str(ord(rows_7x13[r][c]) - 96) for c in range(13)) for r in range(7)]
        variants.append((f"cols{mask_cols}_b->0_row", "".join(g2)))
        variants.append((f"cols{mask_cols}_b->0_col", "".join(g2[r][c] for c in range(13) for r in range(7))))
        # borrar esas cols
        g3 = ["".join("" if c in mask_cols else str(ord(rows_7x13[r][c]) - 96) for c in range(13)) for r in range(7)]
        variants.append((f"cols{mask_cols}_del_row", "".join(g3)))
        variants.append((f"cols{mask_cols}_del_col", "".join(g3[r][c] for c in range(len(g3[0])) for r in range(7))))

    # 2) Tambien cada fila (7) y cada columna (13) suelta en el decodificador decimal->hex->ascii
    for r in range(7):
        variants.append((f"fila{r}_raw", to_digits(rows_7x13[r])))
    for c in range(13):
        variants.append((f"col{c}_raw", to_digits(cols_13x7[c])))

    best_runs = []
    for name, dstr in variants:
        bs = decode_salph_decimal(dstr)
        if bs:
            run = ascii_run(bs)
            best_runs.append((run, len(bs), name, bs))
            if is_printable_ascii(bs) and len(bs) >= 3:
                print(f"  [PRINTABLE] {name}: len={len(bs)} -> {bs!r}")

    best_runs.sort(key=lambda x: (-x[0], -x[1]))
    print("  Top 8 rachas ASCII en decodificador decimal->hex->ascii:")
    for run, ln, name, bs in best_runs[:8]:
        print(f"    run={run:2d}/{ln:2d} {name:22s} -> {bs!r}")


if __name__ == "__main__":
    main()
