# -*- coding: utf-8 -*-
"""
Generador de scripts de re-evaluación saneada para Exp 27 a Exp 35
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

# --- EXP 27 ---
cands_27 = '''
lsb = [86, 126, 120, 124, 127, 25, 10, 83, 125, 126, 87, 82, 111]
msb = [53, 63, 15, 31, 127, 76, 40, 101, 95, 63, 117, 37, 123]
lsb_del = lsb[:4] + lsb[5:]
msb_del = msb[:4] + msb[5:]
lsb_zero = lsb[:4] + [0] + lsb[5:]
msb_zero = msb[:4] + [0] + msb[5:]
lsb_comp = [127 - x for x in lsb]
msb_comp = [127 - x for x in msb]
lsb_comp_del = lsb_comp[:4] + lsb_comp[5:]
msb_comp_del = msb_comp[:4] + msb_comp[5:]

vecs = [
    lsb, msb, lsb_del, msb_del, lsb_zero, msb_zero,
    lsb_comp, msb_comp, lsb_comp_del, msb_comp_del
]

rows_14 = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]

for vec in vecs:
    candidatos_exp27.add(bytes(vec))
    candidatos_exp27.add("".join(map(str, vec)))
    candidatos_exp27.add("".join(f"{x:02x}" for x in vec))
    for r_drop in (4, 7):
        rows_13 = rows_14[:r_drop] + rows_14[r_drop+1:]
        v_plus = [(a + b) for a, b in zip(vec[:13], rows_13)]
        candidatos_exp27.add(bytes(v_plus))
        candidatos_exp27.add("".join(map(str, v_plus)))
'''

# --- EXP 28 ---
cands_28 = '''
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
incase = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
head_21 = "VOZIJBDTIQBRGVEOMZNBC"
full_diff = head_21 + "YOUWON" + tail_64
plus_mod26 = "".join(chr(ord('A') + ((ord(c_d)-ord('a')) + (ord(c_i)-ord('A'))) % 26) for c_d, c_i in zip(dbbi, incase))
rev_diff = "".join(chr(ord('A') + ((ord(c_i)-ord('A')) - (ord(c_d)-ord('a'))) % 26) for c_d, c_i in zip(dbbi, incase))

base_cands = [
    tail_64, tail_64.lower(),
    head_21, head_21.lower(),
    full_diff, full_diff.lower(),
    "YOUWON", "youwon",
    plus_mod26, plus_mod26.lower(),
    rev_diff, rev_diff.lower(),
    "YOUWON" + tail_64, ("YOUWON" + tail_64).lower(),
]
for c in base_cands:
    candidatos_exp28.add(c)
'''

# --- EXP 29 ---
cands_29 = '''
POEM_LINES = [
    "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "itmighthaveshownyouonlyonedoor",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "hushhush",
]

full_poem = "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush."

candidatos_exp29.add(full_poem)
candidatos_exp29.add(full_poem.lower())
candidatos_exp29.add(full_poem.replace(" ", "").replace(".", "").replace(",", "").lower())
candidatos_exp29.add("".join(POEM_LINES))
candidatos_exp29.add(" ".join(POEM_LINES))

for line in POEM_LINES:
    candidatos_exp29.add(line)
    candidatos_exp29.add(line.upper())

prefixes = ["shabef ", "shabef", "", "enter ", "thispassword "]
suffixes = [" shabef anstoo", " anstoo", " shabef", "", " thispassword", " enter"]

for p in ["rosesarewhitebutoftenred", "ourfirsthintisyourlastcommand", "yellowhasanumberandsodoesblue", "hushhush"]:
    for pre in prefixes:
        for suf in suffixes:
            candidatos_exp29.add(f"{pre}{p}{suf}".strip())

# Numeros Yellow vs Blue
# 9 yellow, 15 blue, total 24
candidatos_exp29.add("9 15")
candidatos_exp29.add("915")
candidatos_exp29.add("15 9")
candidatos_exp29.add("159")
candidatos_exp29.add("24")
candidatos_exp29.add("8686159")
candidatos_exp29.add("64") # ancla FEFEFE
candidatos_exp29.add("104")
'''

# --- EXP 30 ---
cands_30 = '''
CHAIN_PASSWORDS = [
    "gsmg.io/theseedisplanted",
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "causality",
    "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf",
    "jacquefresco",
    "giveitjustonesecond",
    "heisenbergsuncertaintyprinciple",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "HASHTHETEXT",
    "hashthetext",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "thispassword",
    "enter",
    "ciaobella",
    "ciaobellao",
]

for cp in CHAIN_PASSWORDS:
    candidatos_exp30.add(cp)
    candidatos_exp30.add(hashlib.sha256(cp.encode()).hexdigest())

# Pares de contraseñas consecutivas
for i in range(len(CHAIN_PASSWORDS)-1):
    c1, c2 = CHAIN_PASSWORDS[i], CHAIN_PASSWORDS[i+1]
    candidatos_exp30.add(c1 + c2)
    candidatos_exp30.add(f"{c1} {c2}")
    candidatos_exp30.add(c2 + c1)
'''

# --- EXP 31 ---
cands_31 = '''
base_words = [
    "Roses are White but often Red.",
    "Roses are White but often Red",
    "rosesarewhitebutoftenred",
    "ourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "yellowhasanumberandsodoesblue",
    "yellow has a number and so does blue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "itmighthaveshownyouonlyonedoor",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "hushhush",
    "hush hush",
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "yinyang",
    "yingyang",
    "salvation",
    "salphaseion",
]

for bw in base_words:
    candidatos_exp31.add(bw)
    h1 = hashlib.sha256(bw.encode()).hexdigest()
    candidatos_exp31.add(h1)
    candidatos_exp31.add(hashlib.sha256(h1.encode()).hexdigest())
    for suf in ["anstoo", " anstoo", "thispassword"]:
        candidatos_exp31.add(f"{bw}{suf}")
        candidatos_exp31.add(f"{h1}{suf}")
        candidatos_exp31.add(hashlib.sha256(f"{bw}{suf}".encode()).hexdigest())
        candidatos_exp31.add(hashlib.sha256(f"{h1}{suf}".encode()).hexdigest())
'''

# --- EXP 32 ---
cands_32 = '''
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

d_digits = [ord(c) - ord("a") + 1 for c in dbbi]
f_digits = [ord(c) - ord("a") + 1 for c in faed]

dbbi_sums = []
for r, c in [(7, 13), (13, 7)]:
    arr = np.array(d_digits).reshape((r, c))
    r_s = "".join(map(str, arr.sum(axis=1)))
    c_s = "".join(map(str, arr.sum(axis=0)))
    dbbi_sums.extend([r_s, c_s, r_s + c_s, c_s + r_s])

faed_sums = []
for r, c in [(19, 30), (30, 19), (6, 95), (95, 6), (15, 38), (38, 15), (10, 57), (57, 10)]:
    arr = np.array(f_digits).reshape((r, c))
    r_s = "".join(map(str, arr.sum(axis=1)))
    c_s = "".join(map(str, arr.sum(axis=0)))
    faed_sums.extend([r_s, c_s, r_s + c_s, c_s + r_s])

for ds in dbbi_sums:
    candidatos_exp32.add(ds)
    for fs in faed_sums[:8]:
        candidatos_exp32.add(f"{ds}{fs}")
        candidatos_exp32.add(f"{ds}matrixsumlistlastwordsbeforearchichoice{fs}")
'''

# --- EXP 33 ---
cands_33 = '''
cands_raw = [
    "8686159", "86 86 15 9", "1598686", "8686", "172",
    "-41,-17", "-41-17", "-41,-17,0", "4117",
    "mrrobot", "mr.robot", "elliotalderson", "fsociety",
    "51522842423", "51.5228,4.2423",
    "theoryofeverything", "42", "theoryofeverything42",
    "yellowblueprimes", "salvation", "salphaseion",
    "thispassword", "anstoo", "shabef",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
]

for cr in cands_raw:
    candidatos_exp33.add(cr)
    candidatos_exp33.add(cr.lower())
    candidatos_exp33.add(cr.upper())
'''

# --- EXP 34 ---
cands_34 = '''
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

d_num = [ord(c) - ord('a') + 1 for c in dbbi]
f_num = [ord(c) - ord('a') + 1 for c in faed]

diff_d = [(d_num[i+1] - d_num[i]) % 9 for i in range(len(d_num)-1)]
diff_f = [(f_num[i+1] - f_num[i]) % 9 for i in range(len(f_num)-1)]

map_0_8 = "oabcdefgh"
str_diff_d = "".join(map_0_8[x] for x in diff_d)
str_diff_f = "".join(map_0_8[x] for x in diff_f)

candidatos_exp34.add(str_diff_d)
candidatos_exp34.add(str_diff_f)
candidatos_exp34.add("".join(map(str, diff_d)))
candidatos_exp34.add("".join(map(str, diff_f)))

trans_field = str.maketrans("abcdefghio", "1234567890")
for s in [str_diff_d, str_diff_f]:
    num_str = s.translate(trans_field)
    if num_str.isdigit():
        val = int(num_str)
        hx = hex(val)[2:]
        if len(hx) % 2: hx = "0" + hx
        try:
            ascii_txt = bytes.fromhex(hx).decode("latin1", errors="ignore")
            candidatos_exp34.add(ascii_txt)
        except Exception:
            pass
'''

# --- EXP 35 ---
cands_35 = '''
human_words = [
    "followthewhiterabbit", "follow_the_white_rabbit", "follow the white rabbit",
    "meganigma", "gsmgmeganigma", "meganigma5btc",
    "betterhalf", "thebetterhalf", "halfandbetterhalf",
    "ciaobella", "ciaobellao", "theone", "ireallyhopeyouretheone",
    "ouroboros", "whiterabbit", "downtherabbithole", "rabbithole",
    "thechoiceisours", "the choice is ours",
    "salvation", "thefeelingofsalvation", "the feeling of salvation",
    "5btc", "gsmg5btc", "gsmg.io", "gsmg",
    "thankyou", "youwon", "congratulations",
    "satoshi", "satoshinakamoto",
]

for hw in human_words:
    candidatos_exp35.add(hw)
    candidatos_exp35.add(hw.lower())
    candidatos_exp35.add(hw.upper())
    candidatos_exp35.add(hw.title())
'''

EXPERIMENTS = [
    (27, "experimento_27_13del_bits.py", "re_eval_exp027_13del_bits.py", cands_27),
    (28, "experimento_28_youwon_64.py", "re_eval_exp028_youwon_64.py", cands_28),
    (29, "experimento_29_salph_inner_nuclear.py", "re_eval_exp029_salph_inner_nuclear.py", cands_29),
    (30, "experimento_30_chain_salph_inner.py", "re_eval_exp030_chain_salph_inner.py", cands_30),
    (31, "experimento_31_two_stage_salph.py", "re_eval_exp031_two_stage_salph.py", cands_31),
    (32, "experimento_32_matrix_sumlist_operator.py", "re_eval_exp032_matrix_sumlist_operator.py", cands_32),
    (33, "experimento_33_oraculos_pequenos.py", "re_eval_exp033_oraculos_pequenos.py", cands_33),
    (34, "experimento_34_diff_mod9_zeros.py", "re_eval_exp034_diff_mod9_zeros.py", cands_34),
    (35, "experimento_35_vision_humana_y_emocional.py", "re_eval_exp035_vision_humana_y_emocional.py", cands_35),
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

print("\n[+] Batería de scripts Exp 27 a Exp 35 generada exitosamente.")
