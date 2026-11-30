#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REVALIDACIÓN RUTA #8 (MAPA_GSMG #faed — 570 letras a..i):
Re-evalúa con gsmg_oracle.py todos los candidatos derivados de faed (a..i, 1..9, 0..8,
complemento, reverso), cruces dbbi<->faed (Exp 42), tablero VIC (Exp 421-423) y Bacon
binario 5-bits (Exp 426) sobre los 4 blobs con SHA256 y MD5.
"""

import base64
import hashlib
import json
import os
import time
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    bloques = json.load(f)

faed = bloques["faed"]
dbbi = bloques["dbbi"]
assert len(faed) == 570 and len(dbbi) == 91

BLOBS = {}
for name, fname in [
    ("salph", "ct_salphaseion.txt"),
    ("p32", "ct_p32_trailing.txt"),
    ("cosmic", "ct_cosmic.txt"),
    ("urlblob", "ct_urlblob.txt"),
]:
    with open(os.path.join(BASE_DIR, fname), "rb") as f:
        raw = f.read().strip()
        if not raw.startswith(b"Salted__"):
            raw = base64.b64decode(raw)
        BLOBS[name] = raw

cands: set[bytes] = set()

def add_bytes(b: bytes):
    cands.add(b)
    cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))

def add_str(s: str):
    add_bytes(s.encode("utf-8", errors="ignore"))

# 1. faed bruto y representaciones numericas / complemento / reverso
faed_19 = "".join(str(ord(c) - ord("a") + 1) for c in faed)
faed_08 = "".join(str(ord(c) - ord("a")) for c in faed)
faed_comp = "".join(chr(ord("a") + (8 - (ord(c) - ord("a")))) for c in faed)
for s in (faed, faed[::-1], faed_19, faed_19[::-1], faed_08, faed_08[::-1], faed_comp):
    add_str(s)

# 2. Cruces dbbi <-> faed (Exp 42)
add_str(dbbi + faed)
add_str(faed + dbbi)
db_b = dbbi.encode("ascii")
fa_b = faed.encode("ascii")
add_bytes(bytes(db_b[i % 91] ^ fa_b[i] for i in range(570)))
add_bytes(bytes(db_b[i] ^ fa_b[i] for i in range(91)))

db_n = [ord(c) - ord("a") for c in dbbi]
fa_n = [ord(c) - ord("a") for c in faed]
add_str("".join(chr(ord("a") + (db_n[i % 91] + fa_n[i]) % 9) for i in range(570)))
add_str("".join(chr(ord("a") + (fa_n[i] - db_n[i % 91]) % 9) for i in range(570)))
add_str("".join(chr(ord("a") + (db_n[i % 91] + fa_n[i]) % 26) for i in range(570)))
add_str("".join(chr(ord("a") + (fa_n[i] - db_n[i % 91]) % 26) for i in range(570)))

# 3. VIC 436 tokens (escapes 7 y 9) + Top-row ESTONIA (Exp 421-423)
tokens = []
i = 0
while i < len(faed_19):
    if faed_19[i] in ("7", "9") and i + 1 < len(faed_19):
        tokens.append(faed_19[i : i + 2])
        i += 2
    else:
        tokens.append(faed_19[i])
        i += 1

top_map = {"1": "I", "2": "T", "3": "A", "4": "N", "5": "E", "6": "O", "8": "S"}
vic_top_only = "".join(top_map.get(t, "?") for t in tokens)
add_str("".join(tokens))
add_str(vic_top_only)

# 4. Bacon binario 5-bits (Exp 426: vowel=1 / cons=0 y viceversa)
vowels = set("aeiou")
for v_is_one in (True, False):
    bits = [("1" if ((c in vowels) == v_is_one) else "0") for c in faed]
    bitstr = "".join(bits)
    add_str(bitstr)
    # 5-bit chunks -> A=0..Z=25 (con '?' si >=26) y limpio
    letters = []
    for k in range(0, len(bitstr), 5):
        val = int(bitstr[k : k + 5], 2)
        if val < 26:
            letters.append(chr(ord("A") + val))
    bacon_clean = "".join(letters)
    add_str(bacon_clean)
    add_str(bacon_clean.lower())

# 5. Claves lexicas probadas en Exp 428
for kw in ("quit", "desk", "seeds", "youwon", "fead", "faed", "btc"):
    add_str(kw)

t0 = time.time()
ops = 0
pkcs7_rand = 0
hits = []

for bname, ct_raw in BLOBS.items():
    for cand in cands:
        for md in ("sha256", "md5"):
            ops += 1
            res = evaluar_candidato_aes(ct_raw, cand, md=md)
            if res is not None:
                if res.get("pkcs7"):
                    pkcs7_rand += 1
                if res.get("valido"):
                    hits.append((bname, md, cand, res))
                    print(f"[HIT!] {bname} ({md}) pw={cand[:50]!r} -> {res}")

elapsed = time.time() - t0
print(f"Revalidacion Ruta #8 (faed) completada en {elapsed:.2f}s")
print(f"Candidatos unicos: {len(cands)} | Ops AES: {ops} | PKCS7 aleatorios: {pkcs7_rand} | Hits validos (gsmg_oracle): {len(hits)}")
