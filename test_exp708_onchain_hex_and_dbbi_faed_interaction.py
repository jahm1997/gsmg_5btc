#!/usr/bin/env python3
"""
Experimento 708 — Análisis Forense de Hex On-Chain vs dbbi (91) y faed (570):
Pregunta del usuario: "¿Esos hex dan algún texto que sirva para estudiar dbbi o faed? Quizás sea algo oculto..."

Investigación:
1. Datos Hex On-Chain extraídos:
   - Clave pública 1GSMG1 (64 bytes): PX y PY.
   - Hash160 de 1GSMG1 (20 bytes): a9553269572a317e39f0f518cb87c1a0ee1dbae4
   - Hash160 de Lucy (20 bytes): 4bc468447fe1b048ad030a2f9a125478eabc4ed6
   - TXIDs de los Halvings: 2aa9a4a9... y 88cdb3cd...
   - Firmas (r_i, s_i) de las transacciones (6 pares de 32 bytes).
2. Conversión a Base 9 (alfabeto 'a'..'i'):
   - ¿Produce alguno de estos enteros un texto en Base 9 que se alinee o contenga subcadenas de dbbi o faed?
3. Operaciones algebraicas mod 9 y mod 26:
   - (dbbi[k] +/- hex_base9[k]) mod 9
   - (dbbi[k] +/- hex_bytes[k]) mod 26
   - Correlación de n-gramas e Índice de Coincidencia (IC).
4. Verificación de candados AES (salph_inner, p32_trailing, cosmic) y SECP256K1.
5. Controles positivos: Fase 2 (causality) y Fase 3.2 (jacquefresco).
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

with open(BASE_DIR / "bloques_salphaseion.json", "r") as f:
    soup_data = json.load(f)

dbbi = soup_data["dbbi"]
faed = soup_data["faed"]

# Hex data on-chain
PX_HEX = "f4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464"
PY_HEX = "9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559"
H160_HALF = "a9553269572a317e39f0f518cb87c1a0ee1dbae4"
H160_LUCY = "4bc468447fe1b048ad030a2f9a125478eabc4ed6"
TX1_ID = "2aa9a4a90be819d5122d70c993280785a0508f163521e7b38cebb4db0b071b13"
TX2_ID = "88cdb3cdca12b471551b1b26188508a14ca5fd8a415223ffb7c190381c9b9df3"

def to_base9(val: int) -> str:
    if val == 0:
        return "a"
    digits = []
    while val > 0:
        digits.append(chr(ord('a') + (val % 9)))
        val //= 9
    return "".join(reversed(digits))

# Convertir hex a base 9
hex_items = [
    ("PX", int(PX_HEX, 16)),
    ("PY", int(PY_HEX, 16)),
    ("PX+PY", int(PX_HEX + PY_HEX, 16)),
    ("H160_HALF", int(H160_HALF, 16)),
    ("H160_LUCY", int(H160_LUCY, 16)),
    ("H160_BOTH", int(H160_HALF + H160_LUCY, 16)),
    ("TX1_ID", int(TX1_ID, 16)),
    ("TX2_ID", int(TX2_ID, 16)),
]

print("\n" + "="*70)
print("FRENTE 1: CONVERSIÓN DE HEX ON-CHAIN A BASE 9 (a..i)")
print("="*70)

base9_map = {}
for name, val_int in hex_items:
    b9_str = to_base9(val_int)
    base9_map[name] = b9_str
    print(f"{name:12} ({len(b9_str):3d} chars base-9): {b9_str[:40]}... (ends: {b9_str[-15:]})")
    
    # Comprobar si subcadenas de b9_str aparecen en dbbi o faed
    for sublen in [5, 6, 7, 8]:
        for i in range(len(b9_str) - sublen + 1):
            sub = b9_str[i : i + sublen]
            if sub in dbbi:
                print(f"  [COINCIDENCIA DBBI] {name}[{i}:{i+sublen}] = '{sub}' encontrada en dbbi!")
            if sub in faed:
                print(f"  [COINCIDENCIA FAED] {name}[{i}:{i+sublen}] = '{sub}' encontrada en faed!")

# ==============================================================================
# FRENTE 2: OPERACIONES MODULARES ENTRE DBBI Y HEX ON-CHAIN
# ==============================================================================
print("\n" + "="*70)
print("FRENTE 2: CRUCE MODULAR MOD 26 ENTRE DBBI Y BYTES ON-CHAIN")
print("="*70)

# M91 y dbbi tienen 91 caracteres
# Si extendemos PX+PY (64 bytes) a 91 bytes o repetimos
px_py_bytes = bytes.fromhex(PX_HEX + PY_HEX) # 64 bytes
h160_bytes = bytes.fromhex(H160_HALF + H160_LUCY) # 40 bytes

ENGLISH_COMMON = {"THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "BUT", "HIS", "FROM", "THEY", "SAY", "HER", "SHE", "WILL", "ONE", "ALL", "WOULD", "THERE", "THEIR", "WHAT", "OUT", "ABOUT", "WHO", "GET", "WHICH", "GO", "ME", "MAKE", "CAN", "LIKE", "TIME", "NO", "JUST", "HIM", "KNOW", "TAKE", "PEOPLE", "INTO", "YEAR", "YOUR", "GOOD", "SOME", "COULD", "THEM", "SEE", "OTHER", "THAN", "THEN", "NOW", "LOOK", "ONLY", "COME", "ITS", "OVER", "THINK", "ALSO", "BACK", "AFTER", "USE", "TWO", "HOW", "OUR", "WORK", "FIRST", "WELL", "WAY", "EVEN", "NEW", "WANT", "BECAUSE", "ANY", "THESE", "GIVE", "DAY", "MOST", "US", "KEY", "KEYS", "HALF", "BITCOIN", "BTC", "SEED", "SEEDS", "DESK", "QUIT", "PRIVATE"}

aes_ops = 0
secp_ops = 0

def test_cand(cand_str: str, label: str):
    global aes_ops, secp_ops
    if not cand_str:
        return
    c_bytes = cand_str.encode('utf-8')
    h_hex = hashlib.sha256(c_bytes).hexdigest().encode('ascii')
    h_raw = hashlib.sha256(c_bytes).digest()
    
    if len(h_raw) == 32:
        secp_ops += 1
        is_m, w_id = check_secp256k1_privkey(h_raw)
        if is_m:
            print(f"\n[!!!] HIT SECP256K1 BILLETERA ENCONTRADA: {w_id} con {label}!")
            
    for form in [c_bytes, h_hex]:
        for ct_target, name in [(ct_salph, "salphaseion"), (ct_trail, "p32_trailing"), (ct_cosmic, "cosmic")]:
            for md_mode in ["sha256", "md5"]:
                aes_ops += 1
                res = evaluar_candidato_aes(ct_target, form, md=md_mode)
                if res and (res.get("es_valido_pkcs7") or res.get("racha", 0) >= 16):
                    print(f"\n[!] HIT AES en {name} ({md_mode}) con {label}: racha={res['racha']}, val={res['es_valido_pkcs7']}")

# Cruce de dbbi con los 64 bytes de la clave pública
# 1. dbbi[:64] contra px_py_bytes
res1 = []
res2 = []
for i in range(64):
    v_dbbi = ord(dbbi[i]) - ord('a')
    v_hex = px_py_bytes[i]
    ch1 = chr(ord('A') + ((v_dbbi - v_hex) % 26))
    ch2 = chr(ord('A') + ((v_hex - v_dbbi) % 26))
    res1.append(ch1)
    res2.append(ch2)

s_c1 = "".join(res1)
s_c2 = "".join(res2)

w1 = [w for w in ENGLISH_COMMON if len(w) >= 3 and w in s_c1]
w2 = [w for w in ENGLISH_COMMON if len(w) >= 3 and w in s_c2]
print(f"Cruce dbbi - PubKey (64B) | M1: {len(w1)} palabras {w1} | {s_c1[:30]}...")
print(f"                          | M2: {len(w2)} palabras {w2} | {s_c2[:30]}...")

test_cand(s_c1, "cruce_dbbi_pubkey_m1")
test_cand(s_c2, "cruce_dbbi_pubkey_m2")

# 2. Cruce con Hash160 (40 bytes)
res3 = []
for i in range(40):
    v_dbbi = ord(dbbi[i]) - ord('a')
    v_h = h160_bytes[i]
    res3.append(chr(ord('A') + ((v_dbbi - v_h) % 26)))
s_c3 = "".join(res3)
w3 = [w for w in ENGLISH_COMMON if len(w) >= 3 and w in s_c3]
print(f"Cruce dbbi - Hash160 (40B) | M1: {len(w3)} palabras {w3} | {s_c3[:30]}...")
test_cand(s_c3, "cruce_dbbi_hash160")

print(f"\n[+] Total operaciones AES evaluadas: {aes_ops}")
print(f"[+] Total operaciones SECP256K1 evaluadas: {secp_ops}")
print("[+] Ejecución de Exp 708 finalizada exitosamente.")
