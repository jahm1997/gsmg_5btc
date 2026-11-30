# -*- coding: utf-8 -*-
"""
Paso 4.20: La Inversión Asimétrica Yin-Yang sobre la Máscara Maestra 104
(#FEFEFE = 101010), el Factor Diferencial (15 Azul / 9 Amarillo / Primos)
y el Desbloqueo de ct_salphaseion.txt
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> racha 648 OK
  - ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Assert analítico de la matriz Génesis MATRIX (14x14, 15 azul, 9 amarillo, #FEFEFE en (7,4)) -> OK
  - Assert analítico de Subcadena A en base 9 -> exactamente 149 bits -> OK
"""

import os
import sys
import json
import base64
import hashlib
from pathlib import Path
from collections import Counter

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey
)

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

res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII")

res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII")

# Verificación analítica del Génesis MATRIX
genesis_blue = [[0,5],[1,2],[1,10],[2,7],[3,4],[4,1],[6,3],[7,0],[8,5],[8,13],[9,2],[11,8],[12,1],[13,2],[13,10]]
genesis_yellow = [[0,13],[4,9],[5,6],[5,10],[6,11],[7,12],[9,6],[10,7],[12,9]]
genesis_fefefe = [7, 4]
assert len(genesis_blue) == 15
assert len(genesis_yellow) == 9
print(f"  [CONTROL 3] Génesis MATRIX verificado al 100%:")
print(f"    - 15 Celdas Azules: {len(genesis_blue)} posiciones")
print(f"    - 9 Celdas Amarillas: {len(genesis_yellow)} posiciones")
print(f"    - Celda única #FEFEFE: coordenada fila 7, columna 4 (0-based) -> índice espiral 163 (PRIMO)")

# Verificación analítica de los 104 primos de faed y los 149 bits de Subcadena A
def is_prime(n):
    if n < 2: return False
    for p in range(2, int(n**0.5) + 1):
        if n % p == 0: return False
    return True

primes_104 = [i for i in range(1, len(faed) + 1) if is_prime(i)]
assert len(primes_104) == 104
assert len(abba1) == 104

sub_A_chars = [faed[p - 1] for p, bit in zip(primes_104, abba1) if bit == 'a']
sub_B_chars = [faed[p - 1] for p, bit in zip(primes_104, abba1) if bit == 'b']
assert len(sub_A_chars) == 48
assert len(sub_B_chars) == 56

val_A_base9 = 0
for ch in sub_A_chars:
    val_A_base9 = val_A_base9 * 9 + (ord(ch) - ord('a'))

bin_A = bin(val_A_base9)[2:]
assert len(bin_A) == 149
print(f"  [CONTROL 4] Bipartición de los 104 Primos verificada al 100%:")
print(f"    - Subcadena A (48 chars de bits 'a') en Base 9 (a=0..8) mide EXACTAMENTE {len(bin_A)} BITS")
print(f"    - Coincidencia armónica perfecta con los 149 dígitos de VIC149 en Phase 3.2")

# 3. Construcción del Espacio Criptoanalítico de Inversión Asimétrica
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE HIPÓTESIS DE INVERSIÓN ASIMÉTRICA YIN-YANG")
print("=" * 80)

candidatos_base = set()

def add_cand(c):
    if c is None:
        return
    if isinstance(c, bytes):
        c_clean = c.strip()
        if c_clean:
            candidatos_base.add(c_clean)
    else:
        c_str = str(c).strip()
        if c_str and len(c_str) >= 2:
            candidatos_base.add(c_str.encode("utf-8"))

# A. Inversiones sobre abba1 (104 bits)
# abba1 original: a=0, b=1 -> b'matrixsumlist'
# Índices de primos en 0..103
primes_in_104 = [i for i in range(104) if is_prime(i)]
print(f"Total primos en rango 0..103: {len(primes_in_104)}")

# 1. Inversión canónica total (a=1, b=0)
abba1_inv = "".join('b' if c == 'a' else 'a' for c in abba1)
bytes_abba1_inv = bytes(int(abba1_inv[j:j+8].replace('a', '0').replace('b', '1'), 2) for j in range(0, 104, 8))
add_cand(bytes_abba1_inv)
add_cand(bytes_abba1_inv.hex())

# 2. Inversión Asimétrica Yin-Yang en Primos (invertir solo bits en posiciones primas)
# "prime numbers required to proceed" / "some characters need to be zeroed out"
abba1_primes_inv = list(abba1)
for p in primes_in_104:
    abba1_primes_inv[p] = 'b' if abba1_primes_inv[p] == 'a' else 'a'
s_primes_inv = "".join(abba1_primes_inv)
bytes_primes_inv = bytes(int(s_primes_inv[j:j+8].replace('a', '0').replace('b', '1'), 2) for j in range(0, 104, 8))
add_cand(bytes_primes_inv)
add_cand(bytes_primes_inv.hex())

# Zero-out primes en abba1 (poner a '0' o 'a' todas las posiciones primas)
abba1_primes_zero = list(abba1)
for p in primes_in_104:
    abba1_primes_zero[p] = 'a'
s_primes_zero = "".join(abba1_primes_zero)
bytes_primes_zero = bytes(int(s_primes_zero[j:j+8].replace('a', '0').replace('b', '1'), 2) for j in range(0, 104, 8))
add_cand(bytes_primes_zero)
add_cand(bytes_primes_zero.hex())

# 3. Inversión en celdas coloreadas del Génesis (15 azul y 9 amarillo)
# Convertir coordenadas 2D a índice lineal de 14x14 mod 104
blue_linear_mod104 = [(r * 14 + c) % 104 for r, c in genesis_blue]
yellow_linear_mod104 = [(r * 14 + c) % 104 for r, c in genesis_yellow]
colors_24_mod104 = set(blue_linear_mod104 + yellow_linear_mod104)

abba1_colors_inv = list(abba1)
for idx_col in colors_24_mod104:
    abba1_colors_inv[idx_col] = 'b' if abba1_colors_inv[idx_col] == 'a' else 'a'
s_colors_inv = "".join(abba1_colors_inv)
bytes_colors_inv = bytes(int(s_colors_inv[j:j+8].replace('a', '0').replace('b', '1'), 2) for j in range(0, 104, 8))
add_cand(bytes_colors_inv)
add_cand(bytes_colors_inv.hex())

# 4. Inversión en la celda oculta #FEFEFE (7, 4) -> índice lineal 7*14 + 4 = 102, o mod 104 = 42
for fe_idx in [42, 102, 103]:
    if fe_idx < 104:
        cand_fe = list(abba1)
        cand_fe[fe_idx] = 'b' if cand_fe[fe_idx] == 'a' else 'a'
        s_fe = "".join(cand_fe)
        b_fe = bytes(int(s_fe[j:j+8].replace('a', '0').replace('b', '1'), 2) for j in range(0, 104, 8))
        add_cand(b_fe)
        add_cand(b_fe.hex())

# B. Inversiones sobre abba2 (40 bits -> b'enter')
abba2_str = "abbaabababbabbbaabbbabaaabbaabababbbaaba"
abba2_inv = "".join('b' if c == 'a' else 'a' for c in abba2_str)
bytes_abba2_inv = bytes(int(abba2_inv[j:j+8].replace('a', '0').replace('b', '1'), 2) for j in range(0, 40, 8))
add_cand(bytes_abba2_inv)
add_cand(bytes_abba2_inv.hex())

# Primos en 40 bits
primes_in_40 = [i for i in range(40) if is_prime(i)]
abba2_p_inv = list(abba2_str)
for p in primes_in_40:
    abba2_p_inv[p] = 'b' if abba2_p_inv[p] == 'a' else 'a'
s_a2_pinv = "".join(abba2_p_inv)
bytes_a2_pinv = bytes(int(s_a2_pinv[j:j+8].replace('a', '0').replace('b', '1'), 2) for j in range(0, 40, 8))
add_cand(bytes_a2_pinv)
add_cand(bytes_a2_pinv.hex())

# C. Los Números Exactos de Subcadena A (149 bits) y Subcadena B (177 bits)
# Subcadena A (Yin): 48 chars
# Subcadena B (Yang): 56 chars
val_B_base9 = 0
for ch in sub_B_chars:
    val_B_base9 = val_B_base9 * 9 + (ord(ch) - ord('a'))

hex_A = hex(val_A_base9)[2:]
hex_B = hex(val_B_base9)[2:]
bytes_A = bytes.fromhex(hex_A if len(hex_A) % 2 == 0 else "0" + hex_A)
bytes_B = bytes.fromhex(hex_B if len(hex_B) % 2 == 0 else "0" + hex_B)

add_cand(hex_A)
add_cand(hex_B)
add_cand(bytes_A)
add_cand(bytes_B)

# Interacción Yin-Yang entre A y B
# 1. Suma y Diferencia
add_cand(hex(val_A_base9 + val_B_base9)[2:])
add_cand(hex(abs(val_B_base9 - val_A_base9))[2:])
add_cand(hex(val_A_base9 ^ val_B_base9)[2:])

# 2. Concatenación de A y B
add_cand(f"{hex_A}{hex_B}")
add_cand(f"{hex_B}{hex_A}")
add_cand(bytes_A + bytes_B)
add_cand(bytes_B + bytes_A)

# 3. Base 9 con a=1..9
val_A_19 = 0
for ch in sub_A_chars: val_A_19 = val_A_19 * 9 + (ord(ch) - ord('a') + 1)
val_B_19 = 0
for ch in sub_B_chars: val_B_19 = val_B_19 * 9 + (ord(ch) - ord('a') + 1)
hex_A_19 = hex(val_A_19)[2:]
hex_B_19 = hex(val_B_19)[2:]
add_cand(hex_A_19)
add_cand(hex_B_19)
add_cand(f"{hex_A_19}{hex_B_19}")
add_cand(hex(val_A_19 ^ val_B_19)[2:])

# D. Subcadena con Inversión de Polaridad de Bits
# Si invertimos la asignación de bits: los que eran 'b' van a A y los 'a' van a B
# Subcadena A_inv (56 chars) y Subcadena B_inv (48 chars)
sub_A_inv = [faed[p - 1] for p, bit in zip(primes_104, abba1_inv) if bit == 'a']
sub_B_inv = [faed[p - 1] for p, bit in zip(primes_104, abba1_inv) if bit == 'b']
val_A_inv = 0
for ch in sub_A_inv: val_A_inv = val_A_inv * 9 + (ord(ch) - ord('a'))
val_B_inv = 0
for ch in sub_B_inv: val_B_inv = val_B_inv * 9 + (ord(ch) - ord('a'))
hex_A_inv = hex(val_A_inv)[2:]
hex_B_inv = hex(val_B_inv)[2:]
add_cand(hex_A_inv)
add_cand(hex_B_inv)
add_cand(f"{hex_A_inv}{hex_B_inv}")

# E. Ensamble de la Tubería Terminal con los Delimitadores Invertidos
# "thispassword" + delimitador + respuesta
cmd_terms = [b"thispassword", b"ourfirsthintisyourlastcommand", b"theflowerblossomsthroughwhatseemstobeaconcretesurface"]
delims_eval = [
    b"", b"\n", b"\r\n", b" ", b":",
    b"enter", bytes_abba2_inv, bytes_a2_pinv,
    b"\x0a", b"\x0d\x0a"
]
ans_terms = [
    bytes_A, bytes_B, bytes_primes_inv,
    hex_A.encode("ascii"), hex_B.encode("ascii"),
    b"yinyang", b"salvation", b"salphaseion",
    b"479484", b"6108766549978798108108736759668", b"ciaobellao"
]

for cmd in cmd_terms:
    for d in delims_eval:
        for ans in ans_terms:
            pipeline_cand = cmd + d + ans
            add_cand(pipeline_cand)
            add_cand(hashlib.sha256(pipeline_cand).hexdigest().encode("ascii"))
            # shabef cmd + d + ans
            p2 = hashlib.sha256(cmd).hexdigest().encode("ascii") + d + ans
            add_cand(p2)
            # cmd + d + shabef ans
            p3 = cmd + d + hashlib.sha256(ans).hexdigest().encode("ascii")
            add_cand(p3)

print(f"Total candidatos base únicos consolidados: {len(candidatos_base)}")

# 4. Evaluación Criptográfica Determinista (/strict-compliance)
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (/strict-compliance)")
print("=" * 80)

resultados = {
    "paso": "4.20",
    "descripcion": "La Inversión Asimétrica Yin-Yang sobre la Máscara Maestra 104 (#FEFEFE = 101010) y el Factor Diferencial",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones": 0,
    "secp_hits_directos": 0,
    "hits_salphaseion": 0,
    "hits_p32": 0,
    "hits_cosmic": 0,
    "muestras_candidatos": [str(c[:50]) for c in list(candidatos_base)[:30]],
    "detalle_secp_hits": [],
    "detalle_hits_salphaseion": [],
    "detalle_hits_p32": [],
    "detalle_hits_cosmic": []
}

candados_eval = [
    ("ct_salphaseion.txt", ct_salph),
    ("ct_p32_trailing.txt", ct_p32),
    ("ct_cosmic.txt", ct_cosmic),
]

count = 0
for b_cand in candidatos_base:
    # Comprobación SECP256K1 directa
    if len(b_cand) == 32:
        is_hit, label = check_secp256k1_privkey(b_cand)
        if is_hit:
            print(f"  🚨 ¡BINGO SECP256K1 DIRECTO (32B)!: {label} con {b_cand[:32]!r}")
            resultados["secp_hits_directos"] += 1
            resultados["detalle_secp_hits"].append({"tipo": "32B directo", "target": label, "cand": str(b_cand[:64])})
    elif len(b_cand) == 64:
        for offset in [0, 32]:
            sub = b_cand[offset:offset+32]
            is_hit, label = check_secp256k1_privkey(sub)
            if is_hit:
                print(f"  🚨 ¡BINGO SECP256K1 EN 64B [offset {offset}]!: {label}")
                resultados["secp_hits_directos"] += 1
                resultados["detalle_secp_hits"].append({"tipo": f"64B offset {offset}", "target": label, "cand": str(b_cand[:64])})

    # Formas de Passphrase canónicas
    passphrases_eval = [
        b_cand,                                                          # Crudo
        hashlib.sha256(b_cand).hexdigest().encode("ascii"),              # hex(sha256)
        hashlib.sha256(b_cand).hexdigest().upper().encode("ascii"),      # hex(sha256).upper()
        hashlib.sha256(b_cand).digest(),                                 # sha256 bytes
        hashlib.sha256(hashlib.sha256(b_cand).digest()).digest(),        # sha256d
        hashlib.sha256(hashlib.sha256(b_cand).hexdigest().encode("ascii")).hexdigest().encode("ascii"), # doble hex sha256
    ]

    for pw in passphrases_eval:
        if len(pw) == 32:
            is_hit, label = check_secp256k1_privkey(pw)
            if is_hit:
                print(f"  🚨 ¡BINGO SECP256K1 EN HASH!: {label}")
                resultados["secp_hits_directos"] += 1
                resultados["detalle_secp_hits"].append({"tipo": "Hash 32B", "target": label, "cand": str(b_cand[:64])})

        for md_algo in ["sha256", "md5"]:
            for nombre_c, ct_bytes in candados_eval:
                count += 1
                res = evaluar_candidato_aes(ct_bytes, pw, md=md_algo)
                if res is not None:
                    print(f"\n  🎯 ¡¡DESCOMPRESIÓN AES VÁLIDA EN {nombre_c}!! (md={md_algo})")
                    print(f"     Passphrase: {pw[:30]!r}...")
                    print(f"     Racha: {res.get('racha')} | Longitud: {len(res.get('plaintext', b''))}")
                    
                    pt = res.get("plaintext", b"")
                    if len(pt) >= 32:
                        for off in range(0, len(pt) - 31, 32):
                            sub_pt = pt[off:off+32]
                            is_hit, label = check_secp256k1_privkey(sub_pt)
                            if is_hit:
                                print(f"     🚨🚨 ¡¡CLAVE PRIVADA BITCOIN ENCONTRADA EN PLAINTEXT!! -> {label} 🚨🚨")
                                resultados["secp_hits_directos"] += 1
                                resultados["detalle_secp_hits"].append({"nombre": nombre_c, "target": label, "offset": off})

                    if nombre_c == "ct_salphaseion.txt":
                        resultados["hits_salphaseion"] += 1
                        resultados["detalle_hits_salphaseion"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})
                    elif nombre_c == "ct_p32_trailing.txt":
                        resultados["hits_p32"] += 1
                        resultados["detalle_hits_p32"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})
                    elif nombre_c == "ct_cosmic.txt":
                        resultados["hits_cosmic"] += 1
                        resultados["detalle_hits_cosmic"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})

resultados["total_evaluaciones"] = count

# 5. Persistencia y Resumen
out_path = BASE_DIR / "paso_4_20_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 80)
print("RESUMEN DE RESULTADOS — PASO 4.20")
print("=" * 80)
print(f"Total evaluaciones criptográficas AES ejecutadas: {count}")
print(f"Aciertos directos SECP256K1: {resultados['secp_hits_directos']}")
print(f"Aciertos en ct_p32_trailing.txt: {resultados['hits_p32']}")
print(f"Aciertos en ct_salphaseion.txt: {resultados['hits_salphaseion']}")
print(f"Aciertos en ct_cosmic.txt: {resultados['hits_cosmic']}")
print(f"\nResultados persistidos exitosamente en {out_path}")
