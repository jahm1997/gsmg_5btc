#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_pagina39_cosmic_duality.py
Prueba de términos y frases exactas de la Página 39 de Cosmic Duality
contra ct_salphaseion.txt (salt 3ab585348552415d) y ct_p32_trailing.txt (salt b45a5e3d827593ca).
"""

import sys
import os
import hashlib
import time

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

candados = gsmg_oracle.cargar_4_candados()
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]

terminos_p39 = [
    # Conceptos clave
    "polarity",
    "polos",
    "pivot",
    "sigmoid",
    "sigmoid line",
    "sigmoidline",
    "wheel of fortune",
    "wheeloffortune",
    "fortuna",
    "shiva",
    "shakti",
    "shivashakti",
    "shiva and shakti",
    "shiva without shakti is a corpse",
    "shivawithoutshaktiisacorpse",
    "tao",
    "qi",
    "ch'i",
    "chi",
    "the unity of opposites",
    "theunityofopposites",
    "unity of opposites",
    "unityofopposites",
    "half black and half white",
    "halfblackandhalfwhite",
    "the light half, yang",
    "the dark half, yin",
    "thelighthalfyang",
    "thedarkhalfyin",
    "salvation",
    "free will",
    "freewill",
    "book of changes",
    "bookofchanges",
    "iching",
    "i ching",
    # Cruces con las pistas del creador
    "salvationthispassword",
    "thispasswordsalvation",
    "enter salvation",
    "entersalvation",
    "salvationenter",
    "salvation causality",
    "salvationcausality",
    "causalitysalvation",
    "polaritythispassword",
    "halfblackandhalfwhitethispassword",
    "shivashaktithispassword",
]

candidatos = set()
for t in terminos_p39:
    candidatos.add(t)
    candidatos.add(t.lower())
    candidatos.add(t.upper())
    candidatos.add(t.capitalize())
    clean = "".join(c for c in t.lower() if c.isalnum())
    if clean:
        candidatos.add(clean)

print(f"Candidatos generados de la Página 39: {len(candidatos)}")

def probar_candidatos(cand_set, target_name, ct_raw):
    hits = []
    total = 0
    for cand in cand_set:
        cand_b = cand.encode('utf-8', errors='ignore')
        cand_hex = hashlib.sha256(cand_b).hexdigest().encode('ascii')
        cand_raw = hashlib.sha256(cand_b).digest()
        
        formas = [
            ("cruda", cand_b),
            ("sha256hex", cand_hex),
            ("sha256raw", cand_raw),
        ]
        
        for f_name, pw in formas:
            for md in ("sha256", "md5"):
                total += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res:
                    print(f"\n🎉🎉🎉 ¡¡¡HIT EN {target_name} CON CANDIDATO DE PÁGINA 39!!!")
                    print(f"  Cand: '{cand}' | Forma: {f_name} | KDF: {md}")
                    print(f"  Resultado: {res}")
                    hits.append(res)
    print(f"Fin {target_name}: {total} evaluaciones -> {len(hits)} hits.")
    return hits

print("\n--- Probando contra ct_salphaseion ---")
hits_salph = probar_candidatos(candidatos, "ct_salphaseion", ct_salph)

print("\n--- Probando contra ct_p32_trailing ---")
hits_p32 = probar_candidatos(candidatos, "ct_p32_trailing", ct_p32)
