#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_receta_cosmica_exacta_yinyang.py
Asalto a la Receta Cósmica de 2023 con las Piezas Clave Reveladas:
- yellowblueprimes: [71, 79, 151, 167, 191] + [7, 23, 31, 47, 103, 127], 'gsmgio/eseeisae', '12463033', '0xbe2eb9'
- matrixsumlist: '6108766549978798108108736759668'
- lastwordsbeforearchichoice: 'returntothesourcecodes', 'reinsertingtheprimebasics', etc.
- yinyang: 'pointtoyin', 'point to yin', 'yinyang', 'yingyang', 'lucy', 'betterhalf'
Evaluado contra: ct_cosmic.txt (1328B), ct_salphaseion.txt (80B) y ct_p32_trailing.txt (80B).
"""

import sys
import os
import hashlib
import time

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

candados = gsmg_oracle.cargar_4_candados()
ct_cosmic = candados["ct_cosmic.txt"]
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]

print(f"Cargados los candados:")
print(f"  Cosmic: {len(ct_cosmic)}B, Salph: {len(ct_salph)}B, P32: {len(ct_p32)}B")

# Candidatos para cada uno de los 4 componentes:
# 1. yellowblueprimes
cands_ybp = [
    "yellowblueprimes",
    "gsmgio/eseeisae",
    "eseeisae",
    "12463033",
    "be2eb9",
    "0xbe2eb9",
    "51923711131723",
    "2476",
    # Primos exactos de la espiral
    "71791511671917233147103127",
    "72331471031277179151167191",
    "7,23,31,47,103,127,71,79,151,167,191",
    "127",
    "104",
    "fefefe",
    "#fefefe",
]

# 2. matrixsumlist
cands_msl = [
    "matrixsumlist",
    "6108766549978798108108736759668",
    "610876654997879 8108108736759668",
    "610876654997879",
    "8108108736759668",
    "101",
    "101010",
]

# 3. lastwordsbeforearchichoice
cands_last = [
    "lastwordsbeforearchichoice",
    "returntothesourcecodes",
    "reinsertingtheprimebasics",
    "returntothesourcecodesreinsertingtheprimebasics",
    "ciaobellao",
    "ciao bella o",
    "ciaobella",
    "goodlucknever",
    "never",
    "twentythreecipherssixteenencryptionssevenintertwinedpasswords",
    "note that also brute forcing might be required",
    "notethatalsobruteforcingmightberequired",
]

# 4. yinyang
cands_yy = [
    "yinyang",
    "yingyang",
    "yin yang",
    "ying yang",
    "pointtoyin",
    "point to yin",
    "POITTOYIN",
    "POITO YIN",
    "POINT TO YIN",
    "lucy",
    "betterhalf",
    "thebetterhalf",
    "halfandbetterhalf",
    "17ucy1",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "cosmicduality",
    "Cosmic Duality",
]

passphrases = set()

# Combinaciones de los 4 elementos en orden canónico H8
separadores = ["", " ", "-", "_", "\n"]

for sep in separadores:
    for ybp in cands_ybp[:5]:
        for msl in cands_msl[:3]:
            for lwb in cands_last[:4]:
                for yy in cands_yy[:8]:
                    p = f"{ybp}{sep}{msl}{sep}{lwb}{sep}{yy}"
                    passphrases.add(p)
                    passphrases.add(p.lower())

# También probar XOR de hashes SHA256 de los 4 componentes (la hipótesis de Issue #56 extendida)
for ybp in ["yellowblueprimes", "gsmgio/eseeisae", "12463033"]:
    for msl in ["matrixsumlist", "6108766549978798108108736759668"]:
        for lwb in ["lastwordsbeforearchichoice", "returntothesourcecodes"]:
            for yy in ["yinyang", "pointtoyin", "betterhalf", "lucy"]:
                h_ybp = hashlib.sha256(ybp.encode()).digest()
                h_msl = hashlib.sha256(msl.encode()).digest()
                h_lwb = hashlib.sha256(lwb.encode()).digest()
                h_yy  = hashlib.sha256(yy.encode()).digest()
                
                xor4 = bytes(a ^ b ^ c ^ d for a, b, c, d in zip(h_ybp, h_msl, h_lwb, h_yy))
                passphrases.add(xor4.hex())

print(f"Total passphrases candidatas generadas: {len(passphrases)}")

t0 = time.time()
hits_cosmic = 0
hits_salph = 0
hits_p32 = 0
total_ops = 0

for cand in passphrases:
    cand_b = cand.encode('utf-8', errors='ignore')
    cand_hex = hashlib.sha256(cand_b).hexdigest().encode('ascii')
    cand_raw = hashlib.sha256(cand_b).digest()
    
    formas = [
        ("cruda", cand_b),
        ("sha256hex", cand_hex),
        ("sha256raw", cand_raw)
    ]
    
    for f_name, pw in formas:
        for md in ("sha256", "md5"):
            total_ops += 1
            
            # Evaluar contra Cosmic
            r_cosmic = gsmg_oracle.evaluar_candidato_aes(ct_cosmic, pw, md=md)
            if r_cosmic:
                print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN COSMIC DUALITY!!!")
                print(f"  Cand: '{cand[:60]}' | Forma: {f_name} | KDF: {md}")
                print(f"  Resultado: {r_cosmic}")
                hits_cosmic += 1
                
            # Evaluar contra SalPhaseIon
            r_salph = gsmg_oracle.evaluar_candidato_aes(ct_salph, pw, md=md)
            if r_salph:
                print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN SALPHASEION!!!")
                print(f"  Cand: '{cand[:60]}' | Forma: {f_name} | KDF: {md}")
                print(f"  Resultado: {r_salph}")
                hits_salph += 1

            # Evaluar contra P32
            r_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, pw, md=md)
            if r_p32:
                print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN P32_TRAILING!!!")
                print(f"  Cand: '{cand[:60]}' | Forma: {f_name} | KDF: {md}")
                print(f"  Resultado: {r_p32}")
                hits_p32 += 1

dt = time.time() - t0
print(f"\nEvaluadas {total_ops} combinaciones en {dt:.2f}s ({total_ops/max(dt,0.001):.0f} ops/s).")
print(f"Hits: Cosmic={hits_cosmic}, Salphaseion={hits_salph}, P32={hits_p32}")
