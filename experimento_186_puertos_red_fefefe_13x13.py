#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 186: PUERTOS DE RED (8333 Bitcoin / 8000 / 443), MATRIZ 13x13 TRAS ELIMINAR FEFEFE Y CARESANA
1. Puertos de Bitcoin y Web:
   - 8333 (Bitcoin P2P), 8332 (Bitcoin RPC)
   - 8000 (Mensaje #8000 / puerto web dev)
   - 443, 80, 8080, 3000
   - 'port 8333', '8333', 'port 8000', '8000'
2. La Matriz 13x13 tras eliminar la fila 7 y columna 4 (ancla #FEFEFE):
   - Row sums: '4523490189441'
   - Col sums: '53,8/54295738', '53854295738'
   - Coordenadas de Caresana, Italia: '45.2349018944153, 8.54295738', 'Caresana'
3. Máscara XOR de 0xFE (#FEFEFE) y 0x2A (42) sobre las claves y hashes.
4. Cruces con shabef contra salph_inner, p32_trailing, cosmic, urlblob.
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

network_cands = [
    # 1. Puertos de Bitcoin y red
    "8333", "8332", "18333",
    "port 8333", "port8333", "Port 8333",
    "8000", "port 8000", "port8000", "Port 8000",
    "443", "port 443", "80", "port 80",
    "8333/tcp", "8333/udp",
    "localhost:8000", "localhost:8333", "localhost:3000",
    "gsmg.io:443", "gsmg.io:80",
    
    # 2. Matriz 13x13 (FEFEFE eliminado) y Caresana
    "4523490189441",
    "53,8/54295738", "53854295738", "53.8/54295738",
    "452349018944153,8/54295738",
    "4523490189441 53,8/54295738",
    "45.2349018944153, 8.54295738",
    "45.2349018944153 8.54295738",
    "45°14'05.7\"N 8°32'34.7\"E",
    "Caresana", "caresana", "Caresana, Italy",
    "Sesia", "sesia",
    
    # 3. Ancla FEFEFE con puertos
    "fefefe:8333", "fefefe:8000", "42:8333", "42:8000",
    "8333 42", "42 8333",
]

candidates = []

for c in network_cands:
    candidates.append((c, f"literal: {c}"))
    candidates.append((sha256_hex(c), f"sha({c})"))
    candidates.append((sha256_hex(c + "\n"), f"sha({c}+\\n)"))

# Cruce con shabef our first hint is your last command:
hint_cmd = sha256_hex("our first hint is your last command")
for c in network_cands:
    c_h = sha256_hex(c)
    candidates.append((f"{hint_cmd}{c_h}", f"hint+sha({c})"))
    candidates.append((f"{hint_cmd}\n{c_h}", f"hint+\\n+sha({c})"))
    candidates.append((f"{hint_cmd}enter{c_h}", f"hint+enter+sha({c})"))
    candidates.append((sha256_hex(f"our first hint is your last command {c}"), f"sha(hint+{c})"))

print(f"Total candidatos de Experimento 186 generados: {len(candidates)}")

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
