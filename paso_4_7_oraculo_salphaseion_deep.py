# -*- coding: utf-8 -*-
"""
Paso 4.7: Criptoanálisis Focalizado de SalPhaseIon (ct_salphaseion.txt)
Estructura de 29 Caracteres (cfob ⟷ ourfirsthintisyourlastcommand),
Directiva 'enter' (40 bits abba2), 'anstoo' y el Operador YinYang de 42 Bytes
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> OK
  - ct_phase32.txt con sha256("jacquefresco...") -> OK
  - Isomorfismo de 29 caracteres: len(cfob) == len(ourfirsthintisyourlastcommand) == 29 -> OK
  - Decodificación exacta de abba2 (40 bits a=0, b=1) == b'enter' -> OK
"""

import os
import sys
import json
import base64
import hashlib
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey
)

# 1. Cargar candados
candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "sopa_salphaseion_cruda.txt", "r", encoding="utf-8") as f:
    sopa_text = f.read().strip()

chunks = sopa_text.split("z")
cfob = chunks[2]
hint_29 = "ourfirsthintisyourlastcommand"
abba2 = chunks[4][:40]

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

# Control 3: Isomorfismo de 29 caracteres
assert len(cfob) == 29, f"cfob len err: {len(cfob)}"
assert len(hint_29) == 29, f"hint_29 len err: {len(hint_29)}"
print(f"  [OK] Control Positivo 3: Isomorfismo de 29 caracteres validado (len={len(cfob)})")

# Control 4: Decodificación de abba2 a b'enter'
bits_abba2 = "".join("0" if c == "a" else "1" for c in abba2)
bytes_enter = bytes([int(bits_abba2[i:i+8], 2) for i in range(0, len(bits_abba2), 8)])
assert bytes_enter == b"enter", f"abba2 decode err: {bytes_enter}"
print(f"  [OK] Control Positivo 4: abba2 decodifica exactamente a {bytes_enter}")

print("  Todos los controles positivos superados al 100%.")

# 3. Construcción del Espacio de Candidatos
print("\n" + "=" * 70)
print("2. CONSTRUCCIÓN DE CANDIDATOS PARA PASO 4.7")
print("=" * 70)

# Tokens base
thispw = "thispassword"
enter_cmd = "enter"
first_hint_hash = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
phase1_text = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
phase2_ans_hash = "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
phase2_causality = "causality"
salph_page_hash = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"

# Operador 42B de faed (yinyang)
sub_a = "aehcagacagfegcdfgcfgbcgiigediiiafheigcgbdechdifi"
sub_b = "egcdgfgdbebfegbgegbggebaigcbfhgbacifgggihiaefbeididbggca"
def to_base9_int(s):
    val = 0
    for c in s: val = val * 9 + (ord(c) - ord('a'))
    return val

val_a = to_base9_int(sub_a)
val_b = to_base9_int(sub_b)
b_sub_a = val_a.to_bytes((val_a.bit_length() + 7) // 8, 'big')
b_sub_b = val_b.to_bytes((val_b.bit_length() + 7) // 8, 'big')
faed_42b = b_sub_a + b_sub_b
faed_hex = faed_42b.hex()

# A. Interacciones modulares entre cfob (29) y hint_29 (29)
# Vigenere: (cfob + hint) % 26 y (cfob - hint) % 26
vig_add = []
vig_sub1 = []
vig_sub2 = []
for c_c, c_h in zip(cfob, hint_29):
    v_c = ord(c_c) - ord('a')
    v_h = ord(c_h) - ord('a')
    vig_add.append(chr(ord('a') + ((v_c + v_h) % 26)))
    vig_sub1.append(chr(ord('a') + ((v_c - v_h) % 26)))
    vig_sub2.append(chr(ord('a') + ((v_h - v_c) % 26)))

s_vig_add = "".join(vig_add)
s_vig_sub1 = "".join(vig_sub1)
s_vig_sub2 = "".join(vig_sub2)

# Dígitos de cfob como desplazamiento numérico sobre hint_29
trans_cfob = str.maketrans("abcdefghio", "1234567890")
digits_cfob = cfob.translate(trans_cfob)
shift_num = []
for d, c_h in zip(digits_cfob, hint_29):
    shift_val = int(d)
    v_h = ord(c_h) - ord('a')
    shift_num.append(chr(ord('a') + ((v_h + shift_val) % 26)))
s_shift_num = "".join(shift_num)

raw_candidates = set()

# 1. Candidatos derivados de la interacción de 29 caracteres
for s29 in [cfob, hint_29, s_vig_add, s_vig_sub1, s_vig_sub2, s_shift_num]:
    raw_candidates.add(s29)
    raw_candidates.add(s29.upper())
    for st in [thispw, enter_cmd]:
        for sep in ["", " ", "_", "\n"]:
            raw_candidates.add(f"{st}{sep}{s29}")
            raw_candidates.add(f"{s29}{sep}{st}")

# 2. Candidatos de la instrucción directa de la sopa:
# shabef ourfirsthint is yourlastcommand / enter / anstoo
for fh in [first_hint_hash, phase1_text, "theflowerblossoms", "HASHTHETEXT", "theseedisplanted"]:
    for cmd in [enter_cmd, "ENTER", "enter\n", "\n"]:
        for ans in [phase2_ans_hash, phase2_causality, "anstoo", "ans2", "answer2", "42"]:
            for sep in ["", " ", "_", "\n", ":"]:
                raw_candidates.add(f"{fh}{sep}{cmd}{sep}{ans}")
                raw_candidates.add(f"{fh}{sep}{ans}")
                raw_candidates.add(f"{ans}{sep}{fh}")
                raw_candidates.add(f"{thispw}{sep}{fh}{sep}{cmd}")
                raw_candidates.add(f"{fh}{sep}{thispw}")

# 3. El ancla del Taijitu D (4,13), #FEFEFE (104) y el Sentimiento de Salvación (Salvation)
salvation_terms = [
    "salvation", "Salvation", "SALVATION",
    "salphaseion", "SalPhaseIon", "SALPHASEION",
    "the feeling of the phases name",
    "thefeelingofthephasesname",
    "feeling of the phases name",
    "feelingofthephasesname"
]

for st in salvation_terms:
    raw_candidates.add(st)
    for f in ["104", "CIV", "#FEFEFE", "D", "4,13", "(4,13)"]:
        for sep in ["", " ", "_", "\n", ":"]:
            raw_candidates.add(f"{st}{sep}{f}")
            raw_candidates.add(f"{f}{sep}{st}")
            raw_candidates.add(f"{thispw}{sep}{st}{sep}{f}")
            raw_candidates.add(f"{st}{sep}{enter_cmd}{sep}{f}")

# 4. Cruces con el Operador de 42 Bytes de faed (yinyang)
for op in [faed_hex, faed_hex.upper(), faed_42b.hex()]:
    raw_candidates.add(op)
    for st in [thispw, enter_cmd, "salvation", "yinyang"]:
        for sep in ["", " ", "_", "\n"]:
            raw_candidates.add(f"{st}{sep}{op}")
            raw_candidates.add(f"{op}{sep}{st}")

# 5. La Receta de 7 partes de la Sopa (las 7 contraseñas entrelazadas en SalPhaseIon)
# dbbi_24 (seg_24) + msl + faed_42b + agda (ciaobellao) + cfob (thispassword) + enter
seg_24 = "XMJYLZBUWERDNXYDESKUOBXC"
msl = "6108766549978798108108736759668"
lw = "ciaobellao"

recipe_parts = [seg_24, msl, lw, faed_hex[:32], thispw, enter_cmd]
for sep in ["", " ", "_", "\n"]:
    raw_candidates.add(sep.join(recipe_parts))
    raw_candidates.add(sep.join(recipe_parts).lower())

candidatos_lista = sorted(list(raw_candidates), key=lambda x: (len(x), x))
print(f"Total candidatos de passphrase únicos construidos: {len(candidatos_lista)}")

# Búsqueda SECP256K1 sobre los hashes de candidatos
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
print("3. EVALUACIÓN CRIPTOGRÁFICA SOBRE ct_salphaseion.txt, ct_p32_trailing.txt Y ct_cosmic.txt")
print("=" * 70)

hits_p32 = []
hits_salph = []
hits_cosmic = []
total_evals = 0

targets = [
    ("ct_salphaseion.txt", ct_salph, hits_salph),
    ("ct_p32_trailing.txt", ct_p32, hits_p32),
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
print(f"Hits en ct_salphaseion.txt: {len(hits_salph)}")
print(f"Hits en ct_p32_trailing.txt: {len(hits_p32)}")
print(f"Hits en ct_cosmic.txt:       {len(hits_cosmic)}")

# 5. Guardar resultados
output_data = {
    "paso": "4.7",
    "descripcion": "Criptoanálisis Focalizado de SalPhaseIon: cfob (29) ⟷ hint_29, enter, anstoo y YinYang 42B",
    "total_candidatos": len(candidatos_lista),
    "total_evaluaciones": total_evals,
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salph),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "muestras_candidatos": candidatos_lista[:30],
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salph,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic
}

out_path = BASE_DIR / "paso_4_7_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en: {out_path}")
