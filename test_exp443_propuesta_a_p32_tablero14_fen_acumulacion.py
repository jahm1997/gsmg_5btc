"""
test_exp443_propuesta_a_p32_tablero14_fen_acumulacion.py
Experimento 443 (Propuesta A - Ruta 1 2019):
Ejecución sistemática de la hipótesis de ajedrez sobre el tablero 14x14 ("as wide as the first one seen"):
1. Modelado de FEN sobre el tablero 14x14 de Génesis:
   - FEN condensado de piezas coloreadas (Blue=B, Yellow=Q, FEFEFE=K):
     5B7Y/2B7B3/7B6/4B9/1B7Y4/6Y3Y3/3B7Y2/B3F7Y1/5B7B/2B3Y7/7Y6/8B5/1B7Y4/2B7B3
   - FEN con notación estándar de ajedrez (b - - 0 1, w - - 0 1, etc. como en Fase 3).
2. Ley de Acumulación estricta de Fase 3 y 3.2:
   - En Fase 3 la clave fue:
     causality + SafenetLunaHSM11110 + 0x... + FEN
   - En Fase 3.2 acumulando hacia p32_trailing:
     jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple + FEN_14
     ciaobellao + FEN_14
     THEMATRIXHASYOU + ciaobellao + FEN_14
     M91 + FEN_14
3. Evaluación contra ct_p32_trailing.txt (80 bytes) y salph_inner con el oráculo verificado gsmg_oracle.py
   (chequeo de racha ASCII/EBCDIC >= 24 y coincidencia de secp256k1 de 32 bytes contra 1GSMG... y 17ucy...).
"""

import os
import sys
import base64
import hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(os.path.join(BASE_DIR, "ct_p32_trailing.txt"), "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))

# FENs derivados de la proyección del tablero 14x14
FEN_PIEZAS = "5B7Y/2B7B3/7B6/4B9/1B7Y4/6Y3Y3/3B7Y2/B3F7Y1/5B7B/2B3Y7/7Y6/8B5/1B7Y4/2B7B3"
FEN_CHESS = "5B7Q/2B7B3/7B6/4B9/1B7Q4/6Q3Q3/3B7Q2/B3K7Q1/5B7B/2B3Q7/7Q6/8B5/1B7Q4/2B7B3"
FEN_COMPLETO_ROLES = "ppkkpBppkpkkpQ/kkBkppkkkpBpkk/kkpkkkpBppkppk/pkkpBppppkkkpk/pBkpppkkpQpkkp/kppkkpQpkpQpkk/kppBkkpppkpQpp/BkkpKpppppkpQp/pppkkBpkkkkkpB/kkBkkkQpkkpppk/kkpkpppQpkkpkk/kkkkppkpBpkkpp/pBpkkkpkpQpkkp/pkBpkkpkkpBpkk"

SUFIJOS_AJEDREZ = [
    "",
    " b - - 0 1",
    " w - - 0 1",
    " b - -",
    " w - -",
    " b",
    " w"
]

fens_candidatos = []
for base_fen in [FEN_PIEZAS, FEN_CHESS, FEN_COMPLETO_ROLES]:
    for suf in SUFIJOS_AJEDREZ:
        fens_candidatos.append(base_fen + suf)
        fens_candidatos.append(base_fen.lower() + suf)

print(f"FENs candidatos base generados: {len(fens_candidatos)}")

# Componentes de acumulación de Fase 3 y 3.2
F32_KEY = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
CIAO = "ciaobellao"
MATRIX = "THEMATRIXHASYOU"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
HALF_PHRASE = "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF"
STRATEGIC = "beautifulstrategicposition"
ONEFORONE = "oneforonefourforone"

prefijos_acumulacion = [
    "", # Solo el FEN
    F32_KEY,
    F32_KEY + CIAO,
    CIAO,
    MATRIX + CIAO,
    M91,
    HALF_PHRASE,
    STRATEGIC,
    ONEFORONE,
    "causality",
    "causality" + F32_KEY
]

candidatos_totales = []
for pref in prefijos_acumulacion:
    for fen in fens_candidatos:
        candidatos_totales.append(pref + fen)
        if pref:
            candidatos_totales.append(pref + " " + fen)

print(f"Total combinaciones acumulativas generadas: {len(candidatos_totales)}")

hits = 0
total_pruebas = 0

for cand in candidatos_totales:
    b_cand = cand.encode('utf-8')
    
    # Evaluar formatos OpenSSL tradicionales:
    # 1. pass = hex(sha256(cand))
    # 2. pass = cand directo
    # 3. pass = hex(sha256(hex(sha256(cand))))
    # 4. pass = raw digest sha256 (32 bytes)
    pases = [
        hashlib.sha256(b_cand).hexdigest().encode('ascii'),
        b_cand,
        hashlib.sha256(hashlib.sha256(b_cand).hexdigest().encode('ascii')).hexdigest().encode('ascii'),
        hashlib.sha256(b_cand).digest()
    ]
    
    for p in pases:
        for ct_name, ct_bytes in [("ct_p32_trailing", ct_p32), ("salph_inner", ct_salph)]:
            total_pruebas += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, p)
            if res:
                print(f"[!] HIT DETECTADO EN {ct_name}! Candidato: {cand[:35]}..., Resultado: {res}")
                hits += 1

print(f"\nExp 443 finalizado.")
print(f"Total pruebas evaluadas con gsmg_oracle: {total_pruebas}")
print(f"Total hits detectados: {hits}")

