#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 184: FINAL GRID EN SENTIDO CONTRARIO Y METADATOS FINALES DE GSMG
1. Lectura del finalGrid (14x14) desde el centro hacia afuera (espiral centrífuga / inversa):
   - Offset 0: \x02jb\xe7hc`\xec\xe9bjjl\xeaab\xefOigNkl\xee
   - Texto ASCII limpio: 'jbhc`bjjlabOigNkl', 'jb', 'bjjlab', 'OigNkl'
   - Todos los 8 offsets de bit de la cadena invertida (196 bits y 192 bits).
2. Regla H8 sobre finalGrid: invertir bits en cada byte, invertir orden de bytes.
3. Metadatos de la despedida:
   - '2017-2026', '2017 — 2026', '20172026', '20262017'
   - 'Nine years of chaos ended. One mystery remains.'
   - 'logo_GSMG_restored.png' -> 'restored', 'logo restored'
4. Cruces con shabef y las llaves AES de los 4 oráculos.
"""

import os, sys, hashlib, base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

targets = {}
for fname, name in [
    ("ct_salphaseion.txt", "salph_inner"),
    ("ct_p32_trailing.txt", "p32_trailing"),
    ("ct_cosmic.txt", "cosmic"),
    ("ct_urlblob.txt", "urlblob")
]:
    p = os.path.join(BASE_DIR, fname)
    if os.path.exists(p):
        raw = open(p, "rb").read().strip()
        try: blob = base64.b64decode(raw)
        except Exception: blob = raw
        if blob.startswith(b"Salted__"):
            targets[name] = (blob[8:16], blob[16:])

def evp(pw, salt, klen=32, ivlen=16, md="md5"):
    pw = pw.encode('utf-8', errors='ignore') if isinstance(pw, str) else pw
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < klen + ivlen:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:klen], kv[klen:klen+ivlen]

def sha256_hex(s):
    if isinstance(s, str): s = s.encode('utf-8', errors='ignore')
    return hashlib.sha256(s).hexdigest()

hits = []

def check(pt, desc, tname):
    pad = pt[-1]
    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad])*pad:
        clean = pt[:-pad]
        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
        ratio = printable / len(clean) if clean else 0
        if ratio > 0.65 or (len(clean) in (51, 52) and clean[0:1] in (b"5", b"K", b"L")):
            print(f"!!! HIT REAL en {tname}! Ratio: {ratio:.1%}")
            print(f"    Desc: {desc}")
            print(f"    Plaintext ({len(clean)} B): {clean}")
            hits.append((tname, desc, clean))
            return True
    return False

# Construcción de cadenas inversas de la matriz:
grid = [
    [0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 0],
    [1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1],
    [1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1],
    [0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1],
    [0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0],
    [1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1],
    [1, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0],
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1],
    [1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1],
    [1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1],
    [1, 1, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0],
    [0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1]
]

import numpy as np
matrix = np.array(grid)

# CCW espiral
top, bottom, left, right = 0, 13, 0, 13
bits_ccw = []
while top <= bottom and left <= right:
    for r in range(top, bottom + 1): bits_ccw.append(matrix[r, left])
    left += 1
    for c in range(left, right + 1): bits_ccw.append(matrix[bottom, c])
    bottom -= 1
    if left <= right:
        for r in range(bottom, top - 1, -1): bits_ccw.append(matrix[r, right])
        right -= 1
    if top <= bottom:
        for c in range(right, left - 1, -1): bits_ccw.append(matrix[top, c])
        top += 1

str_ccw = "".join(str(b) for b in bits_ccw)
str_rev = str_ccw[::-1]

candidates = []

# 1. Variantes de la cadena inversa (offsets de 0 a 7)
for offset in range(8):
    sub = str_rev[offset:]
    bytes_list = [sub[i:i+8] for i in range(0, len(sub)-7, 8)]
    raw_bytes = bytes([int(b, 2) for b in bytes_list])
    # Como string con caracteres legibles
    clean_str = "".join(chr(b) for b in raw_bytes if 32 <= b <= 126)
    if clean_str:
        candidates.append((clean_str, f"rev_offset_{offset}_clean"))
        candidates.append((sha256_hex(clean_str), f"sha(rev_offset_{offset}_clean)"))
    # El raw string o hex
    hex_str = raw_bytes.hex()
    candidates.append((hex_str, f"rev_offset_{offset}_hex"))
    candidates.append((sha256_hex(hex_str), f"sha(rev_offset_{offset}_hex)"))

# Palabras específicas que aparecen en la inversión:
inverso_words = [
    "jb", "jbhc", "bjjlab", "OigNkl", "jrk bgrt",
    "detnalpsideeseht/oi.gmsg", # url invertida
    "detnalpsideeseht",
    "theseedisplanted"[::-1],
    "gsmg.io"[::-1],
]

for w in inverso_words:
    candidates.append((w, f"inverso_word: {w}"))
    candidates.append((sha256_hex(w), f"sha({w})"))
    candidates.append((sha256_hex(w + "\n"), f"sha({w}+\\n)"))

# 2. Metadatos de fechas y cierre
fechas_cierre = [
    "2017-2026", "2017 — 2026", "2017 2026", "20172026",
    "2026-2017", "20262017",
    "2017", "2026", "9", "nine",
    "logo_GSMG_restored", "logo_GSMG_restored.png",
    "restored", "restored logo", "restoredlogo",
    "logo restored", "logorestored",
    "follow the white rabbit ->", "follow the white rabbit →",
    "Follow the white rabbit ->", "Follow the white rabbit →",
]

for f in fechas_cierre:
    candidates.append((f, f"meta_cierre: {f}"))
    candidates.append((sha256_hex(f), f"sha({f})"))
    candidates.append((sha256_hex(f + "\n"), f"sha({f}+\\n)"))

# 3. Cruces con shabef our first hint is your last command:
hint_cmd = sha256_hex("our first hint is your last command")
for w in inverso_words + fechas_cierre[:8]:
    w_h = sha256_hex(w)
    candidates.append((f"{hint_cmd}{w_h}", f"hint+sha({w})"))
    candidates.append((f"{hint_cmd}\n{w_h}", f"hint+\\n+sha({w})"))
    candidates.append((f"{hint_cmd}enter{w_h}", f"hint+enter+sha({w})"))

print(f"Total candidatos de Experimento 184 generados: {len(candidates)}")

tested = 0
for cand, desc in candidates:
    for tname, (salt, ct) in targets.items():
        for md in ("md5", "sha256"):
            try:
                k, iv = evp(cand, salt, 32, 16, md)
                dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                pt = dec.update(ct) + dec.finalize()
                check(pt, f"{desc} [{md}]", tname)
            except Exception:
                pass
    tested += 1

print(f"Pruebas completadas: {tested} candidatos x 4 oráculos x 2 KDFs")
print(f"Total de hits válidos: {len(hits)}")

