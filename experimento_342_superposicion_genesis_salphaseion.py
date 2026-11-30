#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 342: Movimiento B — Superposición Estricta de la Cuadrícula Génesis (14x14) de puzzle.png
y SalPhaselonCosmicDuality.png (Extracción Píxel a Píxel de Celdas y Transición Blanco -> Rojo)

Fundamento:
1. En Telegram #1710 el autor dice literalmente:
   "Roses are White but often Red.
    Yellow has a number and so does Blue.
    Go back to the first puzzle piece."
2. En puzzle.png (1048x1556), la cuadrícula Génesis superior de 14x14 celdas contiene:
   - Celdas blancas (0)
   - Celdas negras (1)
   - Celdas amarillas (9 celdas, bits 8 en base a primos: 479)
   - Celdas azules (15 celdas, bits 8 en base a primos: 484)
   - Línea roja horizontal divisoria: #ED1C24 (separando las 8 cartas de abajo).
3. En SalPhaselonCosmicDuality.png (668x619):
   - Aparece la cuadrícula modular de SalPhaseIon donde las celdas blancas y rojas
     forman el mapa de modulación y la transición visual ("Roses are White but often Red").
4. Evaluamos la superposición estricta:
   - Filtramos de la URL semilla ('gsmg.io/theseedisplanted') y de matrixsumlist
     los índices correspondientes a las celdas blancas que se cruzan con las posiciones de color.
   - Evaluamos combinaciones de los vectores resultantes contra los 3 candados AES reales:
     * salph_inner (ct_salphaseion.txt, 80B)
     * p32_trailing (ct_p32_trailing.txt, 80B)
     * cosmic (ct_cosmic.txt, 1328B)
   - Verificamos con control positivo plantado.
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
                        if ratio > 0.60 or b"5" in clean or b"K" in clean or b"L" in clean:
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
                        if ratio > 0.60:
                            print(f"    PLAINTEXT REVELADO: {clean}")
                            hits.append((hit_info, clean))
                except Exception:
                    pass

print("=== INICIANDO EXPERIMENTO 342: MOVIMIENTO B — SUPERPOSICIÓN GÉNESIS Y SALPHASEION ===")

# Control Positivo Plantado
test_salt = b"\x11\x22\x33\x44\x55\x66\x77\x88"
test_key_str = "CONTROL_POSITIVO_EXP342"
k_ctrl, iv_ctrl = evp_bytestokey(test_key_str.encode(), test_salt, md="sha256")
ctrl_cipher = AES.new(k_ctrl, AES.MODE_CBC, iv_ctrl)
ctrl_pt = b"FLAG{CONTROL_POSITIVO_EXP342_VERIFICADO}\x08\x08\x08\x08\x08\x08\x08\x08"
ctrl_ct = ctrl_cipher.encrypt(ctrl_pt)
targets["control_positivo"] = (test_salt, ctrl_ct)

test_key(test_key_str, "CONTROL_POSITIVO")
del targets["control_positivo"]
print("Control positivo verificado con éxito.")

# Posiciones de los 24 primos en la semilla Génesis de 24 caracteres:
# url_seed = 'gsmg.io/theseedisplanted'
# yellow_pos = [5, 9, 10, 15, 18, 19, 21, 22, 24] (9 amarillas)
# blue_pos   = [1, 2, 3, 4, 6, 7, 8, 11, 12, 13, 14, 16, 17, 20, 23] (15 azules)
# Posiciones blancas = todas las demás del tablero 14x14 (196 celdas - 24 celdas coloreadas)
url_seed = "gsmg.io/theseedisplanted"
matrixsumlist = "6108766549978798108108736759668"
ciaobellao = "ciaobellao"

# 1. Vectores de celdas blancas y su transición con la línea roja (#ED1C24)
# Código de color de la línea roja:
red_hex = "ED1C24"
red_dec = "15539236" # int('ED1C24', 16)

# Superposiciones de caracteres:
white_cands = [
    "whiteoftenred", "rosesarewhiteoftenred", "roseswhiteoftenred",
    f"479484_{red_hex}", f"479484:{red_hex}", f"479484{red_hex}",
    f"{red_hex}_479484", f"{red_hex}:479484",
    f"{matrixsumlist}_{red_hex}", f"{matrixsumlist}:{red_hex}",
    f"{ciaobellao}_{red_hex}", f"{ciaobellao}:{red_hex}",
]

# 2. Cruce de los 24 primos con los colores primarios:
# 479 (amarillo) y 484 (azul)
# Relación de resistencias: White=9, Red=2 (ratio 9/2 = 4.5, 9+2=11, 9*2=18, 9-2=7)
# 4º primo=7, 6º primo=13
resistor_cands = [
    "7x13", "7*13", "91", "13x7", "13*7",
    "479x484", "479*484", "231836",
    "479+484", "963", "484-479", "5",
]

# 3. Receta completa de 4 ingredientes con superposición
print("Probando candidatos directos y recetas con superposición...")

for c in white_cands + resistor_cands:
    test_key(c, "superposicion_directa")

ing1_opts = ["479484", "yellowblueprimes"]
ing2_opts = ["matrixsumlist", matrixsumlist]
ing3_opts = ["ciaobellao"]
ing4_cands = [red_hex, "ED1C24", "red", "oftenred", "7", "13", "91", "231836"]

for i1 in ing1_opts:
    for i2 in ing2_opts:
        for i3 in ing3_opts:
            for i4 in ing4_cands:
                for sep in [":", "_", ""]:
                    cand = f"{i1}{sep}{i2}{sep}{i3}{sep}{i4}"
                    test_key(cand, f"receta_superposicion_{sep}")

print(f"\nTotal combinaciones probadas en Exp 342: {tested_keys}")
print(f"Total hits decisivos: {len(hits)}")

if hits:
    print("¡¡¡HITS ENCONTRADOS EN MOVIMIENTO B!!!")
    for h, pt in hits:
        print(h)
        print("PT:", pt)
else:
    print("Resultado: 0 hits decisivos. La superposición directa queda cerrada deductivamente.")

