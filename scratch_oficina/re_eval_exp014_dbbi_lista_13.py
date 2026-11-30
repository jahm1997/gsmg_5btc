# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 14 (experimento_14_dbbi_lista_13.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_014_results.json
"""

import sys, os, hashlib, base64, re, json
from pathlib import Path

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

# 2. Extracción fiel de candidatos de Exp 14
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
KEY_13 = "matrixsumlist"

c_vals = [ord(c) - ord('a') for c in DBBI]
k_vals_9 = [ord(c) - ord('a') for c in KEY_13]

v_sub9 = "".join(chr(((c - k_vals_9[i % 13]) % 9) + ord('a')) for i, c in enumerate(c_vals))
v_add9 = "".join(chr(((c + k_vals_9[i % 13]) % 9) + ord('a')) for i, c in enumerate(c_vals))
v_beau9 = "".join(chr(((k_vals_9[i % 13] - c) % 9) + ord('a')) for i, c in enumerate(c_vals))

candidatos_exp14 = set([v_sub9, v_add9, v_beau9])

for cand in [v_sub9, v_add9, v_beau9]:
    d_str = "".join(str(ord(ch) - ord('a') + 1) for ch in cand)
    candidatos_exp14.add(d_str)
    try:
        val = int(d_str)
        h = hex(val)[2:]
        if len(h) % 2 == 1: h = "0" + h
        raw = bytes.fromhex(h)
        txt = raw.decode("latin1")
        candidatos_exp14.add(txt)
        candidatos_exp14.add(txt.lower())
    except Exception:
        pass

grid_7x13 = [DBBI[i*13:(i+1)*13] for i in range(7)]
cols_7x13 = "".join("".join(grid_7x13[r][c] for r in range(7)) for c in range(13))

grid_13x7 = [DBBI[i*7:(i+1)*7] for i in range(13)]
cols_13x7 = "".join("".join(grid_13x7[r][c] for r in range(13)) for c in range(7))

for trans in [cols_7x13, cols_13x7]:
    candidatos_exp14.add(trans)
    d_str = "".join(str(ord(ch) - ord('a') + 1) for ch in trans)
    candidatos_exp14.add(d_str)
    try:
        h = hex(int(d_str))[2:]
        if len(h) % 2 == 1: h = "0" + h
        raw = bytes.fromhex(h)
        txt = raw.decode("latin1")
        candidatos_exp14.add(txt)
        candidatos_exp14.add(txt.lower())
    except Exception:
        pass

candidatos_exp14 = sorted(list(set(c for c in candidatos_exp14 if c)))
print(f"[+] Total candidatos extraídos de Exp 14: {len(candidatos_exp14)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 14,
    "script_original": "experimento_14_dbbi_lista_13.py",
    "total_candidatos": len(candidatos_exp14),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp14:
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

out_json = respuestas_dir / "exp_014_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 14 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
