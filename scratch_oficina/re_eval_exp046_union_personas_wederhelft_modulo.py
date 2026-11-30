# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 46 (experimento_46_union_personas_wederhelft_modulo.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_046_results.json
"""

import sys, os, hashlib, base64, re, json, itertools
from pathlib import Path
import numpy as np
from PIL import Image

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

# 1. Controles positivos obligatorios
candados = cargar_4_candados(str(BASE_DIR))
candados_activos = {
    "ct_p32_trailing": candados["ct_p32_trailing.txt"],
    "ct_salphaseion": candados["ct_salphaseion.txt"],
    "ct_cosmic": candados["ct_cosmic.txt"]
}

ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
hp2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
c1 = evaluar_candidato_aes(ct_p2, hp2, md="sha256")
assert c1 and c1["racha"] >= 600, "Control P2 falló"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
hp32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
c2 = evaluar_candidato_aes(ct_p32, hp32, md="sha256")
assert c2 and c2["racha"] >= 400, "Control P3.2 falló"
print("[+] Controles positivos Fase 2 y Fase 3.2: 100% PASS.")

# 2. Extracción fiel de candidatos de Exp 46
candidatos_exp46 = set()

terms = [
    "wederhelft", "mijn wederhelft", "de wederhelft", "mijnwederhelft", "dewederhelft",
    "echtpaar", "het echtpaar", "hetechtpaar", "huwelijk", "het huwelijk", "hethuwelijk",
    "echtgenoten", "man en vrouw", "manenvrouw", "twee mensen", "tweemensen",
    "twee personen", "tweepersonen", "levenspartner", "levensgezellen",
    "geliefden", "twee geliefden", "liefde", "partners", "samen",
    "vrienden en familie", "vriendenenfamilie", "vrienden en familie samen",
    "two people", "two persons", "twopeople", "twopersons",
    "two lovers", "twolovers", "husband and wife", "husbandandwife",
    "man and woman", "manandwoman", "soulmates", "soulmate", "twinflames", "twinflame",
    "good and evil", "goodandevil", "light and dark", "lightanddark",
    "light and darkness", "lightanddarkness", "order and chaos", "orderandchaos",
    "youwon", "you won", "you_won", "youhavewon", "you have won",
    "congratulations", "congratulationsyouwon", "you won the prize",
    "youwon5btc", "you won 5 btc", "you won 5btc",
    "youwonyinyang", "yinyangyouwon", "youwonyingyang", "yingyangyouwon",
    "5af66b768ee23e64df1f8bd4e311991d668e82b13ac8a296d2c1e1e9eecd67cc535f827f",
    "176710169193941859043603872618628093455342085543111435344107863664181843238363068334719",
    "170520071eb8b8607c53da7f38003d57deaf5611cea957561d8ffac91c229b7342130a0f7fc4",
    "2930788051597948813151005627605335523543223763213665159960275393687005187105147621758435268",
    "11",
]
for t in terms:
    candidatos_exp46.add(t)
    candidatos_exp46.add(t.upper())
    candidatos_exp46.add(t.title())

def _sort_key(x):
    if isinstance(x, bytes):
        return (1, x)
    return (0, str(x).encode("utf-8", errors="ignore"))

candidatos_exp46 = sorted(list(set(c for c in candidatos_exp46 if c is not None and len(c) > 0)), key=_sort_key)
print(f"[+] Total candidatos extraídos de Exp 46: {len(candidatos_exp46)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 46,
    "script_original": "experimento_46_union_personas_wederhelft_modulo.py",
    "total_candidatos": len(candidatos_exp46),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand in candidatos_exp46:
    if isinstance(cand, str):
        b_utf8 = cand.encode("utf-8", errors="ignore")
    else:
        b_utf8 = bytes(cand)
        
    variants = [
        ("crudo", b_utf8),
        ("sha256_hex", hashlib.sha256(b_utf8).hexdigest().encode("ascii")),
        ("sha256_raw", hashlib.sha256(b_utf8).digest())
    ]
    for vname, pwb in variants:
        for cname, ct in candados_activos.items():
            for md in ["sha256", "md5"]:
                total_evals += 1
                res = evaluar_candidato_aes(ct, pwb, md=md)
                if res:
                    tipo = res.get("tipo")
                    racha = res.get("racha", 0)
                    pkcs7 = res.get("pkcs7_valido", False)
                    
                    cand_repr = str(cand)[:60]
                    if tipo == "SECP256K1_HIT":
                        hit_info = {
                            "candado": cname,
                            "candidato": cand_repr,
                            "variante": vname,
                            "md": md,
                            "detalle": res
                        }
                        resultados["hits_secp256k1"].append(hit_info)
                        print("🔥 [¡¡¡HIT SECP256K1 ENCONTRADO!!!]:", hit_info)
                    elif racha >= 20:
                        hit_info = {
                            "candado": cname,
                            "candidato": cand_repr,
                            "variante": vname,
                            "md": md,
                            "racha": racha,
                            "texto": res.get("texto_parcial", "")[:80]
                        }
                        resultados["hits_texto_racha"].append(hit_info)
                        print("✨ [HIT TEXTO RACHA >= 20]:", hit_info)
                    elif pkcs7:
                        pad_len = res.get("pad_len", 0)
                        resultados["padding_validos"].append({
                            "candado": cname,
                            "candidato": cand_repr,
                            "variante": vname,
                            "md": md,
                            "pad_len": pad_len
                        })

resultados["total_evaluaciones"] = total_evals

out_json = respuestas_dir / "exp_046_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 46 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
