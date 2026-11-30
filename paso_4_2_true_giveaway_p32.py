# -*- coding: utf-8 -*-
"""
Paso 4.2: Evaluación Criptográfica del "True Giveaway" sobre ct_p32_trailing.txt
==============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candado objetivo:
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
    -> 64 bytes de texto plano exactos (las 2 claves privadas secp256k1)
Candado complementario:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)

Fundamentación de Inteligencia:
1. Pista Oficial H8 (#8446): "...very last step is a true giveaway promised."
2. Mensaje Descifrado M91 (Fase 3.2):
   "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE"
3. Señal Demostrada en (dbbi - M91):
   - Prefijo VIC (21)
   - "YOUWON" (pos 21..26)
   - tail_64 (64 chars) que contiene "DESK" (celda 104 / #FEFEFE)
4. La dedicación humanitaria a HALF (Hal Finney / 1GSMG1...) y BETTER HALF (Fran Finney / Lucy / 17ucy1...).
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

# 3. Construcción Sistemática del "True Giveaway"
print("\n" + "=" * 70)
print("2. CONSTRUCCIÓN DE CANDIDATOS PARA PASO 4.2 (TRUE GIVEAWAY)")
print("=" * 70)

raw_cands = set()

# A. Bloques Semánticos Centrales
youwon_variants = ["YOUWON", "youwon", "YouWon", "YOU WON", "you won"]
desk_variants = ["DESK", "desk", "Desk"]
civ_variants = ["104", "CIV", "civ", "#FEFEFE", "fefefe", "FEFEFE", "254"]

# B. Identidades de HALF y BETTER HALF
half_phrases = [
    "HALF AND BETTER HALF",
    "half and better half",
    "halfandbetterhalf",
    "HALF",
    "half",
    "BETTER HALF",
    "better half",
    "betterhalf",
    "Hal Finney",
    "hal finney",
    "halfinney",
    "Fran Finney",
    "fran finney",
    "franfinney",
    "Hal and Fran Finney",
    "hal and fran finney",
    "halandfranfinney",
    "LUCY",
    "lucy",
    "Lucy",
    "HALF AND LUCY",
    "half and lucy",
    "halfandlucy",
]

# C. Sentencias del Mensaje Descifrado M91
m91_lines = [
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "IN CASE YOU MANAGE TO CRACK THIS",
    "incaseyoumanagetocrackthis",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF",
    "the private keys belong to half and better half",
    "theprivatekeysbelongtohalfandbetterhalf",
    "THEY ALSO NEED FUNDS TO LIVE",
    "they also need funds to live",
    "theyalsoneedfundstolive",
    "AND THEY ALSO NEED FUNDS TO LIVE",
    "andtheyalsoneedfundstolive",
    "PRIVATE KEYS BELONG TO HALF AND BETTER HALF",
    "privatekeysbelongtohalfandbetterhalf",
]

# D. El Acertijo del Sad Board
chess_clues = [
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "a fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "Afubcd-king&oracle-queen,thingkymvps,onasadboardbutaswideasthefirstoneseen",
    "fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "fubcd-king & oracle-queen",
    "fubcd-king",
    "oracle-queen",
    "thingky mvps",
    "a sad board but as wide as the first one seen",
    "sad board but as wide as the first one seen",
    "on a sad board but as wide as the first one seen",
    "as wide as the first one seen",
    "fubcdking",
    "oraclequeen",
    "thingkymvps",
    "sadboard",
]

# Combinaciones cruzadas:
# 1. YOUWON + DESK + CIV/104 + HALF/BETTER HALF
for yw in youwon_variants:
    raw_cands.add(yw)
    for dk in desk_variants:
        raw_cands.add(f"{yw}{dk}")
        raw_cands.add(f"{yw}_{dk}")
        raw_cands.add(f"{yw} {dk}")
        raw_cands.add(f"{yw}\n{dk}")
        for cv in ["104", "CIV", "fefefe"]:
            raw_cands.add(f"{yw}{dk}{cv}")
            raw_cands.add(f"{yw}_{dk}_{cv}")
            raw_cands.add(f"{yw} {dk} {cv}")
    
    for hp in half_phrases:
        raw_cands.add(f"{yw}{hp}")
        raw_cands.add(f"{yw}_{hp}")
        raw_cands.add(f"{yw} {hp}")
        raw_cands.add(f"{yw}\n{hp}")
        raw_cands.add(f"{hp}_{yw}")
        raw_cands.add(f"{hp} {yw}")

# 2. Sentencias M91 directas y cruzadas
for s in m91_lines:
    raw_cands.add(s)
    raw_cands.add(f"{s}_YOUWON")
    raw_cands.add(f"YOUWON_{s}")
    for dk in ["DESK", "104", "CIV"]:
        raw_cands.add(f"{s}_{dk}")
        raw_cands.add(f"{dk}_{s}")

# 3. Clues de Ajedrez directas y cruzadas
for c in chess_clues:
    raw_cands.add(c)
    raw_cands.add(f"{c}_104")
    raw_cands.add(f"{c}_YOUWON")

# 4. Expresiones del autor: "true giveaway promised"
giveaway_phrases = [
    "verylaststepisatruegiveawaypromised",
    "very last step is a true giveaway promised",
    "a true giveaway promised",
    "true giveaway promised",
    "true giveaway",
    "truegiveaway",
    "promised",
    "PROMISED",
    "giveaway",
    "GIVEAWAY",
]
for g in giveaway_phrases:
    raw_cands.add(g)
    for yw in ["YOUWON", "youwon"]:
        raw_cands.add(f"{g}_{yw}")
        raw_cands.add(f"{yw}_{g}")

# 5. Las dos direcciones de Bitcoin (preimágenes de address)
raw_cands.add("1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe")
raw_cands.add("17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa")
raw_cands.add("1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa")
raw_cands.add("1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe_17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa")
raw_cands.add("1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe\n17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa")

candidatos_lista = sorted(list(raw_cands))
print(f"Total candidatos únicos generados: {len(candidatos_lista)}")

# 4. Evaluación Criptográfica
print("\n" + "=" * 70)
print("3. EVALUACIÓN CRIPTOGRÁFICA SOBRE ct_p32_trailing.txt Y ct_salphaseion.txt")
print("=" * 70)

hits_p32 = []
hits_salph = []
total_evals = 0

targets = [
    ("ct_p32_trailing.txt", ct_p32, hits_p32),
    ("ct_salphaseion.txt", ct_salph, hits_salph),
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

# 5. Guardar resultados
output_data = {
    "paso": "4.2",
    "total_candidatos": len(candidatos_lista),
    "total_evaluaciones": total_evals,
    "hits_p32": len(hits_p32),
    "hits_salphaseion": len(hits_salph),
    "muestras_candidatos": candidatos_lista[:25]
}

out_path = BASE_DIR / "paso_4_2_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en: {out_path}")
