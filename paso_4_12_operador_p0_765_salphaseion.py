# -*- coding: utf-8 -*-
"""
Paso 4.12: El Operador Matricial de P0 (765 = 9 x 85 Celdas Blancas)
y la Interacción Estructural de dbbi, abba1 y faed
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> racha 648 OK
  - ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Assert de anatomía de P0: len(P0) == 765 == 91 (dbbi) + 104 (abba1) + 570 (faed) -> OK
  - Assert de factorización de faed: 570 == 6 * 91 + 24 -> OK
  - Assert de dimensión con celdas blancas del Génesis: 765 == 9 * 85 -> OK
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
p0 = chunks[0]
dbbi = p0[:91]
abba1 = p0[91:195]
faed = p0[195:]

# Cargar tablero Génesis para las coordenadas de las 85 celdas blancas
with open(BASE_DIR / "tablero_genesis_14x14.json", "r", encoding="utf-8") as f:
    grid_14 = json.load(f)

white_cells = []
for r in range(14):
    for c in range(14):
        if grid_14[r][c] == 'W':
            white_cells.append((r, c))

assert len(white_cells) == 85

# 2. Verificación de Controles Positivos (/strict-compliance)
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 verificado -> racha={res_p2['racha']} ASCII")

res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefresco...").hexdigest().encode("ascii") if False else hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 verificado -> racha={res_p32['racha']} ASCII")

assert len(p0) == 765
assert len(dbbi) == 91
assert len(abba1) == 104
assert len(faed) == 570
print(f"  [CONTROL 3] Anatomía de P0 verificada: len(P0)={len(p0)} = {len(dbbi)}(dbbi) + {len(abba1)}(abba1) + {len(faed)}(faed)")

assert len(faed) == 6 * 91 + 24
print(f"  [CONTROL 4] Factorización de faed verificada: 570 = 6 x 91 + 24 (6 bloques completos de dbbi + residuo de 24)")

assert len(p0) == 9 * len(white_cells)
print(f"  [CONTROL 5] Dimensión con celdas blancas del Génesis verificada: 765 = 9 x 85 (base 9 x 85 celdas)")

# 3. Construcción del Espacio de Búsqueda
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN Y GENERACIÓN DE CANDIDATOS DEL OPERADOR P0")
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

# 3.1 Interacción Modular de los 6 Bloques de 91 de faed con dbbi
rem_24 = faed[6*91:]
assert len(rem_24) == 24

diff_blocks_sub26 = []
diff_blocks_add26 = []
diff_blocks_sub9 = []
diff_blocks_add9 = []

for b_idx in range(6):
    block = faed[b_idx*91 : (b_idx+1)*91]
    
    # mod 26
    s_sub26 = "".join(chr((ord(f) - ord(d)) % 26 + ord('a')) for f, d in zip(block, dbbi))
    s_add26 = "".join(chr((ord(f) + ord(d) - 2*ord('a')) % 26 + ord('a')) for f, d in zip(block, dbbi))
    diff_blocks_sub26.append(s_sub26)
    diff_blocks_add26.append(s_add26)
    
    # mod 9
    s_sub9 = "".join(str((ord(f) - ord(d)) % 9) for f, d in zip(block, dbbi))
    s_add9 = "".join(str((ord(f) + ord(d) - 2*ord('a')) % 9) for f, d in zip(block, dbbi))
    diff_blocks_sub9.append(s_sub9)
    diff_blocks_add9.append(s_add9)
    
    # Agregar cada bloque
    add_cand(s_sub26)
    add_cand(s_add26)
    add_cand(s_sub9)
    add_cand(s_add9)

# Secuencias completas de 570 concatenando los 6 bloques + rem_24
stream_sub26 = "".join(diff_blocks_sub26) + rem_24
stream_add26 = "".join(diff_blocks_add26) + rem_24
stream_sub9 = "".join(diff_blocks_sub9) + rem_24
stream_add9 = "".join(diff_blocks_add9) + rem_24

for s in [stream_sub26, stream_add26, stream_sub9, stream_add9, rem_24]:
    add_cand(s)
    add_cand(s.lower())
    add_cand(s.upper())
    # Slices de 16, 24, 32, 64
    for L in [16, 24, 32, 64]:
        add_cand(s[:L])
        add_cand(s[-L:])

# 3.2 Mapeo de P0 (765 chars) sobre la matriz de 85 celdas Blancas
# Cada celda blanca recibe 9 caracteres
grid_white_data = [p0[i*9 : (i+1)*9] for i in range(85)]

# Lectura horizontal por celdas blancas
str_white_rows = "".join(grid_white_data)
# Transposición de las 85 celdas (ancho 5 x 17 o 17 x 5)
for w in [5, 17, 85]:
    cols_white = []
    rows = (85 + w - 1) // w
    for c in range(w):
        for r in range(rows):
            idx = r * w + c
            if idx < 85:
                cols_white.append(grid_white_data[idx])
    col_str = "".join(cols_white)
    add_cand(col_str[:32])
    add_cand(col_str[:64])
    add_cand(hashlib.sha256(col_str.encode("utf-8")).hexdigest())

# 3.3 Interacción con la Máscara abba1 (104 bits)
# Primos de faed
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0: return False
    return True

primes_570 = [i for i in range(570) if is_prime(i)]
assert len(primes_570) == 104

# Bipartición de faed en subcadena A ('a'->0) y subcadena B ('b'->1)
sub_a = "".join(faed[p] for p, bit in zip(primes_570, abba1) if bit == 'a')
sub_b = "".join(faed[p] for p, bit in zip(primes_570, abba1) if bit == 'b')
assert len(sub_a) == 48
assert len(sub_b) == 56

# Valores enteros y bytes de Subcadena A y B
val_a = int("".join(str(ord(c) - ord('a')) for c in sub_a), 9)
val_b = int("".join(str(ord(c) - ord('a')) for c in sub_b), 9)

hx_a = hex(val_a)[2:]
if len(hx_a) % 2 == 1: hx_a = '0' + hx_a
bytes_a = bytes.fromhex(hx_a)

hx_b = hex(val_b)[2:]
if len(hx_b) % 2 == 1: hx_b = '0' + hx_b
bytes_b = bytes.fromhex(hx_b)

assert len(bytes_a) == 19
assert len(bytes_b) == 23
bytes_42 = bytes_a + bytes_b
assert len(bytes_42) == 42

for b_item in [bytes_a, bytes_b, bytes_42, bytes_42[::-1]]:
    add_cand(b_item)
    add_cand(b_item.hex())
    add_cand(hashlib.sha256(b_item).digest())
    add_cand(hashlib.sha256(b_item).hexdigest())

# Combinaciones con directivas de salvación y enter
for sep in ["", " ", "\n", "_"]:
    add_cand(f"{bytes_42.hex()}{sep}enter")
    add_cand(f"enter{sep}{bytes_42.hex()}")
    add_cand(f"{bytes_42.hex()}{sep}salvation")
    add_cand(f"salvation{sep}{bytes_42.hex()}")

# Combinaciones ToE (#8446)
ybp = "479484"
msl = "6108766549978798108108736759668"
lw = "ciaobellao"

for val_yy in [bytes_42.hex(), bytes_a.hex(), bytes_b.hex(), rem_24, "salvation", "Salvation"]:
    for sep in ["", " ", "_"]:
        cosmic_cand = f"{ybp}{sep}{msl}{sep}{lw}{sep}{val_yy}"
        add_cand(cosmic_cand)

print(f"Total candidatos únicos generados para Paso 4.12: {len(candidate_passphrases)}")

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
print("RESUMEN DE RESULTADOS — PASO 4.12")
print("=" * 80)
print(f"Total candidatos de contraseña únicos: {len(candidate_passphrases)}")
print(f"Total evaluaciones criptográficas AES ejecutadas: {total_evals}")
print(f"Aciertos directos SECP256K1: {len(secp_hits)}")
print(f"Aciertos en ct_salphaseion.txt: {len(hits_salph)}")
print(f"Aciertos en ct_p32_trailing.txt: {len(hits_p32)}")
print(f"Aciertos en ct_cosmic.txt: {len(hits_cosmic)}")

# 5. Persistencia de Resultados
output_data = {
    "paso": "4.12",
    "descripcion": "El Operador Matricial de P0 (765 = 9 x 85 Celdas Blancas) y la Interacción Estructural de dbbi, abba1 y faed",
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

with open(BASE_DIR / "paso_4_12_results.json", "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nResultados persistidos exitosamente en {BASE_DIR / 'paso_4_12_results.json'}")
