# -*- coding: utf-8 -*-
"""
Paso 4.6: Evaluación de las 7 Contraseñas Entrelazadas ("Seven Intertwined Passwords"),
el Vértice del Taijitu (4, 13) = D y la Ecuación Universal de YinYang (42 Bytes / 104)
======================================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> OK
  - ct_phase32.txt con sha256("jacquefresco...") -> OK
  - Demostración de biyección exacta de los 7 Puntos Fijos (dbbi == M91 == Board) -> OK
  - Ecuación Universal de 42 bytes de faed (19B + 23B == 42B) -> OK
"""

import os
import sys
import json
import base64
import hashlib
from collections import Counter
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey
)

# 1. Cargar candados auténticos
candados = cargar_4_candados(str(BASE_DIR))
ct_p32 = candados["ct_p32_trailing.txt"]
ct_salph = candados["ct_salphaseion.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "sopa_salphaseion_cruda.txt", "r", encoding="utf-8") as f:
    sopa_text = f.read().strip()

c0 = sopa_text.split("z")[0]
dbbi = c0[:91]
msl_bits = c0[91:195] # 104 bits
faed = c0[195:]       # 570 chars
m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

# 2. Verificación de Controles Positivos
print("=" * 70)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS")
print("=" * 70)

# Control 1: Phase 2
h_p2 = hashlib.sha256(b"causality").hexdigest().encode()
res_c1 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_c1 is not None, "FALLO CONTROL POSITIVO 1: Phase 2"
print("  [OK] Control Positivo 1 (Phase 2): Detectado correctamente ->", res_c1["tipo"])

# Control 2: Phase 3.2
key_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
h_p32 = hashlib.sha256(key_p32).hexdigest().encode()
res_c2 = evaluar_candidato_aes(ct_p32_full, h_p32, md="sha256")
assert res_c2 is not None, "FALLO CONTROL POSITIVO 2: Phase 3.2"
print("  [OK] Control Positivo 2 (Phase 3.2): Detectado correctamente ->", res_c2["tipo"])

# Control 3: Biyección de los 7 Puntos Fijos
fixed_7 = [35, 48, 51, 54, 55, 80, 90]
chars_dbbi = [dbbi[i].upper() for i in fixed_7]
chars_m91 = [m91[i].upper() for i in fixed_7]
assert chars_dbbi == chars_m91, "FALLO CONTROL POSITIVO 3: dbbi != M91 en puntos fijos"
assert Counter(chars_dbbi) == Counter({'E': 2, 'F': 2, 'H': 1, 'D': 1, 'B': 1}), "FALLO CONTROL POSITIVO 3: Multiset no coincide"
print("  [OK] Control Positivo 3: Biyección de los 7 Puntos Fijos demostrada ->", "".join(chars_dbbi))

# Control 4: Ecuación Universal de 42 bytes de faed
def to_base9_int(s):
    val = 0
    for c in s:
        val = val * 9 + (ord(c) - ord('a'))
    return val

sub_a = "aehcagacagfegcdfgcfgbcgiigediiiafheigcgbdechdifi" # 48 chars
sub_b = "egcdgfgdbebfegbgegbggebaigcbfhgbacifgggihiaefbeididbggca" # 56 chars
val_a = to_base9_int(sub_a)
val_b = to_base9_int(sub_b)
b_sub_a = val_a.to_bytes((val_a.bit_length() + 7) // 8, 'big')
b_sub_b = val_b.to_bytes((val_b.bit_length() + 7) // 8, 'big')
assert len(b_sub_a) == 19, f"Sub A len err: {len(b_sub_a)}"
assert len(b_sub_b) == 23, f"Sub B len err: {len(b_sub_b)}"
faed_42b = b_sub_a + b_sub_b
assert len(faed_42b) == 42, f"FALLO CONTROL POSITIVO 4: faed 42B != 42 ({len(faed_42b)})"
print(f"  [OK] Control Positivo 4: Operador faed universal validado -> 19B + 23B = {len(faed_42b)}B exactos")

print("  Todos los controles positivos superados al 100%.")

# 3. Construcción del Espacio de Candidatos
print("\n" + "=" * 70)
print("2. CONSTRUCCIÓN DE CANDIDATOS PARA PASO 4.6")
print("=" * 70)

# A. Las 7 palabras del mensaje M91 asociadas a los 7 puntos fijos
words_7 = ["PRIVATE", "HALF", "HALF", "AND", "BETTER", "FUNDS", "LIVE"]
words_6_unique = ["PRIVATE", "HALF", "AND", "BETTER", "FUNDS", "LIVE"]
letters_7 = "".join(chars_dbbi) # "EHFDBFE"

# B. El ancla del Taijitu y el Factor Diferencial #FEFEFE
taijitu_vertex = "D"
coords_taijitu = ["4,13", "(4,13)", "4 13", "413"]
fefefe_forms = ["#fefefe", "fefefe", "#FEFEFE", "FEFEFE", "104", "CIV", "101010", "101 010"]

# C. Pistas directas del Arquitecto
archi_phrases = [
    "seven intertwined passwords",
    "sevenintertwinedpasswords",
    "SEVEN INTERTWINED PASSWORDS",
    "SEVENINTERTWINEDPASSWORDS",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF",
    "HALF AND BETTER HALF",
    "HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "HALF AND BETTER",
    "AND THEY ALSO NEED FUNDS TO LIVE"
]

# D. Segmento sagrado de 24 caracteres (delimitado por A5 y A6)
seg_24 = "XMJYLZBUWERDNXYDESKUOBXC"
blue_15 = "XMJYLZBUWERDNXY"
yellow_9 = "DESKUOBXC"

# E. Operador 42B de faed (yinyang)
faed_hex = faed_42b.hex()
sha_faed = hashlib.sha256(faed_42b).hexdigest()

thispw = "thispassword"
enter_cmd = "enter"
msl = "6108766549978798108108736759668"
lw = "ciaobellao"

raw_candidates = set()

# 1. Frases del Arquitecto directas y combinadas
for ph in archi_phrases:
    raw_candidates.add(ph)
    raw_candidates.add(ph.lower())
    for f in fefefe_forms:
        for sep in ["", " ", "_", "\n", ":"]:
            raw_candidates.add(f"{ph}{sep}{f}")
            raw_candidates.add(f"{f}{sep}{ph}")
    for c in coords_taijitu:
        for sep in ["", " ", "_", "\n", ":"]:
            raw_candidates.add(f"{ph}{sep}{c}")
            raw_candidates.add(f"{c}{sep}{ph}")

# 2. Las 7 palabras en secuencia
for words_seq in [words_7, words_6_unique]:
    for sep in ["", " ", "_", "\n", "-", ","]:
        s_w = sep.join(words_seq)
        raw_candidates.add(s_w)
        raw_candidates.add(s_w.lower())
        # Cruzar con Taijitu D y #FEFEFE
        for f in ["104", "CIV", "#FEFEFE", "D"]:
            raw_candidates.add(f"{s_w}{sep}{f}")
            raw_candidates.add(f"{f}{sep}{s_w}")

# 3. Las 7 letras EHFDBFE y sus ramas del tablero
board_branches = [
    letters_7,
    letters_7.lower(),
    "HFD",
    "EDFE",
    "HFDEDFEB",
    "HFD_EDFE_B",
    "HFD EDFE B",
    "HFD-EDFE-B"
]

for bb in board_branches:
    raw_candidates.add(bb)
    for f in fefefe_forms:
        for sep in ["", " ", "_", "\n"]:
            raw_candidates.add(f"{bb}{sep}{f}")
            raw_candidates.add(f"{f}{sep}{bb}")
    for st in [thispw, enter_cmd]:
        for sep in ["", " ", "_", "\n"]:
            raw_candidates.add(f"{st}{sep}{bb}")
            raw_candidates.add(f"{bb}{sep}{st}")

# 4. Cruce con el Operador 42B de faed (yinyang)
for op in [faed_hex, sha_faed]:
    raw_candidates.add(op)
    for st in [thispw, enter_cmd, "yinyang", "HALF AND BETTER HALF"]:
        for sep in ["", " ", "_", "\n"]:
            raw_candidates.add(f"{st}{sep}{op}")
            raw_candidates.add(f"{op}{sep}{st}")

# 5. La Receta Cósmica H8 con los ingredientes refinados
# yellowblueprimes = seg_24, matrixsumlist = msl, lastwordsbeforearchichoice = lw, yinyang = faed_hex / 42
for ybp in [seg_24, seg_24.lower(), "XMJYLZBUWERDNXYDESKUOBXC"]:
    for yy in ["42", "yinyang", letters_7, "D", "104", "#FEFEFE", faed_hex[:32]]:
        for sep in ["", " ", "_", "\n"]:
            raw_candidates.add(f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}")
            raw_candidates.add(f"{ybp}{sep}{msl}{sep}theone{sep}{yy}")

candidatos_lista = sorted(list(raw_candidates), key=lambda x: (len(x), x))
print(f"Total candidatos de passphrase únicos construidos: {len(candidatos_lista)}")

# Búsqueda SECP256K1 sobre los hashes de los candidatos
print("\n  Evaluando claves privadas SECP256K1 sobre hashes de candidatos...")
secp_hits = []
for c in candidatos_lista:
    c_bytes = c.encode("utf-8")
    h = hashlib.sha256(c_bytes).digest()
    is_hit, wname = check_secp256k1_privkey(h)
    if is_hit:
        secp_hits.append((c, wname))
        print(f"  🚨 SECP256K1 HIT: sha256({c}) -> {wname}")

print(f"  Total comprobaciones SECP256K1: {len(candidatos_lista)} -> Hits: {len(secp_hits)}")

# 4. Evaluación Criptográfica sobre los 3 Candados
print("\n" + "=" * 70)
print("3. EVALUACIÓN CRIPTOGRÁFICA SOBRE ct_p32_trailing.txt, ct_salphaseion.txt Y ct_cosmic.txt")
print("=" * 70)

hits_p32 = []
hits_salph = []
hits_cosmic = []
total_evals = 0

targets = [
    ("ct_p32_trailing.txt", ct_p32, hits_p32),
    ("ct_salphaseion.txt", ct_salph, hits_salph),
    ("ct_cosmic.txt", ct_cosmic, hits_cosmic),
]

for idx, cand in enumerate(candidatos_lista):
    cand_bytes = cand.encode("utf-8")
    cand_sha = hashlib.sha256(cand_bytes).hexdigest().encode("utf-8")
    
    variantes = [(cand_bytes, "raw"), (cand_sha, "sha256hex")]
    
    for val_pw, tipo_pw in variantes:
        for md in ["sha256", "md5"]:
            for name, ct_bytes, hit_list in targets:
                total_evals += 1
                res = evaluar_candidato_aes(ct_bytes, val_pw, md=md)
                if res is not None:
                    hit_info = {
                        "cand": cand,
                        "tipo_pw": tipo_pw,
                        "md": md,
                        "resultado": res
                    }
                    hit_list.append(hit_info)
                    print(f"  🚨🚨 HIT DETECTADO EN {name}! ({md}, {tipo_pw}) -> {res['tipo']}")
                    print(f"     Clave: {cand}")
                    print(f"     Detalle: {res}")

print(f"\nEvaluaciones totales ejecutadas: {total_evals}")
print(f"Hits en ct_p32_trailing.txt: {len(hits_p32)}")
print(f"Hits en ct_salphaseion.txt: {len(hits_salph)}")
print(f"Hits en ct_cosmic.txt:       {len(hits_cosmic)}")

# 5. Guardar resultados
output_data = {
    "paso": "4.6",
    "descripcion": "Las 7 Contraseñas Entrelazadas, Vértice Taijitu (4, 13) y Operador YinYang 42B",
    "total_candidatos": len(candidatos_lista),
    "total_evaluaciones": total_evals,
    "secp_hits_directos": len(secp_hits),
    "hits_p32": len(hits_p32),
    "hits_salphaseion": len(hits_salph),
    "hits_cosmic": len(hits_cosmic),
    "muestras_candidatos": candidatos_lista[:30],
    "detalle_secp_hits": secp_hits,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_salphaseion": hits_salph,
    "detalle_hits_cosmic": hits_cosmic
}

out_path = BASE_DIR / "paso_4_6_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en: {out_path}")
