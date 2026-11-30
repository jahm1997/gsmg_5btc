# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 7 (experimento_7_yinyang_86.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_007_results.json
"""

import sys, os, hashlib, base64, re, json
from pathlib import Path
from itertools import product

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

# 2. Reconstrucción fiel de candidatos de Exp 7
K_ROWS = "58765643787767"
K_COLS = "78597535657667"
W86_ROWS = "74677689546665"
W86_COLS = "64646797774775"
W85_ROWS = "74677688546665"
W85_COLS = "64645797774775"
STD_ROWS = "610876654997879"
STD_COLS = "8108108736759668"

def to_ai(digits_str):
    return "".join(chr(int(ch) - 1 + ord('a')) for ch in digits_str)

candidatos_exp7 = set()

for d_s in [K_ROWS, K_COLS, W86_ROWS, W86_COLS, W85_ROWS, W85_COLS]:
    candidatos_exp7.add(d_s)
    candidatos_exp7.add(to_ai(d_s))

yinyang_cands = [
    "yinyang", "yingyang",
    "8686", "8685", "8586", "86185", "85186", "86", "172",
    K_ROWS + W86_ROWS, W86_ROWS + K_ROWS,
    K_COLS + W86_COLS, W86_COLS + K_COLS,
    K_ROWS + K_COLS + W86_ROWS + W86_COLS,
    W86_ROWS + W86_COLS + K_ROWS + K_COLS,
    K_ROWS + W85_ROWS, W85_ROWS + K_ROWS,
    K_COLS + W85_COLS, W85_COLS + K_COLS,
    K_ROWS + K_COLS + W85_ROWS + W85_COLS,
    to_ai(K_ROWS + K_COLS), to_ai(W86_ROWS + W86_COLS),
    to_ai(K_ROWS + K_COLS + W86_ROWS + W86_COLS),
]

msl_cands = [
    "matrixsumlist",
    STD_ROWS + STD_COLS,
    STD_COLS + STD_ROWS,
    K_ROWS + K_COLS,
    K_COLS + K_ROWS,
    W86_ROWS + W86_COLS,
    K_ROWS + K_COLS + W86_ROWS + W86_COLS,
]

ybp_cands = [
    "yellowblueprimes",
    "71791511671917233147103127",
    "72331471031277179151167191",
    "72331477179103127151167191",
    "51923711131723",
    "23711131723519",
    "2357",
    "915", "159",
]

lw_cands = [
    "lastwordsbeforearchichoice",
    "ciaobellao",
    "ciaobella",
    "ireallyhopeyouretheoneciaobellao",
    "goodluckneverthelessireallyhopeyouretheoneciaobellao",
    "reinsertingtheprimebasics",
    "returntothesourcecodes",
]

for ybp, msl, lw, yy in product(ybp_cands, msl_cands, lw_cands, yinyang_cands):
    for sep in ("", " "):
        candidatos_exp7.add(sep.join([ybp, msl, lw, yy]))

candidatos_exp7 = sorted(list(set(c for c in candidatos_exp7 if c)))
print(f"[+] Total candidatos extraídos de Exp 7: {len(candidatos_exp7)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 7,
    "script_original": "experimento_7_yinyang_86.py",
    "total_candidatos": len(candidatos_exp7),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp7:
    b_utf8 = cand_str.encode("utf-8", errors="ignore")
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
                    
                    if tipo == "SECP256K1_HIT":
                        hit_info = {
                            "candado": cname,
                            "candidato": cand_str[:60],
                            "variante": vname,
                            "md": md,
                            "detalle": res
                        }
                        resultados["hits_secp256k1"].append(hit_info)
                        print("🔥 [¡¡¡HIT SECP256K1 ENCONTRADO!!!]:", hit_info)
                    elif racha >= 20:
                        hit_info = {
                            "candado": cname,
                            "candidato": cand_str[:60],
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
                            "candidato": cand_str[:40],
                            "variante": vname,
                            "md": md,
                            "pad_len": pad_len
                        })

resultados["total_evaluaciones"] = total_evals

out_json = respuestas_dir / "exp_007_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 7 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
