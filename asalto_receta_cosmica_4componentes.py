#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
asalto_receta_cosmica_4componentes.py
Asalto Frontal sobre ct_cosmic.txt (1.328 bytes, salt 2d3f6fe06dc950e6)
usando la Receta Canónica de 4 Ingredientes del Master Hint de 2023:
  Passphrase = yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + yinyang

Oráculo: gsmg_oracle.py (detección estricta de secp256k1, WIF, ASCII >= 24 y baja entropía)
"""

import sys
import hashlib
import time
import itertools

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

candados = gsmg_oracle.cargar_4_candados()
ct_cosmic = candados["ct_cosmic.txt"]
print(f"Cargado ct_cosmic.txt: {len(ct_cosmic)}B (salt={ct_cosmic[8:16].hex()})")

# 1. Ingrediente 1: yellowblueprimes
v_ybp = [
    "yellowblueprimes",
    "51923711131723",
    "23711131723519",
    "2476",
    "7624",
    "100",
    "0xbe2eb9",
    "be2eb9",
    "12463033",
    "bbbbbgegbccecebahhhfffia",
    "42",
    "104",
    "fefefe",
    "#fefefe",
    "101010",
]

# 2. Ingrediente 2: matrixsumlist
v_msl = [
    "matrixsumlist",
    "6108766549978798108108736759668",
    "8108108736759668610876654997879",
    "610876654997879",
    "8108108736759668",
    "101",
    "101010",
]

# 3. Ingrediente 3: lastwordsbeforearchichoice
v_lwb = [
    "lastwordsbeforearchichoice",
    "ciaobellao",
    "ciaobella",
    "ciao bella o",
    "ciao bella",
    "hopeyouretheone",
    "theone",
    "goodluckneverthelessireallyhopeyouretheoneciaobellao",
    "returntothesourcecodes",
    "reinsertingtheprimebasics",
    "returntothesourcecodesreinsertingtheprimebasics",
    "selfgoodlucknever",
    "goodlucknever",
]

# 4. Ingrediente 4: yinyang
v_yy = [
    "yinyang",
    "yingyang",
    "yin yang",
    "8686",
    "86",
    "1212",
    "lucy",
    "betterhalf",
    "thebetterhalf",
    "17ucy1",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "cosmicduality",
    "Cosmic Duality",
    "cosmic duality",
    "42",
    "104",
    "127",
    "ascii127",
]

separadores = ["", " ", "-", "_"]

total_combinaciones = len(v_ybp) * len(v_msl) * len(v_lwb) * len(v_yy) * len(separadores)
print(f"Generando y evaluando {total_combinaciones} combinaciones de la receta cósmica...")

t0 = time.time()
hits = []
total_evals = 0

for ybp, msl, lwb, yy in itertools.product(v_ybp, v_msl, v_lwb, v_yy):
    for sep in separadores:
        cand_str = f"{ybp}{sep}{msl}{sep}{lwb}{sep}{yy}"
        cand_b = cand_str.encode('utf-8', errors='ignore')
        cand_hex = hashlib.sha256(cand_b).hexdigest().encode('ascii')
        cand_raw = hashlib.sha256(cand_b).digest()
        
        # Probar formas canónicas:
        # 1. hex(sha256(string)) - la ley universal del autor
        # 2. string crudo
        # 3. raw sha256
        formas = [
            ("hex_sha256", cand_hex),
            ("raw_sha256", cand_raw),
            ("crudo", cand_b),
        ]
        
        for f_name, pw in formas:
            for md in ("sha256", "md5"):
                total_evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_cosmic, pw, md=md)
                if res:
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN CT_COSMIC.TXT (COFRE FINAL)!!!")
                    print(f"  Receta:  '{cand_str}'")
                    print(f"  Forma:   {f_name}")
                    print(f"  KDF:     {md}")
                    print(f"  Tipo:    {res.get('tipo')}")
                    print(f"  Wallet:  {res.get('wallet')}")
                    print(f"  Snippet: {res.get('pt')[:150]!r}")
                    hits.append({
                        "receta": cand_str,
                        "forma": f_name,
                        "md": md,
                        "res": res
                    })
                    break
            if hits:
                break
        if hits:
            break
    if hits:
        break

dt = time.time() - t0
print(f"\nTerminado: {total_evals} evaluaciones AES en {dt:.2f}s ({total_evals/max(dt,0.001):.0f} evals/s). Hits: {len(hits)}")

if not hits:
    print("0 hits con los valores discretos probados. Esto confirma que 'yinyang' o 'yellowblueprimes' requieren el valor exacto extraído de salph_inner o de la matriz.")
