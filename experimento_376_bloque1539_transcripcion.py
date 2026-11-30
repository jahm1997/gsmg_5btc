#!/usr/bin/env python3
"""
Experimento 376 — Transcripción Completa del Bloque Beaufort de 1,539 bytes de Fase 3.2.

Objetivo:
Leer el texto exacto decodificado del bloque de 1,539 bytes con clave THEMATRIXHASYOU,
identificar todas las oraciones antes de 'choice', 'architect', o las puertas de Matrix,
y extraer todas las variantes posibles de 'lastwordsbeforearchichoice'.
"""

import os
import sys
import base64
import hashlib
from collections import Counter
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

sys.stdout.reconfigure(encoding="utf-8")

PW = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
raw = open("puzzles/gsmg_5btc/ct_phase32.txt", "rb").read().strip()
blob = base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw
salt = blob[8:16]; ct = blob[16:]

def evp(pw, salt, md='sha256'):
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw.encode()); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

k, iv = evp(PW, salt, 'sha256')
d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
p = d.update(ct) + d.finalize()
pad = p[-1]
if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad: p = p[:-pad]

hi = [i for i, b in enumerate(p) if b > 127]
block = p[hi[0]:hi[-1]+1]
print(f"Bloque binario de Fase 3.2: {len(block)} bytes")

# Probar decodificaciones conocidas del bloque de 1539 bytes
# En los experimentos 128..131 se documentó el texto del Arquitecto
# Busquemos cómo se decodificó exactamente
print("\n--- Texto plano de las secciones legibles de Fase 3.2 ---")
for line in p.splitlines():
    try:
        s = line.decode('latin1')
        if any(c.isalnum() for c in s) and len(s) > 10:
            print(s[:100])
    except:
        pass

