#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 119: Transformaciones Visuales del Tablero del Conejo
----------------------------------------------------------------
1. Inversión de polaridad Yin-Yang (negro <-> blanco) sobre la espiral de Fase 0.
2. Rotaciones (90, 180, 270 grados) y lecturas especulares (Through the Looking-Glass).
3. El rayo diagonal amarillo: coordenadas, bits y bytes de la línea de visión del conejo.
4. Pruebas directas contra salph_inner y p32_trailing.
"""

import os, hashlib, base64, numpy as np
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fn):
    p = os.path.join(BASE_DIR, fn)
    with open(p, 'r', encoding='utf-8') as f:
        return base64.b64decode(f.read().strip())

salph_ct = load_oracle("ct_salphaseion.txt")
p32_ct = load_oracle("ct_p32_trailing.txt")

def evp_bytes_to_key(passphrase: bytes, salt: bytes, key_len=32, iv_len=16, md="md5"):
    digest = hashlib.md5 if md == "md5" else hashlib.sha256
    dtmp = b""
    key_iv = b""
    while len(key_iv) < (key_len + iv_len):
        h = digest()
        if dtmp: h.update(dtmp)
        h.update(passphrase)
        h.update(salt)
        dtmp = h.digest()
        key_iv += dtmp
    return key_iv[:key_len], key_iv[key_len:key_len + iv_len]

hits = []

def try_decrypt(oracle_ct, passphrase_bytes, name=""):
    salt = oracle_ct[8:16]
    ciphertext = oracle_ct[16:]
    for md in ["md5", "sha256"]:
        key, iv = evp_bytes_to_key(passphrase_bytes, salt, 32, 16, md)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        try:
            pt = decryptor.update(ciphertext) + decryptor.finalize()
            pad = pt[-1]
            if 1 <= pad <= 16:
                if pt[-pad:] == bytes([pad]) * pad:
                    valid_pt = pt[:-pad]
                    printable = sum(1 for b in valid_pt if 32 <= b <= 126 or b in (10, 13))
                    if printable / len(valid_pt) > 0.70:
                        msg = f"\n🎉🎉🎉 ¡¡¡BINGO HISTÓRICO EN {name} (KDF {md})!!! 🎉🎉🎉\n" \
                              f"Passphrase: {passphrase_bytes}\n" \
                              f"Texto plano ({len(valid_pt)} bytes): {valid_pt}\n"
                        print(msg)
                        hits.append(msg)
                        return True
        except Exception:
            pass
    return False

# Cargar la matriz 14x14 exacta de puzzle.png
img = Image.open(os.path.join(BASE_DIR, "gsmg_repo", "puzzle.png")).convert("RGB")
cell_w = 1047 / 14
cell_h = 1047 / 14

matrix = np.zeros((14, 14), dtype=object)
for r in range(14):
    for c in range(14):
        cx = int((c + 0.5) * cell_w)
        cy = int((r + 0.5) * cell_h)
        col = img.getpixel((cx, cy))
        if col[0] > 200 and col[1] > 200 and col[2] < 50: ctype = 'Y'
        elif col[0] < 100 and col[1] < 100 and col[2] > 150: ctype = 'B'
        elif col[0] < 50 and col[1] < 50 and col[2] < 50: ctype = 'K'
        elif col == (254, 254, 254): ctype = 'F'
        else: ctype = 'W'
        matrix[r, c] = ctype

def spiral_ccw(m):
    coords = []
    top, bottom, left, right = 0, 13, 0, 13
    while top <= bottom and left <= right:
        for r in range(top, bottom + 1): coords.append(m[r, left])
        left += 1
        for c in range(left, right + 1): coords.append(m[bottom, c])
        bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1): coords.append(m[r, right])
            right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1): coords.append(m[top, c])
            top += 1
    return coords

candidates = set()

# 1. Rotaciones de matriz (0, 90, 180, 270) y lecturas en espiral
for rot in [0, 1, 2, 3]:
    m_rot = np.rot90(matrix, k=rot)
    # Lectura estándar: K,B=1; W,Y,F=0
    # Lectura invertida: K,B=0; W,Y,F=1 (Yin-Yang invertido)
    for rule_name, rule in [("std", {'K':1, 'B':1, 'W':0, 'Y':0, 'F':0}),
                            ("inv", {'K':0, 'B':0, 'W':1, 'Y':1, 'F':1}),
                            ("y1",  {'K':1, 'B':1, 'W':0, 'Y':1, 'F':0})]:
        seq = spiral_ccw(m_rot)
        bits = ''.join(str(rule.get(x, 0)) for x in seq)
        # Bytes de 192 bits (24 bytes)
        for i in range(0, 192, 8):
            by = bytes([int(bits[j:j+8], 2) for j in range(0, 192, 8)])
            candidates.add(by)
            try:
                txt = by.decode('ascii')
                printable = sum(1 for ch in txt if 32 <= ord(ch) <= 126)
                if printable / len(txt) > 0.60:
                    print(f"Texto legible encontrado (rot {rot*90}, {rule_name}): {txt}")
                    candidates.add(txt)
            except Exception:
                pass

# 2. Las celdas de la diagonal amarilla (La línea de visión hacia la madriguera)
yellow_coords = []
for r in range(14):
    for c in range(14):
        if matrix[r, c] == 'Y':
            yellow_coords.append((r, c))

print(f"Total celdas amarillas: {len(yellow_coords)}")
print("Coordenadas amarillas:", yellow_coords)

# La diagonal principal que desciende hacia la madriguera:
diag_cells = [(0,13), (3,9), (4,6), (4,10), (5,11), (6,12), (7,12), (9,6), (9,9)]
diag_str = ''.join(f"{r}{c}" for r, c in diag_cells)
candidates.add(diag_str)
candidates.add("".join(f"{r+1}{c+1}" for r, c in diag_cells))

# Palabras clave del rayo amarillo / sol / visión
vision_words = [
    "yellowbrickroad", "the yellow brick road", "follow theyellowbrickroad",
    "yellowray", "sunlight", "goldenpath", "the golden path",
    "lookingglass", "rabbitvision", "rabbitsgaze", "the rabbits gaze",
    "fromtheeyetothenest", "from the eye to the nest",
    "7,12", "7 12", "712", "8,13", "813",
    "rabbithole712", "madriguera", "hetkonijnenhol"
]

for w in vision_words:
    candidates.add(w)
    candidates.add(w.lower())
    candidates.add(w.upper())
    candidates.add(hashlib.sha256(w.encode('utf-8')).hexdigest())

print(f"Total candidatos compilados en Exp 119: {len(candidates)}")

tested = 0
found = False

for c in candidates:
    if isinstance(c, str):
        cb = c.encode('utf-8')
    else:
        cb = c
    tested += 1

    if try_decrypt(salph_ct, cb, f"salph: {str(c)[:30]}"):
        found = True; break
    if try_decrypt(p32_ct, cb, f"p32: {str(c)[:30]}"):
        found = True; break

print(f"Pruebas completadas: {tested} candidatos evaluados.")
print(f"Resultado: Encontrado = {found}")

