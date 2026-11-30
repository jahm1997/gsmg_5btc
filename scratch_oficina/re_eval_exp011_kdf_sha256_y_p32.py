# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 11 (experimento_11_kdf_sha256_y_p32.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_011_results.json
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

# 2. Extracción fiel de candidatos de Exp 11
P32_PARTS = {
    "blank1": ["why", "Why", "WHY", "why am i here", "whyamihere", "Why am I here?"],
    "blank2": ["neo", "Neo", "NEO", "the matrix has you", "thematrixhasyou", "The Matrix has you.", "THEMATRIXHASYOU", "wakeupneo", "wakeupyou"],
    "hint_ebcdic": ["1141", "cp1141", "ebcdic", "oneforonefourforone", "14"],
    "hint_beaufort": ["beaufort", "Beaufort", "BEAUFORT", "thematrixhasyou", "THEMATRIXHASYOU"],
    "speech_end": [
        "theone", "TheOne", "THEONE",
        "ciaobella", "CiaoBella", "CIAOBELLA",
        "ciaobellao", "CiaoBellaO", "CIAOBELLAO",
        "ireallyhopeyouretheone", "ireallyhopeyouretheoneciaobellao",
        "ireallyhopeyouretheoneciaobella",
        "goodluckneverthelessireallyhopeyouretheoneciaobellao",
        "bullshit", "BULLSHIT",
        "140", "hundredfourty", "hundredforty",
    ],
    "vic_board": [
        "FUBCDORA.LETHINGKYMVPS.JQZXW",
        "fubcdora.lethingkymvps.jqzxw",
        "FUBCDORA/LETHINGKYMVPS/JQZXW",
        "fubcdora/lethingkymvpszjqwx.",
        "FUBCDORA/LETHINGKYMVPSZJQWX.",
        "fubcdoracletingkymvps",
        "fubcdkingoraclequeenthingkymvps",
    ],
    "vic_out": [
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
        "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
        "halfandbetterhalf",
        "HALFANDBETTERHALF",
        "half", "betterhalf",
    ],
    "prev_keys": [
        "thechoiceisours",
        "causality",
        "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    ],
}

candidatos_exp11 = set()

for grp, items in P32_PARTS.items():
    for it in items:
        candidatos_exp11.add(it)

p1_list = ["why", "whyamihere", "neo", "you", ""]
p2_list = ["thematrixhasyou", "THEMATRIXHASYOU", "1141", "beaufort", ""]
p3_list = [
    "theone", "ciaobella", "ciaobellao", "bullshit", "140",
    "ireallyhopeyouretheone", "ireallyhopeyouretheoneciaobellao", ""
]
p4_list = [
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "halfandbetterhalf",
    "fubcdora.lethingkymvps.jqzxw",
    "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "fubcdora/lethingkymvpszjqwx.",
    ""
]

for a in p1_list:
    for b in p2_list:
        for c in p3_list:
            for d in p4_list:
                for perm in itertools.permutations([x for x in (a, b, c, d) if x]):
                    if perm:
                        candidatos_exp11.add("".join(perm))

T1_CANDS = [
    "yellowblueprimes",
    "71791511671917233147103127",
    "72331471031277179151167191",
    "72331477179103127151167191",
    "51923711131723",
    "23711131723519",
    "915", "159", "24", "2357",
    "fff2003f48cc", "FFF2003F48CC",
]
T2_CANDS = [
    "matrixsumlist",
    "75689787857766776109752874888",
    "6108766549978798108108736759668",
    "8108108736759668610876654997879",
    "5876564378776778597535657667",
]
T3_CANDS = [
    "lastwordsbeforearchichoice",
    "theone", "TheOne", "THEONE",
    "ciaobellao", "ciaobella", "ireallyhopeyouretheone",
    "bullshit",
]
T4_CANDS = [
    "yinyang", "yingyang", "YinYang",
    "01", "10", "86", "8686", "8586", "8685", "95101", "10195",
    "58765643787767785975356576677467768954666564646797774775",
    "halfandbetterhalf",
]

for t1 in T1_CANDS:
    for t2 in T2_CANDS:
        for t3 in T3_CANDS:
            for t4 in T4_CANDS:
                for sep in ("", " ", "·", "."):
                    candidatos_exp11.add(sep.join([t1, t2, t3, t4]))

candidatos_exp11 = sorted(list(set(c for c in candidatos_exp11 if c)))
print(f"[+] Total candidatos extraídos de Exp 11: {len(candidatos_exp11)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 11,
    "script_original": "experimento_11_kdf_sha256_y_p32.py",
    "total_candidatos": len(candidatos_exp11),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp11:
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

out_json = respuestas_dir / "exp_011_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 11 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
