# -*- coding: utf-8 -*-
"""
Generador de scripts de re-evaluación saneada para Exp 46 a Exp 55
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

# --- EXP 46 ---
cands_46 = '''
terms = [
    "wederhelft", "mijn wederhelft", "de wederhelft", "mijnwederhelft", "dewederhelft",
    "echtpaar", "het echtpaar", "hetechtpaar", "huwelijk", "het huwelijk", "hethuwelijk",
    "echtgenoten", "man en vrouw", "manenvrouw", "twee mensen", "tweemensen",
    "twee personen", "tweepersonen", "levenspartner", "levensgezellen",
    "geliefden", "twee geliefden", "liefde", "partners", "samen",
    "vrienden en familie", "vriendenenfamilie", "vrienden en familie samen",
    "two people", "two persons", "twopeople", "twopersons",
    "two lovers", "twolovers", "husband and wife", "husbandandwife",
    "man and woman", "manandwoman", "soulmates", "soulmate", "twinflames", "twinflame",
    "good and evil", "goodandevil", "light and dark", "lightanddark",
    "light and darkness", "lightanddarkness", "order and chaos", "orderandchaos",
    "youwon", "you won", "you_won", "youhavewon", "you have won",
    "congratulations", "congratulationsyouwon", "you won the prize",
    "youwon5btc", "you won 5 btc", "you won 5btc",
    "youwonyinyang", "yinyangyouwon", "youwonyingyang", "yingyangyouwon",
    "5af66b768ee23e64df1f8bd4e311991d668e82b13ac8a296d2c1e1e9eecd67cc535f827f",
    "176710169193941859043603872618628093455342085543111435344107863664181843238363068334719",
    "170520071eb8b8607c53da7f38003d57deaf5611cea957561d8ffac91c229b7342130a0f7fc4",
    "2930788051597948813151005627605335523543223763213665159960275393687005187105147621758435268",
    "11",
]
for t in terms:
    candidatos_exp46.add(t)
    candidatos_exp46.add(t.upper())
    candidatos_exp46.add(t.title())
'''

# --- EXP 47 ---
cands_47 = '''
prime_121 = "bbbbbgaehgbhhfffccecebiagfbhgdageghhcfgigagefaaggaeehaccfibacgagiidbighfahehcbehhdfheaffhadchhcfcfhgeggfabfieefaiccbibhhc"
grid = [prime_121[i*11:(i+1)*11] for i in range(11)]
rows = ["".join(r) for r in grid]
cols = ["".join(grid[r][c] for r in range(11)) for c in range(11)]
diag1 = "".join(grid[i][i] for i in range(11))
diag2 = "".join(grid[i][10-i] for i in range(11))
r_sums = [sum(ord(c) - ord('a') + 1 for c in r) for r in rows]
c_sums = [sum(ord(grid[r][c]) - ord('a') + 1 for r in range(11)) for c in range(11)]

candidatos_exp47.add(prime_121)
candidatos_exp47.add(prime_121[::-1])
candidatos_exp47.add("".join(cols))
candidatos_exp47.add(diag1)
candidatos_exp47.add(diag2)
candidatos_exp47.add(diag1 + diag2)
candidatos_exp47.add("".join(str(s) for s in r_sums))
candidatos_exp47.add("".join(str(s) for s in c_sums))
candidatos_exp47.add("".join(str(s) for s in r_sums) + "".join(str(s) for s in c_sums))
'''

# --- EXP 48 ---
cands_48 = '''
rabbits = [
    "black rabbit", "the black rabbit", "blackrabbit", "theblackrabbit",
    "follow the black rabbit", "followtheblackrabbit",
    "black rabbit's nest", "black rabbits nest", "blackrabbitsnest",
    "zwart konijn", "het zwarte konijn", "zwartkonijn", "hetzwartekonijn",
    "volg het zwarte konijn", "volghetzwartekonijn",
    "konijn op zijn kop", "omgekeerd konijn", "omgekeerde konijn",
    "upside down rabbit", "upsidedownrabbit", "inverted rabbit", "invertedrabbit",
    "reverse rabbit", "reverserabbit",
    "white rabbit black rabbit", "whiterabbitblackrabbit",
    "white and black rabbit", "black and white rabbit",
    "wit en zwart konijn", "zwart en wit konijn",
    "rabbit yin yang", "rabbityinyang", "yinyangrabbit",
    "two rabbits", "tworabbits", "twee konijnen", "tweekonijnen",
]

for r in rabbits:
    candidatos_exp48.add(r)
    candidatos_exp48.add(r.upper())
    candidatos_exp48.add(r.title())

dbbi_str = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed_str = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

interleaved = "".join(dbbi_str[i] + faed_str[i] for i in range(len(dbbi_str)))
candidatos_exp48.add(interleaved)
candidatos_exp48.add((dbbi_str + faed_str)[::-1])
candidatos_exp48.add(dbbi_str[::-1] + faed_str[::-1])
'''

# --- EXP 49 ---
cands_49 = '''
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"
inv_dbbi = "".join(chr(ord('a') + (ord('i') - ord(c))) for c in dbbi)
inv_faed = "".join(chr(ord('a') + (ord('i') - ord(c))) for c in faed)

candidatos_exp49.add(dbbi + faed)
candidatos_exp49.add(faed + dbbi)
candidatos_exp49.add(inv_dbbi + inv_faed)
candidatos_exp49.add(inv_faed + inv_dbbi)
candidatos_exp49.add(dbbi + inv_faed)
candidatos_exp49.add(inv_dbbi + faed)

for sep in ["", ".", " "]:
    candidatos_exp49.add(sep.join([dbbi, "matrixsumlist", "lastwordsbeforearchichoice", faed]))
    candidatos_exp49.add(sep.join([faed, "matrixsumlist", "lastwordsbeforearchichoice", dbbi]))
'''

# --- EXP 50 ---
cands_50 = '''
addr1 = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
addr2 = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
h1_17 = addr1[:17]
h2_17 = addr1[17:]
vanity = addr1[:6]
tail14_a = addr1[6:20]
tail14_b = addr1[20:]
h1_addr2 = addr2[:17]
h2_addr2 = addr2[17:]

for a in [addr1, addr2, vanity, h1_17, h2_17, tail14_a, tail14_b, h1_addr2, h2_addr2]:
    candidatos_exp50.add(a)
    candidatos_exp50.add(a.lower())
    candidatos_exp50.add(a.upper())

candidatos_exp50.add(h1_17 + h2_17)
candidatos_exp50.add(h2_17 + h1_17)
candidatos_exp50.add(tail14_a + tail14_b)
'''

# --- EXP 51 ---
cands_51 = '''
jrk_names = ["jorik", "jurek", "jerke", "jurk", "jark", "jerek", "jerrik", "jorick", "jurian", "jeroen"]
bgrt_names = [
    "bogaert", "bogaart", "bogaard", "bogart", "bogert", "boomgaert",
    "burgert", "borghart", "borgart", "boogaert", "boogaart"
]

for j in jrk_names:
    for b in bgrt_names:
        candidatos_exp51.add(f"{j} {b}")
        candidatos_exp51.add(f"{j}{b}")
        candidatos_exp51.add(f"{j.title()} {b.title()}")
        candidatos_exp51.add(f"{j.title()}{b.title()}")

for sep in [" ", "", "_", "-"]:
    candidatos_exp51.add(f"jrk{sep}bgrt")
    candidatos_exp51.add(f"Jrk{sep}Bgrt")
    candidatos_exp51.add(f"JRK{sep}BGRT")

for sw in ["sowut", "so wut", "sowhat", "so what"]:
    candidatos_exp51.add(sw)
    candidatos_exp51.add(sw.title())
    candidatos_exp51.add(sw.upper())
'''

# --- EXP 52 ---
cands_52 = '''
addr1 = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
addr2 = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"

cands_raw = [
    f"GSMGIO5BTCPUZZLECHALLENGE{addr2}",
    f"GSMG.IO 5 BTC PUZZLE CHALLENGE {addr2}",
    f"{addr1}{addr2}", f"{addr2}{addr1}",
    f"{addr1} {addr2}", f"{addr2} {addr1}",
    f"{addr1}:{addr2}", f"{addr2}:{addr1}",
    hashlib.sha256(addr1.encode()).hexdigest(),
    hashlib.sha256(addr2.encode()).hexdigest(),
    hashlib.sha256((addr1 + addr2).encode()).hexdigest(),
    "1GSMG1", "1gsmg1", "17ucy1", "17ucy1k9",
    "1GSMG117ucy1", "17ucy11GSMG1",
]
for c in cands_raw:
    candidatos_exp52.add(c)
'''

# --- EXP 53 ---
cands_53 = '''
cands_raw = [
    "e2915a2d28cb813694f3ff37519595d804a1f432",
    "9595", "95", "95_95", "95 95",
    "xor_addresses", "addresses_xor",
]
for c in cands_raw:
    candidatos_exp53.add(c)
    candidatos_exp53.add(c.upper())
'''

# --- EXP 54 ---
cands_54 = '''
addr1 = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
addr2 = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"

candidatos_exp54.add(addr1 + addr2)
candidatos_exp54.add(addr2 + addr1)
for sep in ["", " ", "-", "_", "+", "&", "/", ":", ",", "|"]:
    candidatos_exp54.add(f"{addr1}{sep}{addr2}")
    candidatos_exp54.add(f"{addr2}{sep}{addr1}")

interleave1 = "".join(a + b for a, b in zip(addr1, addr2))
interleave2 = "".join(b + a for a, b in zip(addr1, addr2))
candidatos_exp54.add(interleave1)
candidatos_exp54.add(interleave2)
'''

# --- EXP 55 ---
cands_55 = '''
addr1 = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
addr2 = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"

recipe_tokens = [
    "yellowblueprimes", "matrixsumlist", "lastwordsbeforearchichoice",
    addr1, addr2, "1GSMG1", "17ucy1", "yinyang"
]

for a, b, c, d in itertools.permutations(recipe_tokens[:5], 4):
    for sep in ["", ".", " "]:
        candidatos_exp55.add(sep.join([a, b, c, d]))
'''

EXPERIMENTS = [
    (46, "experimento_46_union_personas_wederhelft_modulo.py", "re_eval_exp046_union_personas_wederhelft_modulo.py", cands_46),
    (47, "experimento_47_matriz_11x11_primos.py", "re_eval_exp047_matriz_11x11_primos.py", cands_47),
    (48, "experimento_48_conejo_invertido_black_rabbit.py", "re_eval_exp048_conejo_invertido_black_rabbit.py", cands_48),
    (49, "experimento_49_combinaciones_dbbi_faed_cosmic.py", "re_eval_exp049_combinaciones_dbbi_faed_cosmic.py", cands_49),
    (50, "experimento_50_address_mitades_14_17.py", "re_eval_exp050_address_mitades_14_17.py", cands_50),
    (51, "experimento_51_jrk_bgrt_nombres_holandeses.py", "re_eval_exp051_jrk_bgrt_nombres_holandeses.py", cands_51),
    (52, "experimento_52_addr1_addr2_halving.py", "re_eval_exp052_addr1_addr2_halving.py", cands_52),
    (53, "experimento_53_xor_addresses_9595.py", "re_eval_exp053_xor_addresses_9595.py", cands_53),
    (54, "experimento_54_combinacion_dos_addresses.py", "re_eval_exp054_combinacion_dos_addresses.py", cands_54),
    (55, "experimento_55_cosmic_recipe_addresses.py", "re_eval_exp055_cosmic_recipe_addresses.py", cands_55),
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

print("\n[+] Batería de scripts Exp 46 a Exp 55 generada exitosamente.")
