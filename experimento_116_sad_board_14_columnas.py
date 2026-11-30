#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 116: "A fubcd-king & oracle-queen, thingky mvps, on a sad board
but as wide as the first one seen." (texto encima de p32_trailing)

Hipotesis: el alfabeto VIC FUBCDORA.LETHINGKYMVPS.JQZXW (28 = 2 x 14)
se dispone en un tablero de 14 columnas (ancho del grid de puzzle.png).
Se derivan claves y se prueban contra p32_trailing y salph_inner.
Criterio: padding PKCS7 valido + >=70% imprimible.
"""
import os, hashlib, base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load(fn):
    with open(os.path.join(BASE, fn), encoding="utf-8") as f:
        return base64.b64decode(f.read().strip())

ORACLES = {"p32": load("ct_p32_trailing.txt"), "salph": load("ct_salphaseion.txt")}

def evp(p, salt, md):
    d = hashlib.md5 if md == "md5" else hashlib.sha256
    out, prev = b"", b""
    while len(out) < 48:
        prev = d(prev + p + salt).digest()
        out += prev
    return out[:32], out[32:48]

hits, tested = [], 0

def test(pw, label):
    global tested
    for name, ct in ORACLES.items():
        for md in ("md5", "sha256"):
            tested += 1
            k, iv = evp(pw, ct[8:16], md)
            dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
            pt = dec.update(ct[16:]) + dec.finalize()
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                if body and sum(32 <= b < 127 for b in body) / len(body) >= 0.70:
                    hits.append((name, md, label, body))
                    print("HIT", name, md, label, body)

def forms(s, label):
    b = s.encode()
    test(b, label)
    test(hashlib.sha256(b).hexdigest().encode(), "sha256:" + label)

ALPHA = "FUBCDORA.LETHINGKYMVPS.JQZXW"
ROW1, ROW2 = ALPHA[:14], ALPHA[14:]
print("Tablero 14 columnas:\n  " + ROW1 + "\n  " + ROW2)

pos = {}
for r, row in enumerate((ROW1, ROW2)):
    for c, ch in enumerate(row):
        if ch != ".":
            pos[ch] = (r, c)

def encode(word, br, bc, sep):
    return sep.join(f"{pos[ch][0]+br}{pos[ch][1]+bc}" for ch in word.upper() if ch in pos)

WORDS = ["KING", "QUEEN", "ORACLE", "FUBCD", "THINGKY", "MVPS", "THEMATRIXHASYOU",
         "THESEEDISPLANTED", "WHYAMIHERE", "WAKEUPYOU", "FOLLOWTHEWHITERABBIT",
         "RABBIT", "RAB", "BIT", "ENTER", "THISPASSWORD", "THEONE", "CIAOBELLA",
         "HALFANDBETTERHALF", "BETTERHALF", "CHECKMATE", "GSMG", "YINYANG", "SALVATION"]

# 1) Las filas / columnas del tablero
cols = "".join(ROW1[i] + ROW2[i] for i in range(14))
for s in [ROW1, ROW2, ALPHA, ALPHA.replace(".", ""), ALPHA.lower(),
          ALPHA.replace(".", "").lower(), cols, cols.replace(".", ""), cols.lower()]:
    forms(s, "board:" + s)

# 2) Palabras como coordenadas del tablero (0/1-indexado, con y sin separador)
for w in WORDS:
    for br in (0, 1):
        for bc in (0, 1):
            for sep in ("", " ", ","):
                forms(encode(w, br, bc, sep), f"coord{br}{bc}[{sep}]:{w}")

# 3) Rey (K) y Reina (Q) en el tablero: posiciones y combinaciones
k, q = pos["K"], pos["Q"]
for s in [f"{k[0]}{k[1]}{q[0]}{q[1]}", f"{k[0]+1}{k[1]+1}{q[0]+1}{q[1]+1}",
          f"K{k[1]+1}Q{q[1]+1}", "kingqueen", "kingandqueen", "fubcdkingoraclequeen"]:
    forms(s, "kq:" + s)

print(f"\nDescifrados probados: {tested}. Hits: {len(hits)}")

