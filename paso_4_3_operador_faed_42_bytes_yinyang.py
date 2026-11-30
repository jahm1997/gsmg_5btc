# -*- coding: utf-8 -*-
"""
Paso 4.3: Evaluación Criptográfica del Operador de 42 Bytes de faed (Sub A + Sub B en Base 9)
sobre ct_salphaseion.txt y ct_p32_trailing.txt
============================================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (salph_inner: 80B ciphertext OpenSSL, salt 3ab585348552415d)
  - ct_p32_trailing.txt (p32_trailing: 80B ciphertext OpenSSL, salt b45a5e3d827593ca)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> OK
  - ct_phase32.txt con sha256("jacquefresco...") -> OK

Fundamentación Matemática:
- Subcadena A de faed (48 caracteres) en Base 9 -> 149 bits = EXACTAMENTE 19 BYTES.
- Subcadena B de faed (56 caracteres) en Base 9 -> 177 bits = EXACTAMENTE 23 BYTES.
- 19 bytes + 23 bytes = EXACTAMENTE 42 BYTES (La respuesta universal 42, msg #8385 del autor).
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
assert res_c1 is not None, "FALLO CONTROL POSITIVO 1: Phase 2"
print("  [OK] Control Positivo 1 (Phase 2): Detectado correctamente ->", res_c1["tipo"])

key_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
h_p32 = hashlib.sha256(key_p32).hexdigest().encode()
res_c2 = evaluar_candidato_aes(ct_p32_full, h_p32, md="sha256")
assert res_c2 is not None, "FALLO CONTROL POSITIVO 2: Phase 3.2"
print("  [OK] Control Positivo 2 (Phase 3.2): Detectado correctamente ->", res_c2["tipo"])
print("  Ambos controles positivos superados con éxito.")

# 3. Construcción del Operador de 42 Bytes de faed
print("\n" + "=" * 70)
print("2. CONSTRUCCIÓN DE CANDIDATOS PARA PASO 4.3 (EL OPERADOR 42 BYTES)")
print("=" * 70)

sub_a = "aehcagacagfegcdfgcfgbcgiigediiiafheigcgbdechdifi"
sub_b = "egcdgfgdbebfegbgegbggebaigcbfhgbacifgggihiaefbeididbggca"

def to_base9_int(s):
    val = 0
    for ch in s:
        d = ord(ch) - ord('a')
        val = val * 9 + d
    return val

val_a = to_base9_int(sub_a)
val_b = to_base9_int(sub_b)

hex_a = hex(val_a)[2:]
hex_b = hex(val_b)[2:]

if len(hex_a) % 2 != 0: hex_a = "0" + hex_a
if len(hex_b) % 2 != 0: hex_b = "0" + hex_b

bytes_a = bytes.fromhex(hex_a)
bytes_b = bytes.fromhex(hex_b)

assert len(bytes_a) == 19, f"Len A es {len(bytes_a)}"
assert len(bytes_b) == 23, f"Len B es {len(bytes_b)}"
assert len(bytes_a) + len(bytes_b) == 42, f"Total no es 42"

hex_42 = hex_a + hex_b
hex_42_rev = hex_b + hex_a
bytes_42 = bytes_a + bytes_b
bytes_42_rev = bytes_b + bytes_a

# XOR de los primeros 19 bytes
xor_19 = bytes(a ^ b for a, b in zip(bytes_a, bytes_b[:19]))
hex_xor_19 = xor_19.hex()

print(f"Sub A (19B):  {hex_a}")
print(f"Sub B (23B):  {hex_b}")
print(f"42B Hex:      {hex_42}")
print(f"XOR 19B Hex:  {hex_xor_19}")

raw_candidates = set()

# A. Variantes del Operador 42 Bytes
for h in [hex_42, hex_42.upper(), hex_42_rev, hex_42_rev.upper(), hex_a, hex_b, hex_xor_19]:
    raw_candidates.add(h)
    raw_candidates.add(f"0x{h}")

# B. Cruces con las Directivas Canónicas de la Sopa
thispassword = "thispassword"
enter_cmd = "enter"
firsthint_phrase = "ourfirsthintisyourlastcommand"
anstoo = "anstoo"
desks = ["DESK", "CIV", "104", "163"]

soup_tokens = [thispassword, enter_cmd, firsthint_phrase, anstoo]

for h in [hex_42, hex_a, hex_b, hex_xor_19]:
    for st in soup_tokens:
        for sep in ["", " ", "_", "\n", ":"]:
            raw_candidates.add(f"{st}{sep}{h}")
            raw_candidates.add(f"{h}{sep}{st}")
            raw_candidates.add(f"{thispassword}{sep}{enter_cmd}{sep}{h}")
            raw_candidates.add(f"{h}{sep}{enter_cmd}{sep}{thispassword}")
    
    for dk in desks:
        raw_candidates.add(f"{h}_{dk}")
        raw_candidates.add(f"{dk}_{h}")
        raw_candidates.add(f"{thispassword}_{dk}_{h}")

# C. Cruces con las Pistas de Salvación y Sentimiento de Fase (C22)
for sw in ["salvation", "Salvation", "SALVATION", "salphaseion", "yinyang", "yingyang"]:
    for h in [hex_42, hex_a, hex_b]:
        raw_candidates.add(f"{sw}_{h}")
        raw_candidates.add(f"{h}_{sw}")
        raw_candidates.add(f"{sw}\n{h}")

# D. Cruces con los Hashes de la Primera Pista
hints_pool = [
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "theseedisplanted"
]
for hp in hints_pool:
    for h in [hex_42, hex_a, hex_b]:
        raw_candidates.add(f"{hp}_{h}")
        raw_candidates.add(f"{h}_{hp}")
        raw_candidates.add(f"{thispassword}\n{hp}\n{h}")

candidatos_lista = sorted(list(raw_candidates))
print(f"Total candidatos únicos generados: {len(candidatos_lista)}")

# 4. Evaluación Criptográfica
print("\n" + "=" * 70)
print("3. EVALUACIÓN CRIPTOGRÁFICA SOBRE ct_salphaseion.txt Y ct_p32_trailing.txt")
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

# Probar también los bytes crudos (bytes_42, bytes_a, bytes_b, xor_19) directamente como passphrase
print("\n  Evaluando passphrases de bytes binarios crudos...")
for b_cand, label in [(bytes_42, "bytes_42"), (bytes_42_rev, "bytes_42_rev"), (bytes_a, "bytes_a"), (bytes_b, "bytes_b"), (xor_19, "xor_19")]:
    for md in ["sha256", "md5"]:
        for name, ct_bytes, hit_list in targets:
            total_evals += 1
            res = evaluar_candidato_aes(ct_bytes, b_cand, md=md)
            if res is not None:
                hit_info = {
                    "cand": label,
                    "pw_tipo": "raw_binary",
                    "md": md,
                    "resultado": res
                }
                hit_list.append(hit_info)
                print(f"  🚨 HIT DETECTADO EN {name}: {label} ({md}) -> {res['tipo']}")

print(f"\nEvaluaciones totales ejecutadas: {total_evals}")
print(f"Hits en ct_salphaseion.txt: {len(hits_salph)}")
print(f"Hits en ct_p32_trailing.txt: {len(hits_p32)}")

# 5. Guardar resultados
output_data = {
    "paso": "4.3",
    "total_candidatos": len(candidatos_lista),
    "total_evaluaciones": total_evals,
    "hits_salphaseion": len(hits_salph),
    "hits_p32": len(hits_p32),
    "hex_42": hex_42,
    "hex_a_19b": hex_a,
    "hex_b_23b": hex_b,
    "hex_xor_19b": hex_xor_19,
    "muestras_candidatos": candidatos_lista[:25]
}

out_path = BASE_DIR / "paso_4_3_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en: {out_path}")
