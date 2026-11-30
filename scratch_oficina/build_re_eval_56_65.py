# -*- coding: utf-8 -*-
"""
Generador de scripts de re-evaluación saneada para Exp 56 a Exp 65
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

# --- EXP 56 ---
cands_56 = '''
dates = [
    "11sep2001", "11sep01", "11september2001", "11-sep-2001", "11-09-2001", "11/09/2001",
    "09-11-2001", "09/11/2001", "2001-09-11", "20010911", "11092001", "09112001",
    "11 sep 2001", "11 september 2001", "sep 11 2001", "september 11 2001",
    "11SEP2001", "11SEP01", "11SEPTEMBER2001", "11-SEP-2001",
]
for d in dates:
    candidatos_exp56.add(d)
    candidatos_exp56.add(f"neo{d}")
    candidatos_exp56.add(f"passport{d}")
    candidatos_exp56.add(f"neopassport{d}")

for gsmg in ["globallysupportingmygeneration", "Globally Supporting My Generation", "globally-supporting-my-generation"]:
    candidatos_exp56.add(gsmg)

for h in ["half and better half", "halfandbetterhalf", "better half", "betterhalf", "the better half", "theprivatekeysbelongtohalfandbetterhalf"]:
    candidatos_exp56.add(h)
'''

# --- EXP 57 ---
cands_57 = '''
names = ["lucy", "Lucy", "LUCY", "lucia", "loes", "luus", "luz", "lucie", "7ucy", "17ucy", "17ucy1"]
nouns = ["better half", "betterhalf", "wederhelft", "half and better half", "cosmic duality", "yinyang", "liefde"]
creators = ["jrk", "bgrt", "jrk bgrt", "sowut", "gsmg", "1gsmg1"]

for n in names:
    candidatos_exp57.add(n)
    for w in nouns:
        candidatos_exp57.add(f"{n} {w}")
        candidatos_exp57.add(f"{w} {n}")
        candidatos_exp57.add(f"{n}{w}")
    for c in creators:
        candidatos_exp57.add(f"{c} {n}")
        candidatos_exp57.add(f"{n} {c}")
        candidatos_exp57.add(f"{c} and {n}")
'''

# --- EXP 58 ---
cands_58 = '''
p0_ans = ["theseedisplanted", "gsmg.io/theseedisplanted", "the seed is planted"]
p1_ans = ["theflowerblossomsthroughwhatseemstobeaconcretesurface", "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"]
p2_ans = ["causality", "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf"]
p3_ans = ["jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple", "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"]

soup_tokens = ["anstoo", "ans too", "ans_too", "ans2", "ourfirsthintisyourlastcommand", "thispassword", "enter"]

for p in p0_ans + p1_ans + p2_ans + p3_ans + soup_tokens:
    candidatos_exp58.add(p)

for s in ["anstoo", "ans too"]:
    for b in p0_ans + p1_ans + p2_ans + soup_tokens:
        candidatos_exp58.add(f"{s}{b}")
        candidatos_exp58.add(f"{b}{s}")
'''

# --- EXP 59 ---
cands_59 = '''
words = [
    "anstoo", "ans too", "answer too", "answer2", "ans to 0", "ansto0", "ans to 1", "ans to 2",
    "our first hint is your last command", "ourfirsthintisyourlastcommand",
    "thispassword", "this password", "enter", "matrixsumlist", "lastwordsbeforearchichoice",
    "theseedisplanted", "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality", "jacquefresco", "thematrixhasyou",
]
for w in words:
    candidatos_exp59.add(w)

for c1 in ["ourfirsthintisyourlastcommand", "thispassword"]:
    for c2 in ["anstoo", "enter", "matrixsumlist"]:
        candidatos_exp59.add(f"{c1}{c2}")
        candidatos_exp59.add(f"{c2}{c1}")
        candidatos_exp59.add(f"{c1} {c2}")
'''

# --- EXP 60 ---
cands_60 = '''
dutch_h = ["aanstoot", "aanstootnemen", "steendesaanstoots", "steen des aanstoots", "struikelblok", "salvation", "verlossing", "genade"]
p0_h = ["theseedisplanted", "the seed is planted", "theseedisplanted enter", "theseedisplantedenter"]
p2_h = ["causality", "causality enter", "causalityenter", "theseedisplanted causality"]
combo_h = ["openssl", "sha256 theseedisplanted", "sha256 causality", "sha256(theseedisplanted)"]

for h in dutch_h + p0_h + p2_h + combo_h:
    candidatos_exp60.add(h)
    candidatos_exp60.add(h.upper())
'''

# --- EXP 61 ---
cands_61 = '''
commands = ["openssl enc -aes-256-cbc", "openssl", "sha256", "shabef", "decrypt", "echo"]
hints = ["ourfirsthintisyourlastcommand", "Roses are White but often Red", "yellowhasanumberandsodoesblue"]
for c in commands:
    for h in hints:
        candidatos_exp61.add(f"{c} {h}")
        candidatos_exp61.add(f"{h} {c}")
        candidatos_exp61.add(f"{c}{h}")
'''

# --- EXP 62 ---
cands_62 = '''
dec_lastwords = "174161018595377387932283725836301293648834223172419022725145445"
dec_thispass = "36026487402470099740341006948"
candidatos_exp62.add(dec_lastwords)
candidatos_exp62.add(dec_thispass)
candidatos_exp62.add(dec_lastwords + dec_thispass)
candidatos_exp62.add(dec_thispass + dec_lastwords)

raw_lastwords = "agdafaoaheiecggchgicbbhcgbehcfoabicfdhhcdbbcagbdaiobbgbeadedde"
raw_thispass = "cfobfdhgdobdgooigdocdaofidh"
candidatos_exp62.add(raw_lastwords)
candidatos_exp62.add(raw_thispass)

matrix_terms = [
    "trinity", "Trinity", "follow the white rabbit", "followthewhiterabbit",
    "white rabbit", "whiterabbit", "the white rabbit", "the matrix has you", "thematrixhasyou"
]
for mt in matrix_terms:
    candidatos_exp62.add(mt)
'''

# --- EXP 63 ---
cands_63 = '''
phrases = [
    "purple pill", "purplepill", "the purple pill", "purple", "paarse pil",
    "lucy in the sky with diamonds", "lucyintheskywithdiamonds", "lucy in the sky", "lsd", "LSD",
    "white rabbit", "whiterabbit", "feed your head", "feedyourhead", "go ask alice",
    "red pill blue pill", "red and blue", "redblue",
    "lucy and the white rabbit", "lucy and rabbit", "cosmic duality", "cosmicduality", "duality"
]
for p in phrases:
    candidatos_exp63.add(p)
    candidatos_exp63.add(p.lower())
    candidatos_exp63.add(p.upper())
'''

# --- EXP 64 ---
cands_64 = '''
psychedelic_keys = [
    "kaleidoscope eyes", "kaleidoscopeeyes", "kaleidoscope",
    "girl with kaleidoscope eyes", "tangerine trees", "marmalade skies",
    "lucy in the sky with diamonds", "lucy in the sky",
    "feed your head", "feedyourhead", "remember what the dormouse said", "go ask alice",
    "purple pill", "purplepill", "candy flipping",
    "jorik and lucy", "jrk and lucy", "lucy and jorik", "half and better half"
]
for pk in psychedelic_keys:
    candidatos_exp64.add(pk)
    candidatos_exp64.add(pk.lower())
    candidatos_exp64.add(pk.upper())
'''

# --- EXP 65 ---
cands_65 = '''
book_tokens = [
    "0809465167", "0-8094-6516-7", "0809465175", "0-8094-6517-5",
    "9780809465163", "978-0809465163", "9780809465170",
    "cosmic duality", "cosmicduality", "Cosmic Duality",
    "mysteries of the unknown", "mysteriesoftheunknown",
    "time life books", "timelifebooks", "jim hicks", "1991", "144",
    "cosmic duality 1991", "cosmic duality 0809465167", "time life cosmic duality"
]
for bt in book_tokens:
    candidatos_exp65.add(bt)
    candidatos_exp65.add(bt.lower())
    candidatos_exp65.add(bt.upper())
'''

EXPERIMENTS = [
    (56, "experimento_56_neo_passport_betterhalf.py", "re_eval_exp056_neo_passport_betterhalf.py", cands_56),
    (57, "experimento_57_lucy_pareja_salph.py", "re_eval_exp057_lucy_pareja_salph.py", cands_57),
    (58, "experimento_58_anstoo_doble_shabef.py", "re_eval_exp058_anstoo_doble_shabef.py", cands_58),
    (59, "experimento_59_retest_con_b64decode.py", "re_eval_exp059_retest_con_b64decode.py", cands_59),
    (60, "experimento_60_analisis_profundo_anstoo.py", "re_eval_exp060_analisis_profundo_anstoo.py", cands_60),
    (61, "experimento_61_combinaciones_firsthint_lastcmd.py", "re_eval_exp061_combinaciones_firsthint_lastcmd.py", cands_61),
    (62, "experimento_62_trinity_thispassword_numeros.py", "re_eval_exp062_trinity_thispassword_numeros.py", cands_62),
    (63, "experimento_63_purple_pill_lucy_psychedelic.py", "re_eval_exp063_purple_pill_lucy_psychedelic.py", cands_63),
    (64, "experimento_64_psicodelia_y_receta_cosmic.py", "re_eval_exp064_psicodelia_y_receta_cosmic.py", cands_64),
    (65, "experimento_65_cosmic_duality_book_isbn.py", "re_eval_exp065_cosmic_duality_book_isbn.py", cands_65),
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

print("\n[+] Batería de scripts Exp 56 a Exp 65 generada exitosamente.")
