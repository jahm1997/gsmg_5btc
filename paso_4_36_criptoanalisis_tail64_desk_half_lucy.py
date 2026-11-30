# -*- coding: utf-8 -*-
"""
Paso 4.36: Criptoanálisis de tail_64 (64 Caracteres con DESK), la Bipartición 2 x 32
de las Claves de HALF y LUCY, y el Desbloqueo de SalPhaseIon
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - Control 1: ct_phase2.txt con sha256("causality") -> racha 648 OK
  - Control 2: ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Control 3: Assert analítico de la anatomía de (dbbi - M91) mod 26:
      21 chars prefix + 6 chars 'youwon' + 64 chars tail_64 == 91 chars
  - Control 4: Assert analítico de bipartición 2 x 32 y presencia de 'desk':
      len(T1) == 32 and len(T2) == 32, 'desk' in T2
  - Control 5: Assert de reconstrucción de ct_salphaseion.txt -> OK
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path
import itertools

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

dbbi = soup_data["dbbi"]
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"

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

# Control 3: Anatomía de (dbbi - M91) mod 26
diff_std = "".join(chr(ord('a') + (ord(c) - ord(m)) % 26) for c, m in zip(dbbi, M91))
assert len(diff_std) == 91
assert diff_std[:21] == "vozijbdtiqbrgveomznbc"
assert diff_std[21:27] == "youwon"
tail_64 = diff_std[27:]
assert len(tail_64) == 64
assert diff_std[71:75] == "desk"
print(f"  [CONTROL 3] Anatomía de (dbbi - M91) mod 26 verificada al 100%:")
print(f"    - Prefijo armónico (21 chars): {diff_std[:21]} (coincide con 149 - 128 = 21)")
print(f"    - Testigo YOUWON (6 chars):    {diff_std[21:27]}")
print(f"    - Bloque tail_64 (64 chars):  {tail_64[:30]}...")
print(f"    - Testigo DESK (4 chars):      {diff_std[71:75]} en offset {71-27} de tail_64")

# Control 4: Bipartición 2 x 32
T1 = tail_64[:32]
T2 = tail_64[32:]
assert len(T1) == 32
assert len(T2) == 32
assert "desk" in T2
print(f"  [CONTROL 4] Bipartición 2 x 32 verificada: len(T1)=32, len(T2)=32 ('desk' en T2)")

# Control 5: Reconstrucción de ct_salphaseion
assert len(ct_salph) == 96
assert ct_salph[:8] == b"Salted__"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 5] ct_salphaseion.txt verificado (96 bytes, salt 3ab585348552415d)")

# 3. Construcción Sistemática del Espacio Criptográfico de tail_64
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: BIPARTICIÓN, DESCIFRADO CLÁSICO Y HASHES")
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

# A. Bipartición Directa de tail_64
b_t1 = T1.encode('ascii')
b_t2 = T2.encode('ascii')
b_tail = tail_64.encode('ascii')

add_raw_buffer(b_t1)
add_raw_buffer(b_t2)
add_raw_buffer(b_tail)

add_cand(tail_64)
add_cand(T1)
add_cand(T2)
add_cand(T1 + T2)
add_cand(T2 + T1)

# Todas las 33 ventanas de 32 caracteres contiguos en tail_64
for off in range(0, 64 - 32 + 1):
    w_str = tail_64[off:off+32]
    add_cand(w_str)
    add_cand(w_str.upper())
    w_bytes = w_str.encode('ascii')
    add_raw_buffer(w_bytes)

# B. Rotaciones César (1..25) sobre tail_64
for shift in range(1, 26):
    rot_str = "".join(chr(ord('a') + (ord(c) - ord('a') + shift) % 26) for c in tail_64)
    add_cand(rot_str)
    add_cand(rot_str[:32])
    add_cand(rot_str[32:])
    add_cand(rot_str[::-1][:32])
    add_cand(rot_str[::-1][32:])
    add_raw_buffer(rot_str[:32].encode('ascii'))
    add_raw_buffer(rot_str[32:].encode('ascii'))

# C. Descifrados Polialfabéticos (Vigenère y Beaufort) con Claves del Reto
keywords_poly = [
    "desk", "youwon", "thispassword", "enter", "yinyang", "salvation",
    "causality", "fubcdora", "lethi", "civ", "heisenberg", "fresco",
    "matrix", "sumlist", "archichoice", "ciaobellao"
]

for kw in keywords_poly:
    k_len = len(kw)
    # Vigenère: c - k mod 26
    vig = "".join(chr(ord('a') + (ord(c) - ord('a') - (ord(kw[i % k_len]) - ord('a'))) % 26) for i, c in enumerate(tail_64))
    # Beaufort: k - c mod 26
    beau = "".join(chr(ord('a') + ((ord(kw[i % k_len]) - ord('a')) - (ord(c) - ord('a'))) % 26) for i, c in enumerate(tail_64))
    # Variant Beaufort: c + k mod 26
    var_b = "".join(chr(ord('a') + (ord(c) - ord('a') + (ord(kw[i % k_len]) - ord('a'))) % 26) for i, c in enumerate(tail_64))
    
    for dec_str in [vig, beau, var_b]:
        add_cand(dec_str)
        add_cand(dec_str[:32])
        add_cand(dec_str[32:])
        add_raw_buffer(dec_str[:32].encode('ascii'))
        add_raw_buffer(dec_str[32:].encode('ascii'))

# D. Conversión Numérica Base 26 a Bytes
def b26_to_int(s):
    v = 0
    for ch in s:
        v = v * 26 + (ord(ch) - ord('a'))
    return v

val_tail = b26_to_int(tail_64)
val_t1 = b26_to_int(T1)
val_t2 = b26_to_int(T2)

bytes_tail = val_tail.to_bytes((val_tail.bit_length() + 7) // 8, 'big')
bytes_t1 = val_t1.to_bytes((val_t1.bit_length() + 7) // 8, 'big')
bytes_t2 = val_t2.to_bytes((val_t2.bit_length() + 7) // 8, 'big')

add_raw_buffer(bytes_tail)
add_raw_buffer(bytes_t1 + bytes_t2)
add_raw_buffer(bytes_t2 + bytes_t1)

# E. Modulaciones con la Ley Universal shabef
add_cand(hashlib.sha256(b_tail).hexdigest())
add_cand(hashlib.sha256(b_t1).hexdigest())
add_cand(hashlib.sha256(b_t2).hexdigest())
add_cand(hashlib.sha256(bytes_tail).hexdigest())

# Cruces con directivas de terminal
for prefix in ["thispassword", "enter", "shabef", "yinyang", "salvation"]:
    add_cand(f"{prefix}{tail_64}")
    add_cand(f"{tail_64}{prefix}")
    add_cand(f"{prefix}_{tail_64}")
    add_cand(f"{tail_64}_{prefix}")

print(f"Total candidatos base textuales: {len(candidatos_base)}")
print(f"Total buffers de 32 bytes derivados para SECP256K1: {len(buffers_32_eval)}")

# 4. Evaluación Criptográfica Determinista (/strict-compliance)
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (OpenSSL EVP + SECP256K1)")
print("=" * 80)

resultados = {
    "paso": "4.36",
    "descripcion": "Criptoanálisis de tail_64 (64 Caracteres con DESK), Bipartición 2x32 y Desbloqueo de SalPhaseIon",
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
print("4. RESUMEN DE EJECUCIÓN PASO 4.36")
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

out_file = BASE_DIR / "paso_4_36_results.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en {out_file.name}")
