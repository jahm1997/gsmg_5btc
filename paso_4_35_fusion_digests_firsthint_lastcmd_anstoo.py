# -*- coding: utf-8 -*-
"""
Paso 4.35: El Operador de Enlace "ourfirsthintisyourlastcommand" + "shabefanstoo":
Fusión Forense de los Digests Canónicos (H_first ^ C_last ^ A_prev), la Clave de 64 Caracteres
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
  - Control 3: Assert de isometría de 29 caracteres:
      len("cfobfdhgdobdgooiigdocdaoofidh") == len("ourfirsthintisyourlastcommand") == 29
  - Control 4: Assert analítico de los digests canónicos históricos:
      * H_1 = sha256(b"theflowerblossomsthroughwhatseemstobeaconcretesurface").hexdigest() == 5ac40783...
      * H_2 = sha256(b"causality").hexdigest() == eb3efb51...
      * H_32 = sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest() == 250f3772...
  - Control 5: Assert de reconstrucción de ct_salphaseion.txt (96 bytes, salt 3ab585348552415d) -> OK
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

# Control 3: Isometría exacta de 29 caracteres
cfob = "cfobfdhgdobdgooiigdocdaoofidh"
hint_cmd = "ourfirsthintisyourlastcommand"
assert len(cfob) == 29
assert len(hint_cmd) == 29
print(f"  [CONTROL 3] Isometría exacta de 29 caracteres verificada:")
print(f"    - len(cfob) == {len(cfob)} caracteres (decodifica a 'thispassword')")
print(f"    - len(ourfirsthintisyourlastcommand) == {len(hint_cmd)} caracteres")

# Control 4: Verificación de hashes canónicos históricos
p1_str = b"theflowerblossomsthroughwhatseemstobeaconcretesurface"
p2_str = b"causality"
p32_str = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

h_p1 = hashlib.sha256(p1_str).hexdigest()
h_p2 = hashlib.sha256(p2_str).hexdigest()
h_p32 = hashlib.sha256(p32_str).hexdigest()

assert h_p1 == "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
assert h_p2 == "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf"
assert h_p32 == "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
print(f"  [CONTROL 4] Hashes canónicos históricos verificados al 100%:")
print(f"    - Phase 1 (First Hint):     {h_p1[:16]}... ({len(h_p1)} chars)")
print(f"    - Phase 2 (Causality):      {h_p2[:16]}... ({len(h_p2)} chars)")
print(f"    - Phase 3.2 (Last Command): {h_p32[:16]}... ({len(h_p32)} chars)")

# Control 5: Reconstrucción de ct_salphaseion
assert len(ct_salph) == 96
assert ct_salph[:8] == b"Salted__"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 5] ct_salphaseion.txt verificado (96 bytes, salt 3ab585348552415d)")

# 3. Construcción Sistemática del Espacio de Fusión Criptográfica
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: FUSIÓN DE FIRST HINT, LAST COMMAND Y ANSTOO")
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

# Catálogo de First Hints (H)
first_hints = [
    ("flower", p1_str),
    ("theseedisplanted", b"theseedisplanted"),
    ("479484", b"479484"),
    ("address_half", b"1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"),
    ("white_rabbit", b"followthewhiterabbit"),
]

# Catálogo de Last Commands (C)
last_commands = [
    ("jacquefresco_full", p32_str),
    ("hashthetext", b"HASHTHETEXT"),
    ("hash_salphaseion_cmd", b"89727c59cf629cb1dbab589a19d212eb76aa23b49cf525389f4ebc8cb5fce9a1"),
    ("reinserting", b"reinsertingtheprimebasics"),
    ("openssl_cmd", b"openssl enc -d -aes-256-cbc"),
    ("giveitjustonesecond", b"giveitjustonesecondheisenbergsuncertaintyprinciple"),
]

# Catálogo de Answers Too (A)
answers_too = [
    ("causality", p2_str),
    ("ciaobellao", b"ciaobellao"),
    ("matrixsumlist_num", b"6108766549978798108108736759668"),
    ("yinyang", b"yinyang"),
    ("theone", b"theone"),
    ("halfandbetterhalf", b"halfandbetterhalf"),
]

# Fusión Criptográfica entre H, C y A
for (h_name, h_bytes), (c_name, c_bytes) in itertools.product(first_hints, last_commands):
    # Digests de 32 bytes
    d_h = hashlib.sha256(h_bytes).digest()
    d_c = hashlib.sha256(c_bytes).digest()
    
    # 1. XOR de 32 bytes
    xor_hc = bytes(x ^ y for x, y in zip(d_h, d_c))
    add_raw_buffer(xor_hc)
    add_cand(xor_hc.hex())
    add_cand(hashlib.sha256(xor_hc).hexdigest())
    add_cand(hashlib.sha256(xor_hc.hex().encode('ascii')).hexdigest())
    
    # 2. Concatenación de 64 bytes
    concat_hc = d_h + d_c
    concat_ch = d_c + d_h
    add_raw_buffer(concat_hc)
    add_raw_buffer(concat_ch)
    add_cand(hashlib.sha256(concat_hc).hexdigest())
    add_cand(hashlib.sha256(concat_ch).hexdigest())
    
    # 3. Suma y Resta Modular mod 256
    add_raw_buffer(bytes((x + y) % 256 for x, y in zip(d_h, d_c)))
    add_raw_buffer(bytes((x - y) % 256 for x, y in zip(d_h, d_c)))
    
    # 4. Fusión Triple con Answer Too (A)
    for (a_name, a_bytes) in answers_too:
        d_a = hashlib.sha256(a_bytes).digest()
        
        # Triple XOR
        xor_tri = bytes(x ^ y ^ z for x, y, z in zip(d_h, d_c, d_a))
        add_raw_buffer(xor_tri)
        add_cand(xor_tri.hex())
        add_cand(hashlib.sha256(xor_tri).hexdigest())
        add_cand(hashlib.sha256(xor_tri.hex().encode('ascii')).hexdigest())
        
        # Concatenación con directivas de terminal (thispassword + enter)
        h_hex = d_h.hex()
        c_hex = d_c.hex()
        a_hex = d_a.hex()
        
        # shabef anstoo directo
        add_cand(hashlib.sha256(f"{h_hex}{c_hex}{a_hex}".encode('ascii')).hexdigest())
        add_cand(hashlib.sha256(f"{xor_hc.hex()}_{a_hex}".encode('ascii')).hexdigest())
        add_cand(hashlib.sha256(f"{xor_tri.hex()}_enter".encode('ascii')).hexdigest())
        add_cand(f"thispassword_{xor_tri.hex()}")

# Añadir combinaciones directas de los hashes de las 3 fases fundamentales
# h_p1 ("5ac4..."), h_p2 ("eb3e..."), h_p32 ("250f...")
d_p1 = bytes.fromhex(h_p1)
d_p2 = bytes.fromhex(h_p2)
d_p32 = bytes.fromhex(h_p32)

xor_1232 = bytes(x ^ y ^ z for x, y, z in zip(d_p1, d_p2, d_p32))
add_raw_buffer(xor_1232)
add_cand(xor_1232.hex())
add_cand(hashlib.sha256(xor_1232).hexdigest())
add_cand(hashlib.sha256(xor_1232.hex().encode('ascii')).hexdigest())

# Modulación con 'thispassword' y 'enter'
add_cand(f"thispassword{xor_1232.hex()}")
add_cand(f"thispassword_{xor_1232.hex()}")
add_cand(f"{xor_1232.hex()}enter")
add_cand(f"{xor_1232.hex()}_enter")
add_cand(hashlib.sha256(f"thispassword{xor_1232.hex()}enter".encode('ascii')).hexdigest())

print(f"Total candidatos base textuales: {len(candidatos_base)}")
print(f"Total buffers de 32 bytes derivados para SECP256K1: {len(buffers_32_eval)}")

# 4. Evaluación Criptográfica Determinista (/strict-compliance)
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (OpenSSL EVP + SECP256K1)")
print("=" * 80)

resultados = {
    "paso": "4.35",
    "descripcion": "Fusión Forense de Digests Canónicos (H_first ^ C_last ^ A_prev) y Desbloqueo de SalPhaseIon",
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
print("4. RESUMEN DE EJECUCIÓN PASO 4.35")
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

out_file = BASE_DIR / "paso_4_35_results.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en {out_file.name}")
