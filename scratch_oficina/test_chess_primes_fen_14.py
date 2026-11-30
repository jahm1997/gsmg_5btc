# -*- coding: utf-8 -*-
import sys, os, hashlib, base64, itertools
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))

# Controles positivos obligatorios
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
hp2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
c1 = evaluar_candidato_aes(ct_p2, hp2, md="sha256")
assert c1 and c1["racha"] >= 600, "Control P2 falló"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
hp32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
c2 = evaluar_candidato_aes(ct_p32, hp32, md="sha256")
assert c2 and c2["racha"] >= 400, "Control P3.2 falló"
print("[+] Controles positivos Fase 2 y Fase 3.2: 100% PASS.")

# Primos <= 14 y sus letras correspondientes
# B=2, C=3, E=5, G=7, K=11, M=13
PRIMES_14 = [2, 3, 5, 7, 11, 13]
LETTERS_PRIME = ["B", "C", "E", "G", "K", "M"]

# 1. Candidatos directos de la secuencia de primos y letras
candidatos = [
    # Secuencias numéricas
    "23571113",
    "2,3,5,7,11,13",
    "2 3 5 7 11 13",
    "2-3-5-7-11-13",
    "13117532",
    "13,11,7,5,3,2",
    
    # Secuencias de letras de los primos
    "BCEGKM",
    "bcegkm",
    "MKGEСB",
    "mkgecb",
    "B,C,E,G,K,M",
    "b,c,e,g,k,m",
    "B C E G K M",
    "b c e g k m",
    
    # Cruces con las 4 palabras
    "FUBCDORACLETHINGKYMVPS",
    "fubcdoraclethingkymvps",
    "fubcd oracle thingky mvps",
    "fubcd-king oracle-queen thingky mvps",
    "fubcd-king & oracle-queen, thingky mvps",
    "fubcd-king&oracle-queen,thingkymvps",
    "fubcdkingoraclequeenthingkymvps",
    "fubcdking",
    "oraclequeen",
    "thingkymvps",
    
    # Cruces de piezas y primos
    "K2Q3N7P13",
    "K2Q5N7P13",
    "K2Q3B5R7N11P13",
    "k2q3b5r7n11p13",
    "K2Q3R5B7N11P13",
    "K2Q5R3B7N11P13",
]

# 2. Modelado FEN sobre tablero de 14 columnas (Sad Board 2x14)
# Columnas 1..14 (o 0..13):
# Las posiciones primas son 2, 3, 5, 7, 11, 13 (1-based)
# En índices 0-based: 1, 2, 4, 6, 10, 12
# Las columnas NO primas son: 1, 4, 6, 8, 9, 10, 12, 14 (o 0-based: 0, 3, 5, 7, 8, 9, 11, 13)

# Piezas: K (Rey), Q (Dama), B (Alfil), R (Torre), N (Caballo), P (Peón)
# Mapeo por palabras:
# FUBCD -> King (o Bishop) en 2 o 3
# ORACLE -> Queen (o Rook) en 3 o 5
# THINGKY -> Knight en 7 o 11
# MVPS -> Pawn en 13

piece_assignments = [
    # Asignación Canónica: K=2, C=3(B), Q=5, G=7(R), K=11(N), M=13(P)
    {1: 'K', 2: 'B', 4: 'Q', 6: 'R', 10: 'N', 12: 'P'},
    {1: 'K', 2: 'Q', 4: 'B', 6: 'R', 10: 'N', 12: 'P'},
    {1: 'B', 2: 'K', 4: 'Q', 6: 'R', 10: 'N', 12: 'P'},
    {1: 'K', 4: 'Q', 6: 'N', 12: 'P'}, # Solo las 4 nombradas
    {1: 'k', 4: 'q', 6: 'n', 12: 'p'},
    {1: 'K', 4: 'q', 6: 'N', 12: 'p'}, # Blanco vs Negro
    {1: 'k', 4: 'Q', 6: 'n', 12: 'P'},
]

def make_fen_14(row_dict):
    res = []
    empty = 0
    for col in range(14):
        if col in row_dict:
            if empty > 0:
                res.append(str(empty))
                empty = 0
            res.append(row_dict[col])
        else:
            empty += 1
    if empty > 0:
        res.append(str(empty))
    return "".join(res)

for pa in piece_assignments:
    r0 = make_fen_14(pa)
    # Variantes de tablero 2x14
    fens = [
        f"{r0}/14",
        f"14/{r0}",
        f"{r0}/{r0}",
    ]
    for base_fen in fens:
        candidatos.append(base_fen)
        for turn in [" w - - 0 1", " b - - 0 1", " w", " b", ""]:
            candidatos.append(f"{base_fen}{turn}")

# 3. Notaciones algebraicas de casillas sobre tablero 14 (cols a..n)
# a b c d e f g h i j k l m n (1..14)
# Primos: b=2, c=3, e=5, g=7, k=11, m=13
coords = [
    "b1c1e1g1k1m1",
    "b2c2e2g2k2m2",
    "b1,c1,e1,g1,k1,m1",
    "Kb1Qe1",
    "Kb1,Qe1",
    "Kb1Qe1Ng1Pm1",
    "Kb1, Qe1, Ng1, Pm1",
    "Kb1Qe1Bg1Rm1",
    "Kb1Qc1",
    "Kb1Qe1",
]
candidatos.extend(coords)

# Deduplicar
unique_cands = []
seen = set()
for c in candidatos:
    if c not in seen:
        seen.add(c)
        unique_cands.append(c)

print(f"[+] Total candidatos construidos: {len(unique_cands)}")

total_evals = 0
hits = []

for cand_str in unique_cands:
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
    print("[*] 0 hits directos en esta primera formulación de piezas primas.")
