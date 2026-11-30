#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 153: Sustitución de frases con la tabla de 26 letras de dbbi
y prueba contra salph_inner y búsqueda en faed (570 chars).
"""
import base64, binascii, hashlib, json, os, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# Cargar bloques
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json")) as f:
    d = json.load(f)

dbbi = d["dbbi"]
faed = d["faed"]

# Cargar salph_inner
p_salph = os.path.join(BASE_DIR, "ct_salphaseion.txt")
raw_s = open(p_salph, "rb").read().strip()
try: blob_s = base64.b64decode(raw_s)
except: blob_s = raw_s
SALT_SALPH = blob_s[8:16]
CT_SALPH = blob_s[16:]

# Construir tabla de 26 letras A..Z a partir de dbbi.split('b')
parts = dbbi.split('b')
assert len(parts) == 26
dbbi_table = {chr(ord('a') + i): p for i, p in enumerate(parts)}

print("=== TABLA DBBI (26 LETRAS) ===")
for ch in sorted(dbbi_table.keys()):
    print(f"  {ch}: '{dbbi_table[ch]}'")

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_salph(pw, desc=""):
    passwords = {pw}
    h = hashlib.sha256(pw.encode()).hexdigest()
    passwords.add(h)
    passwords.add(hashlib.sha256(h.encode()).hexdigest())

    for p_cand in passwords:
        for md in ("sha256", "md5"):
            k, iv = evp(p_cand, SALT_SALPH, md)
            d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
            try:
                p = d.update(CT_SALPH) + d.finalize()
                pad = p[-1]
                if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                    pt = p[:-pad]
                    printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                    ratio = printable / max(1, len(pt))
                    if ratio >= 0.65:
                        print(f"\n" + "="*50)
                        print(f"🎉🎉🎉 ¡¡¡SALPH_INNER DESCIFRADO EXITOSAMENTE!!! 🎉🎉🎉")
                        print(f"Desc: {desc}")
                        print(f"Clave: '{p_cand}'")
                        print(f"KDF: {md}")
                        print(f"Plaintext: {pt.decode('utf-8', errors='replace')}")
                        print("="*50 + "\n")
                        return True
            except: pass
    return False

# Frases a sustituir
phrases = [
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "firsthintisyourlastcommand",
    "anstoo",
    "answerstoo",
    "thispassword",
    "lastwordsbeforearchichoice",
    "matrixsumlist",
    "enter",
    "yinyang",
    "yingyang",
    "lucy",
    "betterhalf",
    "halfandbetterhalf",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "thewarning",
    "hushhush",
    "gobacktothefirstpuzzlepiece",
    "yellowhasanumberandsodoesblue",
]

print("\n=== EXPANSIONES Y BÚSQUEDA EN FAED ===")
tested_cands = []
for phr in phrases:
    expanded = "".join(dbbi_table.get(c, "") for c in phr)
    in_faed = expanded in faed
    print(f"Frase: '{phr}' -> expansión ({len(expanded)} chars): '{expanded[:40]}...' | ¿En faed?: {in_faed}")
    tested_cands.append((expanded, f"dbbi_table({phr})"))
    # Y con 'b' como separador entre letras (como en dbbi original)
    expanded_b = "b".join(dbbi_table.get(c, "") for c in phr)
    tested_cands.append((expanded_b, f"dbbi_table_b({phr})"))
    # Y también convertir expanded (letras a..i) a dígitos 1..9 -> int -> hex -> ascii
    try:
        digits = "".join(str(ord(c) - ord('a') + 1) for c in expanded)
        h = hex(int(digits))[2:]
        if len(h) % 2 != 0: h = '0' + h
        txt = binascii.unhexlify(h).decode('latin1', errors='ignore')
        tested_cands.append((txt, f"dbbi_table_hex({phr})"))
    except: pass

print(f"\nProbando {len(tested_cands)} candidatos contra salph_inner...")
hits = 0
for cand, desc in tested_cands:
    if test_salph(cand, desc):
        hits += 1
        break

if hits == 0:
    print("Ninguna expansión directa abrió salph_inner.")

