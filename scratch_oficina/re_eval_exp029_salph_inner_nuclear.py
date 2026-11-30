# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 29 (experimento_29_salph_inner_nuclear.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_029_results.json
"""

import sys, os, hashlib, base64, re, json, itertools
from pathlib import Path
import numpy as np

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

# 2. Extracción fiel de candidatos de Exp 29
candidatos_exp29 = set()

POEM_LINES = [
    "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "itmighthaveshownyouonlyonedoor",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "hushhush",
]

full_poem = "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush."

candidatos_exp29.add(full_poem)
candidatos_exp29.add(full_poem.lower())
candidatos_exp29.add(full_poem.replace(" ", "").replace(".", "").replace(",", "").lower())
candidatos_exp29.add("".join(POEM_LINES))
candidatos_exp29.add(" ".join(POEM_LINES))

for line in POEM_LINES:
    candidatos_exp29.add(line)
    candidatos_exp29.add(line.upper())

prefixes = ["shabef ", "shabef", "", "enter ", "thispassword "]
suffixes = [" shabef anstoo", " anstoo", " shabef", "", " thispassword", " enter"]

for p in ["rosesarewhitebutoftenred", "ourfirsthintisyourlastcommand", "yellowhasanumberandsodoesblue", "hushhush"]:
    for pre in prefixes:
        for suf in suffixes:
            candidatos_exp29.add(f"{pre}{p}{suf}".strip())

# Numeros Yellow vs Blue
# 9 yellow, 15 blue, total 24
candidatos_exp29.add("9 15")
candidatos_exp29.add("915")
candidatos_exp29.add("15 9")
candidatos_exp29.add("159")
candidatos_exp29.add("24")
candidatos_exp29.add("8686159")
candidatos_exp29.add("64") # ancla FEFEFE
candidatos_exp29.add("104")

def _sort_key(x):
    if isinstance(x, bytes):
        return (1, x)
    return (0, str(x).encode("utf-8", errors="ignore"))

candidatos_exp29 = sorted(list(set(c for c in candidatos_exp29 if c is not None and len(c) > 0)), key=_sort_key)
print(f"[+] Total candidatos extraídos de Exp 29: {len(candidatos_exp29)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 29,
    "script_original": "experimento_29_salph_inner_nuclear.py",
    "total_candidatos": len(candidatos_exp29),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand in candidatos_exp29:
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

out_json = respuestas_dir / "exp_029_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 29 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
