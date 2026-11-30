"""
test_exp457_ruta2_seeds_and_sigmoid.py
Ejecución de Ruta 2: Geometría Sigmoide y Cruce de Semillas de Yin-Yang en Tablero 14x14.
Evalúa:
1. Lectura Serpentina / Boustrophedon (S-curve) del Triángulo Superior (dbbi) y Tablero 14x14
2. Cruce de Semillas de Color (6 Yellow + 6 Blue en Upper vs 3 Yellow + 9 Blue + 1 F en Lower)
3. Modulaciones con la celda focal F (7, 4) (#FEFEFE) y el ancla POINT TO YIN (163)
Frente a salph_inner y ct_cosmic.txt bajo gsmg_oracle.py.
"""

import sys
import json
import base64
import hashlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent
CT_COSMIC = base64.b64decode(b"".join((BASE_DIR / "ct_cosmic.txt").read_bytes().split()))
CT_SALPH = base64.b64decode(b"".join((BASE_DIR / "ct_salphaseion.txt").read_bytes().split()))

board = json.load(open(BASE_DIR / "tablero_genesis_14x14.json"))
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

# 1. Reconstrucción de la cuadrícula superior con dbbi
upper_grid = {}
idx = 0
for i in range(14):
    for j in range(i + 1, 14):
        upper_grid[(i, j)] = dbbi[idx]
        idx += 1

# Lectura serpentina / boustrophedon (fila par izq->der, fila impar der->izq)
serp_upper = []
for i in range(13):
    cols = [j for j in range(i + 1, 14)]
    if i % 2 == 1:
        cols.reverse()
    for j in cols:
        serp_upper.append(upper_grid[(i, j)])
serp_upper_str = "".join(serp_upper)

# Serpentina por columnas (columna par arriba->abajo, impar abajo->arriba)
serp_cols = []
for j in range(1, 14):
    rows = [i for i in range(j)]
    if j % 2 == 1:
        rows.reverse()
    for i in rows:
        serp_cols.append(upper_grid[(i, j)])
serp_cols_str = "".join(serp_cols)

# 2. Las 12 semillas de color del triángulo superior
upper_colored = [(i, j, board[i][j], upper_grid[(i, j)]) for i in range(14) for j in range(i + 1, 14) if board[i][j] in ('Y', 'B')]
upper_y = "".join(c[3] for c in upper_colored if c[2] == 'Y')
upper_b = "".join(c[3] for c in upper_colored if c[2] == 'B')

# Las 13 celdas especiales del triángulo inferior
lower_colored = [(i, j, board[i][j]) for i in range(14) for j in range(i) if board[i][j] not in ('W', 'K')]
lower_y_coords = [(i, j) for i, j, c in lower_colored if c == 'Y']
lower_b_coords = [(i, j) for i, j, c in lower_colored if c == 'B']
f_cell = (7, 4)

# 3. Mapeos numéricos
a1z9 = {c: str(ord(c) - ord('a') + 1) for c in 'abcdefghi'}
bifid = {'d':'0','b':'1','i':'2','f':'3','h':'4','c':'5','e':'6','g':'7','a':'8','k':'9'}

# Receta Cósmica
COSMIC_AB = "theoneandonly"
COSMIC_D = "matrixsumlist"
COSMIC_E_CANDS = ["lastwordsbeforearchichoice", "lastwords", ""]

candidatos = set()

def add_cand(text):
    if not text:
        return
    t = text.strip()
    candidatos.add(t)
    candidatos.add(t.lower())
    alnum = "".join(c for c in t.lower() if c.isalnum())
    if alnum:
        candidatos.add(alnum)
        for e in COSMIC_E_CANDS:
            candidatos.add(f"{COSMIC_AB}{COSMIC_D}{e}{alnum}")
            candidatos.add(f"{COSMIC_AB}{alnum}{COSMIC_D}{e}")
            candidatos.add(f"{alnum}{COSMIC_AB}{COSMIC_D}{e}")

# Añadir serpentinas
add_cand(serp_upper_str)
add_cand(serp_cols_str)
add_cand("".join(a1z9[c] for c in serp_upper_str))
add_cand("".join(bifid[c] for c in serp_upper_str))

# Añadir cruces de semillas de color
for y, b in [(upper_y, upper_b), (upper_b, upper_y)]:
    add_cand(f"{y}{b}")
    add_cand(f"yellow{y}blue{b}")
    add_cand(f"{b}{y}")
    add_cand("".join(a1z9[c] for c in y) + "".join(a1z9[c] for c in b))
    add_cand("".join(bifid[c] for c in y) + "".join(bifid[c] for c in b))

# Cruzar con coordenadas de la celda focal F (7, 4) y ancla 163
f_tags = ["74", "7,4", "fefefe", "163", "pointtoyin"]
for f in f_tags:
    add_cand(f"{upper_y}{upper_b}{f}")
    add_cand(f"{f}{upper_y}{upper_b}")
    add_cand(f"{COSMIC_AB}{COSMIC_D}lastwordsbeforearchichoice{f}")

print(f"Total candidatos de Ruta 2 (Sigmoide & Semillas): {len(candidatos)}")

evals = 0
hits = []
for pwd in sorted(candidatos):
    pwd_b = pwd.encode("utf-8")
    for ct_name, ct in [("ct_cosmic", CT_COSMIC), ("ct_salph", CT_SALPH)]:
        for md in ("sha256", "md5"):
            evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct, pwd_b, md=md)
            if res:
                hits.append((ct_name, md, pwd, res))
                print(f"[HIT] {ct_name} ({md}) -> pwd='{pwd}' | {res}")

print(f"\n=== RESULTADOS EXP 457 (RUTA 2: SIGMOIDE & SEMILLAS) ===")
print(f"Total evaluaciones AES: {evals}")
print(f"Total HITS reales: {len(hits)}")

