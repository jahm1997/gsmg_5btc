#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 187: PARÁMETROS DE LOS 7 SHARDS DEL LOGO GSMG Y PUERTOS DE RED
1. Parámetros exactos de los 7 Shards:
   - Rotaciones: [-34, 39, -47, 26, 51, 42, -44] -> 'snfazqi', 'hmuzypr'
   - Desplazamientos X: [-72, 74, -84, 12, 86, -76, 72]
   - Desplazamientos Y: [-58, -62, -8, -92, 10, 78, 82]
   - Shard 4 (el shard central): rot=26, dx=12, dy=-92
   - Shard 6 (la rotación 42): rot=42
   - Shard 7 (la rotación -44 / vector 4,4): rot=-44
2. Combinaciones directas y bajo SHA256 contra salph_inner, p32_trailing, cosmic, urlblob.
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

shard_cands = [
    # Palabras derivadas de los ángulos mod 26
    "snfazqi", "hmuzypr", "SNFAZQI", "HMUZYPR",
    "snfazqi"[::-1], "hmuzypr"[::-1],
    
    # Secuencias numéricas
    "-34 39 -47 26 51 42 -44", "-34,39,-47,26,51,42,-44",
    "34 39 47 26 51 42 44", "34394726514244",
    "72 74 84 12 86 76 72", "72748412867672",
    "58 62 8 92 10 78 82", "5862892107882",
    
    # Shard central (4)
    "shard 4", "shard4", "shard 4: 26",
    
    # Shard 6 (42) y 7 (-44)
    "42 -44", "42-44", "-44 42", "42 44",
    
    # Suma de rotaciones
    "33", "rot 33", "rotation 33",
    
    # Delays exactos del script
    "1441", "2442", "13950", "3400", "5000", "4100",
    "1441 2442", "14412442", "24421441",
    
    # Puertos y red
    "8333", "8000", "443", "80",
    "8333 1441", "8333 2442", "8000 1441", "8000 2442",
]

candidates = []

for c in shard_cands:
    candidates.append((c, f"literal: {c}"))
    candidates.append((sha256_hex(c), f"sha({c})"))
    candidates.append((sha256_hex(c + "\n"), f"sha({c}+\\n)"))

# Cruce con shabef our first hint is your last command
hint_cmd = sha256_hex("our first hint is your last command")
for c in shard_cands:
    c_h = sha256_hex(c)
    candidates.append((f"{hint_cmd}{c_h}", f"hint+sha({c})"))
    candidates.append((f"{hint_cmd}\n{c_h}", f"hint+\\n+sha({c})"))
    candidates.append((f"{hint_cmd}enter{c_h}", f"hint+enter+sha({c})"))

print(f"Total candidatos de Experimento 187 generados: {len(candidates)}")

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
