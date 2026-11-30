#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 237: EXTRACCIÓN HUMANA / PYTHONICA DEL ASCII DE DBBI
Vectores:
1. Sumas con offset en matriz 7x13 y 13x7 (rango ASCII 65-122).
2. Pares y tripletas en Base-9 (eliminación de pivotes 0, 45, 90 -> 90 chars).
3. Isomorfismo triangular 14x14 (91 celdas sup/inf, 12/13 coloreadas, lecturas transpuestas).
4. Diferencial y lookup con faed (95 bloques de 6 letras vs 91 caracteres).
"""

import json
import math
from collections import Counter

# Cargar bloques auténticos
with open("puzzles/gsmg_5btc/bloques_salphaseion.json", "r") as f:
    data = json.load(f)

dbbi = data["dbbi"]
faed = data["faed"]
assert len(dbbi) == 91
assert len(faed) == 570

print(f"=== INICIANDO EXPERIMENTO 237 ===")
print(f"Longitud dbbi: {len(dbbi)} | Longitud faed: {len(faed)}")

# ==============================================================================
# VECTOR 1: SUMAS CON OFFSET EN MATRIZ 7x13 Y 13x7 (RANGO ASCII LETRA 65-122)
# ==============================================================================
print("\n" + "="*70)
print("VECTOR 1: SUMAS CON OFFSET EN 7x13 Y 13x7")
print("="*70)

# Mapeos de letras {a..i}
mappings_v1 = {
    "a0_i8": {c: i for i, c in enumerate("abcdefghi")},
    "a1_i9": {c: i + 1 for i, c in enumerate("abcdefghi")},
    "inv_a8_i0": {c: 8 - i for i, c in enumerate("abcdefghi")},
    "inv_a9_i1": {c: 9 - i for i, c in enumerate("abcdefghi")},
    "first_app": {"d": 0, "b": 1, "i": 2, "f": 3, "h": 4, "c": 5, "e": 6, "g": 7, "a": 8},
    "primes_bceg": {"b": 2, "c": 3, "e": 5, "g": 7, "a": 1, "d": 4, "f": 6, "h": 8, "i": 9},
}

# Offsets para desplazar la suma al rango ASCII
# Para 13 elementos, la suma base está entre 13*min y 13*max.
# Si el promedio es ~4, suma es ~52. Offsets aditivos a cada letra: +1, +2, +3, +4, +5.
# O offsets globales a la suma: +0, +13, +26, +32, +48, +64.

def eval_sums(matrix, label):
    # matrix is list of lists
    R = len(matrix)
    C = len(matrix[0])
    # Check row sums and col sums
    row_sums = [sum(row) for row in matrix]
    col_sums = [sum(matrix[r][c] for r in range(R)) for c in range(C)]
    
    # Try direct and shifted ASCII
    results = []
    for sums, s_type in [(row_sums, f"{label}_rows({R})"), (col_sums, f"{label}_cols({C})")]:
        for offset in [0, 13, 14, 26, 32, 48, 64, 65, -32]:
            shifted = [s + offset for s in sums]
            printable = sum(1 for s in shifted if 32 <= s <= 126)
            alpha = sum(1 for s in shifted if (65 <= s <= 90) or (97 <= s <= 122) or (48 <= s <= 57))
            if printable == len(sums) or alpha >= len(sums) - 2:
                txt = "".join(chr(s) if 32 <= s <= 126 else "." for s in shifted)
                results.append((alpha, printable, len(sums), s_type, offset, txt, shifted))
    return results

v1_findings = []
for m_name, cmap in mappings_v1.items():
    vals = [cmap[c] for c in dbbi]
    
    # 7x13 (7 filas, 13 cols)
    m_7x13 = [vals[r*13:(r+1)*13] for r in range(7)]
    v1_findings.extend([(m_name, *f) for f in eval_sums(m_7x13, "7x13")])
    
    # 13x7 (13 filas, 7 cols)
    m_13x7 = [vals[r*7:(r+1)*7] for r in range(13)]
    v1_findings.extend([(m_name, *f) for f in eval_sums(m_13x7, "13x7")])

# Sort by alpha count
v1_findings.sort(key=lambda x: (x[1], x[2]), reverse=True)
print(f"Total configuraciones evaluadas con texto imprimible: {len(v1_findings)}")
for item in v1_findings[:15]:
    m_name, alpha, printable, total, s_type, offset, txt, raw = item
    print(f"[{m_name}] {s_type:<14} off={offset:+3d} | Alpha: {alpha}/{total} | Print: {printable}/{total} | Text: '{txt}' | Raw: {raw}")



# ==============================================================================
# VECTOR 2: PARES Y TRIPLETAS EN BASE-9 (ELIMINACIÓN DE PIVOTES 91 -> 90)
# ==============================================================================
print("\n" + "="*70)
print("VECTOR 2: PARES Y TRIPLETAS EN BASE-9 (PIVOTES 0, 45, 90)")
print("="*70)

pivots = {
    "remove_idx_0 (d)": (dbbi[1:], 0),
    "remove_idx_45 (a)": (dbbi[:45] + dbbi[46:], 45),
    "remove_idx_90 (e)": (dbbi[:90], 90)
}

v2_findings = []

for piv_label, (stream90, p_idx) in pivots.items():
    assert len(stream90) == 90
    for m_name in ["a0_i8", "inv_a8_i0", "first_app"]:
        cmap = mappings_v1[m_name]
        d90 = [cmap[c] for c in stream90]
        
        # 1. Lectura raster horizontal: 45 pares
        pairs_val = [d90[i]*9 + d90[i+1] for i in range(0, 90, 2)]
        for off in [0, 32, 45, 47, 48, 33, 40]:
            shifted = [v + off for v in pairs_val]
            printable = sum(1 for v in shifted if 32 <= v <= 126)
            alpha = sum(1 for v in shifted if (65 <= v <= 90) or (97 <= v <= 122) or (48 <= v <= 57))
            if printable >= 38: # >= 84%
                txt = "".join(chr(v) if 32 <= v <= 126 else "." for v in shifted)
                v2_findings.append((alpha, printable, 45, f"{piv_label}_{m_name}_raster_pairs", off, txt, shifted[:15]))
        
        # 2. Lectura por columnas (matriz 9x10 y 10x9)
        for R, C in [(9, 10), (10, 9), (6, 15), (15, 6)]:
            # Col major reading
            grid = [d90[r*C:(r+1)*C] for r in range(R)]
            col_stream = [grid[r][c] for c in range(C) for r in range(R)]
            col_pairs = [col_stream[i]*9 + col_stream[i+1] for i in range(0, 90, 2)]
            for off in [32, 48]:
                shifted = [v + off for v in col_pairs]
                printable = sum(1 for v in shifted if 32 <= v <= 126)
                alpha = sum(1 for v in shifted if (65 <= v <= 90) or (97 <= v <= 122) or (48 <= v <= 57))
                if printable >= 38:
                    txt = "".join(chr(v) if 32 <= v <= 126 else "." for v in shifted)
                    v2_findings.append((alpha, printable, 45, f"{piv_label}_{m_name}_{R}x{C}_col_pairs", off, txt, shifted[:15]))

        # 3. Triplets: 30 tripletas en Base-9 (0..728) modulo 256 o / 4
        triplets_val = [d90[i]*81 + d90[i+1]*9 + d90[i+2] for i in range(0, 90, 3)]
        # mod 256
        t_mod256 = [v % 256 for v in triplets_val]
        printable_t = sum(1 for v in t_mod256 if 32 <= v <= 126)
        alpha_t = sum(1 for v in t_mod256 if (65 <= v <= 90) or (97 <= v <= 122) or (48 <= v <= 57))
        if printable_t >= 20:
            txt_t = "".join(chr(v) if 32 <= v <= 126 else "." for v in t_mod256)
            v2_findings.append((alpha_t, printable_t, 30, f"{piv_label}_{m_name}_triplets_mod256", 0, txt_t, t_mod256[:10]))

v2_findings.sort(key=lambda x: (x[0], x[1]), reverse=True)
print(f"Total configuraciones de pares/tripletas con alta legibilidad: {len(v2_findings)}")
for item in v2_findings[:15]:
    alpha, printable, total, label, off, txt, sample = item
    print(f"[{label}] off={off:+2d} | Alpha: {alpha}/{total} | Print: {printable}/{total} | Text: '{txt}'")


# ==============================================================================
# VECTOR 3: ISOMORFISMO TRIANGULAR 14x14 (91 CELDAS SUP/INF, CELDAS COLOREADAS)
# ==============================================================================
print("\n" + "="*70)
print("VECTOR 3: ISOMORFISMO TRIANGULAR 14x14 (91 CELDAS)")
print("="*70)

# Celdas coloreadas de matrix.js
blue_cells = [[0,5],[1,2],[1,10],[2,7],[3,4],[4,1],[6,3],[7,0],[8,5],[8,13],[9,2],[11,8],[12,1],[13,2],[13,10]]
yellow_cells = [[0,13],[4,9],[5,6],[5,10],[6,11],[7,12],[9,6],[10,7],[12,9]]
fefefe_cell = [7,4]

# Clasificar por triángulo
upper_colored = [] # r < c
lower_colored = [] # r > c

for r, c in blue_cells:
    if r < c: upper_colored.append(('B', r, c))
    elif r > c: lower_colored.append(('B', r, c))

for r, c in yellow_cells:
    if r < c: upper_colored.append(('Y', r, c))
    elif r > c: lower_colored.append(('Y', r, c))

lower_colored.append(('FE', fefefe_cell[0], fefefe_cell[1]))

# Ordenar por fila y columna
upper_colored.sort(key=lambda x: (x[1], x[2]))
lower_colored.sort(key=lambda x: (x[1], x[2]))

print(f"Celdas coloreadas en Triángulo Superior (12): {upper_colored}")
print(f"Celdas coloreadas en Triángulo Inferior (13): {lower_colored}")

# Mapear 91 posiciones a coordenadas de los triángulos
upper_coords = [(r, c) for r in range(14) for c in range(r + 1, 14)] # 91 celdas
lower_coords = [(r, c) for r in range(14) for c in range(0, r)]     # 91 celdas
assert len(upper_coords) == 91
assert len(lower_coords) == 91

# 1. Asignar dbbi a Triángulo Superior
grid_upper = {}
for i, (r, c) in enumerate(upper_coords):
    grid_upper[(r, c)] = dbbi[i]

# Extraer letras en las 12 celdas coloreadas superiores
chars_upper_col = "".join(grid_upper[(r, c)] for col, r, c in upper_colored)
print(f"Letras dbbi en 12 celdas coloreadas (Superior): {chars_upper_col}")

# 2. Asignar dbbi a Triángulo Inferior
grid_lower = {}
for i, (r, c) in enumerate(lower_coords):
    grid_lower[(r, c)] = dbbi[i]

chars_lower_col = "".join(grid_lower[(r, c)] for col, r, c in lower_colored)
print(f"Letras dbbi en 13 celdas coloreadas (Inferior): {chars_lower_col}")

# 3. Lectura transpuesta del Triángulo Superior (llenado por filas, lectura por columnas)
# Ordenar upper_coords por columna primero
upper_coords_by_col = sorted(upper_coords, key=lambda x: (x[1], x[0]))
transposed_upper = "".join(grid_upper[(r, c)] for r, c in upper_coords_by_col)
print(f"dbbi transpuesto (lectura por columnas del triángulo): {transposed_upper[:40]}...")

# 4. Lectura en Espiral Génesis CCW sobre el triángulo superior
with open("puzzles/gsmg_5btc/hj_content_matrix.js", "r") as f:
    import re
    sp_match = re.search(r'"spiral":(\[\[.*?\]\])', f.read())
    spiral_coords = json.loads(sp_match.group(1))

spiral_upper_chars = [grid_upper[(r, c)] for r, c in spiral_coords if (r, c) in grid_upper]
spiral_lower_chars = [grid_lower[(r, c)] for r, c in spiral_coords if (r, c) in grid_lower]
print(f"dbbi en Espiral CCW (Triángulo Superior, 91 chars): {''.join(spiral_upper_chars)[:40]}...")
print(f"dbbi en Espiral CCW (Triángulo Inferior, 91 chars): {''.join(spiral_lower_chars)[:40]}...")


# ==============================================================================
# VECTOR 4: DIFERENCIAL Y LOOKUP CON FAED (95 BLOQUES VS 91 CARACTERES)
# ==============================================================================
print("\n" + "="*70)
print("VECTOR 4: LOOKUP Y DIFERENCIAL CON FAED (95 BLOQUES DE 6 LETRAS)")
print("="*70)

faed_blocks = [faed[i*6:(i+1)*6] for i in range(95)]
print(f"Total bloques faed de 6 letras: {len(faed_blocks)}")
print(f"Primer bloque faed: '{faed_blocks[0]}' | Último bloque: '{faed_blocks[-1]}'")

# Mapear valores de dbbi
cmap_a0 = mappings_v1["a0_i8"]
cmap_first = mappings_v1["first_app"]

for m_name, cmap in [("a0_i8", cmap_a0), ("first_app", cmap_first)]:
    dbbi_vals = [cmap[c] for c in dbbi]
    
    # Lookup mod 6 sobre los primeros 91 bloques de faed
    extracted_chars_fwd = "".join(faed_blocks[i][dbbi_vals[i] % 6] for i in range(91))
    # Lookup mod 6 sobre los ultimos 91 bloques de faed (offset 4)
    extracted_chars_rev = "".join(faed_blocks[i+4][dbbi_vals[i] % 6] for i in range(91))
    
    print(f"[{m_name}] Lookup faed primeros 91 bloques: {extracted_chars_fwd[:50]}...")
    print(f"[{m_name}] Lookup faed últimos 91 bloques:  {extracted_chars_rev[:50]}...")
    
    # Comprobar si hay palabras en inglés o patrones en las extracciones
    for name, s in [("fwd", extracted_chars_fwd), ("rev", extracted_chars_rev)]:
        for w in ["the", "key", "btc", "you", "won", "gsmg", "prim", "gold", "blue"]:
            if w in s:
                print(f"  🔥 Palabra '{w}' encontrada en {m_name}_{name} en pos {s.find(w)}: {s[max(0, s.find(w)-5):s.find(w)+len(w)+5]}")

    # Diferencial numérico módulo 9 entre dbbi y los bloques de faed (primera letra de cada bloque)
    diff_mod9_first = "".join(chr(ord('a') + (cmap[dbbi[i]] - cmap[faed_blocks[i][0]]) % 9) for i in range(91))
    diff_mod9_last = "".join(chr(ord('a') + (cmap[dbbi[i]] - cmap[faed_blocks[i][-1]]) % 9) for i in range(91))
    print(f"[{m_name}] Diferencia mod 9 con 1a letra faed: {diff_mod9_first[:40]}...")
    print(f"[{m_name}] Diferencia mod 9 con última letra faed: {diff_mod9_last[:40]}...")

print("\n=== EXPERIMENTO 237 COMPLETADO ===")
