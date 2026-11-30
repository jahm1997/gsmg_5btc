#!/usr/bin/env python3
"""
Experimento 377 — Receta Cósmica de 4 Ingredientes sobre ct_cosmic.txt:
  Passphrase = yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + yinyang

Hipótesis Clave de Autor:
lastwordsbeforearchichoice NO es necesariamente 'ciaobellao' (las últimas palabras de todo el discurso).
Son las palabras ANTES de la elección (choice):
- 'the problem is'
- 'worth hundred fourty of the investment'
- 'hundred fourty' / 'hundred forty' / '140'
- 'moment of truth' / 'which brings us at last to the moment of truth'
- 'there are two doors' / 'two doors'
- 'she is going to die'
- 'which door will you choose'

yellowblueprimes:
- 479484, 484479, 157143, 143157, 159, 24, 69555, 55569, bbaebhhffcci

matrixsumlist:
- 6108766549978798108108736759668

yinyang:
- 8686, 86, 172, 86/86, 86-86, yin yang, yinyang, blackwhite, whiteblack, fefefe, 8245, 4582

Separadores:
- '' (sin separador), ' ', '_', '-', '/'
"""

import sys
import base64
import hashlib
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

raw_cosmic = open("puzzles/gsmg_5btc/ct_cosmic.txt", "rb").read().strip()
blob_cosmic = base64.b64decode(raw_cosmic) if not raw_cosmic.startswith(b"Salted__") else raw_cosmic
salt_cosmic = blob_cosmic[8:16]
ct_cosmic = blob_cosmic[16:]
assert salt_cosmic.hex() == "2d3f6fe06dc950e6"

def evp_kdf(pw: bytes, salt: bytes, md='sha256'):
    dg = hashlib.md5 if md == 'md5' else hashlib.sha256
    d = b''; d_i = b''
    while len(d) < 48:
        h = dg()
        if d_i: h.update(d_i)
        h.update(pw); h.update(salt)
        d_i = h.digest()
        d += d_i
    return d[:32], d[32:48]

ybps = [
    "479484", "484479", "157143", "143157", "159", "24",
    "69555", "55569", "bbaebhhffcci", "8245", "4582", ""
]

matrixsumlist = "6108766549978798108108736759668"

lastwords = [
    # Monólogo GSMG
    "worthhundredfourtyoftheinvestment",
    "worth hundred fourty of the investment",
    "hundredfourty",
    "hundredfourtyoftheinvestment",
    "hundredforty",
    "140",
    "momentoftruth",
    "moment of truth",
    "whichbringsusatlasttothemomentoftruth",
    "which brings us at last to the moment of truth",
    # The Matrix Reloaded canónico
    "theproblemis",
    "the problem is",
    "therearetwodoors",
    "there are two doors",
    "twodoors",
    "two doors",
    "whichdoorwillyouchoose",
    "sheisgoingtodie",
    # Clásicos
    "ciaobellao",
    "ciao bella o",
    "ciaobella",
    "theone",
    "the one"
]

yinyangs = [
    "8686", "86", "172", "86/86", "86-86",
    "yinyang", "yin yang", "YinYang", "Yin Yang",
    "blackwhite", "whiteblack", "duality",
    "fefefe", "82", "45", ""
]

seps = ["", " ", "_", "-", "/"]

total = 0
pkcs_events = 0
found_hit = False

print("=" * 80)
print("EXPERIMENTO 377 — BÚSQUEDA SISTEMÁTICA DE RECETA CÓSMICA (BEFORE ARCHI CHOICE)")
print("=" * 80)

# Evaluar
for ybp in ybps:
    for lw in lastwords:
        for yy in yinyangs:
            for sep in seps:
                # Orden canónico: yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + yinyang
                components = [ybp, matrixsumlist, lw, yy] if ybp else [matrixsumlist, lw, yy]
                if not yy:
                    components = components[:-1]
                cand = sep.join(components)
                
                # Probar candidato en minúsculas y tal cual
                for cand_str in (cand, cand.lower(), cand.upper()):
                    cand_bytes = cand_str.encode('utf-8')
                    for md in ('sha256', 'md5'):
                        total += 1
                        k, iv = evp_kdf(cand_bytes, salt_cosmic, md)
                        cipher = AES.new(k, AES.MODE_CBC, iv)
                        pt = cipher.decrypt(ct_cosmic)
                        pad = pt[-1]
                        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                            pkcs_events += 1
                            pt_clean = pt[:-pad]
                            streak = 0; max_s = 0
                            for b in pt_clean:
                                if 32 <= b <= 126 or b in (9, 10, 13):
                                    streak += 1
                                    if streak > max_s: max_s = streak
                                else: streak = 0
                            if max_s >= 24:
                                print(f"\n🔥🔥🔥 ¡¡¡JACKPOT ABSOLUTO EN CT_COSMIC!!! 🔥🔥🔥")
                                print(f"Key: {cand_str!r}")
                                print(f"KDF: {md} | Racha: {max_s}")
                                print(f"Plaintext (primeros 200B): {pt_clean[:200]!r}")
                                found_hit = True
                                break
                    if found_hit: break
                if found_hit: break
            if found_hit: break
        if found_hit: break
    if found_hit: break

print(f"\nOperaciones evaluadas: {total:,}")
print(f"Eventos estocásticos PKCS#7: {pkcs_events}")
print(f"Hits reales: {found_hit}")
print("=" * 80)

