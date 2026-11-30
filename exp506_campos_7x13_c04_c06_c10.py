#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 506 — Paso 11:
Diseccion completa de la tabla 7x13 de dbbi partida por las 3 columnas separadoras [C04, C06, C10]:
  Campo 1: C00..C03 (4 chars)
  Sep 1:   C04
  Campo 2: C05      (1 char)
  Sep 2:   C06
  Campo 3: C07..C09 (3 chars)
  Sep 3:   C10
  Campo 4: C11..C12 (2 chars)
Imprime todos los valores en letras, digitos (a=1..i=9 y a=0..i=8), sumas,
conversiones decimal->ASCII, decimal->hex->ASCII, y diferencia respecto a M91 / s0.
"""

import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    DBBI = json.load(f)["dbbi"]
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
S0 = "".join(chr(((ord(DBBI[i]) - ord(M91[i])) % 26) + 97) for i in range(91))

def to_d1(s: str) -> str:
    return "".join(str(ord(c) - 96) for c in s)

def to_d0(s: str) -> str:
    return "".join(str(ord(c) - 97) for c in s)

def sum_1(s: str) -> int:
    return sum(ord(c) - 96 for c in s)

def sum_0(s: str) -> int:
    return sum(ord(c) - 97 for c in s)

def safe_chr(n: int) -> str:
    return chr(n) if 32 <= n <= 126 else "."

def dec_to_hex_ascii(d_str: str) -> str:
    val = int(d_str)
    hx = hex(val)[2:]
    if len(hx) % 2:
        hx = "0" + hx
    try:
        bs = bytes.fromhex(hx)
        txt = "".join(safe_chr(b) for b in bs)
        return f"0x{hx} -> {txt}"
    except Exception:
        return f"0x{hx}"

def main():
    print("=== EXP 506: DISECCION DE LA TABLA 7x13 PARTIDA POR [C04, C06, C10] ===\n")
    print("Fila | C00..C03 | C04 | C05 | C06 | C07..C09 | C10 | C11..C12 ||  d1 (a=1..i=9)   |  d0 (a=0..i=8)   || sum1 | sum0 | Parches s0")
    print("-" * 125)

    rows_dbbi = [DBBI[r*13:(r+1)*13] for r in range(7)]
    rows_s0 = [S0[r*13:(r+1)*13] for r in range(7)]

    c1_list, c2_list, c3_list, c4_list = [], [], [], []
    for r in range(7):
        row = rows_dbbi[r]
        srow = rows_s0[r]
        f1, sep1, f2, sep2, f3, sep3, f4 = row[0:4], row[4], row[5], row[6], row[7:10], row[10], row[11:13]
        c1_list.append(f1); c2_list.append(f2); c3_list.append(f3); c4_list.append(f4)
        d1_str = f"{to_d1(f1)}|{to_d1(f2)}|{to_d1(f3)}|{to_d1(f4)}"
        d0_str = f"{to_d0(f1)}|{to_d0(f2)}|{to_d0(f3)}|{to_d0(f4)}"
        patch_note = ""
        if r == 1: patch_note = "youwo..."
        elif r == 2: patch_note = "...n"
        elif r == 5: patch_note = "desk"
        print(f" F{r}  |   {f1}   |  {sep1}  |  {f2}  |  {sep2}  |   {f3}    |  {sep3}  |    {f4}    || {d1_str} | {d0_str} ||  {sum_1(row):2d}  |  {sum_0(row):2d}  | {srow} {patch_note}")

    print("\n--- 2. Analisis de cada Campo por separado (a=1..i=9 y a=0..i=8) ---")
    for name, lst in [("Campo 1 (C00..C03, 4 chars)", c1_list),
                      ("Campo 2 (C05, 1 char)", c2_list),
                      ("Campo 3 (C07..C09, 3 chars)", c3_list),
                      ("Campo 4 (C11..C12, 2 chars)", c4_list)]:
        joined = "".join(lst)
        d1 = to_d1(joined)
        d0 = to_d0(joined)
        print(f"\n[{name}] -> '{joined}' (len={len(joined)})")
        print(f"  a=1..9: {' '.join(to_d1(x) for x in lst)} | junto={d1} | {dec_to_hex_ascii(d1)}")
        print(f"  a=0..8: {' '.join(to_d0(x) for x in lst)} | junto={d0} | {dec_to_hex_ascii(d0)}")
        # Si es Campo 4 (2 digitos por fila), probar ASCII directo o +32/+48/+64/+96
        if len(lst[0]) == 2:
            vals1 = [int(to_d1(x)) for x in lst]
            vals0 = [int(to_d0(x)) for x in lst]
            base9_vals = [(ord(x[0])-97)*9 + (ord(x[1])-97) for x in lst]
            print(f"  Vals base10 (1..9): {vals1} -> chr={''.join(safe_chr(v) for v in vals1)} | +32={''.join(safe_chr(v+32) for v in vals1)}")
            print(f"  Vals base10 (0..8): {vals0} -> chr={''.join(safe_chr(v) for v in vals0)} | +32={''.join(safe_chr(v+32) for v in vals0)} | +65={''.join(safe_chr(v+65) for v in vals0)}")
            print(f"  Vals base9  (0..80): {base9_vals} -> chr={''.join(safe_chr(v) for v in base9_vals)} | +32={''.join(safe_chr(v+32) for v in base9_vals)} | +65={''.join(safe_chr(v+65) for v in base9_vals)} | mod26={''.join(chr((v%26)+97) for v in base9_vals)}")
        # Si es Campo 3 (3 digitos por fila), probar ASCII directo (ej. 100..122, 65..90) y mod 26
        if len(lst[0]) == 3:
            vals1 = [int(to_d1(x)) for x in lst]
            vals0 = [int(to_d0(x)) for x in lst]
            print(f"  Vals base10 (1..9): {vals1} -> mod26={''.join(chr((v%26)+97) for v in vals1)}")
            print(f"  Vals base10 (0..8): {vals0} -> mod26={''.join(chr((v%26)+97) for v in vals0)}")
            # Base 9 de 3 digitos (0..728)
            b9 = [(ord(x[0])-97)*81 + (ord(x[1])-97)*9 + (ord(x[2])-97) for x in lst]
            print(f"  Vals base9 (0..728): {b9} -> mod26={''.join(chr((v%26)+97) for v in b9)}")

    print("\n--- 3. Concatenacion de las 7 filas SIN separadores [C04, C06, C10] (70 chars) ---")
    no_seps = "".join(c1_list[r] + c2_list[r] + c3_list[r] + c4_list[r] for r in range(7))
    print(f"70 chars juntos: {no_seps}")
    print(f"70 digitos (a=1..9): {to_d1(no_seps)}")
    print(f"  -> hex->ascii: {dec_to_hex_ascii(to_d1(no_seps))}")
    print(f"70 digitos (a=0..8): {to_d0(no_seps)}")
    print(f"  -> hex->ascii: {dec_to_hex_ascii(to_d0(no_seps))}")

if __name__ == "__main__":
    main()
