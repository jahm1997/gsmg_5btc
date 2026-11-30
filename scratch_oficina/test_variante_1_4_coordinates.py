# -*- coding: utf-8 -*-
"""
Variante 1.4 & 1.5: Coordenadas de Piezas Primas en Sad Board (2x14) / Génesis (14x14)
y Paradojas de Teoría de Juegos / Metáforas de Dificultad Bitcoin.

Aborda la clave de ct_p32_trailing (y demás candados):
"Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen."
"""

import sys, os, hashlib, base64
from pathlib import Path
import itertools

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))

# 1. Controles positivos
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
hp2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
c1 = evaluar_candidato_aes(ct_p2, hp2, md="sha256")
assert c1 and c1["racha"] >= 600, "Control P2 falló"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
hp32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
c2 = evaluar_candidato_aes(ct_p32, hp32, md="sha256")
assert c2 and c2["racha"] >= 400, "Control P3.2 falló"
print("[+] Controles positivos Fase 2 y Fase 3.2: 100% PASS.")

candidatos = set()

# A. Columnas y Primos
# Primos <= 14: 2 (b), 3 (c), 5 (e), 7 (g), 11 (k), 13 (m)
prime_cols = ['b', 'c', 'e', 'g', 'k', 'm']
prime_nums = [2, 3, 5, 7, 11, 13]

# King en FUBCD: b(2), c(3), d(4), f(6)
king_cols = ['b', 'c'] # primas de fubcd
queen_cols = ['c', 'e'] # primas de oracle
knight_cols = ['g', 'k'] # primas de thingky
pawn_cols = ['m'] # prima de mvps

# B. Coordenadas en Sad Board (filas 1 y 2)
sad_rows = ['1', '2']
all_cols_14 = [chr(ord('a') + i) for i in range(14)] # a..n

# Parejas Rey - Dama en Sad Board 2x14
for kc in king_cols:
    for kr in sad_rows:
        for qc in queen_cols:
            for qr in sad_rows:
                k_sq = f"{kc}{kr}"
                q_sq = f"{qc}{qr}"
                if k_sq == q_sq: continue
                # Formatos de pareja
                candidatos.add(f"K{k_sq}Q{q_sq}")
                candidatos.add(f"Q{q_sq}K{k_sq}")
                candidatos.add(f"k{k_sq}q{q_sq}")
                candidatos.add(f"{k_sq}{q_sq}")
                candidatos.add(f"{q_sq}{k_sq}")
                candidatos.add(f"K{k_sq} Q{q_sq}")
                candidatos.add(f"Q{q_sq} K{k_sq}")
                candidatos.add(f"{k_sq} {q_sq}")
                candidatos.add(f"{k_sq},{q_sq}")
                candidatos.add(f"K:{k_sq},Q:{q_sq}")
                candidatos.add(f"King {k_sq} Queen {q_sq}")
                candidatos.add(f"king{k_sq}queen{q_sq}")

# Parejas Rey - Dama conectadas a Génesis (celda #FEFEFE en (7, 5) -> e7 o g5)
genesis_special = [('e', '7'), ('g', '5'), ('e', '5'), ('g', '7')]
for kc in king_cols:
    for kr in ['1', '2', '3', '4', '5', '6', '7']:
        for qc, qr in genesis_special:
            k_sq = f"{kc}{kr}"
            q_sq = f"{qc}{qr}"
            candidatos.add(f"K{k_sq}Q{q_sq}")
            candidatos.add(f"Q{q_sq}K{k_sq}")
            candidatos.add(f"{k_sq}{q_sq}")
            candidatos.add(f"{q_sq}{k_sq}")

# C. Configuraciones completas de 4 a 6 piezas sobre columnas primas (b, c, e, g, k, m)
# King en b, Bishop en c, Queen en e, Knight en g o k, Pawn en m
for kn_c in ['g', 'k']:
    for r in ['1', '2']:
        candidatos.add(f"Kb{r}Qe{r}N{kn_c}{r}Pm{r}")
        candidatos.add(f"kb{r}qe{r}n{kn_c}{r}pm{r}")
        candidatos.add(f"b{r}e{r}{kn_c}{r}m{r}")
        candidatos.add(f"Kb{r}Bc{r}Qe{r}N{kn_c}{r}Pm{r}")
        candidatos.add(f"kb{r}bc{r}qe{r}n{kn_c}{r}pm{r}")
        candidatos.add(f"b{r}c{r}e{r}{kn_c}{r}m{r}")

# Concatenaciones primas puras
candidatos.add("bcegkm")
candidatos.add("BCEGKM")
candidatos.add("2,3,5,7,11,13")
candidatos.add("2 3 5 7 11 13")
candidatos.add("23571113")
candidatos.add("b2c3e5g7k11m13")
candidatos.add("b2c3e5g7k11m13")
candidatos.add("Kb2Bc3Qe5Ng7Nk11Pm13")
candidatos.add("Kb2Bc3Qe5Ng7Pm13")

# D. Variante 1.5: Paradojas de Teoría de Juegos y Metáforas de Dificultad Bitcoin
game_paradoxes = [
    # Paradoja de San Petersburgo (doblar la apuesta sin aumentar probabilidad)
    "st petersburg paradox",
    "stpetersburgparadox",
    "st petersburg",
    "stpetersburg",
    "saint petersburg paradox",
    "saintpetersburgparadox",
    "saint petersburg",
    "saintpetersburg",
    "sint petersburg",
    "sintpetersburg",
    
    # Estrategia Martingala (doblar apuesta tras pérdida)
    "martingale",
    "martingale strategy",
    "martingalestrategy",
    "martingale system",
    "martingalesystem",
    "anti martingale",
    "antimartingale",
    "grand martingale",
    "grandmartingale",
    
    # Falacias del apostador y sesgos
    "gamblers fallacy",
    "gambler fallacy",
    "gamblersfallacy",
    "gamblerfallacy",
    "the gamblers fallacy",
    "thegamblersfallacy",
    "monte carlo fallacy",
    "montecarlosfallacy",
    "sunk cost",
    "sunk cost fallacy",
    "sunkcost",
    "sunkcostfallacy",
    
    # Conceptos de Dificultad y Halving de Bitcoin ("raising stakes without extra chances of winning")
    "difficulty adjustment",
    "difficultyadjustment",
    "difficulty retarget",
    "difficultyretarget",
    "difficulty retargeting",
    "difficultyretargeting",
    "retargeting",
    "difficulty",
    "hashrate",
    "hash rate",
    "proof of work",
    "proofofwork",
    "target",
    "bits",
    "halving",
    "bitcoin halving",
    "bitcoinhalving",
    "block reward",
    "blockreward",
    "2016 blocks",
    "2016blocks",
    "epoch",
    "halving epoch",
    "halvingepoch",
    
    # Apuestas y Poker
    "double or nothing",
    "doubleornothing",
    "all in",
    "allin",
    "double down",
    "doubledown",
    "negative expectation",
    "negativeexpectation",
    "house edge",
    "houseedge",
    "pot odds",
    "potodds",
    "russian roulette",
    "russianroulette",
    
    # Combinaciones con palabras de la pista
    "raising the stakes",
    "raisingthestakes",
    "without extra chances",
    "withoutextrachances",
    "chances of winning",
    "chancesofwinning",
    "fubcd king",
    "fubcdking",
    "oracle queen",
    "oraclequeen",
    "thingky mvps",
    "thingkymvps",
    "sad board",
    "sadboard",
]

for gp in game_paradoxes:
    candidatos.add(gp)
    candidatos.add(gp.lower())
    candidatos.add(gp.upper())
    candidatos.add(gp.title())
    candidatos.add(gp.replace(" ", ""))

print(f"[+] Total candidatos generados (Coordenadas + Paradojas + Dificultad): {len(candidatos)}")

total_evals = 0
hits = []

for cand_str in sorted(candidatos):
    variants = [
        cand_str.encode("utf-8"),
        hashlib.sha256(cand_str.encode("utf-8")).hexdigest().encode("ascii"),
        hashlib.sha256(cand_str.encode("utf-8")).digest(),
    ]
    for cand_bytes in variants:
        for cname, ct in candados.items():
            for md in ["sha256", "md5"]:
                total_evals += 1
                res = evaluar_candidato_aes(ct, cand_bytes, md=md)
                if res and (res.get("racha", 0) >= 20 or res.get("tipo") == "SECP256K1_HIT" or res.get("pkcs7_valido", False)):
                    hits.append((cname, cand_str, md, res))

print(f"Total evaluaciones ejecutadas: {total_evals}")
print(f"Hits encontrados: {len(hits)}")
if hits:
    for h in hits:
        print("  [HIT DETECTADO]:", h)
else:
    print("[*] Variante 1.4 y 1.5 evaluadas al 100%: 0 hits.")
