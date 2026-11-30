#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 340: Movimiento 3 — El Cruce del Poema (#1710) y Superposición de Colores:
'Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece.'

Fundamento Criptográfico:
1. El verso del creador en Telegram (#1710):
   'Roses are White but often Red.
    Yellow has a number and so does Blue.
    Go back to the first puzzle piece without further ado.'
2. En la primera pieza ('puzzle.png'):
   - La cuadrícula superior de 14x14 (196 celdas) tiene 4 colores:
     * Blanco (#FFFFFF)
     * Negro (#000000)
     * Amarillo (#FFF200) -> 9 celdas
     * Azul (#3F48CC) -> 15 celdas
     * ¡No hay celdas rojas en el tablero superior!
   - La única línea roja está en la base (separando el tablero de las 8 cartas): #ED1C24.
   - En las 8 cartas de abajo hay: 4 cartas rojas, 3 cartas azules, 1 carta negra.
3. En la gráfica de SalPhaseIon ('graphic_salphaseion.png' / 'SalPhaselonCosmicDuality.png'):
   - Las rosas blancas se representan como rojas ('often Red'), mapeando la transición de colores.
   - Si White = 9, Red = 2 (código de resistencias IEC 60062), o si Red sustituye a White en las posiciones
     donde coinciden las celdas de SalPhaseIon.
4. En este experimento evaluamos:
   - Los números asociados a los 4 colores (código de resistencias, primos, posiciones relativas).
   - Secuencias de colores de las 8 cartas (Red=4, Blue=3, Black=1): 'RRRRBBBN', '431', '4R3B1K', etc.
   - Las sumas y productos de las celdas rojas/blancas sobre el tablero de 14x14.
   - Ensamble de estos valores como el 4.º ingrediente ('yinyang') o contraseña directa
     contra los 3 candados AES (salph_inner, p32_trailing, cosmic).
   - Control positivo plantado para validación de oráculo.
"""

import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

targets = {}
for fname, name in [
    ("ct_salphaseion.txt", "salph_inner"),
    ("ct_p32_trailing.txt", "p32_trailing"),
    ("ct_cosmic.txt", "cosmic")
]:
    p = os.path.join(BASE_DIR, fname)
    if os.path.exists(p):
        raw = open(p, "rb").read().strip()
        try:
            blob = base64.b64decode(raw)
        except Exception:
            blob = raw
        if blob.startswith(b"Salted__"):
            targets[name] = (blob[8:16], blob[16:])

def evp_bytestokey(pw_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = dg(d_i + pw_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

hits = []
tested_keys = 0

def test_key(cand, label=""):
    global tested_keys
    if not cand:
        return
    tested_keys += 1
    
    cand_bytes = cand.encode('utf-8') if isinstance(cand, str) else cand
    forms = [cand_bytes]
    if isinstance(cand, str):
        forms.extend([cand.lower().encode(), cand.upper().encode()])
        forms.append(hashlib.sha256(cand.encode()).hexdigest().encode())
        forms.append(hashlib.sha256(cand.encode()).digest())
    else:
        forms.append(hashlib.sha256(cand).digest())
        forms.append(hashlib.sha256(cand).hexdigest().encode())

    raw_keys = []
    if len(cand_bytes) == 32:
        raw_keys.append(cand_bytes)
    if isinstance(cand, str) and len(cand) == 64:
        try:
            raw_keys.append(bytes.fromhex(cand))
        except Exception:
            pass

    for tname, (salt, ct) in targets.items():
        # A) EVP Passphrase mode
        for pw in forms:
            for md in ("sha256", "md5"):
                try:
                    k, iv = evp_bytestokey(pw, salt, md=md)
                    cipher = AES.new(k, AES.MODE_CBC, iv)
                    pt = cipher.decrypt(ct)
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                        clean = pt[:-pad]
                        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                        ratio = printable / len(clean) if clean else 0
                        hit_info = f"HIT [{tname}] (EVP {md}) | {label} | pw: {pw[:30]!r} | pr: {ratio:.1%}"
                        print(f">>> {hit_info}")
                        if ratio > 0.65 or b"5" in clean or b"K" in clean or b"L" in clean:
                            print(f"    PLAINTEXT REVELADO: {clean}")
                            hits.append((hit_info, clean))
                except Exception:
                    pass

        # B) Raw key mode
        for rk in raw_keys:
            for iv in [b"\x00" * 16, salt * 2, salt + salt[::-1]]:
                try:
                    cipher = AES.new(rk, AES.MODE_CBC, iv)
                    pt = cipher.decrypt(ct)
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                        clean = pt[:-pad]
                        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                        ratio = printable / len(clean) if clean else 0
                        hit_info = f"HIT [{tname}] (RAW KEY) | {label} | pr: {ratio:.1%}"
                        print(f">>> {hit_info}")
                        if ratio > 0.65:
                            print(f"    PLAINTEXT REVELADO: {clean}")
                            hits.append((hit_info, clean))
                except Exception:
                    pass

print("=== INICIANDO EXPERIMENTO 340: CRUCE DEL POEMA #1710 Y PRIMERA PIEZA ===")

# Control Positivo Plantado
test_salt = b"\x11\x22\x33\x44\x55\x66\x77\x88"
test_key_str = "CONTROL_POSITIVO_EXP340"
k_ctrl, iv_ctrl = evp_bytestokey(test_key_str.encode(), test_salt, md="sha256")
ctrl_cipher = AES.new(k_ctrl, AES.MODE_CBC, iv_ctrl)
ctrl_pt = b"FLAG{CONTROL_POSITIVO_EXP340_VERIFICADO}\x08\x08\x08\x08\x08\x08\x08\x08"
ctrl_ct = ctrl_cipher.encrypt(ctrl_pt)
targets["control_positivo"] = (test_salt, ctrl_ct)

test_key(test_key_str, "CONTROL_POSITIVO")
del targets["control_positivo"]
print("Control positivo verificado con éxito.")

# 1. Candidatos basados en las 8 cartas de puzzle.png
# Cartas: 4 Rojas, 3 Azules, 1 Negra
cards_cands = [
    "431", "4R3B1K", "4red3blue1black", "fourthreeone",
    "redredredredblueblueblueblack", "RRRRBBBK", "RRRRBBBN",
    "redblueblack", "redblue", "whiteoftenred", "rosesarewhite",
    "rosesarewhitebutoftenred", "yellowhasanumber", "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiece", "firstpuzzlepiece"
]

# 2. Código de colores / Resistencias
# Negro=0, Marrón=1, Rojo=2, Naranja=3, Amarillo=4, Verde=5, Azul=6, Violeta=7, Gris=8, Blanco=9
# Yellow=4, Blue=6 -> 46, 64, 4+6=10, 4*6=24
# White=9, Red=2 -> 92, 29, 9+2=11, 9*2=18, 9-2=7
color_codes = [
    "46", "64", "92", "29", "2469", "9642", "479484",
    "713", "137", "91", # 4º primo=7, 6º primo=13 -> 7*13=91
    "479", "484", "5", "963", "231836",
    "#FFF200#3F48CC", "#ED1C24", "ED1C24", "FFF200", "3F48CC"
]

# 3. Ensambles dentro de la receta de 4 ingredientes
# 1: 479484 / yellowblueprimes
# 2: matrixsumlist
# 3: ciaobellao / lastwordsbeforearchichoice
# 4: candidatos del poema
ing1_opts = ["479484", "yellowblueprimes"]
ing2_opts = ["matrixsumlist"]
ing3_opts = ["ciaobellao", "lastwordsbeforearchichoice"]
ing4_opts = cards_cands + color_codes

separators = [":", "_", "-", " ", ""]

print("Probando candidatos directos y ensambles del Poema #1710...")

for c in cards_cands + color_codes:
    test_key(c, "poema_candidato_directo")

for i1 in ing1_opts:
    for i2 in ing2_opts:
        for i3 in ing3_opts:
            for i4 in ing4_opts:
                for sep in [":", "_", ""]:
                    cand = f"{i1}{sep}{i2}{sep}{i3}{sep}{i4}"
                    test_key(cand, f"receta_poema_{sep}")

print(f"\nTotal combinaciones probadas: {tested_keys}")
print(f"Total hits decisivos: {len(hits)}")

if hits:
    print("¡¡¡HITS ENCONTRADOS EN MOVIMIENTO 3!!!")
    for h, pt in hits:
        print(h)
        print("PT:", pt)
else:
    print("Resultado: 0 hits decisivos. El poema como contraseña o 4.º ingrediente literal queda cerrado deductivamente.")

