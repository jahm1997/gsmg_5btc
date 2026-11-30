#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REVALIDACIÓN RUTA #5 (MAPA_GSMG #cosmic — ct_cosmic):
Re-evalúa con gsmg_oracle.py los candidatos de Exp 362, Exp 383 y Exp 162
(Receta Cósmica #8446: yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + yinyang)
sobre ct_cosmic.txt (1328B, salt 2d3f6fe06dc950e6) con SHA256 y MD5.
"""

import base64
import hashlib
import os
import time
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, "ct_cosmic.txt"), "rb") as f:
    raw = f.read().strip()
CT_COSMIC = base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw

cands: set[bytes] = set()

def add_cand(s: str):
    b = s.encode("utf-8", errors="ignore")
    cands.add(b)
    cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))

ybps = [
    "479484", "484479", "479_484", "479-484", "963",
    "157143", "143157", "159", "24", "157", "143",
    "bhgfceebabbbbgaebhhffcci", "bbbbgaebhhffccibhgfceeba",
    "11232947616773798923571317193137414353597183",
    "23571317193137414353597183112329476167737989",
    "yellowblueprimes", "",
]
msls = ["6108766549978798108108736759668", "matrixsumlist"]
lws = [
    "ciaobellao", "ciao bella o", "ciaobella", "theone", "the one",
    "worthhundredfourtyoftheinvestment", "hundredfourty", "140",
    "momentoftruth", "lastwordsbeforearchichoice",
]
yys = ["8686", "86/86", "86", "172", "8685", "86851", "yinyang", "yin yang", ""]
seps = ["", " ", "_"]

for ybp in ybps:
    for lw in lws:
        for yy in yys:
            for sep in seps:
                parts = [p for p in (ybp, msls[0], lw, yy) if p]
                add_cand(sep.join(parts))

# Tambien combinaciones con "matrixsumlist" literal y tokens sueltos de #8446
for ybp in ("479484", "484479", "yellowblueprimes", "157143"):
    for lw in ("ciaobellao", "lastwordsbeforearchichoice", "theone"):
        for yy in ("8686", "yinyang", "86"):
            for sep in ("", " ", "_"):
                add_cand(sep.join((ybp, "matrixsumlist", lw, yy)))

for solo in (
    "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang",
    "yellowblueprimes matrixsumlist lastwordsbeforearchichoice yinyang",
    "wewontgiveawaythepassword",
    "itsinfrontofyoureyesbutyourenotseeingit",
    "verylaststepisatruegiveaway",
    "cosmicduality", "cosmic duality", "Cosmic Duality",
    "halfandbetterhalf", "half and better half",
):
    add_cand(solo)

t0 = time.time()
ops = 0
pkcs7_rand = 0
hits = []

for cand in cands:
    for md in ("sha256", "md5"):
        ops += 1
        res = evaluar_candidato_aes(CT_COSMIC, cand, md=md)
        if res is not None:
            if res.get("pkcs7"):
                pkcs7_rand += 1
            if res.get("valido"):
                hits.append((md, cand, res))
                print(f"[HIT!] ({md}) pw={cand[:50]!r} -> {res}")

elapsed = time.time() - t0
print(f"Revalidacion Ruta #5 (cosmic) completada en {elapsed:.2f}s")
print(f"Candidatos unicos: {len(cands)} | Ops AES: {ops} | PKCS7 aleatorios: {pkcs7_rand} | Hits validos (gsmg_oracle): {len(hits)}")
