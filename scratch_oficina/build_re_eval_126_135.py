# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 126 al 135
GSMG 5 BTC Challenge - Cumplimiento Estricto (/strict-compliance)

Protocolo:
- Oráculo dual: OpenSSL EVP KDF sha256 y md5.
- Candados activos: ct_p32_trailing.txt, ct_salphaseion.txt, ct_cosmic.txt.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas de texto continuo >= 20 (sin filtros destructivos de ratio).
- Control positivo previo validado 100%.
- Cada experimento se guarda individualmente en respuestas_re_evaluacion/exp_XXX_results.json.
"""

import sys, os, hashlib, base64, re, json, itertools, math, string
from pathlib import Path
from collections import Counter
import numpy as np

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

# 1. Controles Positivos Obligatorios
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

respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)
positive_bitacora_path = BASE_DIR / "positive_bitacora.md"

def registrar_positivo_en_bitacora(hit_info):
    linea = f"\n\n### 🔥 HIT SECP256K1 CONFIRMADO - {hit_info.get('candado')}\n"
    linea += f"- **Candidato:** `{hit_info.get('candidato')}`\n"
    linea += f"- **Variante:** `{hit_info.get('variante')}` | **KDF:** `{hit_info.get('md')}`\n"
    linea += f"- **Detalle:** `{json.dumps(hit_info.get('detalle', {}), ensure_ascii=False)}`\n"
    with open(positive_bitacora_path, "a", encoding="utf-8") as f:
        f.write(linea)
    print(f"🚨🚨🚨 POSITIVO REGISTRADO EN BITÁCORA: {positive_bitacora_path} 🚨🚨🚨")

def ejecutar_evaluacion(exp_id, script_name, raw_cands):
    out_file = respuestas_dir / f"exp_{exp_id:03d}_results.json"
    if out_file.exists():
        print(f"[=] Exp {exp_id:03d} ya existe. Omitiendo re-evaluación redundante.")
        return json.loads(out_file.read_text(encoding="utf-8"))
        
    cands_set = set()
    for c in raw_cands:
        if isinstance(c, bytes):
            cands_set.add(c)
        elif isinstance(c, str) and c.strip():
            cands_set.add(c.strip())
            
    cands_list = sorted(list(cands_set), key=lambda x: (1, x) if isinstance(x, bytes) else (0, str(x).encode("utf-8", errors="ignore")))
    
    total_evals = 0
    hits_secp = []
    hits_racha = []
    paddings = []
    
    for cand in cands_list:
        if isinstance(cand, bytes):
            b_cand = cand
            cand_repr = cand.hex()[:40]
            variants = [
                ("raw_bytes", b_cand),
                ("sha256_hex", hashlib.sha256(b_cand).hexdigest().encode("ascii")),
                ("sha256_raw", hashlib.sha256(b_cand).digest())
            ]
        else:
            b_cand = cand.encode("utf-8", errors="ignore")
            cand_repr = cand[:40]
            variants = [
                ("crudo", b_cand),
                ("sha256_hex", hashlib.sha256(b_cand).hexdigest().encode("ascii")),
                ("sha256_raw", hashlib.sha256(b_cand).digest())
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
                                "candado": cname, "candidato": cand_repr,
                                "variante": vname, "md": md, "detalle": res
                            }
                            hits_secp.append(hit_info)
                            registrar_positivo_en_bitacora(hit_info)
                        elif racha >= 20:
                            hit_info = {
                                "candado": cname, "candidato": cand_repr,
                                "variante": vname, "md": md, "racha": racha,
                                "texto": res.get("texto_parcial", "")[:80]
                            }
                            hits_racha.append(hit_info)
                            print("✨ [HIT TEXTO RACHA >= 20]:", hit_info)
                        elif pkcs7:
                            paddings.append({
                                "candado": cname, "candidato": cand_repr,
                                "variante": vname, "md": md, "pad_len": res.get("pad_len", 0)
                            })
                            
    data = {
        "exp_id": exp_id,
        "script_original": script_name,
        "total_candidatos": len(cands_list),
        "total_evaluaciones": total_evals,
        "hits_secp256k1": hits_secp,
        "hits_texto_racha": hits_racha,
        "padding_validos": paddings,
        "anomalias": []
    }
    out_file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[+] Exp {exp_id:03d} ({script_name}): {len(cands_list)} cands -> {total_evals} evals -> {len(hits_secp)} SECP hits. Guardado.")
    return data

# Datos compartidos
with open(BASE_DIR / "bloques_salphaseion.json", encoding="utf-8") as f:
    bloques = json.load(f)
abba1 = bloques["abba1"]
dbbi = bloques["dbbi"]
faed = bloques["faed"]

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"

# =========================================================================
# EXPERIMENTO 126: Conejo #FEFEFE Anatomía + Mojibake 3.2 + Tabla DBBI sobre FAED
# =========================================================================
print("\n--- Procesando Experimento 126 ---")
cands_126 = set()

tokens_fefefe = ["fefefe", "#fefefe", "FEFEFE", "254254254", "0xfefefe"]
tokens_coords = ["104", "64", "40", "164", "82", "42", "(7,4)", "(8,5)", "7,4", "8,5", "74", "85"]
tokens_altered_seed = ["BIT HERE REVERSE", "bitherereverse", "POINT TO YIN", "point to yin", "pointtoyin"]

for group in [tokens_fefefe, tokens_coords, tokens_altered_seed]:
    for t in group:
        cands_126.add(t)

for f in ["fefefe", "#fefefe", "FEFEFE"]:
    for c in ["104", "64", "40", "164", "82", "42", "(7,4)", "(8,5)"]:
        cands_126.add(f"{f} {c}")
        cands_126.add(f"{c} {f}")
        cands_126.add(f"{f}:{c}")
        cands_126.add(f"{c}:{f}")
        cands_126.add(f"{f}{c}")
        cands_126.add(f"{c}{f}")
        cands_126.add(f"{f}\n{c}")

for c in list(cands_126):
    cands_126.add(f"thispassword {c}")
    cands_126.add(f"thispassword:{c}")
    cands_126.add(f"thispassword{c}")
    cands_126.add(f"{c}\n")

for f in ["fefefe", "#fefefe", "64", "104", "BIT HERE REVERSE"]:
    for p in ["82", "45", "POINT TO YIN", "point to yin"]:
        cands_126.add(f"{p} {f}")
        cands_126.add(f"{f} {p}")
        cands_126.add(f"{p}:{f}")
        cands_126.add(f"{p}\n{f}")

# Mojibake cp1141 / cp437 / dbbi split 'b'
parts_dbbi = dbbi.split('b')
code_to_letter = {}
for idx, p in enumerate(parts_dbbi):
    let = chr(ord('A') + idx)
    if p:
        code_to_letter[p] = let

# Probar traducir faed con code_to_letter
decoded_faed_tokens = []
i_f = 0
while i_f < len(faed):
    matched = False
    for l_len in (4, 3, 2, 1):
        chunk = faed[i_f:i_f+l_len]
        if chunk in code_to_letter:
            decoded_faed_tokens.append(code_to_letter[chunk])
            i_f += l_len
            matched = True
            break
    if not matched:
        decoded_faed_tokens.append('.')
        i_f += 1
decoded_faed_str = ''.join(decoded_faed_tokens)
cands_126.add(decoded_faed_str)
cands_126.add(decoded_faed_str.replace('.', ''))

ejecutar_evaluacion(126, "experimento_126_conejo_fefefe + mojibake_32 + tabla_dbbi_sobre_faed", cands_126)

# =========================================================================
# EXPERIMENTO 127: Diagonal I Ching + Mojibake Sustitución + Shabef Anstoo Canónica
# =========================================================================
print("\n--- Procesando Experimento 127 ---")
cands_127 = set()

# Respuestas canónicas completas de las fases previas (como anstoo)
canonical_answers = [
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "PHASE31_ANS",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "HALF AND BETTER HALF",
    "BETTER HALF",
    "HALF",
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "CIAOBELLAO",
    "THEONE"
]

first_hints_127 = [
    "theseedisplanted", "the seed is planted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "Roses are White, Violets are Blue.", "Roses are White, Violets are Blue",
    "Go back to the first puzzle piece without further ado.",
    "beware that the rabbits nest may contain a whole lot more",
    "Hush hush.", "hush hush"
]

for ans in canonical_answers:
    cands_127.add(ans)
    cands_127.add(ans + "\n")
    ans_hash = hashlib.sha256(ans.encode('utf-8')).hexdigest()
    cands_127.add(ans_hash)
    for fh in first_hints_127:
        fh_hash = hashlib.sha256(fh.encode('utf-8')).hexdigest()
        for sep in ["", " ", "\n"]:
            cands_127.add(f"{fh}{sep}{ans}")
            cands_127.add(f"{ans}{sep}{fh}")
            cands_127.add(f"{fh_hash}{sep}{ans_hash}")
            cands_127.add(f"{ans_hash}{sep}{fh_hash}")
            cands_127.add(f"{fh_hash}{sep}{ans}")
            cands_127.add(f"{fh}{sep}{ans_hash}")
            cands_127.add(f"thispassword {fh} {ans}")
            cands_127.add(f"{fh} enter {ans}")

ejecutar_evaluacion(127, "experimento_127_diagonal_iching + shabef_anstoo_canonica", cands_127)

# =========================================================================
# EXPERIMENTO 128: Asalto H8 Point to Yin + Bloque 1539 + Detalle 1 Postura Conejo
# =========================================================================
print("\n--- Procesando Experimento 128 ---")
cands_128 = set()

def bit_reverse_byte(b):
    return int('{:08b}'.format(b)[::-1], 2)

base_strings_128 = [
    "pointtoyin", "point to yin", "POINT TO YIN",
    "yin", "YIN", "yang", "YANG", "yinyang", "YINYANG",
    "82", "45", "104", "164", "42", "101010",
    "fefefe", "#fefefe", "FEFEFE",
    "THEMATRIXHASYOU", "thematrixhasyou",
    "rabbit", "RABBIT", "paw", "hole", "burrow", "nest"
]

for s in base_strings_128:
    cands_128.add(s)
    b_raw = s.encode('latin-1', errors='ignore')
    brev = bytes(bit_reverse_byte(b) for b in b_raw)
    cands_128.add(b_raw)
    cands_128.add(brev)
    cands_128.add(brev.hex())
    cands_128.add(hashlib.sha256(brev).hexdigest())

ejecutar_evaluacion(128, "experimento_128_asalto_h8_point_to_yin + bloque_1539 + postura_conejo", cands_128)

# =========================================================================
# EXPERIMENTO 129: Detalle 2 Mirada Madriguera + Ensamblaje Directo Cosmic + Clave 15
# =========================================================================
print("\n--- Procesando Experimento 129 ---")
cands_129 = set()

# Mirada a madriguera (7,12) y primos
ybp_cands_129 = ["23711131723", "0xF73D92", "519", "51923711131723", "92440157660", "BBBYBBBYBBY"]
msl_cands_129 = ["6108766549978798108108736759668", "matrixsumlist"]
lw_cands_129 = ["ciaobella", "theone", "lastwordsbeforearchichoice", "ciaobellao"]

yy_cands_129 = [
    "712", "0x712", "yellow712", "(7,12)", "7,12", "84", "163", "79",
    "madriguera", "burrow", "rabbithole", "hole", "rabbittoyellow",
    "THEMATRIXHASYOU", "thematrixhasyou"
]

for yy in yy_cands_129:
    cands_129.add(yy)
    for ybp in ybp_cands_129[:3]:
        for msl in msl_cands_129[:1]:
            for lw in lw_cands_129[:2]:
                for sep in ["", " ", "_"]:
                    cands_129.add(f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}")

ejecutar_evaluacion(129, "experimento_129_detalle2_mirada_madriguera + ensamblaje_cosmic", cands_129)

# =========================================================================
# EXPERIMENTO 130: Análisis Lucy Friends Note B + Calibrar Columnas + Direcciones Bitcoin
# =========================================================================
print("\n--- Procesando Experimento 130 ---")
cands_130 = set()

btc_addresses = [
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "1GSMG1", "17ucy1", "HALF", "LUCY", "half", "lucy",
    "betterhalf", "BETTERHALF", "better half", "BETTER HALF"
]
friends_noteb = [
    "lucy", "friends", "lucyandfriends", "lucy and friends",
    "noteB", "noteb", "493", "247", "si", "B"
]
for a in btc_addresses:
    cands_130.add(a)
    for f in friends_noteb:
        cands_130.add(f"{a}{f}")
        cands_130.add(f"{a} {f}")
        cands_130.add(f"{f}{a}")

for f in friends_noteb:
    cands_130.add(f)

ejecutar_evaluacion(130, "experimento_130_analisis_lucy_friends_noteb + direcciones_btc", cands_130)

# =========================================================================
# EXPERIMENTO 131: 15 Incógnitas + Arquitecto Clave 15 + Ensamblaje SalPhaseIon
# =========================================================================
print("\n--- Procesando Experimento 131 ---")
cands_131 = set()

clave15_candidates = [
    "THEMATRIXHASYOU", "thematrixhasyou",
    "IAMTHEARCHITECT", "iamthearchitect",
    "CAUSALITYISKING", "WAKEUPNEOTHEONE",
    "FOLLOWTHERABBIT", "FOLLOWWHITEBUNN",
    "THEREISNOSPOONN", "CHOICEISANILLUS",
    "THISPASSWORDENT", "ENTERTHISPASSWO",
    "SHABEFOURFIRSTH", "YOURLASTCOMMAND",
    "OURFIRSTHINTISY", "ANSTOOSHABEFOUR"
]
for c15 in clave15_candidates:
    cands_131.add(c15)
    cands_131.add(c15.lower())
    cands_131.add(c15.upper())

salph_assembly = [
    "shabefourfirsthintisyourlastcommand",
    "ourfirsthintisyourlastcommand",
    "shabefanstoo", "anstoo", "enter",
    "thispassword", "lastwordsbeforearchichoice"
]
for sa in salph_assembly:
    cands_131.add(sa)

ejecutar_evaluacion(131, "experimento_131_arquitecto_clave15 + ensamblaje_salph", cands_131)

# =========================================================================
# EXPERIMENTO 132: Deconstrucción Shabef Anstoo + HashTheText FirstHint Anstoo + Vigenère 15
# =========================================================================
print("\n--- Procesando Experimento 132 ---")
cands_132 = set()

hints_132 = [
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "Roses are White, Violets are Blue. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush.",
    "Roses are White, Violets are Blue.",
    "beware that the rabbits nest may contain a whole lot more",
    "Hush hush.", "hush hush"
]
anstoo_132 = [
    "causality", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "HALF AND BETTER HALF", "THEMATRIXHASYOU", "CIAOBELLAO"
]

for h in hints_132:
    for a in anstoo_132:
        cands_132.add(f"{h}{a}")
        cands_132.add(f"{h} {a}")
        cands_132.add(f"{a}{h}")
        # sha256
        cands_132.add(hashlib.sha256(f"{h}{a}".encode('utf-8')).hexdigest())
        cands_132.add(hashlib.sha256(f"{h} {a}".encode('utf-8')).hexdigest())
        cands_132.add(hashlib.sha256(f"{h}".encode('utf-8')).hexdigest() + hashlib.sha256(f"{a}".encode('utf-8')).hexdigest())

ejecutar_evaluacion(132, "experimento_132_hashthetext_firsthint_anstoo + vigenere_15", cands_132)

# =========================================================================
# EXPERIMENTO 133: Diccionario + Operación Puente Génesis 163 + Patrón SHA256 Soup Tokens
# =========================================================================
print("\n--- Procesando Experimento 133 ---")
cands_133 = set()

bridge_cands = [
    "163", "79", "84", "phi196", "totient84", "genesis163", "bridge163",
    "seedispla", "eseeedispla", "32b9b2b2b234b9b83630",
    "79163", "16379", "79 163", "163 79"
]
for bc in bridge_cands:
    cands_133.add(bc)

tokens_soup = [dbbi, abba1, faed, "lastwordsbeforearchichoice", "thispassword", "matrixsumlist"]
for tk in tokens_soup:
    cands_133.add(tk)
    cands_133.add(hashlib.sha256(tk.encode('utf-8')).hexdigest())
    cands_133.add(hashlib.sha256(tk.encode('utf-8')).digest())

ejecutar_evaluacion(133, "experimento_133_puente_genesis_163 + patron_sha256_soup", cands_133)

# =========================================================================
# EXPERIMENTO 134: Hash Sopa + Permutaciones Valores Reales + Shabef FirstHint LastCmd
# =========================================================================
print("\n--- Procesando Experimento 134 ---")
cands_134 = set()

fh_list = [
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "Roses are White, Violets are Blue. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush.",
    "beware that the rabbits nest may contain a whole lot more",
    "Hush hush.", "hush hush"
]
lc_list = [
    "hashthetext", "HASHTHETEXT", "hash the text",
    "enter", "ENTER", "sha256", "openssl",
    "ciaobellao", "causality", "thematrixhasyou"
]

for fh in fh_list:
    h_fh = hashlib.sha256(fh.encode('utf-8')).hexdigest()
    for lc in lc_list:
        h_lc = hashlib.sha256(lc.encode('utf-8')).hexdigest()
        cands_134.add(f"{h_fh}{h_lc}")
        cands_134.add(f"{h_lc}{h_fh}")
        cands_134.add(f"{h_fh}\n{h_lc}")
        cands_134.add(f"{h_fh} {h_lc}")
        cands_134.add(f"{h_fh}enter{h_lc}")
        cands_134.add(hashlib.sha256(f"{fh}{lc}".encode()).hexdigest())
        cands_134.add(hashlib.sha256(f"{fh} {lc}".encode()).hexdigest())

ejecutar_evaluacion(134, "experimento_134_hash_sopa + shabef_firsthint_lastcmd", cands_134)

# =========================================================================
# EXPERIMENTO 135: Cruz 127 DBBI + Line 1 Salph Inner + Último Comando
# =========================================================================
print("\n--- Procesando Experimento 135 ---")
cands_135 = set()

# Cruz 127 sobre dbbi
rows13 = [dbbi[i*7:(i+1)*7] for i in range(13)]
rows7 = [dbbi[i*13:(i+1)*13] for i in range(7)]
cols13 = [''.join(rows7[r][c] for r in range(7)) for c in range(13)]

vals_r13_msb = [int(''.join('1' if ch in 'bceg' else '0' for ch in r), 2) for r in rows13]
vals_c13_msb = [int(''.join('1' if ch in 'bceg' else '0' for ch in c), 2) for c in cols13]

cands_135.add("".join(str(x) for x in vals_r13_msb))
cands_135.add(",".join(str(x) for x in vals_r13_msb))
cands_135.add(" ".join(str(x) for x in vals_r13_msb))
cands_135.add("".join(str(x) for x in vals_c13_msb))
cands_135.add(",".join(str(x) for x in vals_c13_msb))
cands_135.add(" ".join(str(x) for x in vals_c13_msb))

# Line 1 salph inner & Último comando
line1_cands = [
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "four first hint is your last command",
    "fourfirsthintisyourlastcommand",
    "first hint is your last command",
    "your last command", "yourlastcommand",
    "HASHTHETEXT", "hashthetext", "anstoo", "ans too",
    "thispassword", "this password", "enter", "theone", "ciaobella",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theseedisplanted", "causality", "THEMATRIXHASYOU", "thematrixhasyou",
    "HALFANDBETTERHALF", "halfandbetterhalf",
    "rosesarewhitebutoftenred", "Roses are White but often Red.",
    "yellowhasanumberandsodoesblue", "gobacktothefirstpuzzlepiece",
    "hushhush", "Hush hush."
]
for lc in line1_cands:
    cands_135.add(lc)
    cands_135.add(lc.lower())
    cands_135.add(hashlib.sha256(lc.encode('utf-8')).hexdigest())

ejecutar_evaluacion(135, "experimento_135_cruz_127_dbbi + line1_salph + ultimo_comando", cands_135)

print("\n========================================================")
print("[+] BATCH 126-135 COMPLETADO EXITOSAMENTE AL 100%.")
print("========================================================")
