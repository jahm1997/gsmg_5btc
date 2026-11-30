#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REVALIDACIÓN RUTA #7 (MAPA_GSMG #dbbi — 91 letras a..i y s0 = (dbbi - M91) mod 26):
Re-evalúa con gsmg_oracle.py todos los candidatos derivados de dbbi, s0, los 6 segmentos
delimitados por 'x', sus rotaciones César (ROT-0..25), Atbash, y las directivas
YOU WON / QUIT / FEAD / DESK / SEEDS sobre los 4 blobs con SHA256 y MD5.
"""

import base64
import hashlib
import os
import time
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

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

dbbi = "dbbi...placeholder"
# dbbi real (91 chars) y s0 = (dbbi - M91) mod 26
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
s0 = "vozijbdtiqbrgveomznbcyouwonxcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
# Reconstruir dbbi exacto desde s0 + M91 mod 26
dbbi_chars = []
for sc, mc in zip(s0, M91):
    val = ((ord(sc) - ord('a')) + (ord(mc) - ord('A'))) % 26
    dbbi_chars.append(chr(ord('a') + val))
dbbi = "".join(dbbi_chars)
assert len(dbbi) == 91 and set(dbbi) <= set("abcdefghi"), f"dbbi invalido: {dbbi}"

cands: set[bytes] = set()

def add_str(s: str):
    b = s.encode("utf-8", errors="ignore")
    cands.add(b)
    cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))

# 1. dbbi en a..i, 1..9, 0..8, reverse, complemento
dbbi_19 = "".join(str(ord(c) - ord('a') + 1) for c in dbbi)
dbbi_08 = "".join(str(ord(c) - ord('a')) for c in dbbi)
dbbi_comp = "".join(chr(ord('a') + (8 - (ord(c) - ord('a')))) for c in dbbi)
for x in (dbbi, dbbi[::-1], dbbi_19, dbbi_19[::-1], dbbi_08, dbbi_08[::-1], dbbi_comp):
    add_str(x)

# 2. s0, puente 42 chars (filas 4..9), y 6 segmentos con ROT-0..25 y Atbash
partes = s0.split("x")
puente42 = s0[27:69]
for base in [s0, s0.replace("x", ""), puente42] + partes:
    add_str(base)
    add_str(base.upper())
    add_str(base[::-1])
    # Atbash
    atb = "".join(chr(ord('z') - (ord(c) - ord('a'))) for c in base)
    add_str(atb)
    # ROT 1..25
    for r in range(1, 26):
        rot = "".join(chr(ord('a') + (ord(c) - ord('a') + r) % 26) for c in base)
        add_str(rot)

# 3. Directivas Exp 427-430
for d in (
    "youwon", "quit", "fead", "faed", "desk", "seeds", "voz",
    "youwonquitfeaddeskseeds", "you won quit fead desk seeds",
    "youwonquitfaeddeskseeds", "youwondesk", "quitdesk", "quitseeds",
    "deskseeds", "vic", "vicyouwon", "vicyouwondesk",
):
    add_str(d)
    add_str(d.upper())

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
print(f"Revalidacion Ruta #7 (dbbi) completada en {elapsed:.2f}s")
print(f"Candidatos unicos: {len(cands)} | Ops AES: {ops} | PKCS7 aleatorios: {pkcs7_rand} | Hits validos (gsmg_oracle): {len(hits)}")
