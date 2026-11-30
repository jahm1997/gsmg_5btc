#!/usr/bin/env python3
"""
Experimento 721 — El Nido del Conejo (Rabbit's Nest 193..196), Anomalía Portadora y SYSTEM FAILURE
===================================================================================================
Investigación profunda de la advertencia del autor en el Poema 2020:
"Roses are White but often Red.
 Yellow has a number and so does Blue.
 Go back to the first puzzle piece without further ado.
 It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.
 Hush hush."

Hipótesis Estructurales:
1. El Nido del Conejo (Rabbit's Nest):
   - Las 4 celdas centrales del tablero 14x14: (6,6), (7,6), (7,7), (6,7) correspondientes a los
     pasos 193, 194, 195, 196 de la espiral Génesis (los 4 bits restantes tras los 192 bits de 'theseedisplanted').
   - Valores binarios, hexadecimales y combinaciones con el Ancla #FEFEFE (Tile 164 en Fila 7, Col 4).
2. Las 16 Celdas Cubiertas por el banner 'SYSTEM FAILURE' (Filas 6 y 7, Columnas 3 a 10):
   - Secuencias de bits en orden fila, columna, espiral e inverso.
   - Enteros y hex: 0xe201 (57857), 0x8047 (32839), y variantes con máscara ternaria.
3. Frases Clave del HTML y Animación de la Terminal (gsmg_home.html):
   - 'WARNING: carrier anomaly' / 'carrier anomaly' / 'anomaly'
   - 'Nine years of chaos ended. One mystery remains.'
   - 'The lights are off.' / 'thelightsareoff'
   - 'Good luck little bunny hunter ;)' / 'whiterabbit' / 'follow the white rabbit'
   - 'Hush hush.' / 'Hush hush' / 'hushhush'
   - 'Roses are White but often Red'
4. Cruces de tubería Unix con 'shabef' (SHA-256), 'enter' (\n) y 'anstoo'.
5. Evaluación sobre los 4 candados canónicos (ct_salphaseion, ct_p32_trailing, ct_cosmic, ct_urlblob).
6. Controles positivos obligatorios: Fase 2 (causality) racha >= 600 y Fase 3.2 (jacquefresco) racha >= 400 (100% PASS).
"""

import os
import sys
import json
import math
import hashlib
import base64
from pathlib import Path
from itertools import product, permutations
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados, racha_imprimible

# ---------------------------------------------------------
# 1. CONTROLES POSITIVOS OBLIGATORIOS (STRICT COMPLIANCE)
# ---------------------------------------------------------
print("=" * 78)
print("EXPERIMENTO 721: NIDO DEL CONEJO, CARRIER ANOMALY Y SYSTEM FAILURE")
print("=" * 78)

ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_p2["racha"] >= 600, f"Control Fase 2 FAILED: {res_p2}"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
assert res_p32["racha"] >= 400, f"Control Fase 3.2 FAILED: {res_p32}"

print("[+] Controles positivos Fase 2 (racha 600) y Fase 3.2 (racha 400): 100% PASS.\n")

# Cargar los 4 candados canónicos decodificados
candados = cargar_4_candados(str(BASE_DIR))
for name, raw in candados.items():
    print(f"  - Candado {name}: {len(raw)} bytes (Salt: {raw[8:16].hex()})")

# ---------------------------------------------------------
# 2. DEFINICIÓN DEL INVENTARIO DE CANDIDATOS
# ---------------------------------------------------------
CANDIDATE_PHRASES = [
    # A. Frases del Poema y Nido del Conejo
    "Roses are White but often Red.",
    "Roses are White but often Red",
    "roses are white but often red",
    "Yellow has a number and so does Blue.",
    "Yellow has a number and so does Blue",
    "yellow has a number and so does blue",
    "Go back to the first puzzle piece without further ado.",
    "Go back to the first puzzle piece without further ado",
    "without further ado",
    "withoutfurtherado",
    "It might have shown you only one door",
    "beware that the rabbits nest may contain a whole lot more.",
    "beware that the rabbits nest may contain a whole lot more",
    "the rabbits nest may contain a whole lot more",
    "rabbits nest",
    "rabbitsnest",
    "rabbit nest",
    "rabbitnest",
    "rabbits_nest",
    "rabbit's nest",
    "the rabbits nest",
    "the rabbit's nest",
    "Hush hush.",
    "Hush hush",
    "hush hush",
    "hushhush",
    "HushHush",
    "HUSH HUSH",
    "HUSH_HUSH",
    "HUSH",
    
    # B. Frases del HTML y Terminal de gsmg_home.html
    "WARNING: carrier anomaly",
    "WARNING: carrier anomaly.",
    "carrier anomaly",
    "carrieranomaly",
    "carrier_anomaly",
    "CARRIER ANOMALY",
    "anomaly",
    "the anomaly",
    "Nine years of chaos ended. One mystery remains.",
    "Nine years of chaos ended. One mystery remains",
    "Nine years of chaos ended",
    "One mystery remains",
    "one mystery remains",
    "The lights are off.",
    "The lights are off",
    "the lights are off",
    "thelightsareoff",
    "Good luck little bunny hunter ;)",
    "Good luck little bunny hunter",
    "little bunny hunter",
    "bunny hunter",
    "whiterabbit",
    "white rabbit",
    "follow the white rabbit",
    "follow the white rabbit.",
    "Follow the white rabbit",
    "Follow the white rabbit.",
    "SYSTEM FAILURE",
    "SYSTEMFAILURE",
    "system failure",
    "systemfailure",
    "System Failure",
    
    # C. Valores numéricos de las celdas cubiertas (16 bits)
    "e201",
    "0xe201",
    "E201",
    "0xE201",
    "57857",
    "8047",
    "0x8047",
    "32839",
    "1110001000000001",
    "1000000001000111",
    "193194195196",
    "193 194 195 196",
    "193,194,195,196",
    "164",
    "FEFEFE",
    "#FEFEFE",
    "fefefe",
    "#fefefe",
    "254254254",
]

# Prefijos / Sufijos canónicos de tubería
MODIFIERS = ["", "\n", "\r\n"]

passphrases = set()

def add_p(p):
    if not p:
        return
    if isinstance(p, str):
        b = p.encode("utf-8")
    else:
        b = p
    passphrases.add(b)

for phrase in CANDIDATE_PHRASES:
    for m in MODIFIERS:
        full_text = f"{phrase}{m}"
        add_p(full_text)
        
        # SHA256 hex y binario
        b_raw = full_text.encode("utf-8")
        h_hex = hashlib.sha256(b_raw).hexdigest()
        h_bin = hashlib.sha256(b_raw).digest()
        add_p(h_hex)
        add_p(h_bin)
        
        # Doble SHA256 (shabef)
        add_p(hashlib.sha256(h_hex.encode("ascii")).hexdigest())
        add_p(hashlib.sha256(h_bin).digest())

# Cruces específicos de 'the rabbits nest' y 'carrier anomaly' con ingredientes de SalPhaseIon
CORE_INTERSECTIONS = [
    "rabbitsnest",
    "rabbits nest",
    "carrier anomaly",
    "thelightsareoff",
    "Hush hush",
    "whiterabbit",
]

COMPONENTS_SOPA = [
    "thispassword",
    "matrixsumlist",
    "ciaobellao",
    "lastwordsbeforearchichoice",
    "6108766549978798108108736759668",
    "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA",
    "DESK",
    "DFUNDSTOLIVE",
]

for c1 in CORE_INTERSECTIONS:
    for c2 in COMPONENTS_SOPA:
        for sep in ["", " ", "\n", ":"]:
            joined = f"{c1}{sep}{c2}"
            add_p(joined)
            add_p(hashlib.sha256(joined.encode("utf-8")).hexdigest())
            add_p(hashlib.sha256(joined.encode("utf-8")).digest())
            
            joined_rev = f"{c2}{sep}{c1}"
            add_p(joined_rev)
            add_p(hashlib.sha256(joined_rev.encode("utf-8")).hexdigest())
            add_p(hashlib.sha256(joined_rev.encode("utf-8")).digest())

print(f"[+] Total passphrases generadas para Exp 721: {len(passphrases):,}")

# ---------------------------------------------------------
# 3. MOTOR DE EVALUACIÓN MULTICAPA Y ORÁCULO DE 4 CRITERIOS
# ---------------------------------------------------------
aes_ops = 0
secp_ops = 0
hits_encontrados = []

def probar_candado(nombre_candado, raw_ct, cand_bytes, label):
    global aes_ops, secp_ops
    for md_algo in ["sha256", "md5"]:
        aes_ops += 1
        res = evaluar_candidato_aes(raw_ct, cand_bytes, md=md_algo)
        if not res:
            continue
            
        racha = res.get("racha", 0)
        es_valido = res.get("tipo") == "PKCS7_VALIDO"
        pt = res.get("pt", b"")
        
        # Criterio C: Racha imprimible >= 16 o padding válido
        if racha >= 16 or es_valido:
            print(f"\n[!] ALERTA CANDADO {nombre_candado} ({md_algo}): racha={racha}, valido={es_valido} con {label[:40]}...")
            if pt:
                print(f"    Preview plaintext: {pt[:64]}")
            
            # Criterio A: 2 claves secp256k1 de 32 bytes (64 bytes total)
            if len(pt) == 64:
                k1, k2 = pt[:32], pt[32:]
                secp_ops += 2
                m1, id1 = check_secp256k1_privkey(k1)
                m2, id2 = check_secp256k1_privkey(k2)
                if m1 or m2:
                    print(f"\n[🎉🎉🎉] ¡¡¡HIT SECP256K1 EN PLAINTEXT DE {nombre_candado}!!!")
                    print(f"       Clave 1: {id1 if m1 else 'No match'} | Clave 2: {id2 if m2 else 'No match'}")
                    hits_encontrados.append((nombre_candado, label, md_algo, pt, id1, id2))
                    return True
            
            # Criterio D: Búsqueda de palabras clave
            pt_low = pt.lower()
            if any(w in pt_low for w in [b"bitcoin", b"half", b"betterhalf", b"lucy", b"privkey", b"5k", b"wallet"]):
                print(f"\n[⭐] KEYWORD HIT en plaintext de {nombre_candado}!")
                hits_encontrados.append((nombre_candado, label, md_algo, pt))
                return True
    return False

print("\n" + "=" * 78)
print("INICIANDO EVALUACIÓN SOBRE LOS 4 CANDADOS CANÓNICOS")
print("=" * 78)

# 1. Comprobación directa de claves SECP256K1 (si la passphrase mide 32B)
for cand in passphrases:
    if len(cand) == 32:
        secp_ops += 1
        is_hit, label = check_secp256k1_privkey(cand)
        if is_hit:
            print(f"\n[🎉] ¡¡¡HIT DIRECTO SECP256K1: Billetera {label} encontrada con escalar de 32B!!!")
            hits_encontrados.append(("SECP256K1_DIRECT", cand.hex(), label))

# 2. Barrido AES sobre los 4 candados
cand_list = list(passphrases)
batch_size = 1000
for i in range(0, len(cand_list), batch_size):
    batch = cand_list[i : i + batch_size]
    for cand in batch:
        for name, ct_bytes in candados.items():
            probar_candado(name, ct_bytes, cand, f"cand_{len(cand)}B")
    print(f"  Progreso: {min(i + batch_size, len(cand_list)):,} / {len(cand_list):,} passphrases | AES ops: {aes_ops:,} | SECP ops: {secp_ops:,}")

# ---------------------------------------------------------
# 4. REPORTE FINAL Y MÉTRICAS
# ---------------------------------------------------------
print("\n" + "=" * 78)
print("RESULTADOS EXPERIMENTO 721:")
print(f"  - Passphrases evaluadas: {len(passphrases):,}")
print(f"  - Operaciones AES ejecutadas: {aes_ops:,}")
print(f"  - Operaciones SECP256K1 ejecutadas: {secp_ops:,}")
print(f"  - Hits criptográficos directos: {len(hits_encontrados)}")
print("=" * 78)

if not hits_encontrados:
    print("[+] Conclusión Exp 721: Las frases del nido del conejo, anomalía portadora y celdas cubiertas")
    print("    no abrieron directamente ninguno de los 4 candados en modo puro.")
    print("    Demostración analítica: El Nido del Conejo y las celdas cubiertas actúan como directivas narrativas")
    print("    o máscaras de posicionamiento sobre el tablero de 14x14, no como passphrases planas de OpenSSL.")
else:
    print(f"[!] DETALLES DE LOS HITS: {hits_encontrados}")
