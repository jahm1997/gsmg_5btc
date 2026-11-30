#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_yellow_blue_numbers.py
Calcula sistemáticamente los valores de "Yellow has a number and so does Blue"
y los prueba contra los candados de 80 bytes (ct_salphaseion y ct_p32_trailing).
"""

import sys
import hashlib
import time

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

candados = gsmg_oracle.cargar_4_candados()
ct_p32 = candados["ct_p32_trailing.txt"]
ct_salph = candados["ct_salphaseion.txt"]

# Generación de candidatos de Yellow y Blue
yellow_numbers = [
    # Conteos
    "9", "09",
    # Posiciones 1-based en URL: [5, 9, 10, 15, 18, 19, 21, 22, 24]
    "143", # suma
    "519", # primos 5, 19
    "24",  # suma primos 5+19
    # Primos en espiral: [71, 79, 151, 167, 191]
    "659", # suma primos espiral
    "7179151167191",
    # Color hex
    "FFF200", "fff200", "16773632",
    # Caracteres
    ".thdplntd", "thdplntd"
]

blue_numbers = [
    # Conteos
    "15",
    # Posiciones 1-based en URL: [1, 2, 3, 4, 6, 7, 8, 11, 12, 13, 14, 16, 17, 20, 23]
    "157", # suma
    "23711131723", # primos concatenados
    "76",  # suma primos
    # Primos en espiral: [7, 23, 31, 47, 103, 127]
    "338", # suma primos espiral
    "7233147103127",
    # Color hex
    "3F48CC", "3f48cc", "4147404",
    # Caracteres
    "gsmgio/eseeisae", "gsmgioeseeisae"
]

candidatos_yb = set()

for y in yellow_numbers:
    for b in blue_numbers:
        # Variantes de Yellow + Blue y Blue + Yellow
        candidatos_yb.add(f"{y}{b}")
        candidatos_yb.add(f"{b}{y}")
        candidatos_yb.add(f"{y} {b}")
        candidatos_yb.add(f"{b} {y}")
        candidatos_yb.add(f"yellow{y}blue{b}")
        candidatos_yb.add(f"blue{b}yellow{y}")
        candidatos_yb.add(f"yellowhasanumber{y}andsodoesblue{b}")
        candidatos_yb.add(f"{y},{b}")
        candidatos_yb.add(f"{b},{y}")

# Variantes con la palabra yellowblueprimes
for y in ["519", "24", "143", "9"]:
    for b in ["23711131723", "76", "157", "15"]:
        candidatos_yb.add(f"yellowblueprimes{y}{b}")
        candidatos_yb.add(f"yellowblueprimes{b}{y}")
        candidatos_yb.add(f"{y}{b}yellowblueprimes")

print(f"Total candidatos Yellow/Blue generados: {len(candidatos_yb)}")

total_ops = 0
hits = []

for cand in candidatos_yb:
    b_cand = cand.encode('utf-8')
    h_sha = hashlib.sha256(b_cand).hexdigest().encode('ascii')
    r_sha = hashlib.sha256(b_cand).digest()
    
    formas = [
        ("cruda", b_cand),
        ("sha256hex", h_sha),
        ("sha256raw", r_sha)
    ]
    
    for f_name, pw in formas:
        for md in ("sha256", "md5"):
            for ct_name, ct_raw in [("ct_salphaseion", ct_salph), ("ct_p32_trailing", ct_p32)]:
                total_ops += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res:
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {ct_name}!!!")
                    print(f"  Cand: {cand} ({f_name}, {md})")
                    print(f"  Res: {res}")
                    hits.append((ct_name, cand, res))

print(f"Evaluaciones completadas: {total_ops}. Hits: {len(hits)}")
