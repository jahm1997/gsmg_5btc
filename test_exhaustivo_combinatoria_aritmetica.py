# -*- coding: utf-8 -*-
"""
Auditoría Exhaustiva de la Combinatoria Aritmética Fundamental:
Multiplicaciones, Concatenaciones, Sumas y Productos de las Constantes Demostradas
contra los 3 Candados Auténticos (ct_salphaseion, ct_p32_trailing, ct_cosmic)
y Claves Privadas SECP256K1
"""

import os
import sys
import json
import base64
import hashlib
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey
)

candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

# Constantes Fundamentales Demostradas
c_24 = 24      # Celdas color Génesis / Primos / Letras 1-dígito tail_64
c_40 = 40      # Bits de abba2 (enter) / Letras 2-dígitos tail_64
c_64 = 64      # Longitud tail_64 / Bytes plaintext ct_p32_trailing
c_104 = 104    # 24*1 + 40*2 / Bits matrixsumlist / Primos faed / Celda FEFEFE (CIV)
c_101 = 101    # Yin sum: K=86 + B=15 (Suma de filas/cols MSL)
c_95 = 95      # Yang sum: W=85 + Y=9 + F=1
c_196 = 196    # 101 + 95 / 14 x 14
c_479 = 479    # Suma primos Yellow (9)
c_484 = 484    # Suma primos Blue (15)
c_ybp = "479484"
c_msl = "6108766549978798108108736759668"
c_lw = "ciaobellao"
c_42 = 42      # ToE / Subcadena A (19B) + Subcadena B (23B)
c_19 = 19
c_23 = 23
c_149 = 149    # Bits Subcadena A / Dígitos VIC149 -> M91
c_177 = 177    # Bits Subcadena B
c_436 = 436    # Tokens faed / Bytes p32_trail
c_29 = 29      # Chars CFOB / Chars ourfirsthintisyourlastcommand
c_86 = 86      # Negras / Blancas puras
c_14 = 14      # Ancho del tablero
c_2 = 2        # Filas del Sad Board

candidates = set()

def add(item):
    if isinstance(item, str):
        b = item.encode("utf-8")
    elif isinstance(item, int):
        b = str(item).encode("utf-8")
    else:
        b = item
    if len(b) > 0:
        candidates.add(b)
        # Hash sha256 hex y bytes
        h_hex = hashlib.sha256(b).hexdigest()
        candidates.add(h_hex.encode("ascii"))
        candidates.add(bytes.fromhex(h_hex))

# 1. Multiplicaciones y Productos
products = [
    c_24 * c_40,              # 960
    c_24 * c_64,              # 1536
    c_40 * c_64,              # 2560
    c_24 * 1 + c_40 * 2,      # 104
    c_101 * c_95,             # 9595
    c_479 * c_484,            # 231836
    c_19 * c_23,              # 437
    c_104 * c_42,             # 4368
    c_14 * c_14,              # 196
    c_2 * c_14,               # 28
    4 * 109,                  # 436
    c_436 * 2,                # 872
    c_29 * c_29,              # 841
    c_86 * c_86,              # 7396
    c_86 * 2,                 # 172
]

for p in products:
    add(p)
    add(hex(p)[2:])

# 2. Concatenaciones de Constantes Clave
concat_patterns = [
    # 24, 40, 64, 104
    f"{c_24}{c_40}",
    f"{c_40}{c_24}",
    f"{c_24}{c_40}{c_64}",
    f"{c_24}{c_40}{c_64}{c_104}",
    f"{c_104}{c_64}{c_40}{c_24}",
    f"{c_64}{c_104}",
    f"{c_104}{c_64}",
    f"{c_24}_{c_40}_{c_64}_{c_104}",
    
    # 101, 95, 196 (Yin-Yang sums)
    f"{c_101}{c_95}",
    f"{c_95}{c_101}",
    f"{c_101}_{c_95}",
    f"{c_95}_{c_101}",
    f"{c_101}-{c_95}",
    f"{c_101}+{c_95}",
    f"{c_101}{c_95}{c_196}",
    
    # YellowBluePrimes: 479, 484
    f"{c_479}{c_484}",
    f"{c_484}{c_479}",
    f"{c_479}_{c_484}",
    f"{c_484}_{c_479}",
    f"{c_479}+{c_484}",
    f"{c_479+c_484}",         # 963
    
    # 19, 23, 42, 149, 177
    f"{c_19}{c_23}",
    f"{c_23}{c_19}",
    f"{c_19}_{c_23}",
    f"{c_19+c_23}",           # 42
    f"{c_149}{c_177}",
    f"{c_177}{c_149}",
    f"{c_149+c_177}",         # 326
    f"{c_149}_{c_177}",
    
    # 436, 436
    f"{c_436}",
    f"{c_436}{c_436}",
    f"{c_436}_{c_436}",
    f"{c_436}-{c_436}",
    f"{c_436+c_436}",         # 872
    
    # 86, 86
    f"{c_86}{c_86}",
    f"{c_86}_{c_86}",
    f"{c_86}-{c_86}",
    f"{c_86+c_86}",           # 172
    f"8685",
    f"86851",
    f"86185",
    
    # 29, 29
    f"{c_29}{c_29}",
    f"{c_29}_{c_29}",
    f"{c_29+c_29}",           # 58
]

for pat in concat_patterns:
    add(pat)
    add(pat.upper())

# 3. Concatenaciones Cuádruples ToE con los valores aritméticos como YinYang
# Receta: yellowblueprimes matrixsumlist lastwordsbeforearchichoice [yinyang]
for yy_val in [
    "8686", "172", "10195", "95101", "2440", "104", "42", "436", "9595", "101_95",
    "244064104", "149", "149177", "1923", "479484", "salvation", "Salvation", "SALVATION"
]:
    for sep in ["", " ", "_"]:
        cosmic_comb = f"{c_ybp}{sep}{c_msl}{sep}{c_lw}{sep}{yy_val}"
        add(cosmic_comb)

print(f"Total candidatos aritméticos generados: {len(candidates)}")

total_evals = 0
hits_salph = []
hits_p32 = []
hits_cosmic = []
secp_hits = []

for cand in candidates:
    if len(cand) >= 32:
        ok1, w1 = check_secp256k1_privkey(cand[:32])
        if ok1: secp_hits.append((str(cand[:32]), w1))
        sha_b = hashlib.sha256(cand).digest()
        ok2, w2 = check_secp256k1_privkey(sha_b)
        if ok2: secp_hits.append((sha_b.hex(), w2))

    for md in ["sha256", "md5"]:
        total_evals += 1
        r1 = evaluar_candidato_aes(ct_salph, cand, md=md)
        if r1 is not None and r1.get("legible"): hits_salph.append((cand, md, r1))

        total_evals += 1
        r2 = evaluar_candidato_aes(ct_p32, cand, md=md)
        if r2 is not None and r2.get("legible"): hits_p32.append((cand, md, r2))

        total_evals += 1
        r3 = evaluar_candidato_aes(ct_cosmic, cand, md=md)
        if r3 is not None and r3.get("legible"): hits_cosmic.append((cand, md, r3))

print(f"Evaluaciones realizadas: {total_evals}")
print(f"Hits SECP256K1: {len(secp_hits)}")
print(f"Hits ct_salphaseion: {len(hits_salph)}")
print(f"Hits ct_p32_trailing: {len(hits_p32)}")
print(f"Hits ct_cosmic: {len(hits_cosmic)}")

out_res = {
    "descripcion": "Auditoría Exhaustiva de Combinatoria Aritmética Fundamental",
    "total_candidatos": len(candidates),
    "total_evaluaciones": total_evals,
    "hits_salph": hits_salph,
    "hits_p32": hits_p32,
    "hits_cosmic": hits_cosmic,
    "secp_hits": secp_hits
}

with open(BASE_DIR / "auditoria_combinatoria_aritmetica.json", "w", encoding="utf-8") as f:
    json.dump(out_res, f, indent=2)

print("Auditoría aritmética completada y guardada.")
