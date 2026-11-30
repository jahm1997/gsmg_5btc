#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 171: Operaciones Profundas entre los 144 Bits (abba1+abba2) y los 144 Coprimos de faed.
Descubrimientos clave:
  - bits144 tiene exactamente 67 ceros y 77 unos.
  - ¡67 es la longitud exacta de agda (lastwordsbeforearchichoice)!
  - 144 = 12 x 12 = 16 x 9 (16 bytes = 1 bloque AES).
Probamos:
1. Las 67 letras de ceros como entero decimal -> hex -> ASCII (método agda).
2. Las 77 letras de unos como entero decimal -> hex -> ASCII.
3. Desplazamiento / Adición modular (char + bit) y (char - bit).
4. Matriz 12x12 y 16x9 sobre los 144 caracteres coprimos.
5. Filtro de abba1 (104 bits) sobre los primeros 104 coprimos.
6. Filtro de abba2 (40 bits) sobre los últimos 40 coprimos.
7. Evaluación exhaustiva contra los 4 oráculos AES (salph_inner, p32_trailing, cosmic, urlblob).
"""
import base64
import hashlib
import json
import math
import os
import sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fn):
    p = os.path.join(BASE_DIR, fn)
    raw = open(p, "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt"),
}

B58_CHARS = set(b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_pw(pw, desc=""):
    passwords = {pw}
    try:
        h = hashlib.sha256(pw.encode()).hexdigest()
        passwords.add(h)
    except: pass

    for p_cand in passwords:
        for oname, (salt, ct) in ORACLES.items():
            for md in ("sha256", "md5"):
                k, iv = evp(p_cand, salt, md)
                d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                try:
                    p = d.update(ct) + d.finalize()
                    pad = p[-1]
                    if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                        pt = p[:-pad]
                        printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                        ratio = printable / max(1, len(pt))
                        
                        is_wif = False
                        if pt and pt[0:1] in (b"5", b"K", b"L") and len(pt) >= 51:
                            if all(c in B58_CHARS for c in pt[:51]):
                                is_wif = True

                        if ratio >= 0.70 or is_wif:
                            print(f"\n" + "="*50)
                            print(f"🎉🎉🎉 ¡¡¡HIT CONFIRMADO REAL EN {oname} ({md})!!! 🎉qq🎉")
                            print(f"Desc: {desc}")
                            print(f"Clave: '{p_cand}'")
                            print(f"Ratio: {ratio:.2f} | Es WIF: {is_wif}")
                            print(f"Plaintext ({len(pt)} bytes): {pt[:120]}")
                            print("="*50 + "\n")
                            return True
                except: pass
    return False

with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r") as f:
    data = json.load(f)

faed = data["faed"]
abba1 = data["abba1"]
soup_line = "a b b a a b a b a b b a b b b a a b b b a b a a a b b a a b a b a b b b a a b a"
abba2 = soup_line.replace(" ", "")

bits1 = "".join("1" if c=="b" else "0" for c in abba1)
bits2 = "".join("1" if c=="b" else "0" for c in abba2)
bits144 = bits1 + bits2

coprimes = [k for k in range(1, 571) if math.gcd(k, 570) == 1]
chars_144 = "".join(faed[k-1] for k in coprimes)

print(f"Coprimos extraídos: {len(chars_144)} caracteres.")
print(f"Bits144: {len(bits144)} bits (1s={bits144.count('1')}, 0s={bits144.count('0')})")

cands = set()

# 1. Separar por bits 0 y bits 1
chars_zeros = "".join(chars_144[i] for i in range(144) if bits144[i] == "0") # 67 chars
chars_ones  = "".join(chars_144[i] for i in range(144) if bits144[i] == "1") # 77 chars

print(f"  Longitud chars_zeros: {len(chars_zeros)} (¡Exactamente 67 como agda!)")
print(f"  Longitud chars_ones:  {len(chars_ones)} (77 chars)")

cands.add(chars_zeros)
cands.add(chars_zeros[::-1])
cands.add(chars_ones)
cands.add(chars_ones[::-1])

# Probar chars_zeros como entero decimal -> hex -> ASCII (método agda/cfob)
digs_zeros = "".join(str(ord(c) - ord('a') + 1) for c in chars_zeros)
try:
    num_z = int(digs_zeros)
    hex_z = hex(num_z)[2:]
    if len(hex_z) % 2 != 0: hex_z = "0" + hex_z
    raw_z = bytes.fromhex(hex_z)
    txt_z = raw_z.decode("latin1", errors="ignore")
    cands.add(txt_z)
    cands.add(hex_z)
    print(f"  chars_zeros (dec->hex): {hex_z[:32]}... | texto: {txt_z[:32]!r}")
except Exception as e:
    pass

# Probar chars_ones como entero decimal -> hex -> ASCII
digs_ones = "".join(str(ord(c) - ord('a') + 1) for c in chars_ones)
try:
    num_o = int(digs_ones)
    hex_o = hex(num_o)[2:]
    if len(hex_o) % 2 != 0: hex_o = "0" + hex_o
    raw_o = bytes.fromhex(hex_o)
    txt_o = raw_o.decode("latin1", errors="ignore")
    cands.add(txt_o)
    cands.add(hex_o)
    print(f"  chars_ones (dec->hex):  {hex_o[:32]}... | texto: {txt_o[:32]!r}")
except Exception as e:
    pass

# 2. Desplazamiento modular por el bit: c + bit (mod 9) y c - bit (mod 9)
shifted_add = []
shifted_sub = []
for i in range(144):
    c = chars_144[i]
    b = int(bits144[i])
    val = ord(c) - ord('a') # 0..8
    # sumar bit mod 9
    add_val = (val + b) % 9
    sub_val = (val - b) % 9
    shifted_add.append(chr(add_val + ord('a')))
    shifted_sub.append(chr(sub_val + ord('a')))

s_add_str = "".join(shifted_add)
s_sub_str = "".join(shifted_sub)
cands.add(s_add_str)
cands.add(s_sub_str)

# 3. Separación abba1 (104) y abba2 (40)
# Primeros 104 coprimos con bits1 (104)
# Últimos 40 coprimos con bits2 (40)
c104 = chars_144[:104]
c40  = chars_144[104:]

cands.add(c104)
cands.add(c40)
cands.add(c104 + c40)
cands.add(c40 + c104)

# 4. Agrupaciones en bloques de 16 (16 bytes = 1 bloque AES)
# 144 / 16 = 9 bloques de 16 caracteres
blocks_16 = [chars_144[i*16:(i+1)*16] for i in range(9)]
for idx, blk in enumerate(blocks_16):
    cands.add(blk)
    cands.add(blk[::-1])

# Cruce con los oráculos y con la Receta Cósmica H8
yellowblue = "51923711131723"
matrix = "6108766549978798108108736759668"
archichoice = "theone"

for test_cand in [chars_zeros, chars_ones, s_add_str[:64], s_sub_str[:64], c104[:64], c40]:
    for sep in ["", " "]:
        cands.add(f"{yellowblue}{sep}{matrix}{sep}{archichoice}{sep}{test_cand}")
        cands.add(f"{test_cand}{sep}{yellowblue}{sep}{matrix}{sep}{archichoice}")

print(f"\n[*] Evaluando {len(cands)} candidatos de la interacción 144 bits x 144 coprimos...")
hits = 0
for cand in sorted(cands):
    if test_pw(cand, f"Coprimes144: {cand[:30]}"):
        hits += 1
        break

print(f"[+] Fin Experimento 171. Probados: {len(cands)}. Hits reales: {hits}")

