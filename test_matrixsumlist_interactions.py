#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EVALUACIÓN DE INTERACCIONES: MATRIXSUMLIST (104 BITS) CON {45, 82, 35, 6, 210, 127}
=====================================================================================
Prueba de hipótesis:
- ¿Los índices 45 y 82 seleccionan límites dentro de los 104 bits de abba1?
- ¿El rango 45..82 (longitud 37 o 38 bits) codifica un payload?
- ¿35 (Blue) y 6 (Yellow) o 210 definen máscaras de bits a conservar o poner en cero?
"""

import json
import base64
import hashlib
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fname):
    with open(f"{BASE_DIR}/{fname}", "r") as f:
        data = base64.b64decode(f.read().strip())
        return data[8:16], data[16:]

oracles = {
    "salph_inner": load_oracle("ct_salphaseion.txt"),
    "p32_trailing": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt")
}

def evp_kdf(password: bytes, salt: bytes, md_name='md5'):
    out = b""
    prev = b""
    while len(out) < 48:
        h = hashlib.new(md_name)
        if prev:
            h.update(prev)
        h.update(password)
        h.update(salt)
        prev = h.digest()
        out += prev
    return out[:32], out[32:48]

def test_oracle_hit(cand, label=""):
    if not cand: return False
    cand_bytes = cand.encode('utf-8', errors='ignore') if isinstance(cand, str) else cand
    for oname, (salt, ct) in oracles.items():
        for md in ['md5', 'sha256']:
            k, iv = evp_kdf(cand_bytes, salt, md)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                    plain = pt[:-pad]
                    printable = sum(1 for b in plain if 32 <= b <= 126 or b in (10, 13)) / len(plain)
                    if printable > 0.65:
                        print(f"\n🔥🔥🔥 [ORACLE HIT {md.upper()}] Oracle: {oname} | Label: {label} | PT: {plain[:100]} 🔥🔥🔥")
                        return True
            except: pass
    return False

# Cargar abba1
d = json.load(open(f"{BASE_DIR}/bloques_salphaseion.json", "r"))
abba1 = d['abba1']
bits_104 = ''.join('0' if c == 'a' else '1' for c in abba1)

print(f"abba1 cargado: {len(abba1)} bits.")

cands = []

# 1. Slices entre 45 y 82 en abba1 (1-based: 44 a 81)
# Longitud 37: [45..81] o [44..81]
s_37 = bits_104[44:81] # 37 bits
s_38 = bits_104[44:82] # 38 bits
s_37_0based = bits_104[45:82]

cands.append((s_37, "Slice 45..81 (37 bits)"))
cands.append((s_38, "Slice 45..82 (38 bits)"))

# 2. Poner a cero bits usando 45 y 82 o 6 y 35
# Máscara donde solo se conservan los bits entre 45 y 82
mask_zero_outside = list(bits_104)
for i in range(104):
    if not (44 <= i < 82):
        mask_zero_outside[i] = '0'
cands.append(("".join(mask_zero_outside), "Bits 104 zeroed outside [45..82]"))

# Máscara donde se ponen a cero los bits entre 45 y 82
mask_zero_inside = list(bits_104)
for i in range(44, 82):
    mask_zero_inside[i] = '0'
cands.append(("".join(mask_zero_inside), "Bits 104 zeroed inside [45..82]"))

# 3. Poner a cero posiciones múltiplos de 6 o 35
for m in [6, 35, 2, 3, 5, 7]:
    b_mod = list(bits_104)
    for i in range(104):
        if (i + 1) % m == 0:
            b_mod[i] = '0'
    cands.append(("".join(b_mod), f"Bits 104 zeroed at multiples of {m}"))

# 4. Inversión de bits (YinYang / Duality) en el rango 45..82
b_inv = list(bits_104)
for i in range(44, 82):
    b_inv[i] = '1' if b_inv[i] == '0' else '0'
cands.append(("".join(b_inv), "Bits 104 inverted in range [45..82]"))

# 5. Convertir las cadenas de bits modificadas a texto ASCII de 13 bytes
for b_str, desc in list(cands):
    if len(b_str) == 104:
        raw_b = bytes(int(b_str[i*8:(i+1)*8], 2) for i in range(13))
        cands.append((raw_b, f"{desc} as 13 bytes"))
        try:
            asc = raw_b.decode('ascii')
            cands.append((asc, f"{desc} as ASCII"))
        except: pass

# 6. Variantes de combinación de yellowblueprimes con {35, 6, 210, 82, 45, 127}
MAT_SUM = "6108766549978798108108736759668"
ARCHI = "lastwordsbeforearchichoice"
YY = "yinyang"

ybp_vals = [
    "356", "635", "35.6", "6.35", "35 6", "6 35",
    "yellow6blue35", "blue35yellow6",
    "210", "127", "8245", "4582",
    "35", "6"
]

for y in ybp_vals:
    for sep in ["", " ", ".", "\n"]:
        p = f"{y}{sep}{MAT_SUM}{sep}{ARCHI}{sep}{YY}"
        cands.append((p, f"Cosmic: ybp={y}, sep='{sep}'"))

print(f"Probando {len(cands)} candidatos contra los 4 oráculos...")
hits = 0
for cand, desc in cands:
    if test_oracle_hit(cand, desc): hits += 1
    # Hash sha256
    cand_b = cand.encode('utf-8', errors='ignore') if isinstance(cand, str) else cand
    h_sha = hashlib.sha256(cand_b).hexdigest()
    if test_oracle_hit(h_sha, f"SHA256 of {desc}"): hits += 1

print(f"Total hits: {hits}")

