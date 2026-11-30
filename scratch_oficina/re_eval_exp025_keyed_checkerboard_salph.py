# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 25 (experimento_25_keyed_checkerboard_salph.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_025_results.json
"""

import sys, os, hashlib, base64, re, json, string
from pathlib import Path
from collections import Counter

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

# 2. Extracción fiel de candidatos de Exp 25
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
digits = [ord(c) - ord("a") + 1 for c in DBBI]

S = {2, 3, 5, 7}
tokens = []
i = 0
while i < len(digits):
    d = digits[i]
    if d in S and i + 1 < len(digits):
        tokens.append(d * 10 + digits[i + 1])
        i += 2
    else:
        tokens.append(d)
        i += 1

uniq_num = sorted(set(tokens))
uniq_app = list(dict.fromkeys(tokens))
uniq_freq = [k for k, _ in Counter(tokens).most_common()]

uniq_col = []
for c in range(1, 10):
    if c in uniq_num:
        uniq_col.append(c)
    for r in [2, 3, 5, 7]:
        v = r * 10 + c
        if v in uniq_num:
            uniq_col.append(v)

def make_keyed(kw: str, base_alpha: str = string.ascii_lowercase) -> str:
    kw_clean = "".join(c for c in kw.lower() if c in base_alpha)
    seen = "".join(dict.fromkeys(kw_clean))
    rest = "".join(c for c in base_alpha if c not in seen)
    return seen + rest

RAW_KEYWORDS = [
    "fubcdoralethingkymvpsjqzxw",
    "fubcdoralethingkymvpszjqwx",
    "fubcdkingoraclequeenthingkymvps",
    "sadboard",
    "onasaadboardbutaswideasthefirstoneseen",
    "gsmgiotheseedisplanted",
    "theseedisplanted",
    "gsmgio",
    "gsmgiobtcpuzzlechallenge",
    "whiterabbit",
    "followthewhiterabbit",
    "rabbitsnest",
    "fefefe",
    "byyybbbybbb",
    "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "itmighthaveshownyouonlyonedoor",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "hushhush",
    "salphaseion",
    "salphation",
    "salvation",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "thispassword",
    "enter",
    "enterthispassword",
    "shabef",
    "anstoo",
    "shabefanstoo",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "shabefourfirsthintisyourlastcommand",
    "yellowblueprimes",
    "yinyang",
    "yingyang",
    "cosmicduality",
    "thewarning",
    "logic",
    "oppositesattract",
    "causality",
    "thechoiceisours",
    "jacquefresco",
    "thematrixhasyou",
    "theone",
    "ciaobella",
    "ciaobellao",
    "halfandbetterhalf",
    "theoryofeverything",
    "etaoinshrdlcumwfgypbvkjxqz",
    "abcdefghijklmnopqrstuvwxyz",
]

alphabets = {}
for kw in RAW_KEYWORDS:
    a_low = make_keyed(kw, string.ascii_lowercase)
    alphabets[f"{kw[:20]}_std"] = a_low
    alphabets[f"{kw[:20]}_rev"] = a_low[::-1]

candidatos_exp25 = set()

for o_name, u_order in [("num", uniq_num), ("app", uniq_app), ("col", uniq_col), ("freq", uniq_freq)]:
    for a_name, alpha in alphabets.items():
        mp = dict(zip(u_order, alpha))
        dec_low = "".join(mp[t] for t in tokens)
        candidatos_exp25.add(dec_low)
        candidatos_exp25.add(dec_low.upper())

candidatos_exp25 = sorted(list(set(c for c in candidatos_exp25 if c)))
print(f"[+] Total candidatos extraídos de Exp 25: {len(candidatos_exp25)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 25,
    "script_original": "experimento_25_keyed_checkerboard_salph.py",
    "total_candidatos": len(candidatos_exp25),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp25:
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

out_json = respuestas_dir / "exp_025_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 25 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
