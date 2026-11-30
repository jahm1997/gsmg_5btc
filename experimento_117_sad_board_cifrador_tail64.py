#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 117: el "sad board" de 14 columnas usado como CIFRADOR sobre tail_64.

Tablero (alfabeto VIC de Fase 3.2, 28 = 2 x 14):
    FUBCDORA.LETHI
    NGKYMVPS.JQZXW
Los dos '.' caen en la columna 8 (0-indexada).

Lecturas de tail_64 sobre el tablero:
  A) fila de cada letra -> 64 bits -> 8 bytes
  B) columna de cada letra -> base 14 -> entero -> bytes
  C) desfase de filas (fila de la letra i + columna de la letra i+d)
  D) intercambio de fila (letra <-> letra de la otra fila, misma columna)
  E) desplazamiento de columna k (1..13) en el tablero
Cada salida se imprime si parece texto y se prueba como clave contra
salph_inner y p32_trailing (texto, sha256 hex, bytes crudos).
"""
import os, hashlib, base64, string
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

def forms(x, label):
    b = x if isinstance(x, bytes) else x.encode()
    test(b, label)
    test(hashlib.sha256(b).hexdigest().encode(), "sha256:" + label)
    if isinstance(x, str):
        test(x.lower().encode(), "lower:" + label)

COMMON = ["THE", "AND", "ING", "ION", "ENT", "HER", "FOR", "YOU", "KEY", "HALF"]
def score(s):
    s = s.upper()
    return sum(s.count(w) for w in COMMON)

ALPHA = "FUBCDORA.LETHINGKYMVPS.JQZXW"
ROWS = [ALPHA[:14], ALPHA[14:]]
pos = {ch: (r, c) for r, row in enumerate(ROWS) for c, ch in enumerate(row) if ch != "."}
cell = {(r, c): ch for r, row in enumerate(ROWS) for c, ch in enumerate(row)}

TAIL = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga".upper()
assert len(TAIL) == 64 and all(ch in pos for ch in TAIL)

outputs = {}

# A) filas -> bits -> bytes
bits = "".join(str(pos[ch][0]) for ch in TAIL)
for name, bb in (("rows", bits), ("rows_inv", bits.translate(str.maketrans("01", "10"))),
                 ("rows_rev", bits[::-1])):
    by = bytes(int(bb[i:i+8], 2) for i in range(0, 64, 8))
    outputs["A_" + name + "_hex"] = by.hex()
    outputs["A_" + name + "_raw"] = by
    print(f"A {name}: {bb}  -> {by.hex()}  {by!r}")

# B) columnas en base 14
cols = [pos[ch][1] for ch in TAIL]
n = 0
for c in cols:
    n = n * 14 + c
by = n.to_bytes((n.bit_length() + 7) // 8, "big")
outputs["B_base14_hex"] = by.hex()
outputs["B_base14_dec"] = str(n)
print(f"B base14 -> {len(by)} bytes: {by.hex()}")
print(f"  columnas: {cols}")

# C) Desfase de filas (Bifid no aplica: el tablero 2x14 no es cuadrado).
#    La fila de la letra i se combina con la columna de la letra i+d.
rws = [pos[ch][0] for ch in TAIL]
for d in (1, -1, 8, 32):
    out = "".join(cell[(rws[i], cols[(i + d) % 64])] for i in range(64))
    outputs[f"C_rowshift{d}"] = out
    print(f"C rowshift {d}: {out}  score={score(out)}")

# D) intercambio de fila
swap = "".join(cell[(1 - pos[ch][0], pos[ch][1])] for ch in TAIL)
outputs["D_swap"] = swap
print(f"D swap: {swap}  score={score(swap)}")

# E) desplazamientos de columna
best = []
for k in range(1, 14):
    out = "".join(cell[(pos[ch][0], (pos[ch][1] + k) % 14)] for ch in TAIL)
    outputs[f"E_shift{k}"] = out
    best.append((score(out), k, out))
best.sort(reverse=True)
print("E mejores desplazamientos:", best[:3])

# Probar todo contra los oraculos
for label, val in outputs.items():
    forms(val, label)
    if isinstance(val, str):
        forms(val.replace(".", ""), label + "_nodot")

print(f"\nDescifrados probados: {tested}. Hits: {len(hits)}")
