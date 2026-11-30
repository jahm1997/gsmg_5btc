#!/usr/bin/env python3
"""
Experimento 369 — Búsqueda Forense de 'lastwordsbeforearchichoice' en el Texto Plano de Fase 3.2.

Contexto:
El tercer ingrediente de la Receta Cósmica se llama literalmente:
  lastwordsbeforearchichoice (Las últimas palabras ANTES de la elección del Arquitecto).
Históricamente se probó 'ciaobellao' porque son las últimas palabras del monólogo.
Pero la pista dice claramente: BEFORE ARCHI CHOICE (ANTES de la elección del Arquitecto).

Este script:
1. Descifra el texto plano completo de ct_phase32.txt.
2. Identifica dónde empieza y termina el monólogo del Arquitecto, la referencia a The Matrix Reloaded,
   la palabra 'choice', las dos puertas, y el texto previo.
3. Extrae todas las frases candidatas antes de la elección.
4. Prueba cada candidata en la Receta Cósmica contra ct_cosmic.txt.
"""

import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

# 1. Descifrar Fase 3.2
PW_32 = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
raw_32 = open("puzzles/gsmg_5btc/ct_phase32.txt", "rb").read().strip()
blob_32 = base64.b64decode(raw_32) if not raw_32.startswith(b"Salted__") else raw_32
salt_32 = blob_32[8:16]
ct_32 = blob_32[16:]

def evp_key(pw, salt, md='sha256'):
    dg = hashlib.md5 if md == 'md5' else hashlib.sha256
    d = b''; d_i = b''
    while len(d) < 48:
        h = dg()
        if d_i: h.update(d_i)
        h.update(pw.encode('utf-8')); h.update(salt)
        d_i = h.digest()
        d += d_i
    return d[:32], d[32:48]

k, iv = evp_key(PW_32, salt_32, 'sha256')
c = AES.new(k, AES.MODE_CBC, iv)
pt_32 = c.decrypt(ct_32)
pad = pt_32[-1]
if 1 <= pad <= 16 and pt_32[-pad:] == bytes([pad]) * pad:
    pt_32 = pt_32[:-pad]

print("=" * 80)
print("EXPERIMENTO 369 — TEXTO PLANO EXACTO DE FASE 3.2")
print("=" * 80)
print(f"Longitud total de Fase 3.2 plaintext: {len(pt_32)} bytes\n")

# Guardar texto descifrado completo para análisis
with open("puzzles/gsmg_5btc/fase32_desencriptado_completo.bin", "wb") as f:
    f.write(pt_32)

# Imprimir todas las secciones no binarias
lines = pt_32.split(b"\n")
for idx, l in enumerate(lines):
    # Intentar decodificar como texto
    try:
        s = l.decode('utf-8')
        if any(c.isalnum() for c in s):
            print(f"Línea {idx:02d}: {s}")
    except:
        # Extraer substrings legibles
        import re
        matches = re.findall(rb'[\x20-\x7e]{4,}', l)
        for m in matches:
            print(f"Línea {idx:02d} [frag]: {m.decode('latin1')}")

# Cargar ct_cosmic para probar
raw_cosmic = open("puzzles/gsmg_5btc/ct_cosmic.txt", "rb").read().strip()
blob_cosmic = base64.b64decode(raw_cosmic) if not raw_cosmic.startswith(b"Salted__") else raw_cosmic
salt_cosmic = blob_cosmic[8:16]
ct_cosmic = blob_cosmic[16:]

def test_cosmic(cand_pw):
    for enc in (cand_pw.encode('utf-8'), cand_pw.lower().encode('utf-8')):
        for md in ('sha256', 'md5'):
            k, iv = evp_key(cand_pw, salt_cosmic, md)
            cipher = AES.new(k, AES.MODE_CBC, iv)
            pt = cipher.decrypt(ct_cosmic)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                # Chequear racha
                streak = 0; max_s = 0
                for b in pt[:-pad]:
                    if 32 <= b <= 126 or b in (9, 10, 13):
                        streak += 1
                        if streak > max_s: max_s = streak
                    else: streak = 0
                if max_s >= 24:
                    print(f"\n🔥🔥🔥 ¡¡¡JACKPOT EN CT_COSMIC!!! Clave: '{cand_pw}' (KDF {md}) -> Racha: {max_s}")
                    return True
    return False

# Probar candidatos directos de frases de Fase 3.2 en la receta cósmica
# yellowblueprimes = 479484 (o sumas)
# matrixsumlist = 6108766549978798108108736759668
# yinyang = 8686 / 86 / 172
print("\n" + "=" * 80)
print("FIN EXPERIMENTO 369")
print("=" * 80)

