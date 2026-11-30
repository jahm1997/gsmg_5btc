# -*- coding: utf-8 -*-
"""
Paso 2.4: Ensamblaje Forense de la Receta Cósmica (#8446) con la Ecuación Unificada de yinyang
=============================================================================================
Mensaje #8446:
  yellowblueprimes + matrixsumlist + yinyang + lastwordsbeforearchichoice

Valores Canónicos Demostrados:
  1. yellowblueprimes: "479484", "963", "479", "484"
  2. matrixsumlist: "6108766549978798108108736759668"
  3. lastwordsbeforearchichoice: "ciaobellao"
  4. yinyang (Ecuación 196 = 24 + 86 + 86):
     - "8686", "86", "172", "yinyang", "yin yang"
     - Subcadena A Base-9 (149 bits hex): "10eb5a8d5890c25ab7eddc6908d5294145842c"
     - Subcadena B Base-9 (177 bits hex): "010b979a4055276e053cbdbefc32cf98dc9944a958"
     - "salvation", "SalPhaseIon"

Candados Evaluados:
  - ct_salphaseion.txt (80B)
  - ct_cosmic.txt (1328B)
  - ct_p32_trailing.txt (80B)
"""

import sys, os, hashlib, json, itertools
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))
targets = {
    "ct_salphaseion": candados["ct_salphaseion.txt"],
    "ct_cosmic": candados["ct_cosmic.txt"],
    "ct_p32_trailing": candados["ct_p32_trailing.txt"]
}

ybp_vals = ["479484", "963"]
msl_vals = ["6108766549978798108108736759668"]
lw_vals = ["ciaobellao"]
yy_vals = [
    "8686", "86", "172",
    "yinyang",
    "10eb5a8d5890c25ab7eddc6908d5294145842c",
    "010b979a4055276e053cbdbefc32cf98dc9944a958",
    "salvation"
]

separators = ["", " ", "_", "-", "\n"]

# Construir combinaciones de la Receta #8446 en orden canónico y permutaciones directas
recetas = []

for ybp in ybp_vals:
    for msl in msl_vals:
        for yy in yy_vals:
            for lw in lw_vals:
                for sep in separators:
                    # Orden canónico #8446: ybp + msl + yy + lw (o ybp + msl + lw + yy)
                    recetas.append(f"{ybp}{sep}{msl}{sep}{yy}{sep}{lw}")
                    recetas.append(f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}")

print(f"[+] Total recetas candidatas generadas: {len(recetas)}")

hits = []
log_eval = []
total_evals = 0

for r_str in recetas:
    raw_b = r_str.encode('utf-8')
    sha_hex = hashlib.sha256(raw_b).hexdigest().encode('ascii')
    
    for cand_input, enc_type in [(raw_b, "raw_utf8"), (sha_hex, "sha256_hex")]:
        for md in ["sha256", "md5"]:
            for t_name, ct in targets.items():
                total_evals += 1
                res = evaluar_candidato_aes(ct, cand_input, md=md)
                if res:
                    racha = res.get("racha", 0)
                    secp_match = res.get("secp256k1_match")
                    if secp_match or racha >= 20:
                        hit_entry = {
                            "candado": t_name,
                            "texto": r_str[:40],
                            "enc": enc_type,
                            "md": md,
                            "racha": racha,
                            "secp_match": secp_match,
                            "pt_sample": res.get("pt", b"")[:60].decode('latin1', errors='ignore')
                        }
                        hits.append(hit_entry)
                        print(f"!!! HIT DETECTADO en {t_name}: {hit_entry}")

output_data = {
    "paso": "2.4",
    "descripcion": "Ensamblaje Forense de la Receta Cósmica (#8446) con yinyang unificado",
    "total_recetas": len(recetas),
    "total_evaluaciones": total_evals,
    "hits_encontrados": len(hits),
    "hits_detalle": hits
}

out_path = BASE_DIR / "respuestas_re_evaluacion" / "paso_2_4_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2)

print(f"[+] Paso 2.4 completado. Total evaluaciones: {total_evals}")
print(f"[+] Hits encontrados: {len(hits)}")
