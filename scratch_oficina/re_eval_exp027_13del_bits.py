# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 27 (experimento_27_13del_bits.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_027_results.json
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

# 2. Extracción fiel de candidatos de Exp 27
candidatos_exp27 = set()

lsb = [86, 126, 120, 124, 127, 25, 10, 83, 125, 126, 87, 82, 111]
msb = [53, 63, 15, 31, 127, 76, 40, 101, 95, 63, 117, 37, 123]
lsb_del = lsb[:4] + lsb[5:]
msb_del = msb[:4] + msb[5:]
lsb_zero = lsb[:4] + [0] + lsb[5:]
msb_zero = msb[:4] + [0] + msb[5:]
lsb_comp = [127 - x for x in lsb]
msb_comp = [127 - x for x in msb]
lsb_comp_del = lsb_comp[:4] + lsb_comp[5:]
msb_comp_del = msb_comp[:4] + msb_comp[5:]

vecs = [
    lsb, msb, lsb_del, msb_del, lsb_zero, msb_zero,
    lsb_comp, msb_comp, lsb_comp_del, msb_comp_del
]

rows_14 = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]

for vec in vecs:
    candidatos_exp27.add(bytes(vec))
    candidatos_exp27.add("".join(map(str, vec)))
    candidatos_exp27.add("".join(f"{x:02x}" for x in vec))
    for r_drop in (4, 7):
        rows_13 = rows_14[:r_drop] + rows_14[r_drop+1:]
        v_plus = [(a + b) for a, b in zip(vec[:13], rows_13)]
        candidatos_exp27.add(bytes(v_plus))
        candidatos_exp27.add("".join(map(str, v_plus)))

def _sort_key(x):
    if isinstance(x, bytes):
        return (1, x)
    return (0, str(x).encode("utf-8", errors="ignore"))

candidatos_exp27 = sorted(list(set(c for c in candidatos_exp27 if c is not None and len(c) > 0)), key=_sort_key)
print(f"[+] Total candidatos extraídos de Exp 27: {len(candidatos_exp27)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 27,
    "script_original": "experimento_27_13del_bits.py",
    "total_candidatos": len(candidatos_exp27),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand in candidatos_exp27:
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

out_json = respuestas_dir / "exp_027_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 27 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
