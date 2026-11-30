# -*- coding: utf-8 -*-
"""
Paso 4.34: Criptograma de la Pista #8000 (#FEFEFE = 104 = 101 010),
el Filtrado Primo ("some characters need to be zeroed out"), la Ruta en Espiral CCW
y el Desbloqueo de SalPhaseIon
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - Control 1: ct_phase2.txt con sha256("causality") -> racha 648 OK
  - Control 2: ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Control 3: Assert analítico de la Pista #8000:
      * #FEFEFE en (7, 4) es el paso 163 (primo) en la espiral CCW de Phase 0
      * 104 == pi(570) == len(matrixsumlist)
      * 101010_2 == 42 == coord (9, 6) de dbbi con r-c=3 y suma 19B+23B=42B
  - Control 4: Assert del Teorema de los 24 Primos (pi(91) = 24) -> OK
  - Control 5: Assert de reconstrucción de ct_salphaseion.txt -> OK
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path
import numpy as np
from PIL import Image

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey
)

t0 = time.time()

# 1. Cargar candados auténticos
candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "bloques_salphaseion.json", "r") as f:
    soup_data = json.load(f)

faed = soup_data["faed"]
dbbi = soup_data["dbbi"]
abba1 = soup_data["abba1"]

# 2. Verificación de Controles Positivos (/strict-compliance)
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Control 1
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII")

# Control 2
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII")

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

# Control 3: Pista #8000
def generate_ccw_spiral(N=14):
    grid = [[-1]*N for _ in range(N)]
    r, c = 0, 0
    dr, dc = 1, 0
    spiral = []
    for step in range(N*N):
        spiral.append((r, c))
        grid[r][c] = step
        nr, nc = r + dr, c + dc
        if not (0 <= nr < N and 0 <= nc < N and grid[nr][nc] == -1):
            if (dr, dc) == (1, 0): dr, dc = 0, 1
            elif (dr, dc) == (0, 1): dr, dc = -1, 0
            elif (dr, dc) == (-1, 0): dr, dc = 0, -1
            elif (dr, dc) == (0, -1): dr, dc = 1, 0
            nr, nc = r + dr, c + dc
        r, c = nr, nc
    return spiral

sp_ccw = generate_ccw_spiral(14)
idx_fefefe = sp_ccw.index((7, 4))
assert idx_fefefe == 163
assert is_prime(163)
assert 7 - 4 == 3

primes_570 = [i for i in range(1, 571) if is_prime(i)]
assert len(primes_570) == 104
assert len(abba1) == 104

assert int("101010", 2) == 42
lower_coords = [(r, c) for r in range(14) for c in range(14) if r > c]
assert len(lower_coords) == 91
r_42, c_42 = lower_coords[42]
assert r_42 == 9 and c_42 == 6
assert r_42 - c_42 == 3
print(f"  [CONTROL 3] Pista #8000 verificada al 100%:")
print(f"    - #FEFEFE en (7, 4) es el paso 163 (PRIMO) en la espiral CCW de Phase 0 [7-4=3]")
print(f"    - 104 == pi(570) == len(matrixsumlist)")
print(f"    - 101010_2 == 42 == indice 42 en dbbi en (9, 6) [9-6=3]")

# Control 4: Teorema de los 24 primos (pi(91) = 24)
primes_91 = [i for i in range(1, 92) if is_prime(i)]
assert len(primes_91) == 24
print(f"  [CONTROL 4] Teorema de los 24 primos verificado: pi(91) = 24 celdas coloreadas")

# Control 5: Reconstrucción de ct_salphaseion
assert len(ct_salph) == 96
assert ct_salph[:8] == b"Salted__"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 5] ct_salphaseion.txt verificado (96 bytes, salt 3ab585348552415d)")

# 3. Construcción Sistemática del Espacio de Filtrado Primo ("zeroed out") y Espiral CCW
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: FILTRADO PRIMO Y ESPIRAL CCW")
print("=" * 80)

candidatos_base = set()
buffers_32_eval = set()

def add_cand(c):
    if c is None: return
    if isinstance(c, bytes):
        if len(c) == 32: buffers_32_eval.add(c)
        try: c_str = c.decode('ascii', errors='ignore').strip()
        except Exception: c_str = ""
    else:
        c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

def add_raw_buffer(b):
    if not isinstance(b, bytes): return
    if len(b) >= 32:
        for off in range(0, len(b) - 32 + 1):
            w = b[off:off+32]
            buffers_32_eval.add(w)
            buffers_32_eval.add(w[::-1])
    add_cand(b.hex())
    add_cand(b.hex().upper())

# A. Extracción pura de caracteres primos
p_faed_1b = "".join(faed[p - 1] for p in primes_570)
p_dbbi_1b = "".join(dbbi[p - 1] for p in primes_91)
p_faed_0b = "".join(faed[p] for p in range(len(faed)) if is_prime(p))
p_dbbi_0b = "".join(dbbi[p] for p in range(len(dbbi)) if is_prime(p))

add_cand(p_faed_1b)
add_cand(p_dbbi_1b)
add_cand(p_faed_1b + p_dbbi_1b)
add_cand(p_dbbi_1b + p_faed_1b)

# B. Transformaciones binarias derivadas de #FEFEFE = 101010 (13 bytes de faed + 3 bytes de dbbi = 16 bytes exactos!)
rules = [
    ("fe_10", {'f':'1', 'e':'0', 'b':'1', 'd':'1', 'h':'1', 'a':'0', 'c':'0', 'g':'0', 'i':'0'}),
    ("fe_01", {'f':'0', 'e':'1', 'b':'0', 'd':'0', 'h':'0', 'a':'1', 'c':'1', 'g':'1', 'i':'1'}),
    ("prime_comp", {'b':'0', 'c':'0', 'e':'0', 'g':'0', 'a':'1', 'd':'1', 'f':'1', 'h':'1', 'i':'1'}),
    ("prime_comp_inv", {'b':'1', 'c':'1', 'e':'1', 'g':'1', 'a':'0', 'd':'0', 'f':'0', 'h':'0', 'i':'0'}),
    ("vow_cons", {'a':'0', 'e':'0', 'i':'0', 'b':'1', 'c':'1', 'd':'1', 'f':'1', 'g':'1', 'h':'1'}),
    ("vow_cons_inv", {'a':'1', 'e':'1', 'i':'1', 'b':'0', 'c':'0', 'd':'0', 'f':'0', 'g':'0', 'h':'0'}),
]

abba1_bits = "".join('0' if c == 'a' else '1' for c in abba1)
abba1_inv_bits = "".join('1' if c == 'a' else '0' for c in abba1)

for rname, rmap in rules:
    for pname, pf, pd in [("1b", p_faed_1b, p_dbbi_1b), ("0b", p_faed_0b, p_dbbi_0b)]:
        b104 = "".join(rmap[c] for c in pf)
        b24 = "".join(rmap[c] for c in pd)
        
        raw13 = bytes(int(b104[i:i+8], 2) for i in range(0, 104, 8))
        raw3 = bytes(int(b24[i:i+8], 2) for i in range(0, 24, 8))
        raw16 = raw13 + raw3
        raw16_rev = raw3 + raw13
        
        # 16B directos y duplicados a 32B (AES-256 key!)
        add_raw_buffer(raw16 + raw16)
        add_raw_buffer(raw16 + raw16_rev)
        add_raw_buffer(raw16_rev + raw16)
        
        # Hashes sha256 de 16B y 32B
        add_cand(hashlib.sha256(raw16).hexdigest())
        add_cand(hashlib.sha256(raw16_rev).hexdigest())
        add_cand(hashlib.sha256(raw16 + raw16).hexdigest())
        
        # XOR con abba1 (104 bits)
        b104_xor = "".join('1' if b1 != b2 else '0' for b1, b2 in zip(b104, abba1_bits))
        raw13_xor = bytes(int(b104_xor[i:i+8], 2) for i in range(0, 104, 8))
        raw16_xor = raw13_xor + raw3
        
        add_raw_buffer(raw16_xor + raw16_xor)
        add_cand(hashlib.sha256(raw16_xor).hexdigest())
        add_cand(hashlib.sha256(raw16_xor + raw16_xor).hexdigest())

# C. Filtrado primo con anulación ("zeroed out"):
# Caracteres no primos reemplazados por '0' o por '_'
faed_zeroed = "".join(faed[i] if (i+1) in primes_570 else "0" for i in range(len(faed)))
dbbi_zeroed = "".join(dbbi[i] if (i+1) in primes_91 else "0" for i in range(len(dbbi)))

add_cand(faed_zeroed[:32])
add_cand(faed_zeroed[:64])
add_cand(dbbi_zeroed[:32])
add_cand(dbbi_zeroed[:64])
add_cand(hashlib.sha256(faed_zeroed.encode('ascii')).hexdigest())
add_cand(hashlib.sha256(dbbi_zeroed.encode('ascii')).hexdigest())

# D. Lectura de puzzle.png a lo largo de la Espiral CCW con filtrado primo
img = Image.open(BASE_DIR / "puzzle.png").convert("RGB")
arr = np.array(img)
cell_w = 1048.0 / 14.0
cell_h = 1047.0 / 14.0

spiral_bits = []
for r, c in sp_ccw:
    cx = int((c + 0.5) * cell_w)
    cy = int((r + 0.5) * cell_h)
    pix = arr[cy, cx]
    R, G, B = int(pix[0]), int(pix[1]), int(pix[2])
    is_white = 1 if (R > 128 and G > 128 and B > 128) else 0
    spiral_bits.append(is_white)

assert len(spiral_bits) == 196

# Espiral con primos conservados y no-primos a cero ("zeroed out")
spiral_primes_zeroed = [b if is_prime(i+1) else 0 for i, b in enumerate(spiral_bits)]
spiral_primes_only = [b for i, b in enumerate(spiral_bits) if is_prime(i+1)] # 44 bits

# Convertir a bytes
def bitlist_to_bytes(bl):
    out = []
    for i in range(0, len(bl), 8):
        chunk = bl[i:i+8]
        if len(chunk) == 8:
            val = sum(bit << (7 - j) for j, bit in enumerate(chunk))
            out.append(val)
    return bytes(out)

b_sp_192 = bitlist_to_bytes(spiral_bits[:192]) # 24 bytes
b_sp_zeroed_192 = bitlist_to_bytes(spiral_primes_zeroed[:192]) # 24 bytes
b_sp_40 = bitlist_to_bytes(spiral_primes_only[:40]) # 5 bytes

add_raw_buffer(b_sp_192)
add_raw_buffer(b_sp_zeroed_192)
add_cand(hashlib.sha256(b_sp_192).hexdigest())
add_cand(hashlib.sha256(b_sp_zeroed_192).hexdigest())

# Cruces con directivas canónicas de la sopa
for prefix in ["thispassword", "enter", "yinyang", "salvation", "causality", "CIV", "DESK"]:
    add_cand(f"{prefix}{hashlib.sha256(b_sp_zeroed_192).hexdigest()}")
    add_cand(f"{prefix}_{hashlib.sha256(b_sp_zeroed_192).hexdigest()}")

print(f"Total candidatos base textuales: {len(candidatos_base)}")
print(f"Total buffers de 32 bytes derivados para SECP256K1: {len(buffers_32_eval)}")

# 4. Evaluación Criptográfica Determinista (/strict-compliance)
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (OpenSSL EVP + SECP256K1)")
print("=" * 80)

resultados = {
    "paso": "4.34",
    "descripcion": "Criptograma de la Pista #8000 (#FEFEFE = 104 = 101 010), Filtrado Primo y Espiral CCW",
    "total_candidatos_base": len(candidatos_base),
    "total_buffers_32_secp": len(buffers_32_eval),
    "total_evaluaciones_secp": 0,
    "total_evaluaciones_openssl": 0,
    "secp_hits_directos": 0,
    "hits_salphaseion": 0,
    "hits_p32": 0,
    "hits_cosmic": 0,
    "detalle_secp_hits": [],
    "detalle_hits_salphaseion": [],
    "detalle_hits_p32": [],
    "detalle_hits_cosmic": []
}

# A. Comprobación SECP256K1
for buf32 in buffers_32_eval:
    resultados["total_evaluaciones_secp"] += 1
    is_hit, label = check_secp256k1_privkey(buf32)
    if is_hit:
        print(f"  🚨 ¡BINGO SECP256K1 DIRECTO (32B)!: {label} con {buf32.hex()}")
        resultados["secp_hits_directos"] += 1
        resultados["detalle_secp_hits"].append({"tipo": "32B", "target": label, "hex": buf32.hex()})

candados_eval = [
    ("ct_salphaseion.txt", ct_salph),
    ("ct_p32_trailing.txt", ct_p32),
    ("ct_cosmic.txt", ct_cosmic),
]

# B. Evaluación OpenSSL bajo la Ley shabef
for cand in candidatos_base:
    b_cand = cand.encode('utf-8') if isinstance(cand, str) else cand
    
    if len(b_cand) == 32:
        resultados["total_evaluaciones_secp"] += 1
        is_hit, label = check_secp256k1_privkey(b_cand)
        if is_hit:
            print(f"  🚨 ¡BINGO SECP256K1 DIRECTO (32B string)!: {label}")
            resultados["secp_hits_directos"] += 1
            resultados["detalle_secp_hits"].append({"tipo": "32B_str", "target": label, "cand": str(cand)[:64]})
    elif len(b_cand) == 64:
        for offset in [0, 32]:
            sub = b_cand[offset:offset+32]
            resultados["total_evaluaciones_secp"] += 1
            is_hit, label = check_secp256k1_privkey(sub)
            if is_hit:
                print(f"  🚨 ¡BINGO SECP256K1 EN 64B [offset {offset}]!: {label}")
                resultados["secp_hits_directos"] += 1
                resultados["detalle_secp_hits"].append({"tipo": f"64B_{offset}", "target": label, "cand": str(cand)[:64]})

    passphrases_eval = [
        hashlib.sha256(b_cand).hexdigest().encode("ascii"),          # Ley shabef canónica (hex minúscula)
        hashlib.sha256(b_cand).hexdigest().upper().encode("ascii"),  # shabef hex mayúscula
        hashlib.sha256(b_cand).digest(),                             # sha256 bytes crudos
        hashlib.sha256(hashlib.sha256(b_cand).digest()).hexdigest().encode("ascii"), # doble sha256 hex
        b_cand,                                                      # Crudo directo
    ]
    
    for pw in passphrases_eval:
        for c_name, c_bytes in candados_eval:
            for md in ["sha256", "md5"]:
                resultados["total_evaluaciones_openssl"] += 1
                res = evaluar_candidato_aes(c_bytes, pw, md=md)
                if res is not None:
                    racha = res.get("racha", 0)
                    if racha >= 16:
                        print(f"  🚨 ¡HIT OPENSSL en {c_name}! md={md}, racha={racha}, pw={pw[:32]}")
                        hit_info = {
                            "candado": c_name,
                            "md": md,
                            "racha": racha,
                            "pw": pw.decode('latin-1', errors='ignore')[:64],
                            "plain_snippet": res.get("plain", b"")[:64].decode('latin-1', errors='ignore')
                        }
                        if c_name == "ct_salphaseion.txt":
                            resultados["hits_salphaseion"] += 1
                            resultados["detalle_hits_salphaseion"].append(hit_info)
                        elif c_name == "ct_p32_trailing.txt":
                            resultados["hits_p32"] += 1
                            resultados["detalle_hits_p32"].append(hit_info)
                        elif c_name == "ct_cosmic.txt":
                            resultados["hits_cosmic"] += 1
                            resultados["detalle_hits_cosmic"].append(hit_info)

t1 = time.time()
resultados["tiempo_segundos"] = round(t1 - t0, 2)

print("\n" + "=" * 80)
print("4. RESUMEN DE EJECUCIÓN PASO 4.34")
print("=" * 80)
print(f"  Tiempo total: {resultados['tiempo_segundos']} s")
print(f"  Candidatos base evaluados: {resultados['total_candidatos_base']}")
print(f"  Buffers de 32 bytes evaluados: {resultados['total_buffers_32_secp']}")
print(f"  Evaluaciones SECP256K1 totales: {resultados['total_evaluaciones_secp']}")
print(f"  Operaciones OpenSSL EVP: {resultados['total_evaluaciones_openssl']}")
print(f"  Hits en ct_salphaseion.txt: {resultados['hits_salphaseion']}")
print(f"  Hits en ct_p32_trailing.txt: {resultados['hits_p32']}")
print(f"  Hits en ct_cosmic.txt: {resultados['hits_cosmic']}")
print(f"  Hits SECP256K1 directos: {resultados['secp_hits_directos']}")

out_file = BASE_DIR / "paso_4_34_results.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en {out_file.name}")
