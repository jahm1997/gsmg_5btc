# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 17 (experimento_17_fase0_pura_y_xor.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_017_results.json
"""

import sys, os, hashlib, base64, re, json, itertools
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

# 2. Extracción fiel de candidatos de Exp 17
ybp_list = [
    "yellowblueprimes",
    "23571113171923",
    "23571113171923293137414347535961677173798389",
    "51923711131723",
    "23711131723519",
    "71791511671917233147103127",
    "72331471031277179151167191",
    "72331477179103127151167191",
    "111101110011110110010010",
    "f73d92",
    "F73D92",
]

msl_list = [
    "matrixsumlist",
    "6108766659978798108108737859668",
    "8108108737859668610876665997879",
    "610876665997879",
    "8108108737859668",
    "5876565478776778597536757667",
    "7859753675766758765654787767",
    "58765654787767",
    "78597536757667",
]

lwb_list = [
    "lastwordsbeforearchichoice",
    "theone",
    "ciaobella",
    "ciaobellao",
    "ireallyhopeyouretheoneciaobellao",
    "ireallyhopeyouretheone",
]

yy_list = [
    "yinyang",
    "yingyang",
    "86",
    "8686",
    "8785",
    "8587",
    "172",
    "42",
    "104",
    "103",
    "64",
    "fefefe",
    "FEFEFE",
]

candidatos_exp17 = set()

# A. 4 ingredientes en varios separadores
for ybp in ybp_list:
    for msl in msl_list:
        for lwb in lwb_list:
            for yy in yy_list:
                for sep in ("", " ", ":", "-"):
                    candidatos_exp17.add(sep.join([ybp, msl, lwb, yy]))

# B. XOR de SHA256 de los 4 items
def xor_bytes(b1, b2):
    return bytes(x ^ y for x, y in zip(b1, b2))

for ybp in ybp_list[:4]:
    for msl in msl_list[:4]:
        for lwb in lwb_list[:4]:
            for yy in yy_list[:4]:
                h1 = hashlib.sha256(ybp.encode()).digest()
                h2 = hashlib.sha256(msl.encode()).digest()
                h3 = hashlib.sha256(lwb.encode()).digest()
                h4 = hashlib.sha256(yy.encode()).digest()
                x1 = xor_bytes(xor_bytes(h1, h2), xor_bytes(h3, h4))
                candidatos_exp17.add(x1.hex())

candidatos_exp17 = sorted(list(set(c for c in candidatos_exp17 if c)))
print(f"[+] Total candidatos extraídos de Exp 17: {len(candidatos_exp17)}")

# 3. Evaluación exhaustiva en paralelo contra los 3 candados
import multiprocessing

def _eval_chunk(chunk):
    local_evals = 0
    hits_secp = []
    hits_racha = []
    paddings = []
    for cand_str in chunk:
        b_utf8 = cand_str.encode("utf-8", errors="ignore")
        variants = [
            ("crudo", b_utf8),
            ("sha256_hex", hashlib.sha256(b_utf8).hexdigest().encode("ascii")),
            ("sha256_raw", hashlib.sha256(b_utf8).digest())
        ]
        for vname, pwb in variants:
            for cname, ct in candados_activos.items():
                for md in ["sha256", "md5"]:
                    local_evals += 1
                    res = evaluar_candidato_aes(ct, pwb, md=md)
                    if res:
                        tipo = res.get("tipo")
                        racha = res.get("racha", 0)
                        pkcs7 = res.get("pkcs7_valido", False)
                        if tipo == "SECP256K1_HIT":
                            hit_info = {
                                "candado": cname, "candidato": cand_str[:60],
                                "variante": vname, "md": md, "detalle": res
                            }
                            hits_secp.append(hit_info)
                            print("🔥 [¡¡¡HIT SECP256K1 ENCONTRADO!!!]:", hit_info)
                        elif racha >= 20:
                            hit_info = {
                                "candado": cname, "candidato": cand_str[:60],
                                "variante": vname, "md": md, "racha": racha,
                                "texto": res.get("texto_parcial", "")[:80]
                            }
                            hits_racha.append(hit_info)
                            print("✨ [HIT TEXTO RACHA >= 20]:", hit_info)
                        elif pkcs7:
                            paddings.append({
                                "candado": cname, "candidato": cand_str[:40],
                                "variante": vname, "md": md, "pad_len": res.get("pad_len", 0)
                            })
    return local_evals, hits_secp, hits_racha, paddings

if __name__ == '__main__':
    respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
    respuestas_dir.mkdir(exist_ok=True)

    num_workers = max(1, min(14, os.cpu_count() or 4))
    chunk_size = max(1, len(candidatos_exp17) // (num_workers * 4))
    chunks = [candidatos_exp17[i:i + chunk_size] for i in range(0, len(candidatos_exp17), chunk_size)]
    print(f"[+] Ejecutando en paralelo con {num_workers} procesos sobre {len(chunks)} chunks...")

    with multiprocessing.Pool(num_workers) as pool:
        chunk_results = pool.map(_eval_chunk, chunks)

    total_evals = 0
    all_hits_secp = []
    all_hits_racha = []
    all_paddings = []

    for evs, hs, hr, pads in chunk_results:
        total_evals += evs
        all_hits_secp.extend(hs)
        all_hits_racha.extend(hr)
        all_paddings.extend(pads)

    resultados = {
        "exp_id": 17,
        "script_original": "experimento_17_fase0_pura_y_xor.py",
        "total_candidatos": len(candidatos_exp17),
        "total_evaluaciones": total_evals,
        "hits_secp256k1": all_hits_secp,
        "hits_texto_racha": all_hits_racha,
        "padding_validos": all_paddings,
        "anomalias": []
    }

    out_json = respuestas_dir / "exp_017_results.json"
    out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"\n[+] Re-evaluación Exp 17 Finalizada:")
    print(f"    - Evaluaciones ejecutadas: {total_evals}")
    print(f"    - Hits SECP256K1: {len(all_hits_secp)}")
    print(f"    - Hits Texto Racha >= 20: {len(all_hits_racha)}")
    print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(all_paddings)}")
    print(f"    - Guardado en: {out_json}")

