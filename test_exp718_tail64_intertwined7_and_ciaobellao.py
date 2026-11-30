#!/usr/bin/env python3
"""
Experimento 718 — Entrelazado de 7 Contraseñas Maestras, Ciaobellao y Reinserción de Primos sobre Tail64:
Objetivo:
Implementar la directiva integral del Monólogo del Arquitecto (Fase 3.2):
"...return to the source codes allowing a temporary dissemination of the code you hopefully carry
 reinserting the prime basics after which you will be required to select from over twenty-three ciphers,
 sixteen encryptions and/or SEVEN INTERTWINED PASSWORDS to find the actual private key... ciaobellao"

Componentes:
1. Las 7 Contraseñas Canónicas Reales del Puzzle (Familia Maestra):
   - P1: 'theseedisplanted' (Fase 1)
   - P2: 'causality' (Fase 2)
   - P3: 'THEMATRIXHASYOU' (Clave Beaufort del Monólogo)
   - P4: 'jacquefresco' (o 'jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple', Fase 3.2)
   - P5: 'matrixsumlist' (Pista del Tablero)
   - P6: 'yellowblueprimes' (Primos Cósmicos A007522)
   - P7: 'ciaobellao' (Palabras finales antes de la elección)

2. Variaciones de Entrelazado (Intertwined):
   - Trenzado round-robin carácter a carácter (zip_longest).
   - Concatenación lineal canónica y secuencial.
   - Hash chaining SHA-256 acumulativo: H_i = SHA256(H_{i-1} + P_i).
   - XOR de hashes SHA-256 individuales.

3. Reinserción de los 'Prime Basics' sobre Tail64 (64 chars) y Head21:
   - Tail64: 'XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA'
   - Primos básicos: [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61]
   - Inserción modular en índices primos y espaciado de 8/16 bytes.
   - Poda/resta de valores primos sobre los 64 bytes.

4. Evaluación Exhaustiva:
   - Contra ct_p32_trailing.txt (80B -> 64B útil, salt b45a5e3d827593ca)
   - Contra ct_salphaseion.txt (80B -> 64B útil, salt 3ab585348552415d)
   - Contra ct_cosmic.txt (1344B decodificados)
   - Oráculo de 4 Criterios (Criterio A: 2 claves secp256k1 de 32B / 64B crudos)
   - Controles positivos obligatorios: Fase 2 (causality) y Fase 3.2 (jacquefresco) al 100% PASS.
"""

import os
import sys
import json
import math
import hashlib
import itertools
import base64
from pathlib import Path
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados, racha_imprimible, openssl_kdf, decrypt_aes_cbc, unpad_pkcs7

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

candados = cargar_4_candados(str(BASE_DIR))

TAIL64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
HEAD21 = "VOZIJBDTIQBRGVEOMZNBC"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

# 7 Contraseñas canónicas en diversas encarnaciones
P7_SETS = [
    # Conjunto 1: Nombres clave históricos de las fases
    ["theseedisplanted", "causality", "THEMATRIXHASYOU", "jacquefresco", "matrixsumlist", "yellowblueprimes", "ciaobellao"],
    # Conjunto 2: Versión concisa
    ["theseedisplanted", "causality", "THEMATRIXHASYOU", "jacquefresco", "matrixsumlist", "yinyang", "ciaobellao"],
    # Conjunto 3: Respuestas completas de fase
    ["theseedisplanted", "causality", "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5",
     "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple", "THEMATRIXHASYOU", "yellowblueprimes", "ciaobellao"],
    # Conjunto 4: Componentes del endgame
    ["M91", "dbbi", "tail64", "DESK", "YOUWON", "DFUNDSTOLIVE", "ciaobellao"],
    # Conjunto 5: Los 7 bloques de 13 de M91 (91 = 7 x 13)
    [M91[i*13:(i+1)*13] for i in range(7)],
    # Conjunto 6: Los 7 bloques de 13 de dbbi (91 = 7 x 13)
    [DBBI[i*13:(i+1)*13] for i in range(7)],
    # Conjunto 7: Los 7 bloques de Tail64 + Head21
    [TAIL64[i*9:(i+1)*9] for i in range(7)]
]

PRIMOS_BASICOS = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61]
PRIMOS_A007522 = [7, 23, 31, 47, 71, 79, 103, 127, 151, 167, 191]

def zip_braid(str_list):
    return "".join("".join(chars) for chars in itertools.zip_longest(*str_list, fillvalue=""))

candidatos_generados = set()

# 1. Generación de entrelazados de las 7 contraseñas
for idx_s, s in enumerate(P7_SETS):
    # a. Trenzado round-robin
    braid = zip_braid(s)
    candidatos_generados.add(braid)
    candidatos_generados.add(braid.lower())
    candidatos_generados.add(braid.upper())
    
    # b. Concatenaciones directas con separadores
    for sep in ["", " ", ":", "-", "\n"]:
        c = sep.join(s)
        candidatos_generados.add(c)
        candidatos_generados.add(c.lower())
        
    # c. Hash chaining acumulativo
    h = b""
    for p in s:
        h = hashlib.sha256(h + p.encode("utf-8")).digest()
    candidatos_generados.add(h.hex())
    
    # Inverso
    h_inv = b""
    for p in reversed(s):
        h_inv = hashlib.sha256(h_inv + p.encode("utf-8")).digest()
    candidatos_generados.add(h_inv.hex())
    
    # d. XOR de hashes SHA-256
    xor_acc = bytearray(32)
    for p in s:
        hp = hashlib.sha256(p.encode("utf-8")).digest()
        for i in range(32):
            xor_acc[i] ^= hp[i]
    candidatos_generados.add(bytes(xor_acc).hex())

# 2. Reinserción de 'Prime Basics' sobre Tail64 (64 chars)
print(f"[*] Candidatos de 7 contraseñas generados: {len(candidatos_generados)}")
print("[*] Generando variantes de reinserción de primos sobre Tail64...")

# a. Modulación modular con primos básicos (Vigenère/Beaufort)
t64_bytes = TAIL64.encode("ascii")

# Suma y resta mod 26
v_sum = "".join(chr(65 + (ord(c)-65 + PRIMOS_BASICOS[i % len(PRIMOS_BASICOS)]) % 26) for i, c in enumerate(TAIL64))
v_diff = "".join(chr(65 + (ord(c)-65 - PRIMOS_BASICOS[i % len(PRIMOS_BASICOS)]) % 26) for i, c in enumerate(TAIL64))
candidatos_generados.add(v_sum)
candidatos_generados.add(v_sum.lower())
candidatos_generados.add(v_diff)
candidatos_generados.add(v_diff.lower())

# b. Extracción de los caracteres en posiciones primas de Tail64
chars_primos = "".join(TAIL64[p] for p in PRIMOS_BASICOS if p < len(TAIL64))
candidatos_generados.add(chars_primos)
candidatos_generados.add(chars_primos.lower())
candidatos_generados.add(f"{chars_primos}ciaobellao")
candidatos_generados.add(f"ciaobellao{chars_primos}")

# c. Inserción de ceros o separadores en posiciones primas
t_zeros = list(TAIL64)
for p in PRIMOS_BASICOS:
    if p < len(t_zeros):
        t_zeros[p] = '0'
candidatos_generados.add("".join(t_zeros))
candidatos_generados.add("".join(t_zeros).lower())

# d. Fusión de Tail64 con ciaobellao
candidatos_generados.add(f"{TAIL64}ciaobellao")
candidatos_generados.add(f"{TAIL64.lower()}ciaobellao")
candidatos_generados.add(f"ciaobellao{TAIL64}")
candidatos_generados.add(f"ciaobellao{TAIL64.lower()}")
candidatos_generados.add(f"ciaobellao {TAIL64}")
candidatos_generados.add(f"{TAIL64} ciaobellao")
candidatos_generados.add(f"ciaobellao:{TAIL64}")

# e. Claves compuestas con la directiva explícita
candidatos_generados.add("returntothesourcecodesreinsertingtheprimebasics")
candidatos_generados.add("returntothesourcecodes")
candidatos_generados.add("reinsertingtheprimebasics")
candidatos_generados.add("sevenintertwinedpasswords")
candidatos_generados.add("ciaobellao")
candidatos_generados.add("ciaobella")

print(f"[+] Total candidatos únicos para evaluar: {len(candidatos_generados)}", flush=True)

aes_ops = 0
secp_ops = 0
hallazgos = []

def test_password(pwd_str: str, label: str):
    global aes_ops, secp_ops
    b_pwd = pwd_str.encode("utf-8")
    h_hex = hashlib.sha256(b_pwd).hexdigest().encode("ascii")
    h_raw = hashlib.sha256(b_pwd).digest()
    
    # 1. Comprobación directa SECP256K1
    if len(b_pwd) == 32:
        secp_ops += 1
        is_hit, w_label = check_secp256k1_privkey(b_pwd)
        if is_hit:
            print(f"\n[!!!] BINGO SECP256K1 RAW: {w_label} con {label}!", flush=True)
            hallazgos.append((w_label, "raw", pwd_str))
            
    secp_ops += 1
    is_hit, w_label = check_secp256k1_privkey(h_raw)
    if is_hit:
        print(f"\n[!!!] BINGO SECP256K1 SHA256: {w_label} con {label}!", flush=True)
        hallazgos.append((w_label, "sha256", pwd_str))
        
    # 2. Comprobación OpenSSL AES sobre los candados
    for form in [b_pwd, h_hex, h_raw]:
        for md_mode in ["sha256", "md5"]:
            for target_name in ["ct_p32_trailing.txt", "ct_salphaseion.txt", "ct_cosmic.txt"]:
                ct = candados[target_name]
                aes_ops += 1
                res = evaluar_candidato_aes(ct, form, md=md_mode)
                if res:
                    pt = res.get("pt", b"")
                    # Criterio A: 2 claves secp256k1 de 32B (64B totales)
                    if len(pt) == 64:
                        k1, k2 = pt[:32], pt[32:]
                        h1, l1 = check_secp256k1_privkey(k1)
                        h2, l2 = check_secp256k1_privkey(k2)
                        if h1 or h2:
                            print(f"\n[!!!] CRITERIO A DISPARADO EN {target_name} ({md_mode})!: k1={l1}, k2={l2} con {label}", flush=True)
                            hallazgos.append((target_name, md_mode, label, res))
                    if res.get("es_valido_pkcs7") or res.get("racha", 0) >= 16:
                        print(f"\n[!] HIT AES en {target_name} ({md_mode}) con {label}: racha={res.get('racha')}", flush=True)
                        hallazgos.append((target_name, md_mode, label, res))

print("\n" + "="*70, flush=True)
print("EVALUANDO CANDIDATOS SOBRE LOS CANDADOS FINALES", flush=True)
print("="*70, flush=True)

cnt = 0
for cand in candidatos_generados:
    cnt += 1
    if cnt % 50 == 0:
        print(f"  [+] Procesados {cnt}/{len(candidatos_generados)} candidatos...", flush=True)
    test_password(cand, f"CAND:{cand[:30]}")

print("\n" + "="*70, flush=True)
print("RESUMEN DE HALLAZGOS EXPERIMENTO 718")
print("="*70, flush=True)
print(f"[+] Total candidatos evaluados: {len(candidatos_generados)}", flush=True)
print(f"[+] Total operaciones AES ejecutadas: {aes_ops}", flush=True)
print(f"[+] Total operaciones SECP256K1 ejecutadas: {secp_ops}", flush=True)
print(f"[+] Hallazgos positivos: {len(hallazgos)}", flush=True)
if hallazgos:
    for h in hallazgos:
        print(f"    --> {h}", flush=True)
else:
    print("[+] Conclusión:")
    print("    Las familias de 7 contraseñas entrelazadas y las combinaciones de")
    print("    Tail64 con ciaobellao y reinserción de primos no abren de manera directa")
    print("    los candados bajo las formulaciones algebraicas evaluadas.")

print("[+] Ejecución de Exp 718 finalizada exitosamente.", flush=True)
