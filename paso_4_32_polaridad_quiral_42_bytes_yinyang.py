# -*- coding: utf-8 -*-
"""
Paso 4.32: Criptoanálisis de la Polaridad Quiral Invertida de YinYang ('a' <-> 'b'),
el Factor Diferencial de 42 Bytes y la Resonancia con los Puntos Fijos del Taijitu
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - Control 1: ct_phase2.txt con sha256("causality") -> racha 648 OK
  - Control 2: ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Control 3: Assert de cantidad exacta de primos pi(570) = 104 -> OK
  - Control 4: Assert de la ecuación armónica de 42 bytes (19B + 23B = 42B) -> OK
  - Control 5: Assert de reconstrucción de ct_salphaseion.txt -> OK
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path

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

# Control 3: pi(570) = 104
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

primes_1b = [p for p in range(1, 571) if is_prime(p)]
primes_0b = [p for p in range(0, 570) if is_prime(p)]
assert len(primes_1b) == 104
assert len(primes_0b) == 104
print(f"  [CONTROL 3] Teorema de primos en faed verificado: pi(570) = 104 posiciones primas exactas")

# Control 4: Ecuación armónica de 42 bytes (19B + 23B = 42B)
chars_1b = [faed[p - 1] for p in primes_1b]
sub_a_std = "".join([c for c, m in zip(chars_1b, abba1) if m == 'a'])
sub_b_std = "".join([c for c, m in zip(chars_1b, abba1) if m == 'b'])
assert len(sub_a_std) == 48
assert len(sub_b_std) == 56

def to_base9_int(s, offset=0):
    v = 0
    for ch in s:
        v = v * 9 + (ord(ch) - ord('a') + offset)
    return v

v_a_std = to_base9_int(sub_a_std, 0)
v_b_std = to_base9_int(sub_b_std, 0)
b_a_std = v_a_std.to_bytes((v_a_std.bit_length() + 7) // 8, 'big')
b_b_std = v_b_std.to_bytes((v_b_std.bit_length() + 7) // 8, 'big')
assert len(b_a_std) == 19
assert len(b_b_std) == 23
assert len(b_a_std) + len(b_b_std) == 42
assert v_a_std.bit_length() == 149
print(f"  [CONTROL 4] Ecuación armónica de 42 bytes verificada: 19B (149 bits) + 23B (177 bits) = 42B exactos")

# Control 5: Reconstrucción de ct_salphaseion
assert len(ct_salph) == 96
assert ct_salph[:8] == b"Salted__"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 5] ct_salphaseion.txt verificado (96 bytes, salt 3ab585348552415d)")

# 3. Construcción Sistemática del Espacio de Polaridad Quiral de 42 Bytes
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: DUALIDAD QUIRAL Y PUNTOS FIJOS DEL TAIJITU")
print("=" * 80)

candidatos_base = set()
buffers_32_eval = set()

def add_cand(c):
    if c is None:
        return
    if isinstance(c, bytes):
        if len(c) == 32:
            buffers_32_eval.add(c)
        try:
            c_str = c.decode('ascii', errors='ignore').strip()
        except Exception:
            c_str = ""
    else:
        c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

def add_raw_buffer(b):
    if not isinstance(b, bytes):
        return
    # Comprobar si puede evaluarse como buffer directo
    if len(b) >= 32:
        # Ventanas de 32 bytes contiguas
        for off in range(0, len(b) - 32 + 1):
            w = b[off:off+32]
            buffers_32_eval.add(w)
            buffers_32_eval.add(w[::-1])
    add_cand(b.hex())
    add_cand(b.hex().upper())

# Máscaras de Polaridad Quiral
abba1_std = abba1
abba1_inv = abba1.translate(str.maketrans('ab', 'ba')) # Inversión de bits 'a' <-> 'b'

# Generar variantes de partición
sistemas_particion = []

# 1-based vs 0-based
for indexing_name, prime_list in [("1-based", primes_1b), ("0-based", primes_0b)]:
    chars = [faed[p - (1 if indexing_name == "1-based" else 0)] for p in prime_list]
    
    # Mapeos de base: base 9 con offset 0 (0..8) y offset 1 (1..9)
    for b_offset in [0, 1]:
        # Estándar ('a'=sub_a, 'b'=sub_b)
        sa = "".join([c for c, m in zip(chars, abba1_std) if m == 'a'])
        sb = "".join([c for c, m in zip(chars, abba1_std) if m == 'b'])
        
        va = to_base9_int(sa, b_offset)
        vb = to_base9_int(sb, b_offset)
        ba = va.to_bytes((va.bit_length() + 7) // 8, 'big')
        bb = vb.to_bytes((vb.bit_length() + 7) // 8, 'big')
        
        sistemas_particion.append((f"{indexing_name}_off{b_offset}_std", ba, bb, sa, sb))
        
        # Quiral Invertido ('a' <-> 'b')
        sa_inv = "".join([c for c, m in zip(chars, abba1_inv) if m == 'a']) # era 'b'
        sb_inv = "".join([c for c, m in zip(chars, abba1_inv) if m == 'b']) # era 'a'
        
        va_inv = to_base9_int(sa_inv, b_offset)
        vb_inv = to_base9_int(sb_inv, b_offset)
        ba_inv = va_inv.to_bytes((va_inv.bit_length() + 7) // 8, 'big')
        bb_inv = vb_inv.to_bytes((vb_inv.bit_length() + 7) // 8, 'big')
        
        sistemas_particion.append((f"{indexing_name}_off{b_offset}_inv", ba_inv, bb_inv, sa_inv, sb_inv))

print(f"Sistemas de partición analizados: {len(sistemas_particion)}")

for label, ba, bb, sa, sb in sistemas_particion:
    # 1. Concatenaciones de 42 bytes directas e inversas
    buf_ab = ba + bb
    buf_ba = bb + ba
    buf_ab_rev = buf_ab[::-1]
    buf_ba_rev = buf_ba[::-1]
    
    for buf in [buf_ab, buf_ba, buf_ab_rev, buf_ba_rev]:
        add_raw_buffer(buf)
        add_cand(hashlib.sha256(buf).hexdigest())
        add_cand(hashlib.sha256(buf).digest())
        add_cand(hashlib.sha256(hashlib.sha256(buf).digest()).digest())
    
    # 2. Operaciones XOR entre ramas
    min_len = min(len(ba), len(bb))
    xor_start = bytes(x ^ y for x, y in zip(ba[:min_len], bb[:min_len]))
    xor_end = bytes(x ^ y for x, y in zip(ba[-min_len:], bb[-min_len:]))
    add_raw_buffer(xor_start)
    add_raw_buffer(xor_end)
    
    # 3. Operaciones Modulares (+ y - mod 256)
    add_raw_buffer(bytes((x + y) % 256 for x, y in zip(ba[:min_len], bb[:min_len])))
    add_raw_buffer(bytes((x - y) % 256 for x, y in zip(ba[:min_len], bb[:min_len])))
    
    # 4. Modulación con los Puntos Fijos del Taijitu
    # Constante 42 (coordenada 9,6 de dbbi con r-c=3 y longitud total 42)
    # y constante #FEFEFE (coordenada 7,4 con r-c=3, valor 0xFEFEFE)
    fefefe_bytes = bytes.fromhex("fefefe")
    add_cand(hashlib.sha256(buf_ab + fefefe_bytes).hexdigest())
    add_cand(hashlib.sha256(fefefe_bytes + buf_ab).hexdigest())
    add_cand(hashlib.sha256(buf_ba + fefefe_bytes).hexdigest())
    add_cand(hashlib.sha256(fefefe_bytes + buf_ba).hexdigest())
    
    # Cruces con las directivas canónicas de la sopa
    for prefix in ["thispassword", "enter", "yinyang", "salvation", "causality", "CIV", "DESK"]:
        add_cand(f"{prefix}{buf_ab.hex()}")
        add_cand(f"{buf_ab.hex()}{prefix}")
        add_cand(f"{prefix}{buf_ba.hex()}")
        add_cand(f"{buf_ba.hex()}{prefix}")
        add_cand(f"{prefix}_{buf_ab.hex()}")
        add_cand(f"{prefix}_{buf_ba.hex()}")

# Añadir preimágenes directas de las subcadenas como texto
for _, _, _, sa, sb in sistemas_particion:
    add_cand(sa)
    add_cand(sb)
    add_cand(sa + sb)
    add_cand(sb + sa)

print(f"Total candidatos base textuales: {len(candidatos_base)}")
print(f"Total buffers de 32 bytes derivados para SECP256K1: {len(buffers_32_eval)}")

# 4. Evaluación Criptográfica Determinista (/strict-compliance)
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (OpenSSL EVP + SECP256K1)")
print("=" * 80)

resultados = {
    "paso": "4.32",
    "descripcion": "Criptoanálisis de la Polaridad Quiral Invertida de YinYang ('a' <-> 'b'), el Factor Diferencial de 42 Bytes y la Resonancia con los Puntos Fijos del Taijitu",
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

# A. Búsqueda exhaustiva en SECP256K1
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
    
    # Comprobación SECP256K1 en cadenas de 32/64 bytes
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
print("4. RESUMEN DE EJECUCIÓN PASO 4.32")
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

out_file = BASE_DIR / "paso_4_32_results.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en {out_file.name}")
