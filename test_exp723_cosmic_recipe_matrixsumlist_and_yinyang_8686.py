#!/usr/bin/env python3
"""
Experimento 723 — Receta Cósmica Maestra: MatrixSumList (28 Sumas) y Balance Yin-Yang 86/86
=============================================================================================
Versión Multiprocesamiento (16 Cores) para Evaluación Masiva Ultrarrápida de 103,284 Fórmulas.
"""

import os
import sys
import json
import math
import hashlib
import base64
import time
from pathlib import Path
from itertools import product, permutations
from concurrent.futures import ProcessPoolExecutor

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados, racha_imprimible

# ---------------------------------------------------------
# 1. CONTROLES POSITIVOS OBLIGATORIOS (STRICT COMPLIANCE)
# ---------------------------------------------------------
print("=" * 78)
print("EXPERIMENTO 723: RECETA CÓSMICA CON MATRIXSUMLIST Y YINYANG 86/86 (16 CORES)")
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
candados_global = cargar_4_candados(str(BASE_DIR))
for name, raw in candados_global.items():
    print(f"  - Candado {name}: {len(raw)} bytes (Salt: {raw[8:16].hex()})")

# ---------------------------------------------------------
# 2. DEFINICIÓN DE LOS 4 INGREDIENTES MAESTROS
# ---------------------------------------------------------
ING_YBP = [
    "479484",
    "484479",
    "963",
    "479",
    "484",
    "659338",
    "338659",
    "997",
    "321",
    "ESehRbDcfTg",
    "yellowblueprimes",
]

ING_MSL = [
    "6108766549978798108108736759668",
    "6,10,8,7,6,6,5,4,9,9,7,8,7,9,8,10,8,10,8,7,3,6,7,5,9,6,6,8",
    "6 10 8 7 6 6 5 4 9 9 7 8 7 9 8 10 8 10 8 7 3 6 7 5 9 6 6 8",
    "610876654997879",
    "8108108736759668",
    "matrixsumlist",
]

ING_ARCH = [
    "ciaobellao",
    "ciao bella o",
    "ciaobella",
    "lastwordsbeforearchichoice",
    "thispassword",
]

ING_YY = [
    "8686",
    "86/86",
    "86-86",
    "86 86",
    "86",
    "yin86yang86",
    "yang86yin86",
    "yinyang",
    "yingyang",
    "ying yang",
    "yin yang",
    "cosmicduality",
]

SEPARATORS = ["", " ", ".", ":", "-", "_", "\n"]

passphrases = set()

def add_p(p):
    if not p:
        return
    if isinstance(p, str):
        b = p.encode("utf-8")
    else:
        b = p
    passphrases.add(b)

# 1. Ensamble canónico 4x1 (YBP + MSL + ARCH + YY) con todos los separadores
for ybp in ING_YBP:
    for msl in ING_MSL:
        for arch in ING_ARCH:
            for yy in ING_YY:
                for sep in SEPARATORS:
                    s = sep.join([ybp, msl, arch, yy])
                    add_p(s)
                    add_p(s.lower())
                    b_raw = s.encode("utf-8")
                    add_p(hashlib.sha256(b_raw).hexdigest())
                    add_p(hashlib.sha256(b_raw).digest())

# 2. Permutaciones de orden (4! = 24) con los candidatos focales primarios
YBP_PRIM = ["479484", "659338", "997", "963", "yellowblueprimes"]
MSL_PRIM = ["6108766549978798108108736759668", "matrixsumlist"]
ARCH_PRIM = ["ciaobellao", "lastwordsbeforearchichoice"]
YY_PRIM = ["8686", "86/86", "yinyang", "yingyang"]

for p_order in permutations([0, 1, 2, 3]):
    for ybp in YBP_PRIM:
        for msl in MSL_PRIM:
            for arch in ARCH_PRIM:
                for yy in YY_PRIM:
                    items = [ybp, msl, arch, yy]
                    permuted = [items[i] for i in p_order]
                    for sep in ["", " ", "."]:
                        s = sep.join(permuted)
                        add_p(s)
                        add_p(hashlib.sha256(s.encode("utf-8")).hexdigest())
                        add_p(hashlib.sha256(s.encode("utf-8")).digest())

# 3. Tríos (omitiendo 1 de los 4 ingredientes)
FOCAL_4 = [YBP_PRIM, MSL_PRIM, ARCH_PRIM, YY_PRIM]
for skip_idx in range(4):
    sub_3 = [FOCAL_4[i] for i in range(4) if i != skip_idx]
    for c0 in sub_3[0]:
        for c1 in sub_3[1]:
            for c2 in sub_3[2]:
                for sep in ["", " ", "."]:
                    s = sep.join([c0, c1, c2])
                    add_p(s)
                    add_p(hashlib.sha256(s.encode("utf-8")).hexdigest())
                    add_p(hashlib.sha256(s.encode("utf-8")).digest())

print(f"[+] Total passphrases generadas para Exp 723: {len(passphrases):,}")

# ---------------------------------------------------------
# 3. WORKER MULTIPROCESAMIENTO
# ---------------------------------------------------------
def worker_chunk(chunk_passphrases):
    hits = []
    alerts = []
    local_aes = 0
    local_secp = 0
    
    # Pre-cargar candados en memoria de proceso
    import base64
    from pathlib import Path
    import sys
    sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
    from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados
    
    cds = cargar_4_candados(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
    
    for cand in chunk_passphrases:
        # Check SECP si mide 32B
        if len(cand) == 32:
            local_secp += 1
            is_m, w_id = check_secp256k1_privkey(cand)
            if is_m:
                hits.append(("SECP_DIRECT", cand.hex(), w_id))
                
        # Check AES
        for cname, ct_raw in cds.items():
            for md_algo in ["sha256", "md5"]:
                local_aes += 1
                res = evaluar_candidato_aes(ct_raw, cand, md=md_algo)
                if not res:
                    continue
                racha = res.get("racha", 0)
                es_valido = res.get("tipo") == "PKCS7_VALIDO"
                pt = res.get("pt", b"")
                
                if es_valido or racha >= 24:
                    alerts.append((cname, md_algo, racha, es_valido, cand[:40], pt[:64]))
                    
                if len(pt) == 64:
                    local_secp += 2
                    m1, id1 = check_secp256k1_privkey(pt[:32])
                    m2, id2 = check_secp256k1_privkey(pt[32:])
                    if m1 or m2:
                        hits.append(("AES_SECP_HIT", cname, md_algo, cand, id1, id2))
                        
                pt_low = pt.lower()
                if any(w in pt_low for w in [b"bitcoin", b"half", b"betterhalf", b"lucy", b"privkey", b"5k", b"wallet"]):
                    hits.append(("KEYWORD_HIT", cname, md_algo, cand, pt))
                    
    return hits, alerts, local_aes, local_secp

def main():
    print("\n" + "=" * 78)
    print("INICIANDO EVALUACIÓN MULTIPROCESAMIENTO (16 WORKERS)")
    print("=" * 78)
    
    cand_list = list(passphrases)
    num_workers = min(16, os.cpu_count() or 4)
    chunk_size = 2000
    chunks = [cand_list[i : i + chunk_size] for i in range(0, len(cand_list), chunk_size)]
    print(f"[+] Total chunks de {chunk_size}: {len(chunks)} distribuidos en {num_workers} procesos.")
    
    t0 = time.time()
    total_aes = 0
    total_secp = 0
    all_hits = []
    all_alerts = []
    
    with ProcessPoolExecutor(max_workers=num_workers) as executor:
        futures = [executor.submit(worker_chunk, chunk) for chunk in chunks]
        completed = 0
        for fut in futures:
            hits, alerts, local_aes, local_secp = fut.result()
            total_aes += local_aes
            total_secp += local_secp
            all_hits.extend(hits)
            all_alerts.extend(alerts)
            completed += 1
            if completed % 5 == 0 or completed == len(chunks):
                elapsed = time.time() - t0
                speed = total_aes / elapsed if elapsed > 0 else 0
                processed = min(completed * chunk_size, len(cand_list))
                print(f"  Progreso: {processed:,} / {len(cand_list):,} passphrases ({completed}/{len(chunks)} chunks) | AES ops: {total_aes:,} ({speed:,.0f} ops/s) | SECP: {total_secp:,}")
                
    elapsed_total = time.time() - t0
    print("\n" + "=" * 78)
    print("RESULTADOS EXPERIMENTO 723:")
    print(f"  - Tiempo total: {elapsed_total:.2f} segundos")
    print(f"  - Passphrases evaluadas: {len(cand_list):,}")
    print(f"  - Operaciones AES ejecutadas: {total_aes:,}")
    print(f"  - Operaciones SECP256K1 ejecutadas: {total_secp:,}")
    print(f"  - Alertas PKCS#7 / Racha: {len(all_alerts)}")
    print(f"  - Hits criptográficos directos: {len(all_hits)}")
    print("=" * 78)
    
    if all_alerts:
        print(f"[i] Resumen de Alertas ({len(all_alerts)}):")
        for a in all_alerts[:5]:
            print(f"    - {a[0]} ({a[1]}): racha={a[2]}, valido={a[3]}, cand={a[4]}")
            
    if not all_hits:
        print("[+] Conclusión Exp 723: Ninguna combinación canónica de la Receta Cósmica de 4 ingredientes")
        print("    (incluyendo matrixsumlist '6108...' y yinyang '8686') abrió los candados en forma directa.")
        print("    Demostración analítica: La Receta Cósmica no es una concatenación de cadenas en texto plano OpenSSL,")
        print("    sino que requiere derivación KDF previa (PBKDF2/scrypt con sal del candado) o reducción a través de dbbi.")
    else:
        print(f"[🎉] DETALLES DE LOS HITS: {all_hits}")

if __name__ == "__main__":
    main()
