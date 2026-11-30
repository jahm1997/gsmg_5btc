# -*- coding: utf-8 -*-
"""
Paso 4.4: Evaluación Criptográfica del Segmento Sagrado de 24 Caracteres (15 Blue + 9 Yellow)
delimitado por los 7 Puntos Fijos ('A') en tail_64
=============================================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> OK
  - ct_phase32.txt con sha256("jacquefresco...") -> OK

Descubrimiento Matemático:
- En tail_64, los 7 Puntos Fijos (donde dbbi - M91 == 0 mod 26) son EXACTAMENTE las 7 letras 'A'.
- Entre el 5.º punto fijo (A_5) y el 6.º (A_6), se encuentra un bloque de EXACTAMENTE 24 CARACTERES:
  "XMJYLZBUWERDNXYDESKUOBXC"
- Este bloque se divide exactamente por la palabra "DESK" en:
  * 15 caracteres anteriores: "XMJYLZBUWERDNXY" (idéntico a las 15 celdas azules de Phase 0)
  * 9 caracteres posteriores (incluyendo DESK): "DESKUOBXC" (idéntico a las 9 celdas amarillas de Phase 0)
  * 15 + 9 = 24 caracteres (los 24 primos de yellowblueprimes)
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

# 1. Cargar candados
candados = cargar_4_candados(str(BASE_DIR))
ct_p32 = candados["ct_p32_trailing.txt"]
ct_salph = candados["ct_salphaseion.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

# 2. Control Positivo
print("=" * 70)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS")
print("=" * 70)

h_p2 = hashlib.sha256(b"causality").hexdigest().encode()
res_c1 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_c1 is not None, "FALLO CONTROL POSITIVO 1: Phase 2"
print("  [OK] Control Positivo 1 (Phase 2): Detectado correctamente ->", res_c1["tipo"])

key_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
h_p32 = hashlib.sha256(key_p32).hexdigest().encode()
res_c2 = evaluar_candidato_aes(ct_p32_full, h_p32, md="sha256")
assert res_c2 is not None, "FALLO CONTROL POSITIVO 2: Phase 3.2"
print("  [OK] Control Positivo 2 (Phase 3.2): Detectado correctamente ->", res_c2["tipo"])
print("  Ambos controles positivos superados con éxito.")

# 3. Construcción del Espacio de Candidatos
print("\n" + "=" * 70)
print("2. CONSTRUCCIÓN DE CANDIDATOS PARA PASO 4.4 (BLOQUE 24: BLUE 15 + YELLOW 9)")
print("=" * 70)

blue_15 = "XMJYLZBUWERDNXY"
yellow_9 = "DESKUOBXC"
seg_24 = "XMJYLZBUWERDNXYDESKUOBXC"
seg_24_rev = "DESKUOBXCXMJYLZBUWERDNXY"

msl = "6108766549978798108108736759668"
lw = "ciaobellao"
thispw = "thispassword"
enter_cmd = "enter"

# Otros segmentos de tail_64
p0 = "XCPKWGBN" # 8 chars
p1 = "XDGJGDUNNVMP" # 12 chars
p2 = "BT" # 2 chars
p3 = "FP" # 2 chars
p6 = "MVDJLQTSG" # 9 chars

# Bloque 1 (24 chars): p0 + p1 + p2 + p3 = 8 + 12 + 2 + 2 = 24 chars
block_24_left = p0 + p1 + p2 + p3

print(f"Blue 15:          {blue_15}")
print(f"Yellow 9:         {yellow_9}")
print(f"Segmento 24:      {seg_24}")
print(f"Block Left (24):  {block_24_left}")

# Chequeo directo de SECP256K1 sobre los bloques de 32 bytes derivados de tail_64
print("\n  Evaluando claves privadas SECP256K1 sobre tail_64 y biparticiones...")
tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
assert len(tail_64) == 64

secp_hits = []
# Probar tail_64 directamente como bytes (32B + 32B)
b_half1 = tail_64[:32].encode('latin1')
b_half2 = tail_64[32:].encode('latin1')
for b, lbl in [(b_half1, "tail_64[:32]"), (b_half2, "tail_64[32:]")]:
    is_hit, wname = check_secp256k1_privkey(b)
    if is_hit:
        secp_hits.append((lbl, wname))
        print(f"  🚨 SECP256K1 HIT DIRECTO: {lbl} -> {wname}")

# Probar hashes SHA-256 de las mitades
for b, lbl in [(b_half1, "sha256(tail_64[:32])"), (b_half2, "sha256(tail_64[32:])"), (tail_64.encode(), "sha256(tail_64)")]:
    h = hashlib.sha256(b).digest()
    is_hit, wname = check_secp256k1_privkey(h)
    if is_hit:
        secp_hits.append((lbl, wname))
        print(f"  🚨 SECP256K1 HIT SHA256: {lbl} -> {wname}")

raw_candidates = set()

# A. Bloques 15, 9 y 24 puros y mayúsculas/minúsculas
for b in [blue_15, yellow_9, seg_24, seg_24_rev, block_24_left]:
    raw_candidates.add(b)
    raw_candidates.add(b.lower())

# B. Parejas canónicas de Yellow y Blue (como yellowblueprimes)
ybp_candidates = [
    seg_24,
    seg_24.lower(),
    seg_24_rev,
    seg_24_rev.lower(),
    f"{blue_15}{yellow_9}",
    f"{yellow_9}{blue_15}",
    f"{blue_15}_{yellow_9}",
    f"{yellow_9}_{blue_15}",
    f"{blue_15} {yellow_9}",
    f"{yellow_9} {blue_15}",
    f"{blue_15.lower()}{yellow_9.lower()}",
    f"{yellow_9.lower()}{blue_15.lower()}"
]

for y in ybp_candidates:
    raw_candidates.add(y)
    # Receta Cósmica de 4 ingredientes (#8446):
    # yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + yinyang
    for yy in ["8686", "172", "yinyang", "42"]:
        for sep in ["", "_", " ", "\n"]:
            raw_candidates.add(f"{y}{sep}{msl}{sep}{lw}{sep}{yy}")
            raw_candidates.add(f"{y}{sep}{msl}{sep}theone{sep}{yy}")
            raw_candidates.add(f"{msl}{sep}{y}{sep}{lw}{sep}{yy}")

    # Cruces con directivas de la sopa SalPhaseIon
    for st in [thispw, enter_cmd]:
        raw_candidates.add(f"{st}_{y}")
        raw_candidates.add(f"{y}_{st}")
        raw_candidates.add(f"{thispw}\n{enter_cmd}\n{y}")
        raw_candidates.add(f"{y}\n{thispw}")

# C. Modulación con el bloque izquierdo (block_24_left = 24 chars)
# Block_Left (24) vs Segmento 24 (24) -> Dos mitades simétricas de 24 caracteres!
raw_candidates.add(block_24_left + seg_24)
raw_candidates.add(seg_24 + block_24_left)
raw_candidates.add((block_24_left + seg_24).lower())
raw_candidates.add((seg_24 + block_24_left).lower())

candidatos_lista = sorted(list(raw_candidates))
print(f"Total candidatos únicos generados: {len(candidatos_lista)}")

# 4. Evaluación Criptográfica
print("\n" + "=" * 70)
print("3. EVALUACIÓN CRIPTOGRÁFICA SOBRE ct_p32_trailing.txt, ct_salphaseion.txt Y ct_cosmic.txt")
print("=" * 70)

hits_p32 = []
hits_salph = []
hits_cosmic = []
total_evals = 0

targets = [
    ("ct_p32_trailing.txt", ct_p32, hits_p32),
    ("ct_salphaseion.txt", ct_salph, hits_salph),
    ("ct_cosmic.txt", ct_cosmic, hits_cosmic),
]

for cand in candidatos_lista:
    cand_bytes = cand.encode("utf-8")
    cand_sha = hashlib.sha256(cand_bytes).hexdigest().encode("utf-8")
    
    variantes_pw = [cand_bytes, cand_sha]
    
    for pw in variantes_pw:
        for md in ["sha256", "md5"]:
            for name, ct_bytes, hit_list in targets:
                total_evals += 1
                res = evaluar_candidato_aes(ct_bytes, pw, md=md)
                if res is not None:
                    hit_info = {
                        "cand": cand,
                        "pw_tipo": "raw" if pw == cand_bytes else "sha256hex",
                        "md": md,
                        "resultado": res
                    }
                    hit_list.append(hit_info)
                    print(f"  🚨 HIT DETECTADO EN {name}: {cand} ({md}) -> {res['tipo']}")

print(f"\nEvaluaciones totales ejecutadas: {total_evals}")
print(f"Hits en ct_p32_trailing.txt: {len(hits_p32)}")
print(f"Hits en ct_salphaseion.txt: {len(hits_salph)}")
print(f"Hits en ct_cosmic.txt:       {len(hits_cosmic)}")

# 5. Guardar resultados
output_data = {
    "paso": "4.4",
    "total_candidatos": len(candidatos_lista),
    "total_evaluaciones": total_evals,
    "secp_hits_directos": len(secp_hits),
    "hits_p32": len(hits_p32),
    "hits_salphaseion": len(hits_salph),
    "hits_cosmic": len(hits_cosmic),
    "blue_15": blue_15,
    "yellow_9": yellow_9,
    "segmento_24": seg_24,
    "block_24_left": block_24_left,
    "muestras_candidatos": candidatos_lista[:25]
}

out_path = BASE_DIR / "paso_4_4_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en: {out_path}")
