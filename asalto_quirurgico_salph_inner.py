#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
asalto_quirurgico_salph_inner.py
Asalto Quirúrgico sobre el candado ct_salphaseion.txt (salph_inner, 80B CT, salt 3ab585348552415d)
Explorando exhaustivamente:
1. Permutaciones y órdenes de los 4 tokens de la sopa (matrixsumlist, enter, lastwords..., thispassword)
2. Los comandos del poema de 2020 y Decentraland (Saint-Exupery, HASHTHETEXT)
3. La ecuación del marco: first_hint + anstoo (causality) + enter + thispassword
4. El concepto central de "salvation"
5. Todas las formas de clave: hex(sha256), cruda, raw sha256, double-sha256 con md5 y sha256.
"""

import sys
import os
import hashlib
import itertools
import time

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

candados = gsmg_oracle.cargar_4_candados()
ct_salph = candados["ct_salphaseion.txt"]
print(f"Cargado ct_salphaseion.txt: {len(ct_salph)}B (salt={ct_salph[8:16].hex()})")

candidatos_base = set()

# ------------------------------------------------------------------------------
# 1. Los 4 Tokens Decodificados de la Sopa y anstoo (causality)
# ------------------------------------------------------------------------------
t_msl = "matrixsumlist"
t_ent = "enter"
t_lwb = "lastwordsbeforearchichoice"
t_tpw = "thispassword"
t_ans = "causality"
t_sal = "salvation"

tokens_4 = [t_msl, t_ent, t_lwb, t_tpw]

# Todas las 24 permutaciones de los 4 tokens juntos
for p in itertools.permutations(tokens_4):
    candidatos_base.add("".join(p))
    candidatos_base.add(" ".join(p))
    candidatos_base.add("".join(p) + t_ans)
    candidatos_base.add(t_ans + "".join(p))
    candidatos_base.add("".join(p) + t_sal)
    candidatos_base.add(t_sal + "".join(p))

# Subconjuntos de 2 y 3 tokens
for r in [2, 3]:
    for p in itertools.permutations(tokens_4 + [t_ans, t_sal], r):
        candidatos_base.add("".join(p))
        candidatos_base.add(" ".join(p))

# Pares clave centrados en thispassword y enter
pares_foco = [
    f"{t_ent}{t_tpw}",
    f"{t_tpw}{t_ent}",
    f"{t_tpw}{t_ans}",
    f"{t_ans}{t_tpw}",
    f"{t_ent}{t_ans}",
    f"{t_ans}{t_ent}",
    f"{t_tpw}{t_sal}",
    f"{t_sal}{t_tpw}",
    f"{t_ent}{t_sal}",
    f"{t_sal}{t_ent}",
    f"{t_ent}{t_tpw}{t_ans}",
    f"{t_tpw}{t_ent}{t_ans}",
    f"{t_ans}{t_ent}{t_tpw}",
    f"{t_ans}{t_tpw}{t_ent}",
]
for pf in pares_foco:
    candidatos_base.add(pf)
    candidatos_base.add(pf.upper())
    candidatos_base.add(pf.capitalize())

# ------------------------------------------------------------------------------
# 2. El Poema de las Rosas (14-Ene-2020) y sus Comandos
# ------------------------------------------------------------------------------
comandos_poema = [
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "gobacktothefirstpuzzlepiece",
    "withoutfurtherado",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "therabbitsnestmaycontainawholelotmore",
    "hushhush",
    "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue",
    "theseedisplanted",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "firsthintisyourlastcommand",
]

for cmd in comandos_poema:
    candidatos_base.add(cmd)
    candidatos_base.add(f"{cmd}{t_ans}")
    candidatos_base.add(f"{t_ans}{cmd}")
    candidatos_base.add(f"{cmd} {t_ans}")
    candidatos_base.add(f"{cmd}{t_tpw}")
    candidatos_base.add(f"{t_tpw}{cmd}")
    candidatos_base.add(f"{cmd}{t_ent}")
    candidatos_base.add(f"{t_ent}{cmd}")
    candidatos_base.add(f"{cmd}{t_sal}")
    candidatos_base.add(f"{t_sal}{cmd}")
    candidatos_base.add(f"{cmd}anstoo")
    candidatos_base.add(f"anstoo{cmd}")

# ------------------------------------------------------------------------------
# 3. La Pista de Decentraland (Audio del Principito y Comandos de Entrada)
# ------------------------------------------------------------------------------
audio_saint_exupery = "itisonlywiththeheartthatoneseesrightlywhatisessentialisinvisibletotheeye"
decentraland_cands = [
    audio_saint_exupery,
    f"{audio_saint_exupery}{t_ans}",
    f"{audio_saint_exupery}{t_tpw}",
    "hashthetext",
    "HASHTHETEXT",
    f"hashthetext{t_ans}",
    f"HASHTHETEXT{t_ans}",
    "-41,-17",
    "-41, -17",
    "-41-17",
]
for dc in decentraland_cands:
    candidatos_base.add(dc)

# ------------------------------------------------------------------------------
# 4. Variantes de Casing y Valores Numéricos del Tablero
# ------------------------------------------------------------------------------
# En Fase 3 el FEN fue con espacios. ¿Y si matrixsumlist lleva los números reales?
msl_nums = "6108766549978798108108736759668"
candidatos_base.add(f"{msl_nums}{t_ent}{t_lwb}{t_tpw}")
candidatos_base.add(f"{t_msl}{t_ent}{t_lwb}{t_tpw}{t_msl}")
candidatos_base.add(f"{msl_nums}{t_ent}{t_lwb}{t_tpw}{msl_nums}")
candidatos_base.add(f"{t_tpw}{msl_nums}")
candidatos_base.add(f"{t_tpw}{t_ans}{msl_nums}")

# Variantes con la palabra "salvation"
candidatos_base.add("salvation")
candidatos_base.add("Salvation")
candidatos_base.add("SALVATION")
candidatos_base.add("salphaseion")
candidatos_base.add("SalPhaseIon")
candidatos_base.add("SALPHASEION")

print(f"Total candidatos base únicos generados: {len(candidatos_base)}")

# ------------------------------------------------------------------------------
# EVALUACIÓN CRIPTOGRÁFICA
# ------------------------------------------------------------------------------
t0 = time.time()
hits = []
total_evals = 0

for cand in candidatos_base:
    cand_b = cand.encode('utf-8', errors='ignore')
    cand_hex = hashlib.sha256(cand_b).hexdigest().encode('ascii')
    cand_raw = hashlib.sha256(cand_b).digest()
    cand_dhex = hashlib.sha256(cand_hex).hexdigest().encode('ascii')
    
    # 4 Formas estándar del autor
    formas = [
        ("sha256hex", cand_hex),
        ("cruda", cand_b),
        ("sha256raw", cand_raw),
        ("sha_sha_hex", cand_dhex)
    ]
    
    for f_name, pw in formas:
        for md in ("sha256", "md5"):
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_salph, pw, md=md)
            if res:
                print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN SALPH_INNER (CT_SALPHASEION)!!!")
                print(f"  Candidato: '{cand}'")
                print(f"  Forma:     {f_name}")
                print(f"  KDF:       {md}")
                print(f"  Tipo:      {res.get('tipo')}")
                print(f"  Modo:      {res.get('modo')}")
                print(f"  Wallet:    {res.get('wallet')}")
                print(f"  Snippet:   {res.get('pt')[:150]!r}")
                hits.append({
                    "cand": cand,
                    "forma": f_name,
                    "md": md,
                    "res": res
                })
                break
        if hits: break
    if hits: break

dt = time.time() - t0
print(f"\n==================================================================")
print(f"EVALUACIÓN COMPLETADA: {total_evals} operaciones en {dt:.2f}s ({total_evals/max(dt,0.001):.0f} ops/s)")
print(f"HITS ENCONTRADOS: {len(hits)}")
print(f"==================================================================")
