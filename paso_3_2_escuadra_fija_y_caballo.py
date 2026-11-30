# -*- coding: utf-8 -*-
"""
Paso 3.2: Evaluación de la Escuadra de los 7 Puntos Fijos y Paseo del Caballo
============================================================================
Matriz 14x14 Unificada:
  - Fila 4: (4, 7)='H', (4, 10)='F', (4, 13)='D' (Paso delta_c = +3 constante!)
  - Columna 13: (2, 13)='E', (4, 13)='D', (8, 13)='F', (12, 13)='E' (Filas 2, 4, 8, 12)
  - Punto Isla: (5, 6)='B'
  - Reflexión celda #FEFEFE: (7, 4)='h' <-> (4, 7)='H'

Candidatos a Evaluar:
  1. Secuencias canónicas de la escuadra:
     - "HFD", "EDFE", "E D F E", "H F D"
     - Cruce en vértice D: "HFDEDFE", "HFD FEED", "HFDDFEE"
     - Con el punto isla B: "HFDBEDFE", "BHFDEDFE", "HFDEDFEB", "BEEFHFD"
  2. Modulación Vigenère / Beaufort de tail_64 con estas claves:
     - tail_64 descifrado con "HFD"
     - tail_64 descifrado con "EDFE"
     - tail_64 descifrado con "HFDEDFE"
     - tail_64 descifrado con "HFDEDFEB"
  3. Derivaciones de clave elíptica secp256k1 y oráculo ct_p32_trailing.txt.
"""

import sys, os, hashlib, json
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))
ct_p32 = candados["ct_p32_trailing.txt"]
ct_salph = candados["ct_salphaseion.txt"]

tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"

# 1. Claves de la escuadra
escuadra_keys = [
    "HFD",
    "EDFE",
    "FEED",
    "B",
    "HFDEDFE",
    "HFDDFEE",
    "HFDFEED",
    "HFDEDFEB",
    "BHFDEDFE",
    "BEEFHFD",
    "HFD FEED B",
    "FEED HFD B",
    "HFDB",
    "EDFEB"
]

def vig_sub(ct, k):
    return "".join(chr(ord('A') + (ord(c) - ord('A') - (ord(k[i % len(k)]) - ord('A'))) % 26) for i, c in enumerate(ct))

def beaufort(ct, k):
    return "".join(chr(ord('A') + (ord(k[i % len(k)]) - ord('A') - (ord(c) - ord('A'))) % 26) for i, c in enumerate(ct))

def calc_ic(s):
    n = len(s)
    if n <= 1: return 0.0
    freqs = {}
    for c in s: freqs[c] = freqs.get(c, 0) + 1
    return sum(f * (f - 1) for f in freqs.values()) / (n * (n - 1))

candidatos_eval = []

# Cadenas directas
for k in escuadra_keys:
    clean_k = k.replace(" ", "")
    candidatos_eval.append((f"key_{clean_k}", clean_k))
    candidatos_eval.append((f"key_{clean_k}_lower", clean_k.lower()))
    
    # Modulación sobre tail_64
    pt_vig = vig_sub(tail_64, clean_k)
    pt_beau = beaufort(tail_64, clean_k)
    
    candidatos_eval.append((f"tail64_vig_{clean_k}", pt_vig))
    candidatos_eval.append((f"tail64_beau_{clean_k}", pt_beau))

print(f"[+] Total candidatos derivados de la escuadra: {len(candidatos_eval)}")

hits_secp = []
hits_p32 = []
total_evals = 0

for name, cand in candidatos_eval:
    raw_b = cand.encode('ascii', errors='ignore')
    
    # Test elíptico (mitades de 32 bytes o SHA-256)
    if len(raw_b) >= 32:
        hit1, addr1 = check_secp256k1_privkey(raw_b[:32])
        if hit1: hits_secp.append((name, "half1", addr1))
        if len(raw_b) >= 64:
            hit2, addr2 = check_secp256k1_privkey(raw_b[32:64])
            if hit2: hits_secp.append((name, "half2", addr2))
            
    sha_k = hashlib.sha256(raw_b).digest()
    hit_s, addr_s = check_secp256k1_privkey(sha_k)
    if hit_s: hits_secp.append((name, "sha256", addr_s))
    
    # Test AES sobre ct_p32_trailing
    forms = [
        (raw_b, "raw"),
        (hashlib.sha256(raw_b).hexdigest().encode('ascii'), "sha256_hex")
    ]
    for c_in, enc in forms:
        for md in ["sha256", "md5"]:
            total_evals += 1
            res = evaluar_candidato_aes(ct_p32, c_in, md=md)
            if res and (res.get("secp256k1_match") or res.get("racha", 0) >= 20):
                hits_p32.append((name, enc, md, res))
                print(f"!!! HIT en ct_p32_trailing: {name} ({enc}/{md})")

output_data = {
    "paso": "3.2_escuadra_fija",
    "total_candidatos": len(candidatos_eval),
    "total_evaluaciones_aes": total_evals,
    "hits_secp": hits_secp,
    "hits_p32": hits_p32,
    "muestras": [(c[0], c[1][:40], round(calc_ic(c[1]), 5)) for c in candidatos_eval if len(c[1]) == 64]
}

out_path = BASE_DIR / "respuestas_re_evaluacion" / "paso_3_2_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2)

print(f"\n[+] Paso 3.2 completado.")
print(f"    - Evaluaciones AES: {total_evals} | Hits AES: {len(hits_p32)}")
print(f"    - Hits SECP256K1:   {len(hits_secp)}")
print("\nTop transformaciones de tail_64 con las claves de la escuadra:")
for name, sample, ic_val in output_data["muestras"][:6]:
    print(f"  {name:<24}: {sample[:36]}... (IC={ic_val})")
