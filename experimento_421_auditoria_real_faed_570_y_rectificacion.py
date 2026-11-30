#!/usr/bin/env python3
"""
Experimento 421 — Auditoría Científica y Re-ejecución sobre el FAED REAL (570 caracteres)
de bloques_salphaseion.json.

Objetivo:
1. Verificar el faed REAL de 570 caracteres ('faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghgg...').
2. Re-ejecutar sobre el faed REAL de 570 caracteres la hipótesis del Punto 3.A:
   - ASCII decimal (97..122, 65..90) y octal (141..172) carácter por carácter con ceros eliminados ('Zeroed out').
   - Verificar cuántos prefijos válidos existen y qué produce en el inicio real ('61547755463241288773143654476472797115477916153787...').
3. Re-ejecutar sobre los 436 tokens VIC REALES (escapes 7 y 9, IC = 0.07429) las asignaciones directas del
   tablero VIC de Fase 3.2 (FUBCDORA.LETHINGKYMVPS.JQZXW) y pares base 12 / base 9.
"""

import json
import os
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    bloques = json.load(f)

faed_real = bloques["faed"]
dbbi_real = bloques["dbbi"]

assert len(faed_real) == 570, f"Longitud inesperada: {len(faed_real)}"
assert len(dbbi_real) == 91, f"Longitud inesperada: {len(dbbi_real)}"

digits_faed = "".join(str(ord(c) - ord('a') + 1) for c in faed_real)
digits_dbbi = "".join(str(ord(c) - ord('a') + 1) for c in dbbi_real)

print("=" * 80)
print("AUDITORÍA SOBRE EL FAED REAL (570 chars) Y DBBI REAL (91 chars)")
print("=" * 80)
print(f"Inicio real de faed (50 chars): {faed_real[:50]}")
print(f"Inicio real en dígitos (1..9):  {digits_faed[:50]}")
print(f"Conteo de letras en faed real:  {dict(Counter(faed_real).most_common())}")
print(f"Conteo de dígitos en faed real: {dict(Counter(digits_faed).most_common())}")

# 1. Prueba REAL de ASCII decimal char-by-char sin ceros sobre faed_real (570 chars)
# Códigos ASCII minúsculas: 97..122 -> sin ceros:
# a=97, b=98, c=99, d=1(100), e=11(101), f=12(102), g=13(103), h=14(104), i=15(105),
# j=16(106), k=17(107), l=18(108), m=19(109), n=11(110), o=111, p=112, q=113, r=114,
# s=115, t=116, u=117, v=118, w=119, x=12(120), y=121, z=122
dec_lower_map = {}
for code in range(97, 123):
    k = str(code).replace("0", "")
    dec_lower_map.setdefault(k, []).append(chr(code))

# Con mayúsculas 65..90 y espacio 32:
dec_full_map = {k: list(v) for k, v in dec_lower_map.items()}
for code in range(65, 91):
    k = str(code).replace("0", "")
    dec_full_map.setdefault(k, []).append(chr(code))
dec_full_map.setdefault("32", []).append(" ")

# ¿Hasta qué posición de digits_faed puede avanzar una segmentación con dec_full_map?
reachable = [False] * (len(digits_faed) + 1)
reachable[0] = True
parent = {}
for i in range(len(digits_faed)):
    if not reachable[i]:
        continue
    for l in (1, 2, 3):
        if i + l <= len(digits_faed):
            sub = digits_faed[i:i+l]
            if sub in dec_full_map:
                reachable[i + l] = True
                if (i + l) not in parent:
                    parent[i + l] = (i, sub, dec_full_map[sub][0])

max_reach = max(i for i, r in enumerate(reachable) if r)
print(f"\n[Test 1: ASCII Decimal Zeroed-Out sobre FAED REAL]")
print(f"  Máxima posición alcanzable desde pos 0: {max_reach} / 570")
if max_reach < 570:
    print(f"  Se detiene en pos {max_reach}: siguientes dígitos = '{digits_faed[max_reach:max_reach+15]}' (letras: '{faed_real[max_reach:max_reach+15]}')")

# 2. Tokenización VIC REAL de los 570 dígitos con escapes 7 y 9
tokens_79 = []
i = 0
while i < len(digits_faed):
    if digits_faed[i] in ('7', '9'):
        tokens_79.append(digits_faed[i:i+2])
        i += 2
    else:
        tokens_79.append(digits_faed[i])
        i += 1

cnt_tok = Counter(tokens_79)
N = len(tokens_79)
ic = sum(v * (v - 1) for v in cnt_tok.values()) / (N * (N - 1))
print(f"\n[Test 2: Tokenización VIC REAL de faed (570 dígitos -> escapes 7 y 9)]")
print(f"  Total de tokens exactos: {N} (sin residuo)")
print(f"  Símbolos distintos: {len(cnt_tok)} (los 25 símbolos de un tablero 7+9+9)")
print(f"  Índice de Coincidencia (IC) REAL: {ic:.5f}")
print(f"  Top 10 tokens reales: {cnt_tok.most_common(10)}")

# 3. Decodificación directa de los 436 tokens reales con el tablero FUBCDORA.LETHINGKYMVPS.JQZXW
# Fila 0 (1,2,3,4,5,6,8 -> 7 celdas):
# Fila 7 (71..79 -> 9 celdas):
# Fila 9 (91..99 -> 9 celdas):
board_letters = "FUBCDORALETHINGKYMVPSJQZX" # 25 letras
singles = ['1', '2', '3', '4', '5', '6', '8']
row7 = ['7' + str(d) for d in range(1, 10)]
row9 = ['9' + str(d) for d in range(1, 10)]
all_25_toks = singles + row7 + row9
map_fub = {tok: board_letters[idx] for idx, tok in enumerate(all_25_toks)}
dec_fub = "".join(map_fub[t] for t in tokens_79)
print(f"\n[Test 3: Traducción directa con orden FUBCDORALETHINGKYMVPSJQZX (primeros 120 chars)]:")
print(f"  {dec_fub[:120]}")

