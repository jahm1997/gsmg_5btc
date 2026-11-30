#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 186: DEVELOPERS / COLEGAS, PUERTOS Y ANCLA #FEFEFE
1. 'Mis amigos' = Desarrolladores / Colegas de GSMG / Comunidad cripto:
   - 'Globally Supporting My Generation' (acrónimo de GSMG)
   - 'GloballySupportingMyGeneration', 'globally supporting my generation'
   - 'help us build it', 'us guys at gsmg', 'helpusbuildit'
   - 'Alice and Bob', 'Alice & Bob', 'alice', 'bob'
2. Puertos de red y web:
   - Bitcoin mainnet: 8333, RPC: 8332, testnet: 18333
   - Web: 443, 80, 8000, 8080, 8443, 3000, 5000
   - Localhost: 127.0.0.1:8333, 127.0.0.1:8000, localhost:8333
3. Ancla #FEFEFE (eliminando fila 7 y col 4 -> cuadrícula 13x13):
   - '452349018944153,8/54295738', '45.2349018944153, 8.54295738'
   - '4523490189441', '53,8/54295738', '452349018944153854295738'
   - Caresana: 'Caresana', 'caresana', 'Sesia', 'sesia'
4. Cruces con shabef y combinaciones de OpenSSL contra salph_inner, p32_trailing, cosmic.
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

# Colegas, Desarrolladores, Misión de GSMG
dev_cands = [
    # Misión GSMG
    "Globally Supporting My Generation", "globally supporting my generation",
    "GloballySupportingMyGeneration", "globallysupportingmygeneration",
    "help us build it", "helpusbuildit", "Help us build it",
    "us guys at gsmg", "us guys at GSMG", "usguysatgsmg",
    "GSMG team", "gsmg team", "GSMG developers", "gsmg developers",
    "developers", "developers developers developers",
    
    # Alice and Bob (amigos en criptografía)
    "Alice and Bob", "alice and bob", "Alice & Bob", "alice & bob",
    "Alice", "Bob", "alice", "bob",
    
    # Puertos
    "8333", "8332", "18333", "8000", "8080", "8443", "443", "80", "3000", "5000",
    "port 8333", "port 8000", "port 8080", "port 443",
    "127.0.0.1:8333", "localhost:8333", "127.0.0.1:8000", "localhost:8000",
    "gsmg.io:443", "gsmg.io:8000",
    
    # Ancla #FEFEFE cuadrícula 13x13 (eliminando fila 7 y col 4)
    "452349018944153,8/54295738", "452349018944153854295738",
    "45.2349018944153, 8.54295738", "45.2349018944153,8.54295738",
    "4523490189441", "53,8/54295738",
    "Caresana", "caresana", "Sesia", "sesia",
    
    # Combinación con valores clave
    "fefefe 104", "104 fefefe", "104 42", "42 104",
]

candidates = []

for c in dev_cands:
    candidates.append((c, f"literal: {c}"))
    candidates.append((sha256_hex(c), f"sha({c})"))
    candidates.append((sha256_hex(c + "\n"), f"sha({c}+\\n)"))

hints = [
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "Go back to the first puzzle piece without further ado.",
    "thispassword",
    "matrixsumlist",
    "lastwordsbeforearchichoice"
]

hint_h = sha256_hex("our first hint is your last command")
for c in dev_cands:
    c_h = sha256_hex(c)
    candidates.append((f"{hint_h}{c_h}", f"hint+sha({c[:10]})"))
    candidates.append((f"{hint_h}\n{c_h}", f"hint+\\n+sha({c[:10]})"))
    candidates.append((f"{hint_h}enter{c_h}", f"hint+enter+sha({c[:10]})"))
    candidates.append((sha256_hex(f"{hint_h}{c}"), f"sha(hint+{c[:10]})"))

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

