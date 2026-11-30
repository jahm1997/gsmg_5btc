# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 26 (experimento_26_layoutA_y_layoutC.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_026_results.json
"""

import sys, os, hashlib, base64, re, json, string, random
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

# 2. Extracción fiel de candidatos de Exp 26
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
dbbi_no_b4 = DBBI[:28] + DBBI[35:]
digits_84 = [ord(c) - ord('a') + 1 for c in dbbi_no_b4]
S = {2, 3, 5, 7}

tokens_84 = []
i = 0
while i < len(digits_84):
    d = digits_84[i]
    if d in S and i + 1 < len(digits_84):
        tokens_84.append(d * 10 + digits_84[i + 1])
        i += 2
    else:
        tokens_84.append(d)
        i += 1

candidatos_exp26 = set()

def add_cand_str(val_str: str):
    if val_str:
        candidatos_exp26.add(val_str)

KEYWORDS = [
    "salvation", "salphaseion", "fubcdoralethingkymvpsjqzxw",
    "thematrixhasyou", "whiterabbit", "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue", "rabbitsnest", "theone",
    "ciaobella", "ciaobellao", "halfandbetterhalf"
]

uniq_84 = sorted(set(tokens_84))
for kw in KEYWORDS:
    clean_kw = "".join(dict.fromkeys(c for c in kw.lower() if c in string.ascii_lowercase))
    rest = "".join(c for c in string.ascii_lowercase if c not in clean_kw)
    full_alpha = clean_kw + rest
    mp_84 = {t: full_alpha[idx % 26] for idx, t in enumerate(uniq_84)}
    txt_84 = "".join(mp_84[t] for t in tokens_84)
    add_cand_str(txt_84)
    add_cand_str(txt_84[::-1])

tokens_orig = []
digits_all = [ord(c) - ord('a') + 1 for c in DBBI]
i = 0
while i < len(digits_all):
    d = digits_all[i]
    if d in S and i + 1 < len(digits_all):
        tokens_orig.append(d * 10 + digits_all[i + 1])
        i += 2
    else:
        tokens_orig.append(d)
        i += 1

uniq_tokens = list(dict.fromkeys(tokens_orig))
token_to_sym = {t: chr(ord('A') + idx) for idx, t in enumerate(uniq_tokens)}
cipher_54 = "".join(token_to_sym[t] for t in tokens_orig)

COMMON_WORDS = ["THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "BUT", "SALVATION", "SOUL", "LIFE", "FREE", "WILL", "PRIME", "DOOR", "KEY", "YIN", "YANG", "ROSE", "WHITE", "RED", "BLUE", "YELLOW"]
BIGRAMS = Counter({
    "TH": 38, "HE": 35, "IN": 28, "ER": 23, "AN": 21, "RE": 20, "ND": 19, "ON": 18, "EN": 17,
    "AT": 16, "OU": 16, "ED": 15, "HA": 14, "TO": 14, "OR": 14, "IT": 13, "IS": 13, "HI": 13,
})
TRIGRAMS = Counter({
    "THE": 100, "AND": 80, "ING": 70, "HER": 60, "HAT": 55, "HIS": 50, "THA": 45, "ERE": 45,
    "FOR": 40, "ENT": 40, "ION": 38, "YOU": 35
})

def score_text(txt: str) -> float:
    sc = 0.0
    for i in range(len(txt) - 1):
        sc += BIGRAMS.get(txt[i:i+2], -2.0)
    for i in range(len(txt) - 2):
        sc += TRIGRAMS.get(txt[i:i+3], -5.0)
    for w in COMMON_WORDS:
        if w in txt:
            sc += len(w) * 30.0
    return sc

def decode_with_map(ct: str, key_map: dict) -> str:
    return "".join(key_map[c] for c in ct)

letters = list(string.ascii_uppercase)
for restart in range(30):
    shuffled = letters.copy()
    random.shuffle(shuffled)
    current_key = {chr(ord('A') + i): shuffled[i] for i in range(26)}
    current_text = decode_with_map(cipher_54, current_key)
    current_score = score_text(current_text)
    improved = True
    iterations = 0
    while improved and iterations < 500:
        improved = False
        iterations += 1
        a, b = random.sample(letters, 2)
        current_key[a], current_key[b] = current_key[b], current_key[a]
        cand_text = decode_with_map(cipher_54, current_key)
        cand_score = score_text(cand_text)
        if cand_score > current_score:
            current_score = cand_score
            current_text = cand_text
            improved = True
        else:
            current_key[a], current_key[b] = current_key[b], current_key[a]
    add_cand_str(current_text.lower())
    add_cand_str(current_text)

candidatos_exp26 = sorted(list(set(c for c in candidatos_exp26 if c)))
print(f"[+] Total candidatos extraídos de Exp 26: {len(candidatos_exp26)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 26,
    "script_original": "experimento_26_layoutA_y_layoutC.py",
    "total_candidatos": len(candidatos_exp26),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp26:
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

out_json = respuestas_dir / "exp_026_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 26 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
