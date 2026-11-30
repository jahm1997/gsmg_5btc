# -*- coding: utf-8 -*-
"""
Paso 4.1: Evaluación Criptográfica del Candado Intermedio ct_salphaseion.txt
y la Conexión Taijitu / Factor Diferencial #FEFEFE
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (salph_inner: 80B ciphertext OpenSSL, salt 3ab585348552415d)
  - ct_p32_trailing.txt (p32_trailing: 80B ciphertext OpenSSL, salt b45a5e3d827593ca)
Controles positivos:
  - ct_phase2.txt con "causality" -> OK
  - ct_phase32.txt con "jacquefresco..." -> OK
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
    check_secp256k1_privkey,
    openssl_kdf,
    decrypt_aes_cbc,
    unpad_pkcs7,
    racha_imprimible,
    entropia_shannon
)

# 1. Cargar candados
candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]

# Candados de control positivo
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

# 2. Control Positivo
print("=" * 70)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS")
print("=" * 70)

h_p2 = hashlib.sha256(b"causality").hexdigest().encode()
res_c1 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_c1 is not None, "FALLO CONTROL POSITIVO 1: Phase 2 con sha256('causality')"
print("  [OK] Control Positivo 1 (Phase 2): Detectado correctamente ->", res_c1["tipo"])

key_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
h_p32 = hashlib.sha256(key_p32).hexdigest().encode()
res_c2 = evaluar_candidato_aes(ct_p32_full, h_p32, md="sha256")
assert res_c2 is not None, "FALLO CONTROL POSITIVO 2: Phase 3.2 con sha256(key_p32)"
print("  [OK] Control Positivo 2 (Phase 3.2): Detectado correctamente ->", res_c2["tipo"])
print("  Ambos controles positivos superados con éxito.")

# 3. Construcción Sistemática del Espacio de Claves para Paso 4.1
print("\n" + "=" * 70)
print("2. CONSTRUCCIÓN DE CANDIDATOS PARA PASO 4.1 (YINYANG & SALPHASEION)")
print("=" * 70)

# Componentes Clave:
# A. El Vértice del Taijitu y Puntos Fijos
# Celda única blanca en negro: (4, 13) 0-based / (5, 14) 1-based = 'D'
# Reflejo de #FEFEFE (7, 4): (4, 7) = 'H'
puntos_fijos_fila4 = "HFD"
puntos_fijos_col13 = "EDFE"
vertice_taijitu = "D"
escuadra_fija = "HFDEDFEB"

# B. Identidades y Directivas de la Sopa SalPhaseIon
thispassword = "thispassword"
enter_cmd = "enter"
firsthint_phrase = "ourfirsthintisyourlastcommand"
anstoo = "anstoo"

# C. Pistas del Primer Hint
hint_hash_225 = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
hint_preimage_225 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
hint_hash_decent = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
hint_url_0 = "theseedisplanted"
hint_url_full = "gsmg.io/theseedisplanted"

# D. El Factor Diferencial #FEFEFE
fefefe_hex = "fefefe"
fefefe_dec = "254"
fefefe_idx = "104"
fefefe_roman = "CIV"
fefefe_prime = "163"

# E. Palabras de Salvación y Sentimiento de Fase (Regla C22)
salvation_words = ["salvation", "Salvation", "SALVATION", "salphaseion", "SalPhaseIon", "salphation"]

# Construir lista exhaustiva pero sin basura
raw_candidates = set()

# 1. Familias del Vértice Taijitu (D) y Escuadra Fija con Directivas
for pf in [vertice_taijitu, puntos_fijos_fila4, puntos_fijos_col13, escuadra_fija]:
    for base in [thispassword, enter_cmd, firsthint_phrase, "yinyang", "yingyang", "DESK"]:
        for sep in ["", " ", "_", "\n", ":"]:
            raw_candidates.add(f"{pf}{sep}{base}")
            raw_candidates.add(f"{base}{sep}{pf}")
            raw_candidates.add(f"{pf.lower()}{sep}{base}")
            raw_candidates.add(f"{base}{sep}{pf.lower()}")

# 2. Protocolo Canónico Sopa: thispassword + enter + firsthint / anstoo
hints_pool = [hint_hash_225, hint_preimage_225, hint_hash_decent, hint_url_0, "5ac40783", "89727c59"]
for h in hints_pool:
    for sep in ["\n", "", " ", "_"]:
        raw_candidates.add(f"{thispassword}{sep}{enter_cmd}{sep}{h}")
        raw_candidates.add(f"{h}{sep}{enter_cmd}{sep}{thispassword}")
        raw_candidates.add(f"{thispassword}{sep}{h}")
        raw_candidates.add(f"{h}{sep}{thispassword}")
        raw_candidates.add(f"{firsthint_phrase}{sep}{enter_cmd}{sep}{h}")
        raw_candidates.add(f"{h}{sep}{enter_cmd}")
        raw_candidates.add(f"{h}{sep}{anstoo}")

# 3. Factor Diferencial #FEFEFE y Celda 104
diff_factors = [fefefe_hex, fefefe_hex.upper(), fefefe_dec, fefefe_idx, fefefe_roman, fefefe_prime, "101010", "0xFEFEFE"]
for df in diff_factors:
    for base in [thispassword, enter_cmd, "yinyang", "yingyang", "DESK", "CIV"]:
        for sep in ["", " ", "_", "\n"]:
            raw_candidates.add(f"{df}{sep}{base}")
            raw_candidates.add(f"{base}{sep}{df}")
            raw_candidates.add(f"fefefe{sep}{df}{sep}{base}")

# 4. Palabras de Salvación (Regla C22) cruzadas con protocolos
for sw in salvation_words:
    raw_candidates.add(sw)
    for base in [thispassword, enter_cmd, fefefe_idx, fefefe_roman, "163"]:
        raw_candidates.add(f"{sw}_{base}")
        raw_candidates.add(f"{sw}{base}")
        raw_candidates.add(f"{base}_{sw}")
        raw_candidates.add(f"{sw}\n{base}")

# 5. La pista personal "My close friends / friends and family / Jrk Bgrt / SafeNet"
personal_clues = ["jrk", "jrk bgrt", "jrk_bgrt", "jrkbgrt", "safenet", "SafeNet", "friends", "friendsandfamily", "closefriends"]
for pc in personal_clues:
    raw_candidates.add(pc)
    raw_candidates.add(f"{pc}_{thispassword}")
    raw_candidates.add(f"{thispassword}_{pc}")
    raw_candidates.add(f"{pc}\n{enter_cmd}")

candidatos_lista = sorted(list(raw_candidates))
print(f"Total candidatos únicos generados: {len(candidatos_lista)}")

# 4. Evaluación Determinista sobre ct_salphaseion.txt y ct_p32_trailing.txt
print("\n" + "=" * 70)
print("3. EJECUCIÓN DEL ORÁCULO SOBRE ct_salphaseion.txt Y ct_p32_trailing.txt")
print("=" * 70)

hits_salph = []
hits_p32 = []
total_evals = 0

targets = [
    ("ct_salphaseion.txt", ct_salph, hits_salph),
    ("ct_p32_trailing.txt", ct_p32, hits_p32),
]

for cand in candidatos_lista:
    cand_bytes = cand.encode("utf-8")
    cand_sha = hashlib.sha256(cand_bytes).hexdigest().encode("utf-8")
    
    # Probar como string utf-8 y como hash sha256hex
    variantes_pw = [cand_bytes, cand_sha]
    
    for pw in variantes_pw:
        for md in ["sha256", "md5"]:
            for name, ct_bytes, hit_list in targets:
                total_evals += 1
                res = evaluar_candidato_aes(ct_bytes, pw, md=md)
                if res is not None:
                    hit_info = {
                        "cand": cand,
                        "pw_tipo": "raw" if pw == cand_bytes else "sha256hex",
                        "md": md,
                        "resultado": res
                    }
                    hit_list.append(hit_info)
                    print(f"  🚨 HIT DETECTADO EN {name}: {cand} ({md}) -> {res['tipo']}")

print(f"\nEvaluaciones totales ejecutadas: {total_evals}")
print(f"Hits en ct_salphaseion.txt: {len(hits_salph)}")
print(f"Hits en ct_p32_trailing.txt: {len(hits_p32)}")

# 5. Guardar resultados
output_data = {
    "paso": "4.1",
    "total_candidatos": len(candidatos_lista),
    "total_evaluaciones": total_evals,
    "hits_salphaseion": len(hits_salph),
    "hits_p32": len(hits_p32),
    "muestras_candidatos": candidatos_lista[:20]
}

out_path = BASE_DIR / "paso_4_1_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en: {out_path}")
