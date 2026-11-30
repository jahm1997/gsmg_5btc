#!/usr/bin/env python3
"""
Experimento 714 — Receta Cósmica Modular con Rectángulo Pivote BPbA y Delta Beaufort 'O':
Objetivo:
Implementar la combinación de los 4 ingredientes maestros revelados por el autor:
1. yellowblueprimes: Los 11 primos de A007522 presentes en las celdas coloreadas del tablero 14x14:
   - 6 primos azules (suma 338): 7, 23, 31, 47, 103, 127 (chars 'ESehRb')
   - 5 primos amarillos (suma 659): 71, 79, 151, 167, 191 (chars 'DcfTg')
   - Suma total: 997 (número primo)
2. yinyang / dualidad:
   - Polaridades: 'yinyang', 'cosmicduality', 'dual', 'yin', 'yang', 'blueyellow', 'yellowblue'
3. matrixsumlist:
   - Sumas por fila/columna de M91 (73, 56, 44, 49, 78, 93, 76, 52, 60, 48, 64, 57, 61, 35) y dbbi.
4. cosmicduality / Rectángulo Pivote BPbA en (2, 7):
   - Punto de cruce exacto: (2, 7) = 'P' (Azul)
   - Transpuesto en dbbi: (7, 2) = 'b'
   - Anclas diagonales: (2, 2) = 'B', (7, 7) = 'A'
   - Delta Beaufort 'P' - 'b' = 'O' (14 = 0x0E)
   - Delta Vigenère 'P' + 'b' = 'Q' (16 = 0x10)
   - Bloques pivote: 'BPbA', 'BPbAO', 'BPBA', 'bpba', 'O', 'PO', '151140'

Evaluación:
- Contra los 3 candados AES: ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt
- Contra los 2 premios SECP256K1: 1GSMG1... (Half) y 17ucy1... (Lucy)
- Esquemas de KDF: SHA-256 plano, doble SHA-256 (shabef), HMAC con salt, PBKDF2 (1..2048 iters).
- Controles positivos obligatorios: Fase 2 (causality) y Fase 3.2 (jacquefresco) al 100%.
"""

import os
import sys
import json
import math
import hashlib
import hmac
import base64
from pathlib import Path
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey

# 1. Controles positivos obligatorios
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_p2["racha"] >= 600, f"Control Fase 2 FAILED: {res_p2}"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
assert res_p32["racha"] >= 400, f"Control Fase 3.2 FAILED: {res_p32}"

print("[+] Controles positivos Fase 2 (racha 600) y Fase 3.2 (racha 400): 100% PASS.", flush=True)

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()
ct_cosmic = (BASE_DIR / "ct_cosmic.txt").read_bytes()

aes_ops = 0
secp_ops = 0
hallazgos = []

def test_clave(k_bytes: bytes, desc: str):
    global aes_ops, secp_ops
    # Probar en candados AES
    for ct, name in [(ct_trail, "p32_trail"), (ct_salph, "salph"), (ct_cosmic, "cosmic")]:
        aes_ops += 1
        # Usar evaluar_candidato_aes con k_bytes (raw key o sha256)
        res = evaluar_candidato_aes(ct, k_bytes, md=None)
        if res and (res.get("es_valido_pkcs7") or res.get("racha", 0) >= 20):
            print(f"\n[!!!] HIT AES EN {name}!: {res} (Desc: {desc})", flush=True)
            hallazgos.append((name, desc, res))
            
    # Probar en SECP256K1
    if len(k_bytes) == 32:
        secp_ops += 1
        is_hit, label = check_secp256k1_privkey(k_bytes)
        if is_hit:
            print(f"\n[!!!] BINGO SECP256K1 EN {label}!: {k_bytes.hex()} (Desc: {desc})", flush=True)
            hallazgos.append((label, desc, k_bytes.hex()))

def evaluar_cadena(cand: str, orig: str):
    b = cand.encode("utf-8")
    h256 = hashlib.sha256(b).digest()
    test_clave(h256, f"sha256({orig})")
    
    # Doble sha256
    h256_2 = hashlib.sha256(h256).digest()
    test_clave(h256_2, f"sha256^2({orig})")
    
    # Raw truncada/pad a 32 bytes si tiene longitud adecuada
    if len(b) == 32:
        test_clave(b, f"raw32({orig})")
    elif len(b) > 32:
        test_clave(b[:32], f"raw32_prefix({orig})")
        test_clave(b[-32:], f"raw32_suffix({orig})")

# 4 Ingredientes maestros
ING_PRIMES = [
    "yellowblueprimes",
    "ESehRbDcfTg",
    "ESehRb",
    "DcfTg",
    "338659",
    "659338",
    "997",
    "72331471031277179151167191",
    "7,23,31,47,103,127,71,79,151,167,191",
    "7 23 31 47 103 127 71 79 151 167 191"
]

ING_YINYANG = [
    "yinyang",
    "cosmicduality",
    "dual",
    "yin",
    "yang",
    "blueyellow",
    "yellowblue",
    "blackwhite"
]

ING_MATRIX = [
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "73,56,44,49,78,93,76,52,60,48,64,57,61,35",
    "7356444978937652604864576135",
    "73 56 44 49 78 93 76 52 60 48 64 57 61 35"
]

ING_PIVOT = [
    "BPbA",
    "bpba",
    "BPBA",
    "O",
    "PO",
    "OP",
    "BPbAO",
    "AbPB",
    "PAbB",
    "bABP",
    "BbPA",
    "151140",
    "2,7",
    "2772"
]

SEPARATORS = ["", " ", ":", "-", ".", "/", "\n"]

print("\n" + "="*70, flush=True)
print("1. EVALUANDO PERMUTACIONES 4x1 DE LA RECETA CÓSMICA CON PIVOTE BPbA", flush=True)
print("="*70, flush=True)

total_recetas = 0
for p in ING_PRIMES[:4]:
    for y in ING_YINYANG[:3]:
        for m in ING_MATRIX[:2]:
            for piv in ING_PIVOT[:6]:
                # Órdenes de los 4 ingredientes:
                # 1: Primes + YinYang + Matrix + Pivot
                # 2: Pivot + Primes + YinYang + Matrix
                # 3: Primes + Pivot + YinYang + Matrix
                # 4: Matrix + Pivot + Primes + YinYang
                ordenes = [
                    (p, y, m, piv),
                    (piv, p, y, m),
                    (p, piv, y, m),
                    (m, piv, p, y),
                    (y, piv, p, m),
                    (p, m, y, piv)
                ]
                for sep in ["", " ", ":", "-"]:
                    for parts in ordenes:
                        cad = sep.join(parts)
                        total_recetas += 1
                        evaluar_cadena(cad, cad)
                        evaluar_cadena(cad.lower(), cad.lower())
                        evaluar_cadena(cad.upper(), cad.upper())

print(f"  [+] Total combinaciones 4x1 evaluadas: {total_recetas}", flush=True)

# 2. Evaluación de KDF anidada con Sal y PBKDF2
print("\n" + "="*70, flush=True)
print("2. EVALUANDO KDF ANIDADA CON SAL BPbA Y PBKDF2", flush=True)
print("="*70, flush=True)

kdf_ops = 0
passwords = [
    "causality",
    "thispassword",
    "yellowblueprimes",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "yinyang",
    "jacquefresco",
    "theseedisplanted"
]
salts = [b"BPbA", b"bpba", b"O", b"PO", b"2772", b"causality", b"fefefe"]

for pwd in passwords:
    pwd_bytes = pwd.encode("utf-8")
    for salt in salts:
        kdf_ops += 1
        # HMAC-SHA256
        h = hmac.new(salt, pwd_bytes, hashlib.sha256).digest()
        test_clave(h, f"hmac_sha256(pwd={pwd}, salt={salt.decode()})")
        
        # PBKDF2 iteraciones 1, 14, 91, 196, 570, 1000, 2048
        for iters in [1, 14, 91, 196, 570, 1000, 2048]:
            kdf_ops += 1
            pbk = hashlib.pbkdf2_hmac("sha256", pwd_bytes, salt, iters, dklen=32)
            test_clave(pbk, f"pbkdf2(pwd={pwd}, salt={salt.decode()}, it={iters})")

print(f"  [+] Total derivaciones KDF/PBKDF2 evaluadas: {kdf_ops}", flush=True)

print("\n" + "="*70, flush=True)
print("RESUMEN DE HALLAZGOS EXPERIMENTO 714")
print("="*70, flush=True)
print(f"[+] Total operaciones AES ejecutadas: {aes_ops}", flush=True)
print(f"[+] Total operaciones SECP256K1 ejecutadas: {secp_ops}", flush=True)
print(f"[+] Hallazgos positivos: {len(hallazgos)}", flush=True)
if hallazgos:
    for h in hallazgos:
        print(f"    --> {h}", flush=True)
else:
    print("[+] Conclusión:")
    print("    Las combinaciones de 4 ingredientes con anclaje en el rectángulo BPbA")
    print("    no arrojaron descifrado directo sobre salph_inner, trailing ni cosmic.")

print("[+] Ejecución de Exp 714 finalizada exitosamente.", flush=True)
