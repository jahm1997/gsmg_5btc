"""
test_exp446_movimiento2_dbbi_faed.py
Movimiento 2: Análisis Estructural y Oracular de Bloque 0 (dbbi, matrixsumlist, faed)
Bajo la disciplina de /strict-compliance.
"""

import os
import sys
import json
import base64
import hashlib
from collections import Counter

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# Cargar Sopa SalPhaseIon
with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8") as f:
    sopa = f.read().strip()

parts = sopa.split('z')
sec0 = parts[0]

import re
m = re.search(r'([ab]{104})', sec0)
start, end = m.span()
dbbi = sec0[:start]
abba1 = sec0[start:end]
faed = sec0[end:]

print(f"dbbi len: {len(dbbi)}: {dbbi[:20]}...")
print(f"abba1 len: {len(abba1)} (matrixsumlist binary)")
print(f"faed len: {len(faed)}: {faed[:20]}...")

# 28 sumas Genesis
r_sums = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
c_sums = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
all_sums = r_sums + c_sums

# Mapeos
bifid_map = {'d':'0','b':'1','i':'2','f':'3','h':'4','c':'5','e':'6','g':'7','a':'8','k':'9'}
a1z9_map = {c: str(ord(c) - ord('a') + 1) for c in 'abcdefghi'}

PRIMOS_91 = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89}

candidatos_claves = []

def agregar_candidato(desc: str, b: bytes):
    if b and len(b) > 0:
        candidatos_claves.append((desc, b))
        # También versión SHA-256
        candidatos_claves.append((desc + "_sha256", hashlib.sha256(b).digest()))
        candidatos_claves.append((desc + "_sha256_hex", hashlib.sha256(b).hexdigest().encode()))

# 1. dbbi directo en base 9
for name, m_dict in [("bifid", bifid_map), ("a1z9", a1z9_map)]:
    try:
        d_str = "".join(m_dict.get(c, '0') for c in dbbi)
        # Base 9
        val9 = int(d_str, 9)
        hex9 = hex(val9)[2:]
        if len(hex9) % 2 != 0: hex9 = '0' + hex9
        agregar_candidato(f"dbbi_{name}_base9", bytes.fromhex(hex9))
        
        # Base 10
        val10 = int(d_str, 10)
        hex10 = hex(val10)[2:]
        if len(hex10) % 2 != 0: hex10 = '0' + hex10
        agregar_candidato(f"dbbi_{name}_base10", bytes.fromhex(hex10))
    except Exception as e:
        pass

# 2. dbbi con Zero-Out en b y e según primos
for zero_target in ['b', 'e', 'be']:
    for name, m_dict in [("bifid", bifid_map), ("a1z9", a1z9_map)]:
        d_list = list(m_dict.get(c, '0') for c in dbbi)
        for i, c in enumerate(dbbi):
            if c in zero_target and (i + 1) in PRIMOS_91:
                d_list[i] = '0'
        d_str = "".join(d_list)
        try:
            val10 = int(d_str, 10)
            hex10 = hex(val10)[2:]
            if len(hex10) % 2 != 0: hex10 = '0' + hex10
            agregar_candidato(f"dbbi_zero_{zero_target}_{name}_base10", bytes.fromhex(hex10))
        except Exception:
            pass

# 3. dbbi modulado por matrixsumlist (28 sumas)
for op_name, op in [("sub", lambda a, b: (a - b) % 10), ("add", lambda a, b: (a + b) % 10)]:
    for name, m_dict in [("bifid", bifid_map), ("a1z9", a1z9_map)]:
        digits = [int(m_dict.get(c, '0')) for c in dbbi]
        mod_digits = "".join(str(op(digits[i], all_sums[i % len(all_sums)])) for i in range(len(digits)))
        try:
            val10 = int(mod_digits, 10)
            hex10 = hex(val10)[2:]
            if len(hex10) % 2 != 0: hex10 = '0' + hex10
            agregar_candidato(f"dbbi_{op_name}_msl_{name}_base10", bytes.fromhex(hex10))
        except Exception:
            pass

# 4. Concatenaciones de 4 tokens oficiales de la pista de 2023:
# yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + yinyang
t_msl = "matrixsumlist"
t_lw = "lastwordsbeforearchichoice"
cands_ybp = ["yellowblueprimes", "4582", "8245", "479485", "915", "159", "2476", "51923711131723"]
cands_yy = ["yinyang", "yin yang", "salvation", "salphaseion", "forhereevensoviet", "cosmicduality"]

for ybp in cands_ybp:
    for yy in cands_yy:
        for sep in ["", " "]:
            phrase = f"{ybp}{sep}{t_msl}{sep}{t_lw}{sep}{yy}"
            agregar_candidato(f"recipe_4tok_{ybp}_{yy}_{'sp' if sep else 'nosp'}", phrase.encode())

print(f"\nTotal candidatos generados: {len(candidatos_claves)}")

# Cargar oráculos
with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "rb") as f:
    ct_salph = base64.b64decode(f.read().strip())

with open(os.path.join(BASE_DIR, "ct_p32_trailing.txt"), "rb") as f:
    ct_p32 = base64.b64decode(f.read().strip())

with open(os.path.join(BASE_DIR, "ct_cosmic.txt"), "rb") as f:
    ct_cosmic = base64.b64decode(f.read().strip())

hits = []

for desc, key_bytes in candidatos_claves:
    for md in ["sha256", "md5"]:
        # Probar en ct_salphaseion
        r_salph = gsmg_oracle.evaluar_candidato_aes(ct_salph, key_bytes, md=md)
        if r_salph:
            hits.append(("salph", f"{desc} [{md}]", r_salph))
        
        # Probar en ct_p32_trailing
        r_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, key_bytes, md=md)
        if r_p32:
            hits.append(("p32", f"{desc} [{md}]", r_p32))
            
        # Probar en ct_cosmic
        r_cosmic = gsmg_oracle.evaluar_candidato_aes(ct_cosmic, key_bytes, md=md)
        if r_cosmic:
            hits.append(("cosmic", f"{desc} [{md}]", r_cosmic))

print("\n=== RESULTADOS ORACULARES ===")
print(f"Total pruebas: {len(candidatos_claves) * 3 * 2}")
print(f"Total HITS: {len(hits)}")

if hits:
    for target, desc, res in hits:
        print(f"\n[!] HIT EN {target}: {desc}")
        print(f"    Detalle: {res}")
else:
    print("Cero falsos positivos. Todas las combinaciones de Bloque 0 evaluadas dieron padding fail o entropia aleatoria.")
