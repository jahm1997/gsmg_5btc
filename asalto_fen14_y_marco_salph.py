#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
asalto_fen14_y_marco_salph.py
Asalto Exhaustivo Combinando:
1. Todos los FENs posibles de un Rey y una Dama en un tablero 14x14 (182 posiciones x 14 filas)
2. Coordenadas algebraicas de ajedrez en 14 columnas (a..n)
3. La ecuación del marco de SalPhaseIon: first_hint + anstoo (causality) + thispassword + enter
Evaluado contra: ct_p32_trailing.txt y ct_salphaseion.txt
"""

import sys
import os
import hashlib
import time

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

candados = gsmg_oracle.cargar_4_candados()
ct_p32 = candados["ct_p32_trailing.txt"]
ct_salph = candados["ct_salphaseion.txt"]

# ==============================================================================
# BLOQUE 1: Generación exhaustiva de FENs en tablero de 14 columnas
# ==============================================================================
fen_candidatos = set()

# Una fila de 14 casillas con 1 Rey y 1 Dama
# k_pos in 0..13, q_pos in 0..13, k_pos != q_pos
cols_14 = "abcdefghijklmn"

def fila_fen(k_idx, q_idx, k_char='K', q_char='Q'):
    row = ['1'] * 14
    row[k_idx] = k_char
    row[q_idx] = q_char
    # Comprimir '1' consecutivos en números
    res = []
    count_empty = 0
    for cell in row:
        if cell == '1':
            count_empty += 1
        else:
            if count_empty > 0:
                res.append(str(count_empty))
                count_empty = 0
            res.append(cell)
    if count_empty > 0:
        res.append(str(count_empty))
    return "".join(res)

for k_pos in range(14):
    for q_pos in range(14):
        if k_pos == q_pos:
            continue
        
        # FEN de la fila simple
        for k_c, q_c in [('K', 'Q'), ('k', 'q'), ('K', 'q'), ('k', 'Q')]:
            f = fila_fen(k_pos, q_pos, k_c, q_c)
            fen_candidatos.add(f)
            
            # Coordenadas algebraicas (ej. Ke1Qf1, Ke14Qf14, etc.)
            col_k = cols_14[k_pos]
            col_q = cols_14[q_pos]
            for row_num in [1, 14, 5]:
                fen_candidatos.add(f"{col_k}{row_num}{col_q}{row_num}")
                fen_candidatos.add(f"{k_c}{col_k}{row_num}{q_c}{col_q}{row_num}")
                fen_candidatos.add(f"{col_k}{row_num} {col_q}{row_num}")
            
            # Tablero completo de 14 filas:
            # Opción A: fila con piezas en la primera fila (fila 14), resto vacías (14)
            tab_top = f"{f}" + "/14" * 13
            # Opción B: fila con piezas en la última fila (fila 1)
            tab_bot = "14/" * 13 + f
            # Opción C: fila con piezas en fila 5 (fila de fubcd)
            tab_mid = "14/" * 4 + f + "/14" * 9
            
            for tab in [tab_top, tab_bot, tab_mid]:
                fen_candidatos.add(tab)
                fen_candidatos.add(f"{tab} w - - 0 1")
                fen_candidatos.add(f"{tab} b - - 0 1")
                fen_candidatos.add(f"{tab} w")
                fen_candidatos.add(f"{tab} b")

# Posición de MVPs (thingky = T, H, I, N, G, K, Y en columnas)
fen_candidatos.add("fubcdkingoraclequeenthingkymvps")
fen_candidatos.add("fubcdkingoraclequeen")
fen_candidatos.add("FUBCDkingORACLEqueen")
fen_candidatos.add("4K1Q7")
fen_candidatos.add("4K6Q1")
fen_candidatos.add("e1f1")
fen_candidatos.add("e14f14")
fen_candidatos.add("n5")
fen_candidatos.add("e14n5")

print(f"Total candidatos FEN y ajedrez 14x14 generados: {len(fen_candidatos)}")

# ==============================================================================
# BLOQUE 2: Ecuación del Marco de SalPhaseIon (firsthint + anstoo + tokens)
# ==============================================================================
salph_marco_cands = set()

versos = [
    "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "withoutfurtherado",
    "itmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmore",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "therabbitsnestmaycontainawholelotmore",
    "hushhush",
    "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradoitmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmorehushhush",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
]

tokens_nucleo = [
    "causality",
    "thispassword",
    "enter",
    "matrixsumlist",
    "salvation",
    "pointtoyin",
    "POITO YIN",
    "lucy",
    "betterhalf",
]

# Cruces firsthint + causality
for v in versos:
    salph_marco_cands.add(v)
    salph_marco_cands.add(f"{v}causality")
    salph_marco_cands.add(f"causality{v}")
    salph_marco_cands.add(f"{v} causality")
    salph_marco_cands.add(f"causality {v}")
    salph_marco_cands.add(f"{v}anstoo")
    salph_marco_cands.add(f"anstoo{v}")
    
    # Con thispassword y enter
    salph_marco_cands.add(f"{v}thispassword")
    salph_marco_cands.add(f"{v}enter")
    salph_marco_cands.add(f"enter{v}")
    salph_marco_cands.add(f"{v}causalitythispassword")
    salph_marco_cands.add(f"{v}thispasswordcausality")

for t in tokens_nucleo:
    salph_marco_cands.add(t)
    salph_marco_cands.add(f"{t}causality")
    salph_marco_cands.add(f"causality{t}")

print(f"Total candidatos de marco SalPhaseIon generados: {len(salph_marco_cands)}")

# ==============================================================================
# EVALUACIÓN SISTEMÁTICA CON ORÁCULO
# ==============================================================================
def evaluar_grupo(candidatos, target_name, ct_raw):
    print(f"\nIniciando prueba sobre {target_name} ({len(candidatos)} candidatos)...")
    t0 = time.time()
    hits = []
    total = 0
    
    for cand in candidatos:
        cand_b = cand.encode('utf-8', errors='ignore')
        cand_hex = hashlib.sha256(cand_b).hexdigest().encode('ascii')
        cand_raw = hashlib.sha256(cand_b).digest()
        
        formas = [
            ("sha256hex", cand_hex),
            ("cruda", cand_b),
            ("sha256raw", cand_raw),
        ]
        
        for f_name, pw in formas:
            for md in ("sha256", "md5"):
                total += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res:
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {target_name}!!!")
                    print(f"  Candidato: '{cand}' | Forma: {f_name} | KDF: {md}")
                    print(f"  Resultado: {res}")
                    hits.append(res)
                    break
            if hits: break
        if hits: break
        
    dt = time.time() - t0
    print(f"Completado {target_name}: {total} evaluaciones en {dt:.2f}s ({total/max(dt,0.001):.0f} evals/s). Hits: {len(hits)}")
    return hits

# Evaluar FEN contra ct_p32_trailing
hits_p32 = evaluar_grupo(fen_candidatos, "ct_p32_trailing", ct_p32)

# Evaluar marco contra ct_salphaseion
hits_salph = evaluar_grupo(salph_marco_cands, "ct_salphaseion", ct_salph)
