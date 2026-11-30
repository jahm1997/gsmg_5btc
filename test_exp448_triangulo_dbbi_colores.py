"""
test_exp448_triangulo_dbbi_colores.py
Movimiento Geométrico T13=91:
Evaluación de las 12 Celdas de Color de dbbi (Upper Triangle Genesis 14x14).
Bajo el protocolo /strict-compliance.
"""

import sys
import json
import base64
import hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

# Cargar oráculos
with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\ct_salphaseion.txt", "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))

with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\ct_p32_trailing.txt", "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

board = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\tablero_genesis_14x14.json"))
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

# 1. Extracción Row-Major del Triángulo Superior
cells_r_major = []
for i in range(14):
    for j in range(i+1, 14):
        cells_r_major.append((i, j, board[i][j]))

overlay_row = [(c[0], c[1], c[2], char) for c, char in zip(cells_r_major, dbbi)]
y_row = "".join(x[3] for x in overlay_row if x[2] == 'Y')
b_row = "".join(x[3] for x in overlay_row if x[2] == 'B')

# 2. Extracción Spiral Order del Triángulo Superior
from analizar_azules_espiral import generate_ccw_spiral
g_spiral = generate_ccw_spiral(14)
cells_spiral = []
for i in range(14):
    for j in range(i+1, 14):
        cells_spiral.append((g_spiral[i][j], i, j, board[i][j]))
cells_spiral.sort(key=lambda x: x[0])

overlay_sp = [(c[0], c[1], c[2], c[3], char) for c, char in zip(cells_spiral, dbbi)]
y_sp = "".join(x[4] for x in overlay_sp if x[3] == 'Y')
b_sp = "".join(x[4] for x in overlay_sp if x[3] == 'B')

print(f"Row-Major: Yellow = {y_row}, Blue = {b_row}")
print(f"Spiral:    Yellow = {y_sp}, Blue = {b_sp}")

# Mapeos a números
a1z9 = {c: str(ord(c) - ord('a') + 1) for c in 'abcdefghi'}
bifid = {'d':'0','b':'1','i':'2','f':'3','h':'4','c':'5','e':'6','g':'7','a':'8','k':'9'}

y_row_num_a1z9 = "".join(a1z9[c] for c in y_row)
b_row_num_a1z9 = "".join(a1z9[c] for c in b_row)
y_row_num_bifid = "".join(bifid[c] for c in y_row)
b_row_num_bifid = "".join(bifid[c] for c in b_row)

y_sp_num_a1z9 = "".join(a1z9[c] for c in y_sp)
b_sp_num_a1z9 = "".join(a1z9[c] for c in b_sp)
y_sp_num_bifid = "".join(bifid[c] for c in y_sp)
b_sp_num_bifid = "".join(bifid[c] for c in b_sp)

candidatos = []

def add_cand(desc: str, text: str):
    if not text: return
    for t in set([text, text.lower(), text.upper()]):
        b = t.encode('utf-8')
        candidatos.append((f"{desc} [raw]", b))
        candidatos.append((f"{desc} [sha256_hex]", hashlib.sha256(b).hexdigest().encode('ascii')))
        candidatos.append((f"{desc} [sha256_digest]", hashlib.sha256(b).digest()))
        candidatos.append((f"{desc} [double_sha256_hex]", hashlib.sha256(hashlib.sha256(b).hexdigest().encode('ascii')).hexdigest().encode('ascii')))

# Familia 1: Cadenas directas de letras
for name, y, b in [("row", y_row, b_row), ("sp", y_sp, b_sp)]:
    add_cand(f"yb_letters_{name}", f"{y}{b}")
    add_cand(f"by_letters_{name}", f"{b}{y}")
    add_cand(f"y_only_letters_{name}", y)
    add_cand(f"b_only_letters_{name}", b)
    add_cand(f"yb_named_{name}", f"yellow{y}blue{b}")
    add_cand(f"by_named_{name}", f"blue{b}yellow{y}")

# Familia 2: Cadenas de números
for name, y_num, b_num in [
    ("row_a1z9", y_row_num_a1z9, b_row_num_a1z9),
    ("row_bifid", y_row_num_bifid, b_row_num_bifid),
    ("sp_a1z9", y_sp_num_a1z9, b_sp_num_a1z9),
    ("sp_bifid", y_sp_num_bifid, b_sp_num_bifid)
]:
    add_cand(f"yb_num_{name}", f"{y_num}{b_num}")
    add_cand(f"by_num_{name}", f"{b_num}{y_num}")
    add_cand(f"y_only_num_{name}", y_num)
    add_cand(f"b_only_num_{name}", b_num)
    add_cand(f"yb_named_num_{name}", f"yellow{y_num}blue{b_num}")
    add_cand(f"by_named_num_{name}", f"blue{b_num}yellow{y_num}")

# Familia 3: Integración en la Receta Maestra Cósmica de 2023
# yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + yinyang
t_msl = "matrixsumlist"
t_lw = "lastwordsbeforearchichoice"
t_yy_list = ["yinyang", "yin yang", "salvation", "cosmicduality", "forhereevensoviet"]

# Los candidatos a "yellowblueprimes" derivados del triángulo
ybp_candidates = [
    f"{y_row}{b_row}", f"{b_row}{y_row}",
    f"{y_sp}{b_sp}", f"{b_sp}{y_sp}",
    f"{y_row_num_a1z9}{b_row_num_a1z9}", f"{b_row_num_a1z9}{y_row_num_a1z9}",
    f"{y_row_num_bifid}{b_row_num_bifid}", f"{b_row_num_bifid}{y_row_num_bifid}",
    f"{y_sp_num_a1z9}{b_sp_num_a1z9}", f"{b_sp_num_a1z9}{y_sp_num_a1z9}",
    f"{y_sp_num_bifid}{b_sp_num_bifid}", f"{b_sp_num_bifid}{y_sp_num_bifid}"
]

for ybp in ybp_candidates:
    for yy in t_yy_list:
        for sep in ["", " "]:
            phrase = f"{ybp}{sep}{t_msl}{sep}{t_lw}{sep}{yy}"
            add_cand(f"cosmic_recipe_{ybp[:6]}_{yy}_{'sp' if sep else 'nosp'}", phrase)

print(f"Total candidatos generados: {len(candidatos)}")

hits = []
total_evals = 0

for desc, key_bytes in candidatos:
    for md in ["sha256", "md5"]:
        total_evals += 1
        # 1. Probar en salph_inner
        r_salph = gsmg_oracle.evaluar_candidato_aes(ct_salph, key_bytes, md=md)
        if r_salph:
            hits.append(("salph_inner", desc, md, r_salph))
            
        # 2. Probar en p32_trailing
        r_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, key_bytes, md=md)
        if r_p32:
            hits.append(("p32_trailing", desc, md, r_p32))
            
        # 3. Probar en ct_cosmic
        r_cosmic = gsmg_oracle.evaluar_candidato_aes(ct_cosmic, key_bytes, md=md)
        if r_cosmic:
            hits.append(("cosmic", desc, md, r_cosmic))

print(f"\n=== EVALUACIÓN MOVIMIENTO GEOMÉTRICO T13 (EXP 448) ===")
print(f"Total evaluaciones: {total_evals * 3}")
print(f"Total HITS: {len(hits)}")

if hits:
    for target, desc, md, res in hits:
        print(f"\n[!] HIT EN {target}: {desc} (md={md})")
        print(f"    Resultado: {res}")
        if res.get("pt"):
            print(f"    Texto plano preview: {res['pt'][:60]}")
else:
    print("Cero falsos positivos. Ninguna de las combinaciones directas de las 12 celdas de color abrió los candados.")

