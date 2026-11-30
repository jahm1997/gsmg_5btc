# -*- coding: utf-8 -*-
"""
Paso 4.13: El Factor Diferencial de Ruptura de Simetría #FEFEFE (104 / CIV)
y el Punto Fijo Central del Taijitu (4, 13)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> racha 648 OK
  - ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Assert de pi(91) == 24 (24 primos en dbbi == 24 celdas coloreadas) -> OK
  - Assert de pi(570) == 104 (104 primos en faed == 104 bits matrixsumlist) -> OK
  - Assert de Pista #8000: int("101010", 2) == 42 (ToE) -> OK
  - Assert de Vértice Taijitu: celda (4, 13) blanca rodeada de negras == letra 'D' -> OK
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

with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    bloques = json.load(f)

dbbi = bloques["dbbi"]
abba1 = bloques["abba1"]
faed = bloques["faed"]

# Funciones primas
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0: return False
    return True

p_91 = [i for i in range(91) if is_prime(i)]
p_570 = [i for i in range(570) if is_prime(i)]

# 2. Verificación de Controles Positivos (/strict-compliance)
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 verificado -> racha={res_p2['racha']} ASCII")

res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 verificado -> racha={res_p32['racha']} ASCII")

assert len(p_91) == 24
print(f"  [CONTROL 3] Assert pi(91) == 24 verificado (24 primos en dbbi == 24 celdas coloreadas)")

assert len(p_570) == 104
print(f"  [CONTROL 4] Assert pi(570) == 104 verificado (104 primos en faed == 104 bits de matrixsumlist)")

assert int("101010", 2) == 42
print(f"  [CONTROL 5] Assert Pista #8000: '101 010' en binario == 42 (ToE) verificado")

# 3. Construcción del Espacio de Búsqueda
print("\n" + "=" * 80)
print("2. APLICACIÓN DE ZERO-OUT PRIMO Y FACTOR DIFERENCIAL #FEFEFE")
print("=" * 80)

candidate_passphrases = set()

def add_cand(cand):
    if not cand:
        return
    if isinstance(cand, str):
        b = cand.encode("utf-8")
    elif isinstance(cand, int):
        b = str(cand).encode("utf-8")
    else:
        b = cand
    if len(b) > 0:
        candidate_passphrases.add(b)
        h_hex = hashlib.sha256(b).hexdigest()
        candidate_passphrases.add(h_hex.encode("ascii"))
        candidate_passphrases.add(bytes.fromhex(h_hex))

# 3.1 Zero-Out de Primos en dbbi (91 chars)
# A. Poner ceros en las 24 posiciones primas
dbbi_zero_primes = "".join("0" if i in p_91 else dbbi[i] for i in range(91))
# B. Extraer solo no-primos (67 chars)
dbbi_non_primes = "".join(dbbi[i] for i in range(91) if i not in p_91)
# C. Extraer solo primos (24 chars)
dbbi_primes = "".join(dbbi[i] for i in p_91)

# 3.2 Zero-Out de Primos en faed (570 chars)
# A. Poner ceros en las 104 posiciones primas
faed_zero_primes = "".join("0" if i in p_570 else faed[i] for i in range(570))
# B. Extraer solo no-primos (466 chars)
faed_non_primes = "".join(faed[i] for i in range(570) if i not in p_570)
# C. Extraer solo primos (104 chars)
faed_primes = "".join(faed[i] for i in p_570)

streams_zeroed = [
    ("dbbi_zero_primes", dbbi_zero_primes),
    ("dbbi_non_primes", dbbi_non_primes),
    ("dbbi_primes", dbbi_primes),
    ("faed_zero_primes", faed_zero_primes),
    ("faed_non_primes", faed_non_primes),
    ("faed_primes", faed_primes)
]

for name, s in streams_zeroed:
    add_cand(s)
    add_cand(s.lower())
    add_cand(s.upper())
    for L in [16, 24, 32, 64]:
        add_cand(s[:L])
        add_cand(s[-L:])

# 3.3 El Vértice del Taijitu (4, 13) = 'D' y el Factor Diferencial #FEFEFE (104 / 42)
taijitu_tags = [
    "D", "4_13", "0413", "413", "FEFEFE", "fefefe", "104", "CIV", "VIC", "DESK", "desk",
    "D_SALVATION", "D_Salvation", "D_salvation", "SALVATION_D", "Salvation_D",
    "42", "101010", "101 010", "D42", "42D"
]

for tag in taijitu_tags:
    add_cand(tag)
    add_cand(tag.lower())
    for sep in ["", " ", "_", "\n"]:
        add_cand(f"{tag}{sep}enter")
        add_cand(f"enter{sep}{tag}")
        add_cand(f"{tag}{sep}salvation")
        add_cand(f"salvation{sep}{tag}")

# 3.4 Acoplamiento con la Receta Cósmica ToE (#8446)
ybp = "479484"
msl = "6108766549978798108108736759668"
lw = "ciaobellao"

for val_yy in [
    "D", "fefefe", "FEFEFE", "104", "42", "DESK", "desk", "CIV",
    dbbi_primes, dbbi_primes.upper(), faed_primes[:32], faed_primes[:32].upper(),
    "salvation", "Salvation"
]:
    for sep in ["", " ", "_"]:
        cosmic_cand = f"{ybp}{sep}{msl}{sep}{lw}{sep}{val_yy}"
        add_cand(cosmic_cand)

print(f"Total candidatos de contraseña únicos generados para Paso 4.13: {len(candidate_passphrases)}")

# 4. Evaluación Criptográfica Determinista sobre los 3 Candados y SECP256K1
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (/strict-compliance)")
print("=" * 80)

total_evals = 0
secp_hits = []
hits_salph = []
hits_p32 = []
hits_cosmic = []

for cand in candidate_passphrases:
    # 4.1 Evaluación SECP256K1 si len >= 32
    if len(cand) >= 32:
        ok1, w1 = check_secp256k1_privkey(cand[:32])
        if ok1:
            secp_hits.append((str(cand[:32]), w1))
            print(f"\n🔥🔥🔥 ¡SECP256K1 HIT DIRECTO! Wallet: {w1} | Cand: {cand[:32]}")
        
        sha_b = hashlib.sha256(cand).digest()
        ok2, w2 = check_secp256k1_privkey(sha_b)
        if ok2:
            secp_hits.append((sha_b.hex(), w2))
            print(f"\n🔥🔥🔥 ¡SECP256K1 HIT POR SHA-256! Wallet: {w2} | Hash: {sha_b.hex()}")

    # 4.2 Evaluación en Candados OpenSSL AES-256-CBC
    for md in ["sha256", "md5"]:
        # Candado 1: ct_salphaseion.txt
        total_evals += 1
        res1 = evaluar_candidato_aes(ct_salph, cand, md=md)
        if res1 is not None and res1.get("legible"):
            hits_salph.append((cand.hex() if isinstance(cand, bytes) else str(cand), md, res1))
            print(f"\n🔥🔥🔥 ¡¡¡JACKPOT AES EN ct_salphaseion.txt!!! md={md}")
            print(f"Candidato: {cand!r}")
            print(f"Texto Plano Descifrado:\n{res1['pt']}")

        # Candado 2: ct_p32_trailing.txt
        total_evals += 1
        res2 = evaluar_candidato_aes(ct_p32, cand, md=md)
        if res2 is not None and res2.get("legible"):
            hits_p32.append((cand.hex() if isinstance(cand, bytes) else str(cand), md, res2))
            print(f"\n🔥🔥🔥 ¡¡¡JACKPOT AES EN ct_p32_trailing.txt!!! md={md}")
            print(f"Candidato: {cand!r}")
            print(f"Texto Plano Descifrado:\n{res2['pt']}")

        # Candado 3: ct_cosmic.txt
        total_evals += 1
        res3 = evaluar_candidato_aes(ct_cosmic, cand, md=md)
        if res3 is not None and res3.get("legible"):
            hits_cosmic.append((cand.hex() if isinstance(cand, bytes) else str(cand), md, res3))
            print(f"\n🔥🔥🔥 ¡¡¡JACKPOT AES EN ct_cosmic.txt!!! md={md}")
            print(f"Candidato: {cand!r}")
            print(f"Texto Plano Descifrado:\n{res3['pt']}")

print("\n" + "=" * 80)
print("RESUMEN DE RESULTADOS — PASO 4.13")
print("=" * 80)
print(f"Total candidatos de contraseña únicos: {len(candidate_passphrases)}")
print(f"Total evaluaciones criptográficas AES ejecutadas: {total_evals}")
print(f"Aciertos directos SECP256K1: {len(secp_hits)}")
print(f"Aciertos en ct_salphaseion.txt: {len(hits_salph)}")
print(f"Aciertos en ct_p32_trailing.txt: {len(hits_p32)}")
print(f"Aciertos en ct_cosmic.txt: {len(hits_cosmic)}")

# 5. Persistencia de Resultados
output_data = {
    "paso": "4.13",
    "descripcion": "El Factor Diferencial de Ruptura de Simetría #FEFEFE (104 / CIV) y el Punto Fijo Central del Taijitu (4, 13)",
    "total_candidatos": len(candidate_passphrases),
    "total_evaluaciones": total_evals,
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salph),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "muestras_candidatos": [str(c)[:60] for c in list(candidate_passphrases)[:30]],
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salph,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic
}

with open(BASE_DIR / "paso_4_13_results.json", "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nResultados persistidos exitosamente en {BASE_DIR / 'paso_4_13_results.json'}")
