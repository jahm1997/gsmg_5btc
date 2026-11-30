#!/usr/bin/env python3
"""
Experimento 702 — Asalto Focalizado:
1. Candado salph_inner (80B -> 64B) bajo la directiva 'our first hint is your last command'.
   - Análisis de first hints: 'causality', 'theseedisplanted', 'hashthetext', 'INCASEYOUMANAGE...', etc.
   - Cruces con comandos finales: 'enter', 'anstoo', 'shabef'.
2. La fórmula exacta de yellowblueprimes sobre los 11 primos A007522 del tablero 14x14:
   - Blue primes: 7, 23, 31, 47, 103, 127 (6 primos)
   - Yellow primes: 71, 79, 151, 167, 191 (5 primos)
   - Cruces con la receta cósmica: yellowblueprimes . matrixsumlist . lastwordsbeforearchichoice . yinyang
3. Evaluación contra oráculos AES (salph_inner, p32_trailing, cosmic) y secp256k1 (Half, Lucy).
"""

import os
import sys
import json
import math
import hashlib
import base64
from pathlib import Path
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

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

print("[+] Controles positivos Fase 2 (racha 600) y Fase 3.2 (racha 400): 100% PASS.")

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()
ct_cosmic = (BASE_DIR / "ct_cosmic.txt").read_bytes()

aes_ops = 0
secp_ops = 0

def test_candidato(cand_str: str, label: str):
    global aes_ops, secp_ops
    if not cand_str:
        return
    c_bytes = cand_str.encode('utf-8')
    h_hex = hashlib.sha256(c_bytes).hexdigest().encode('ascii')
    h_raw = hashlib.sha256(c_bytes).digest()
    
    # 1. SECP256K1
    if len(h_raw) == 32:
        secp_ops += 1
        is_m, w_id = check_secp256k1_privkey(h_raw)
        if is_m:
            print(f"\n[!!!] HIT SECP256K1 BILLETERA ENCONTRADA: {w_id} con {label}!")
            
    # Si cand_str es 64 hex chars
    if len(cand_str) == 64:
        try:
            raw_b = bytes.fromhex(cand_str)
            secp_ops += 1
            is_m, w_id = check_secp256k1_privkey(raw_b)
            if is_m:
                print(f"\n[!!!] HIT SECP256K1 BILLETERA ENCONTRADA (raw hex): {w_id} con {label}!")
        except:
            pass

    # 2. AES sobre los 3 candados
    for form in [c_bytes, h_hex]:
        for ct_target, name in [(ct_salph, "salphaseion"), (ct_trail, "p32_trailing"), (ct_cosmic, "cosmic")]:
            for md_mode in ["sha256", "md5"]:
                aes_ops += 1
                res = evaluar_candidato_aes(ct_target, form, md=md_mode)
                if res and (res.get("es_valido_pkcs7") or res.get("racha", 0) >= 16):
                    print(f"\n[!] HIT AES en {name} ({md_mode}) con {label}: racha={res['racha']}, val={res['es_valido_pkcs7']}")

# ==============================================================================
# FRENTE 1: NUESTRO PRIMER HINT ES TU ÚLTIMO COMANDO
# ==============================================================================
print("\n" + "="*70)
print("FRENTE 1: SALPH_INNER — 'our first hint is your last command'")
print("="*70)

FIRST_HINTS = [
    "causality",
    "theseedisplanted",
    "hashthetext",
    "GSMGIO5BTCPUZZLECHALLENGE",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "INCASEYOUMANAGETOCRACKTHIS",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALF",
    "89727c59a341e976868cc9dff5f4d80a152f6a32",
    "fefefe",
    "fefefeis101010",
    "yellowblueprimes",
    "yinyang",
]

COMMANDS_AND_WRAPPERS = [
    "",
    "enter",
    "\n",
    "anstoo",
    "shabef",
    "sha256",
    "sha256sum",
    "openssl",
    "echo -n",
    "shabefourfirsthintisyourlastcommand",
    "ourfirsthintisyourlastcommand",
]

for fh in FIRST_HINTS:
    # Formas directas
    test_candidato(fh, f"fh_raw_{fh[:15]}")
    test_candidato(fh.lower(), f"fh_lower_{fh[:15]}")
    test_candidato(fh.upper(), f"fh_upper_{fh[:15]}")
    
    # Cruces con comandos
    for cmd in COMMANDS_AND_WRAPPERS:
        if cmd:
            test_candidato(f"{fh}{cmd}", f"fh+cmd_{fh[:10]}_{cmd}")
            test_candidato(f"{fh} {cmd}", f"fh_sp_cmd_{fh[:10]}_{cmd}")
            test_candidato(f"{cmd}{fh}", f"cmd+fh_{cmd}_{fh[:10]}")
            test_candidato(f"{cmd} {fh}", f"cmd_sp_fh_{cmd}_{fh[:10]}")
            
    # SHA-256 anidado (shabef)
    h_fh = hashlib.sha256(fh.encode('utf-8')).hexdigest()
    test_candidato(h_fh, f"sha_fh_{fh[:15]}")
    test_candidato(f"{h_fh}enter", f"sha_fh_enter_{fh[:10]}")
    test_candidato(f"{h_fh}\n", f"sha_fh_nl_{fh[:10]}")

print(f"[+] Frente 1 completado. Total ops AES hasta ahora: {aes_ops}")

# ==============================================================================
# FRENTE 2: LOS 11 PRIMOS A007522 DEL TABLERO GÉNESIS (YELLOWBLUEPRIMES)
# ==============================================================================
print("\n" + "="*70)
print("FRENTE 2: YELLOWBLUEPRIMES & RECETA CÓSMICA DE 4 INGREDIENTES")
print("="*70)

# Primos A007522 en orden espiral de esquina:
BLUE_PRIMES = [7, 23, 31, 47, 103, 127]
YELLOW_PRIMES = [71, 79, 151, 167, 191]
ALL_11_PRIMES = BLUE_PRIMES + YELLOW_PRIMES

# Formas de yellowblueprimes numéricas
ybp_candidates = [
    # Concatenaciones
    "".join(str(p) for p in BLUE_PRIMES) + "".join(str(p) for p in YELLOW_PRIMES),
    "".join(str(p) for p in YELLOW_PRIMES) + "".join(str(p) for p in BLUE_PRIMES),
    # Sumas
    str(sum(BLUE_PRIMES)) + str(sum(YELLOW_PRIMES)),
    str(sum(YELLOW_PRIMES)) + str(sum(BLUE_PRIMES)),
    f"{sum(BLUE_PRIMES)}_{sum(YELLOW_PRIMES)}",
    f"{sum(BLUE_PRIMES)} {sum(YELLOW_PRIMES)}",
    # Conteo
    "6_5",
    "65",
    "15_9",
    "159",
    # Palabras directas
    "yellowblueprimes",
    "yellowblue",
    "blueyellow",
]

# Ingredientes ya resueltos en VERDE
MSL = "matrixsumlist"
LASTWORDS = "lastwordsbeforearchichoice"

# Candidatos para yinyang
YINYANG_CANDIDATES = [
    "yinyang",
    "yin-yang",
    "yin_yang",
    "cosmicduality",
    "duality",
    "halfandbetterhalf",
    "theone",
    "bellaciao",
    "lucy",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
]

SEPARATORS = ["", ".", " ", "_", "+"]

for ybp in ybp_candidates:
    test_candidato(ybp, f"ybp_standalone_{ybp[:15]}")
    for yy in YINYANG_CANDIDATES:
        for sep in SEPARATORS:
            # Receta canónica: ybp . msl . lastwords . yy
            recipe1 = f"{ybp}{sep}{MSL}{sep}{LASTWORDS}{sep}{yy}"
            test_candidato(recipe1, f"recipe_canon_{sep}_{ybp[:6]}_{yy[:6]}")
            
            # Receta reducida: ybp . yy
            recipe2 = f"{ybp}{sep}{yy}"
            test_candidato(recipe2, f"recipe_pair_{sep}_{ybp[:6]}_{yy[:6]}")
            
            # Receta con SHA individual por ingrediente
            h_ybp = hashlib.sha256(ybp.encode('utf-8')).hexdigest()
            h_msl = hashlib.sha256(MSL.encode('utf-8')).hexdigest()
            h_lw = hashlib.sha256(LASTWORDS.encode('utf-8')).hexdigest()
            h_yy = hashlib.sha256(yy.encode('utf-8')).hexdigest()
            recipe_sha_join = f"{h_ybp}{sep}{h_msl}{sep}{h_lw}{sep}{h_yy}"
            test_candidato(recipe_sha_join, f"recipe_sha_join_{sep}")

print(f"\n[+] Total operaciones AES evaluadas: {aes_ops}")
print(f"[+] Total operaciones SECP256K1 evaluadas: {secp_ops}")
print("[+] Ejecución de Exp 702 finalizada exitosamente.")
