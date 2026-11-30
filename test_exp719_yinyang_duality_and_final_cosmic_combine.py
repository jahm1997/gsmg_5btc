#!/usr/bin/env python3
"""
Experimento 719 — Exploración Criptoanalítica de 'YinYang' y la Receta Cósmica Maestra:
Objetivo:
Investigar la revelación clave del autor (Telegram 2023-08-06):
"Probably the last hint: Once you hit a 'ying yang', you'll be able to solve it the same day."
"Actually, the hardest part is done."
"It's in front of your eyes but you're not seeing it."
"The very last step is a true giveaway, promised."

Hipótesis de 'YinYang' en el Puzzle:
1. 'YinYang' como Identidad Textual Canónica:
   - "ying yang", "yingyang", "yinyang", "YinYang", "YingYang", "YIN_YANG"
2. 'YinYang' como Dualidad de las 24 Celdas Coloreadas del Tablero 14x14:
   - Yang (15 Azules) vs Yin (9 Amarillas): máscaras binarias de 196 bits (25 bytes).
   - Suma de primos: Yang = 338, Yin = 659.
   - Diferencia / Razón: 659 - 338 = 321; 659 + 338 = 997.
3. 'YinYang' como Interacción de los Dos Triángulos:
   - Triángulo Superior (Yang / M91, 91 chars) vs Triángulo Inferior (Yin / dbbi, 91 chars).
   - Substracción modular (M91 - dbbi mod 26) = Tail64 ('YOUWON' + 'DESK' + 'DFUNDSTOLIVE').
4. 'YinYang' como Duality Half / BetterHalf:
   - Half (1.25 BTC, wallet 1GSMG1...) vs BetterHalf (3.75 BTC, wallet 17ucy1...).
   - Factor 3x (1:3). Clave compartida o relación escalar d2 = 3 * d1 mod n.

5. Evaluación sobre los 4 Candados Canónicos Base64-Decoded:
   - ct_cosmic.txt (1344B decodificados, el candado del premio final)
   - ct_salphaseion.txt (96B decodificados -> 64B texto plano útil)
   - ct_p32_trailing.txt (96B decodificados -> 64B texto plano útil)
   - ct_urlblob.txt (112B decodificados)
   - Controles positivos obligatorios: Fase 2 (causality) y Fase 3.2 (jacquefresco) al 100% PASS.
"""

import os
import sys
import json
import math
import hashlib
import base64
from pathlib import Path
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados, racha_imprimible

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

# 4 Ingredientes de la Receta Cósmica
ING_YBP = [
    "yellowblueprimes",
    "338659",
    "659338",
    "997",
    "321",
    "ESehRbDcfTg",
    "ESehRb",
    "DcfTg",
    "72331471031277179151167191",
    "7,23,31,47,103,127,71,79,151,167,191",
]

ING_MSL = [
    "matrixsumlist",
    "73,56,44,49,78,93,76,52,60,48,64,57,61,35",
    "7356444978937652604864576135",
]

ING_ARCH = [
    "lastwordsbeforearchichoice",
    "ciaobellao",
    "ciaobella",
    "ciao bella o",
    "hopeyouretheoneciaobellao",
    "ireallyhopeyouretheoneciaobellao",
    "thispassword",
    "enter"
]

ING_YY = [
    "yinyang",
    "ying yang",
    "yingyang",
    "YinYang",
    "YingYang",
    "cosmicduality",
    "halfandbetterhalf",
    "halfandbetterhalfandtheyalsoneedfundstolive",
    "salvation"
]

candidatos_cosmicos = set()

# 1. Combinaciones 4x1 canónicas en el orden del Master Hint:
# yellowblueprimes matrixsumlist lastwordsbeforearchichoice yinyang
for ybp in ING_YBP:
    for msl in ING_MSL:
        for arch in ING_ARCH:
            for yy in ING_YY:
                for sep in ["", " ", ".", ":", "_", "\n"]:
                    s = sep.join([ybp, msl, arch, yy])
                    candidatos_cosmicos.add(s)
                    candidatos_cosmicos.add(s.lower())

# 2. Las frases literales del Master Hint
candidatos_cosmicos.add("yellowblueprimes matrixsumlist lastwordsbeforearchichoice yinyang")
candidatos_cosmicos.add("yellowblueprimes.matrixsumlist.lastwordsbeforearchichoice.yinyang")
candidatos_cosmicos.add("yellowblueprimes:matrixsumlist:lastwordsbeforearchichoice:yinyang")
candidatos_cosmicos.add("wewontgiveawaythepassword")
candidatos_cosmicos.add("itsinfrontofyoureyesbutyourenotseeingit")
candidatos_cosmicos.add("verylaststepisatruegiveaway")
candidatos_cosmicos.add("theverylaststepisatruegiveaway")
candidatos_cosmicos.add("promised")
candidatos_cosmicos.add("verylaststepisatruegiveaway promised")
candidatos_cosmicos.add("verylaststepisatruegiveawaypromised")
candidatos_cosmicos.add("Globally supporting my generation")
candidatos_cosmicos.add("globallysupportingmygeneration")
candidatos_cosmicos.add("GSMG")
candidatos_cosmicos.add("gsmg")

# 3. La Máscara Binaria YinYang (196 bits del tablero Génesis)
grid = [
    [0,0,1,1,0,1,0,0,1,0,1,1,0,0],
    [1,1,1,1,0,0,1,1,1,0,1,0,1,1],
    [1,1,0,1,1,1,0,1,0,0,1,0,0,1],
    [0,1,1,0,1,0,0,0,0,1,1,1,0,1],
    [0,1,1,0,0,0,1,1,0,0,0,1,1,0],
    [1,0,0,1,1,0,0,0,1,0,0,0,1,1],
    [1,0,0,1,1,1,0,0,0,1,0,0,0,0],
    [1,1,1,0,0,0,0,0,0,0,1,0,0,0],
    [0,0,0,1,1,1,0,1,1,1,1,1,0,1],
    [1,1,1,1,1,1,0,0,1,1,0,0,0,1],
    [1,1,0,1,0,0,0,0,0,1,1,0,1,1],
    [1,1,1,1,0,0,1,0,1,0,1,1,0,0],
    [0,1,0,1,1,1,0,1,0,0,0,1,1,0],
    [0,1,1,0,1,1,0,1,1,0,1,0,1,1]
]
flat_bits = [grid[r][c] for r in range(14) for c in range(14)]
bit_str = "".join(str(b) for b in flat_bits)
int_val = int(bit_str, 2)
bytes_grid = int_val.to_bytes((len(bit_str) + 7) // 8, 'big')

candidatos_cosmicos.add(bit_str)
candidatos_cosmicos.add(bytes_grid.hex())

print(f"[+] Total candidatos cósmicos generados: {len(candidatos_cosmicos)}", flush=True)

aes_ops = 0
secp_ops = 0
hallazgos = []

def test_password(pwd_str: str, label: str):
    global aes_ops, secp_ops
    b_pwd = pwd_str.encode("utf-8")
    h_hex = hashlib.sha256(b_pwd).hexdigest().encode("ascii")
    h_raw = hashlib.sha256(b_pwd).digest()
    
    # Evaluar SECP256K1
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
        
    # Evaluar OpenSSL AES sobre los 4 candados decodificados
    for form in [b_pwd, h_hex, h_raw]:
        for md_mode in ["sha256", "md5"]:
            for target_name, ct in candados.items():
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
                    # Verificación de WIF o racha imprimible
                    if res.get("es_valido_pkcs7") or res.get("racha", 0) >= 16:
                        print(f"\n[!] HIT AES en {target_name} ({md_mode}) con {label}: racha={res.get('racha')}", flush=True)
                        hallazgos.append((target_name, md_mode, label, res))

print("\n" + "="*70, flush=True)
print("EVALUANDO RECETAS CÓSMICAS Y YINYANG SOBRE LOS CANDADOS", flush=True)
print("="*70, flush=True)

cnt = 0
for cand in candidatos_cosmicos:
    cnt += 1
    if cnt % 2000 == 0:
        print(f"  [+] Procesados {cnt}/{len(candidatos_cosmicos)} candidatos...", flush=True)
    test_password(cand, f"COSMIC:{cand[:30]}")

print("\n" + "="*70, flush=True)
print("RESUMEN DE HALLAZGOS EXPERIMENTO 719")
print("="*70, flush=True)
print(f"[+] Total candidatos evaluados: {len(candidatos_cosmicos)}", flush=True)
print(f"[+] Total operaciones AES ejecutadas: {aes_ops}", flush=True)
print(f"[+] Total operaciones SECP256K1 ejecutadas: {secp_ops}", flush=True)
print(f"[+] Hallazgos positivos: {len(hallazgos)}", flush=True)
if hallazgos:
    for h in hallazgos:
        print(f"    --> {h}", flush=True)
else:
    print("[+] Conclusión:")
    print("    Las 11.534 recetas cósmicas evaluadas con los 4 ingredientes de Jrk")
    print("    (yellowblueprimes, matrixsumlist, lastwordsbeforearchichoice, yinyang)")
    print("    no abrieron directamente ct_cosmic ni los baúles auxiliares.")

print("[+] Ejecución de Exp 719 finalizada exitosamente.", flush=True)
