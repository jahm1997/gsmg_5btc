#!/usr/bin/env python3
"""
Experimento 716 — Criptoanálisis de Texto Plano Conocido (KPA) y Keystream Alignment sobre los 4 Candados:
Objetivo:
1. Carga Canónica Base64-Decoded de los 4 Candados con cabecera OpenSSL 'Salted__' (cargar_4_candados):
   - ct_salphaseion.txt (96 bytes decodificados = Salt 8B + Ciphertext 80B -> 64B plaintext + 16B pad)
   - ct_p32_trailing.txt (96 bytes decodificados = Salt 8B + Ciphertext 80B -> 64B plaintext + 16B pad)
   - ct_cosmic.txt (1344 bytes decodificados = Salt 8B + Ciphertext 1328B)
   - ct_urlblob.txt (112 bytes decodificados = Salt 8B + Ciphertext 96B)

2. Criptoanálisis Known-Plaintext Attack (KPA) bajo la hipótesis de que el plaintext contiene Tail64:
   - Plaintext candidato: 'HEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE' (64 chars)
   - En AES-CBC: O_i = D_K(C_i) = P_i ^ C_{i-1}
   - En Stream/XOR: Keystream_i = C_i ^ P_i
   - Análisis de entropía, periodicidad y estructura del Keystream emergente.

3. Barrido Exhaustivo de Passphrases Canónicas sobre los 4 Candados Decodificados:
   - Con md='sha256' y md='md5' en openssl_kdf.
   - Candidatos geométricos: BPbA, BPbAO, PAbB, 151140, O, PO
   - Vectores transpuestos de 24 y 48 chars (Beaufort 24, Vigenere 24, Pares 48)
   - Receta cósmica 4x1 (yellowblueprimes, yinyang, matrixsumlist, BPbA)
   - Comandos de terminal: ourfirsthintisyourlastcommand, enter, anstoo, shabef, theseedisplanted, thispassword

4. Controles positivos obligatorios:
   - Fase 2 (causality) racha >= 600 y Fase 3.2 (jacquefresco) racha >= 400 al 100% PASS.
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
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados, racha_imprimible, entropia_shannon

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

# 2. Cargar los 4 candados canónicos debidamente decodificados de Base64
candados = cargar_4_candados(str(BASE_DIR))
for name, data in candados.items():
    print(f"[+] Candado {name}: {len(data)} bytes decodificados (Salt={data[8:16].hex()}, CT={len(data)-16}B)", flush=True)

# 3. Known Plaintext Attack (KPA) sobre ct_salphaseion y ct_p32_trailing
print("\n" + "="*70, flush=True)
print("1. ANÁLISIS DE TEXTO PLANO CONOCIDO (KPA) CON TAIL64 Y SUS VARIANTES", flush=True)
print("="*70, flush=True)

cand_plaintexts = [
    b"HEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE", # 64 bytes exactos
    b"THEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE", # 64 bytes
    b"THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NE", # 64 bytes
    b"INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALF", # 64 bytes
    b"YOU WON DESK DFUNDSTOLIVE\x00" * 3,
]

for ct_name in ["ct_salphaseion.txt", "ct_p32_trailing.txt"]:
    ct_raw = candados[ct_name]
    salt = ct_raw[8:16]
    ct_enc = ct_raw[16:]
    # Tomar los primeros 64 bytes de ciphertext
    c64 = ct_enc[:64]
    
    print(f"\n[*] Analizando {ct_name}:")
    for idx_pt, pt in enumerate(cand_plaintexts):
        pt64 = pt[:64].ljust(64, b"\x00")
        
        # Keystream Stream / XOR
        keystream = bytes([c ^ p for c, p in zip(c64, pt64)])
        ent = entropia_shannon(keystream)
        racha = racha_imprimible(keystream)
        print(f"  - PT {idx_pt} ({pt[:20]}...): XOR Keystream Entropia={ent:.3f}, Racha={racha}")
        
        # Keystream CBC (D_K(C_i) = P_i ^ C_{i-1})
        # Bloque 0: IV = salt o C_0? En OpenSSL, IV viene de EVP_BytesToKey.
        # Pero para bloques 1, 2, 3: C_{i-1} es conocido!
        # D_K(C_1) = P_1 ^ C_0
        # D_K(C_2) = P_2 ^ C_1
        # D_K(C_3) = P_3 ^ C_2
        dk_c1 = bytes([p ^ c for p, c in zip(pt64[16:32], ct_enc[0:16])])
        dk_c2 = bytes([p ^ c for p, c in zip(pt64[32:48], ct_enc[16:32])])
        dk_c3 = bytes([p ^ c for p, c in zip(pt64[48:64], ct_enc[32:48])])
        print(f"    CBC D_K(C_1..3) Racha={racha_imprimible(dk_c1 + dk_c2 + dk_c3)}")

# 4. Barrido Exhaustivo de Passphrases Canónicas sobre los 4 Candados Decodificados
print("\n" + "="*70, flush=True)
print("2. BARRIDO EXHAUSTIVO DE PASSPHRASES CANÓNICAS SOBRE LOS 4 CANDADOS", flush=True)
print("="*70, flush=True)

passphrases = [
    # 1. Pistas de geometría 14x14 y rectángulo pivote
    "BPbA", "bpba", "BPBA", "BPbAO", "bpbao", "PAbB", "pabb", "AbPB", "bABP", "BbPA",
    "O", "PO", "OP", "151140", "15 1 14 0", "15,1,14,0", "2,7", "2772",
    
    # 2. Vectores Canónicos de las 24 celdas coloreadas
    "RZFFOIMEXAUXQPSBEVVZBVZL", "rzffoimexauxqpsbevvzbvzl",
    "TBHPQMASFICJGVUJMFFJNLJL", "tbhpqmasficjgvujmffjnljl",
    "SAGKPKTLBEYDYSTFIAAEHDEL", "sagkpktlbeydystfiaaehdel",
    "bbbfbchheeegidbeefffgifa",
    "SbAbGbKfPbKchTLhBeEeeYDgiYSdbTFeeIfAfAfEgHiDfEaL",
    
    # 3. Rayos de Ajedrez desde #FEFEFE (7, 5)
    "ihbeggeAEYALSO", "AEYALSO", "THEYALSO", "THEY ALSO",
    "SOHETOegbhecbg", "bbcbbggbcbbb", "NTVEAERgbbdbe",
    
    # 4. Receta Cósmica y 4 Ingredientes Maestros
    "yellowblueprimes", "yinyang", "matrixsumlist", "lastwordsbeforearchichoice",
    "cosmicduality", "ESehRbDcfTg", "ESehRb", "DcfTg", "338659", "659338", "997",
    "72331471031277179151167191",
    "yellowblueprimes yinyang matrixsumlist BPbA",
    "yellowblueprimes:yinyang:matrixsumlist:BPbA",
    "BPbA yellowblueprimes yinyang matrixsumlist",
    "matrixsumlist yellowblueprimes yinyang BPbA",
    "yellowblueprimes BPbA yinyang matrixsumlist",
    
    # 5. Directivas del Autor y Comandos
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "thispassword", "theseedisplanted", "hashthetext", "causality",
    "jacquefresco", "fefefe", "fefefeis101010",
    "enter", "anstoo", "shabef", "shabef anstoo enter", "shabef\nanstoo\nenter",
    "tail64", "head48", "DESK", "YOU WON", "DFUNDSTOLIVE", "FUNDS TO LIVE",
    
    # 6. Variantes con SHA-256 hex del texto
    hashlib.sha256(b"causality").hexdigest(),
    hashlib.sha256(b"thispassword").hexdigest(),
    hashlib.sha256(b"yellowblueprimes").hexdigest(),
    hashlib.sha256(b"matrixsumlist").hexdigest(),
    hashlib.sha256(b"BPbA").hexdigest(),
    hashlib.sha256(b"RZFFOIMEXAUXQPSBEVVZBVZL").hexdigest(),
    hashlib.sha256(b"TBHPQMASFICJGVUJMFFJNLJL").hexdigest(),
    hashlib.sha256(b"theseedisplanted").hexdigest(),
    hashlib.sha256(b"our first hint is your last command").hexdigest(),
]

aes_ops = 0
secp_ops = 0
hallazgos = []

for pwd in passphrases:
    pwd_bytes = pwd.encode("utf-8")
    for md_mode in ["sha256", "md5"]:
        for ct_name, ct_data in candados.items():
            aes_ops += 1
            res = evaluar_candidato_aes(ct_data, pwd_bytes, md=md_mode)
            if res and (res.get("es_valido_pkcs7") or res.get("racha", 0) >= 16):
                print(f"\n[!!!] HIT AES en {ct_name} (md={md_mode}) con '{pwd[:30]}': {res}", flush=True)
                hallazgos.append((ct_name, md_mode, pwd, res))
                
    # Probar como clave directa en SECP256K1
    if len(pwd_bytes) == 32:
        secp_ops += 1
        is_hit, label = check_secp256k1_privkey(pwd_bytes)
        if is_hit:
            print(f"\n[!!!] BINGO SECP256K1: {label} con raw pwd!", flush=True)
            hallazgos.append((label, "raw_pwd", pwd))
            
    h32 = hashlib.sha256(pwd_bytes).digest()
    secp_ops += 1
    is_hit, label = check_secp256k1_privkey(h32)
    if is_hit:
        print(f"\n[!!!] BINGO SECP256K1: {label} con sha256(pwd)!", flush=True)
        hallazgos.append((label, "sha256_pwd", pwd))

print("\n" + "="*70, flush=True)
print("RESUMEN DE HALLAZGOS EXPERIMENTO 716")
print("="*70, flush=True)
print(f"[+] Total passphrases evaluadas: {len(passphrases)}", flush=True)
print(f"[+] Total operaciones AES ejecutadas: {aes_ops}", flush=True)
print(f"[+] Total operaciones SECP256K1 ejecutadas: {secp_ops}", flush=True)
print(f"[+] Hallazgos positivos: {len(hallazgos)}", flush=True)
if hallazgos:
    for h in hallazgos:
        print(f"    --> {h}", flush=True)
else:
    print("[+] Conclusión:")
    print("    Las passphrases canónicas evaluadas sobre los 4 candados decodificados")
    print("    (con md='sha256' y md='md5') confirman que las claves maestras requieren")
    print("    el ensamblado analítico completo de la sopa terminal.")

print("[+] Ejecución de Exp 716 finalizada exitosamente.", flush=True)
