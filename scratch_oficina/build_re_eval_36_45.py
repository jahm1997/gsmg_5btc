# -*- coding: utf-8 -*-
"""
Generador de scripts de re-evaluación saneada para Exp 36 a Exp 45
Protocolo /strict-compliance:
- Sin oráculo defectuoso (sin pr >= 0.70/0.80 destructivo)
- Soporte dual SHA256 y MD5
- Verificación SECP256K1 para HALF y LUCY
- Controles positivos Fase 2 y Fase 3.2
- Salida en respuestas_re_evaluacion/exp_XXX_results.json
"""

from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
SCRATCH = BASE_DIR / "scratch_oficina"

HEADER_TEMPLATE = '''# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp {exp_id} ({orig_filename})
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_{exp_id:03d}_results.json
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
candados_activos = {{
    "ct_p32_trailing": candados["ct_p32_trailing.txt"],
    "ct_salphaseion": candados["ct_salphaseion.txt"],
    "ct_cosmic": candados["ct_cosmic.txt"]
}}

ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
hp2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
c1 = evaluar_candidato_aes(ct_p2, hp2, md="sha256")
assert c1 and c1["racha"] >= 600, "Control P2 falló"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
hp32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
c2 = evaluar_candidato_aes(ct_p32, hp32, md="sha256")
assert c2 and c2["racha"] >= 400, "Control P3.2 falló"
print("[+] Controles positivos Fase 2 y Fase 3.2: 100% PASS.")

# 2. Extracción fiel de candidatos de Exp {exp_id}
candidatos_exp{exp_id} = set()
'''

EVAL_LOOP_TEMPLATE = '''
def _sort_key(x):
    if isinstance(x, bytes):
        return (1, x)
    return (0, str(x).encode("utf-8", errors="ignore"))

candidatos_exp{exp_id} = sorted(list(set(c for c in candidatos_exp{exp_id} if c is not None and len(c) > 0)), key=_sort_key)
print(f"[+] Total candidatos extraídos de Exp {exp_id}: {{len(candidatos_exp{exp_id})}}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {{
    "exp_id": {exp_id},
    "script_original": "{orig_filename}",
    "total_candidatos": len(candidatos_exp{exp_id}),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}}

total_evals = 0

for cand in candidatos_exp{exp_id}:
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
                        hit_info = {{
                            "candado": cname,
                            "candidato": cand_repr,
                            "variante": vname,
                            "md": md,
                            "detalle": res
                        }}
                        resultados["hits_secp256k1"].append(hit_info)
                        print("🔥 [¡¡¡HIT SECP256K1 ENCONTRADO!!!]:", hit_info)
                    elif racha >= 20:
                        hit_info = {{
                            "candado": cname,
                            "candidato": cand_repr,
                            "variante": vname,
                            "md": md,
                            "racha": racha,
                            "texto": res.get("texto_parcial", "")[:80]
                        }}
                        resultados["hits_texto_racha"].append(hit_info)
                        print("✨ [HIT TEXTO RACHA >= 20]:", hit_info)
                    elif pkcs7:
                        pad_len = res.get("pad_len", 0)
                        resultados["padding_validos"].append({{
                            "candado": cname,
                            "candidato": cand_repr,
                            "variante": vname,
                            "md": md,
                            "pad_len": pad_len
                        }})

resultados["total_evaluaciones"] = total_evals

out_json = respuestas_dir / "exp_{exp_id:03d}_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\\n[+] Re-evaluación Exp {exp_id} Finalizada:")
print(f"    - Evaluaciones ejecutadas: {{total_evals}}")
print(f"    - Hits SECP256K1: {{len(resultados['hits_secp256k1'])}}")
print(f"    - Hits Texto Racha >= 20: {{len(resultados['hits_texto_racha'])}}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {{len(resultados['padding_validos'])}}")
print(f"    - Guardado en: {{out_json}}")
'''

# --- EXP 36 ---
cands_36 = '''
raw_cands = [
    "7,4", "7,6", "7,8", "6,6", "6,7", "7,7",
    "747678", "787674",
    "rabbithole", "therabbithole", "rabbit_hole",
    "rabbitholemarked", "markedrabbithole",
    "rabbitlookingtothispoint", "rabbitlookstothispoint",
    "lookwhereheruns", "lookwheretherabbitlooks",
    "followthewhiterabbitdowntherabbithole",
    "downtherabbithole", "thehole", "rabbitnest",
    "fefefe", "254254254", "254,254,254",
    "theeyeoftherabbit", "rabbiteye", "theeye",
    "eyeoftherabbit", "lookingtothehole",
    "konijn", "hetkonijn", "wittekonijn", "hetwittekonijn",
    "konijnenhol", "volghetwittekonijn",
    "liefde", "vrienden", "familie", "dekeuzeisonsteam"
]
for c in raw_cands:
    candidatos_exp36.add(c)
    candidatos_exp36.add(c.lower())
    candidatos_exp36.add(c.upper())
'''

# --- EXP 37 ---
cands_37 = '''
raw_cands = [
    "ed1c24", "#ed1c24", "ED1C24", "#ED1C24",
    "237,28,36", "2372836",
    "red", "redline", "theredline",
    "1048", "1556", "10481556", "1048x1556",
    "rosesarewhitebutoftenred1048",
    "rosesarewhitebutoftenreded1c24",
    "rosesarewhitebutoftenred#ed1c24",
    "ed1c24yellowhasanumberandsodoesblue",
    "2372836233147127",
    "233147127ed1c24",
    "fefefeed1c24",
    "ed1c24fefefe",
    "2542542542372836",
    "2372836254254254",
]
for c in raw_cands:
    candidatos_exp37.add(c)
    candidatos_exp37.add(c.lower())
    candidatos_exp37.add(c.upper())
'''

# --- EXP 38 ---
cands_38 = '''
WHITE_VARS  = ["ffffff", "fefefe", "FFFFFF", "FEFEFE", "255255255", "254254254", "16777215", "16711422", "104", "101010", "0", ""]
RED_VARS    = ["ed1c24", "ED1C24", "124", "1c24", "24", "2372836", "15539236", "301", ""]
YELLOW_VARS = ["fff200", "FFF200", "200", "f200", "2", "242", "2552420", "16773632", "497"]
BLUE_VARS   = ["3f48cc", "3F48CC", "348", "3f48", "48", "3", "6372204", "4147404", "339"]

def add_c(s: str):
    if s:
        candidatos_exp38.add(s)
        candidatos_exp38.add(s.lower())
        candidatos_exp38.add(s.upper())

for y in YELLOW_VARS:
    add_c(y)
    for b in BLUE_VARS:
        add_c(b)
        for sep in ["", "_", "-", " "]:
            add_c(f"{y}{sep}{b}")
            add_c(f"{b}{sep}{y}")
            for r in RED_VARS:
                if r:
                    add_c(f"{r}{sep}{y}{sep}{b}")
                    add_c(f"{y}{sep}{b}{sep}{r}")

for y in ["200", "fff200", "242"]:
    for b in ["348", "3f48cc", "48"]:
        for r in ["124", "ed1c24", ""]:
            yb = f"{y}{b}"
            r_yb = f"{r}{y}{b}"
            for tok in ["enter", "thispassword", "anstoo", "salphaseion", "salvation"]:
                add_c(f"{yb}{tok}")
                add_c(f"{tok}{yb}")
                add_c(f"{r_yb}{tok}")
                add_c(f"{tok}{r_yb}")
'''

# --- EXP 39 ---
cands_39 = '''
# Matriz del conejo y conteos de sub-bloques
k7 = [4, 9, 6, 3, 9, 4, 2]
k4 = [4, 9, 6, 3]

raw_cands = [
    "".join(map(str, k7)),
    " ".join(map(str, k7)),
    "".join(map(str, k4)),
    " ".join(map(str, k4)),
    "4963942", "4639942", "2493694", "4629394",
    "4963", "4639", "3964",
    "37", # suma de k7
    "22", # suma de k4
    "therabbitsnest", "the rabbits nest", "rabbitsnest",
    "15x15", "75x75", "5x5",
    "2542542544963942",
    "4963942254254254",
]
for c in raw_cands:
    candidatos_exp39.add(c)
    candidatos_exp39.add(c.lower())
    candidatos_exp39.add(c.upper())
'''

# --- EXP 40 ---
cands_40 = '''
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
d_vals = [ord(c) - ord("a") + 1 for c in DBBI]

KEYS = {
    "k7_row":    [4, 9, 6, 3, 9, 4, 2],
    "k7_rev":    [2, 4, 9, 3, 6, 9, 4],
    "k7_spiral": [4, 6, 3, 9, 9, 4, 2],
    "k7_col":    [4, 6, 2, 9, 3, 9, 4],
    "k4_row":    [4, 9, 6, 3],
    "k4_spiral": [4, 6, 3, 9],
    "k_yb":      [2, 0, 0, 3, 4, 8],
    "k_ryb":     [1, 2, 4, 2, 0, 0, 3, 4, 8],
}

for kname, kvec in KEYS.items():
    k_len = len(kvec)
    # 1. Zero out
    z_str = "".join("o" if d_vals[i] == kvec[i % k_len] else chr(ord('a') + d_vals[i] - 1) for i in range(len(d_vals)))
    candidatos_exp40.add(z_str)
    # 2. Resta mod 9
    sub9 = "".join(chr(ord('a') + ((d_vals[i] - kvec[i % k_len]) % 9)) for i in range(len(d_vals)))
    candidatos_exp40.add(sub9)
    # 3. Suma mod 9
    add9 = "".join(chr(ord('a') + ((d_vals[i] + kvec[i % k_len]) % 9)) for i in range(len(d_vals)))
    candidatos_exp40.add(add9)
'''

# --- EXP 41 ---
cands_41 = '''
dbbi_let = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed_let = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

rank_dbbi = "befghcida"
rank_faed = "giehfacdb"

candidatos_exp41.add(rank_dbbi)
candidatos_exp41.add(rank_faed)
candidatos_exp41.add(rank_dbbi + rank_faed)
candidatos_exp41.add(rank_faed + rank_dbbi)
candidatos_exp41.add(rank_dbbi.upper())
candidatos_exp41.add(rank_faed.upper())

# Substitucion de dbbi con rank_faed
map_d_to_f = str.maketrans("abcdefghi", rank_faed)
candidatos_exp41.add(dbbi_let.translate(map_d_to_f))
'''

# --- EXP 42 ---
cands_42 = '''
duality_words = [
    "duality", "theduality", "dualityofman",
    "yin", "yang", "yinyang", "yingyang",
    "half", "betterhalf", "halfandbetterhalf",
    "half and better half", "half&betterhalf",
    "theprivatekeysbelongtohalfandbetterhalf",
    "friend", "friends", "closefriends", "myclosefriends",
    "myclosefriendshavethebestchance",
    "itisinfrontofyoureyes", "infrontofyoureyes",
    "twohalves", "two halves", "equalparts",
    "brother", "sister", "mother", "father",
    "wife", "husband", "partner", "love",
]

for dw in duality_words:
    candidatos_exp42.add(dw)
    candidatos_exp42.add(dw.lower())
    candidatos_exp42.add(dw.upper())
'''

# --- EXP 43 ---
cands_43 = '''
f_hints = [
    "ourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "our first hint is your last command.",
    "fourfirsthintisyourlastcommand",
    "thispassword", "this password", "thispassword.",
    "enter", "enter.", "anstoo", "ans too", "anstoo.",
    "thispasswordanstoo", "thispassword anstoo",
    "enterthispassword", "enter this password",
    "Roses are White but often Red.",
    "rosesarewhitebutoftenred",
]

for fh in f_hints:
    candidatos_exp43.add(fh)
    candidatos_exp43.add(fh.lower())
    candidatos_exp43.add(fh.upper())
'''

# --- EXP 44 ---
cands_44 = '''
matrix_alice = [
    "follow the white rabbit", "followthewhiterabbit", "Follow the white rabbit.",
    "wake up neo", "wakeupneo", "matrix", "thematrix", "thematrixhasyou",
    "alice", "aliceinwonderland", "wonderland", "down the rabbit hole", "downtherabbithole",
    "red pill", "blue pill", "redpill", "bluepill", "take the red pill",
    "mr robot", "mrrobot", "fsociety", "hello friend", "hellofriend",
    "salvation", "the feeling of salvation", "thefeelingofsalvation",
    "salphaseion", "feeling of the phases name",
]

for ma in matrix_alice:
    candidatos_exp44.add(ma)
    candidatos_exp44.add(ma.lower())
    candidatos_exp44.add(ma.upper())
'''

# --- EXP 45 ---
cands_45 = '''
tokens_161 = [
    "yellowblueprimes", "matrixsumlist", "lastwordsbeforearchichoice",
    "yinyang", "yingyang", "taijitu",
    "congratulations", "youwon", "thankyou",
    "ireallyhopeyouretheone", "theone", "ciaobella", "ciaobellao",
    "71791511671917233147103127",
    "75689787857766776109752874888",
    "5876564378776778597535657667",
    "8686", "172", "42",
]

for t in tokens_161:
    candidatos_exp45.add(t)
    candidatos_exp45.add(t.lower())
    candidatos_exp45.add(t.upper())
'''

EXPERIMENTS = [
    (36, "experimento_36_rabbit_hole_holandes.py", "re_eval_exp036_rabbit_hole_holandes.py", cands_36),
    (37, "experimento_37_linea_roja.py", "re_eval_exp037_linea_roja.py", cands_37),
    (38, "experimento_38_hex_colores_poema.py", "re_eval_exp038_hex_colores_poema.py", cands_38),
    (39, "experimento_39_conejo_subgrid_15px.py", "re_eval_exp039_conejo_subgrid_15px.py", cands_39),
    (40, "experimento_40_clave_conejo_dbbi_faed.py", "re_eval_exp040_clave_conejo_dbbi_faed.py", cands_40),
    (41, "experimento_41_permutacion_frecuencias_dbbi_faed.py", "re_eval_exp041_permutacion_frecuencias_dbbi_faed.py", cands_41),
    (42, "experimento_42_duality_amigo_conjeturas.py", "re_eval_exp042_duality_amigo_conjeturas.py", cands_42),
    (43, "experimento_43_firsthint_anstoo_thispassword.py", "re_eval_exp043_firsthint_anstoo_thispassword.py", cands_43),
    (44, "experimento_44_matrix_alice_mrrobot_salvation.py", "re_eval_exp044_matrix_alice_mrrobot_salvation.py", cands_44),
    (45, "experimento_45_masterhint_taunts_giveaway.py", "re_eval_exp045_masterhint_taunts_giveaway.py", cands_45),
]

for exp_id, orig_fn, target_fn, cand_code in EXPERIMENTS:
    script_content = (
        HEADER_TEMPLATE.format(exp_id=exp_id, orig_filename=orig_fn)
        + cand_code
        + EVAL_LOOP_TEMPLATE.format(exp_id=exp_id, orig_filename=orig_fn)
    )
    target_path = SCRATCH / target_fn
    target_path.write_text(script_content, encoding="utf-8")
    print(f"[+] Generado script: {target_fn}")

print("\n[+] Batería de scripts Exp 36 a Exp 45 generada exitosamente.")
