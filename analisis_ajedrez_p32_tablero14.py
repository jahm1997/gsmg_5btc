"""
analisis_ajedrez_p32_tablero14.py
Auditoría Estricta F2/F3 del Acertijo de Ajedrez de p32_trailing:
"Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen."

Análisis Semántico y Geométrico:
1. "as wide as the first one seen":
   El primer tablero visto en el puzzle es el de la FASE 1 (el conejo):
   ¡Un tablero de exactamente 14x14! Ancho = 14 columnas.
2. "A fubcd-king & oracle-queen, thingky mvps":
   El alfabeto de Fase 3.2 es:
   FUBCDORA.LETHINGKYMVPS.JQZXW (28 símbolos = 2 filas de 14 columnas, o 14x2).
   - "fubcd-king": Letras F, U, B, C, D (5 posiciones).
   - "oracle-queen": O, R, A, C, L, E (6 letras).
   - "thingky mvps": T, H, I, N, G, K, Y, M, V, P, S.
3. Coordenadas y notaciones FEN en tablero 14x14 (o posiciones derivadas).
4. Evaluación sistemática con gsmg_oracle.py contra p32_trailing y salph_inner.
"""

import sys
import base64
import hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\ct_p32_trailing.txt", "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\ct_salphaseion.txt", "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))

# Construcción de candidatos basados en la semántica 14x14 y las piezas
ALFABETO_28 = "FUBCDORALETHINGKYMVPSJQZXW" # 26 letras + 2 puntos
ROW1_14 = "FUBCDORALETHIN" # Primeras 14
ROW2_14 = "GKYMVPSJQZXW.." # Segundas 14

candidatos_ajedrez = [
    # 1. El ancho del primer tablero visto (14) y sus nombres
    "14",
    "14x14",
    "board14",
    "sadboard14",
    "sad board 14",
    "aswideasthefirstoneseen",
    "as wide as the first one seen",
    
    # 2. Las piezas exactas sobre el tablero de 14
    "fubcdking",
    "oraclequeen",
    "thingkymvps",
    "fubcdkingoraclequeen",
    "fubcdkingoraclequeenthingkymvps",
    "FUBCDkingORACLEqueen",
    "FUBCD-king & ORACLE-queen",
    
    # 3. Notaciones de posición en tablero 14x14
    # En Fase 3 se usó notación FEN: B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1
    # ¿Cuál es la posición de King y Queen en el tablero 14?
    # fubcd (posiciones 0..4), oracle (posiciones 5..10)
    "K5Q8",
    "k5q8",
    "5K6Q",
    "5k6q",
    
    # 4. Los dos renglones de 14 caracteres del alfabeto VIC
    ROW1_14,
    ROW1_14.lower(),
    ROW2_14,
    ALFABETO_28,
    ALFABETO_28.lower(),
    
    # 5. La frase completa del monólogo sin espacios
    "oneforonefourforone",
    "Oneforonefourforone",
    "raisingthestakeswithoutextrachancesofwinningafubcdkingoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen",
    "afubcdkingoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen"
]

print(f"Candidatos semánticos de ajedrez cargados: {len(candidatos_ajedrez)}")

hits = 0
total = 0

for cand in candidatos_ajedrez:
    b_cand = cand.encode('utf-8')
    pases = [
        b_cand,
        hashlib.sha256(b_cand).hexdigest().encode('ascii'),
        hashlib.sha256(b_cand).digest(),
        hashlib.sha256(hashlib.sha256(b_cand).hexdigest().encode('ascii')).hexdigest().encode('ascii')
    ]
    
    for p in pases:
        for ct_name, ct_raw in [("p32_trailing", ct_p32), ("salph_inner", ct_salph)]:
            total += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_raw, p)
            if res:
                print(f"[!] HIT AJEDREZ EN {ct_name}! Cand: {cand}, Res: {res}")
                hits += 1

print(f"Auditoría de ajedrez completada. Total pruebas: {total}, Hits: {hits}")

