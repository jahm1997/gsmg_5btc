# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 13 (experimento_13_salph_p32_directo.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_013_results.json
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

# 2. Extracción fiel de candidatos de Exp 13
candidatos_exp13 = set()

salvation_words = [
    "salvation", "Salvation", "SALVATION",
    "salphaseion", "SalPhaseIon", "SALPHASEION",
    "salphation", "Salphation", "SALPHATION",
    "psilocybe", "psilocybe azurescens", "psilocybeazurescens",
    "5-meo-dmt", "5meodmt", "dmt", "DMT", "5-MeO-DMT",
    "mao inhibitors", "maoinhibitors",
    "altered consciousness", "consciousness",
    "feeling of the phases name", "the feeling of the phases name",
    "the feeling of salvation", "feeling of salvation",
]
for sw in salvation_words:
    candidatos_exp13.add(sw)

commands = [
    "enter", "return", "exit", "quit", "shabef", "sha256", "decrypt", "crack",
    "follow the white rabbit", "followthewhiterabbit",
    "the seed is planted", "theseedisplanted",
    "warning", "logic", "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality", "why", "thematrixhasyou", "the choice is ours", "thechoiceisours",
    "jacquefresco", "giveitjustonesecond", "heisenbergsuncertaintyprinciple",
    "roses are white but often red", "rosesarewhitebutoftenred",
]

suffixes = ["", "enter", "anstoo", "ans too", "thispassword", "shabef", "shabefanstoo"]

for cmd in commands:
    for suf in suffixes:
        candidatos_exp13.add(cmd + suf)
        candidatos_exp13.add(suf + cmd)
        candidatos_exp13.add(f"{cmd} {suf}".strip())

vic_alphabets = [
    "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "fubcdora.lethingkymvps.jqzxw",
    "FUBCDORA/LETHINGKYMVPS/JQZXW",
    "fubcdora/lethingkymvpszjqwx.",
]

for va in vic_alphabets:
    r0, r1 = va[:14], va[14:]
    cols = "".join(r0[i] + r1[i] for i in range(14))
    cols_rev = "".join(r1[i] + r0[i] for i in range(14))
    snake = r0 + r1[::-1]
    
    cand_p32 = [
        va, r0, r1, cols, cols_rev, snake,
        va.replace(".", "").replace("/", ""),
        cols.replace(".", "").replace("/", ""),
        snake.replace(".", "").replace("/", ""),
    ]
    for cp in cand_p32:
        candidatos_exp13.add(cp)
        candidatos_exp13.add(cp.lower())

chess_cands = [
    "fubcd-king", "fubcdking", "oracle-queen", "oraclequeen",
    "fubcd-king & oracle-queen", "fubcdkingandoraclequeen",
    "thingky mvps", "thingkymvps",
    "sad board", "sadboard",
    "as wide as the first one seen", "aswideasthefirstoneseen",
    "fubcdkingoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen",
    "king", "queen", "fubcd", "oracle", "thingky", "mvps",
]
for cc in chess_cands:
    candidatos_exp13.add(cc)
    candidatos_exp13.add(cc.lower())
    candidatos_exp13.add(cc.upper())

candidatos_exp13 = sorted(list(set(c for c in candidatos_exp13 if c)))
print(f"[+] Total candidatos extraídos de Exp 13: {len(candidatos_exp13)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 13,
    "script_original": "experimento_13_salph_p32_directo.py",
    "total_candidatos": len(candidatos_exp13),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp13:
    b_utf8 = cand_str.encode("utf-8", errors="ignore")
    h1_hex = hashlib.sha256(b_utf8).hexdigest().encode("ascii")
    h2_hex = hashlib.sha256(h1_hex).hexdigest().encode("ascii")
    h1_raw = hashlib.sha256(b_utf8).digest()
    variants = [
        ("crudo", b_utf8),
        ("sha256_hex", h1_hex),
        ("sha256_hex2", h2_hex),
        ("sha256_raw", h1_raw),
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

out_json = respuestas_dir / "exp_013_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 13 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
