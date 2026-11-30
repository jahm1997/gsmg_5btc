"""
test_exp453_cosmic_unity_of_opposites.py
Evaluación sistemática de los términos, opuestos y citas del ensayo real
"The Unity of Opposites" (Cosmic Duality, Time-Life 1991) frente a
ct_cosmic.txt y salph_inner bajo gsmg_oracle.py.
"""

import os
import sys
import base64
import hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(os.path.join(BASE_DIR, "ct_cosmic.txt"), "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))
with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))

# Términos exactos extraídos del ensayo "The Unity of Opposites"
unity_terms = [
    "theunityofopposites", "unityofopposites", "unity of opposites",
    "harmonyfromadivideduniverse", "harmony from a divided universe",
    "theeternaldanceofmaleandfemale", "lifeanddeathinanendlesscycle",
    "receptiveandcreative", "creativeandreceptive", "receptive", "creative",
    "passiveandactive", "activeandpassive", "passive", "active",
    "lightanddarkness", "darknessandlight", "maleandfemale", "goodandevil", "lifeanddeath",
    "halfblackandhalfwhite", "half black and half white",
    "seedofitsopposite", "theseedofitsopposite", "embryonicgerm",
    "cosmicbalance", "stateofcosmicbalance",
    "taijitu", "chuangchou", "zhuangzi", "shiva", "linga", "yoni", "yantra",
    "phoenix", "500years", "westandnorth", "eastandsouth",
    "inthebeginninggodcreatedtheheavenandtheearth",
    "lettherebelight", "andtherewaslight",
    "feminitymasculinity", "darknesslight", "nightdaytime", "valleysmountains",
    "yinyang", "yinandyang", "yin and yang", "yingyang",
    "cosmicduality", "cosmic duality"
]

# Combinación con la Receta Cósmica oficial (2023):
# yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + [yinyang_cand]
t_msl = "matrixsumlist"
t_lw = "lastwordsbeforearchichoice"
ybp_list = [
    "yellowblueprimes",
    "4582", "8245", "479485", "479484", "915", "159", "2476",
    "51923711131723", "bbaebhhffccibgfcea", "gebcgcbbiehf"
]

candidatos = {}

def add_cand(desc: str, s: str):
    if not s:
        return
    for v_name, v in [("exact", s), ("lower", s.lower()), ("clean", s.lower().replace(" ", ""))]:
        b = v.encode("utf-8")
        if b not in candidatos:
            candidatos[b] = f"{desc}_{v_name} [raw]"
        h_hex = hashlib.sha256(b).hexdigest().encode("ascii")
        if h_hex not in candidatos:
            candidatos[h_hex] = f"{desc}_{v_name} [sha256_hex]"
        h_dig = hashlib.sha256(b).digest()
        if h_dig not in candidatos:
            candidatos[h_dig] = f"{desc}_{v_name} [sha256_dig]"

# 1. Términos individuales del ensayo
for t in unity_terms:
    add_cand(f"term_{t[:18]}", t)

# 2. Integrados como 4to ingrediente en la Receta Cósmica
for ybp in ybp_list:
    for yy in unity_terms:
        add_cand(f"recipe_{ybp[:6]}_{yy[:12]}", f"{ybp}{t_msl}{t_lw}{yy}")
        add_cand(f"recipe_sp_{ybp[:6]}_{yy[:12]}", f"{ybp} {t_msl} {t_lw} {yy}")

print(f"Total candidatos únicos generados: {len(candidatos)}")

hits = []
total_evals = 0
for key_b, desc in candidatos.items():
    for md in ["sha256", "md5"]:
        for ct_name, ct_raw in [("cosmic", ct_cosmic), ("salph_inner", ct_salph)]:
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_raw, key_b, md=md)
            if res:
                hits.append((ct_name, desc, md, res))

print(f"\n=== RESULTADOS EXP 453 (UNITY OF OPPOSITES) ===")
print(f"Total evaluaciones AES: {total_evals}")
print(f"Total HITS reales: {len(hits)}")
for h in hits:
    print("[!] HIT:", h)

