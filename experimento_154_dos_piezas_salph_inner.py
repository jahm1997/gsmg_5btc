#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 154: Hipótesis de las Dos Piezas de salph_inner (Half y Better Half).
En la sopa:
shabef ourfirsthintisyourlastcommand
[Línea 1: 64 Base64 chars = Salted__ + salt + 32 bytes CT]
enter (40 bits)
[Línea 2: 64 Base64 chars = 48 bytes raw]
shabef anstoo

Probando:
1. Línea 1 como blob independiente con clave derivada de 'ourfirsthintisyourlastcommand'
   y sus variantes (el primer hint, el poema, la canción theflowerblossoms, etc.)
2. Línea 2 con clave derivada de 'anstoo' (las respuestas de fases previas)
3. Descifrado de los primeros 2 bloques (32 bytes) y los siguientes 3 bloques (48 bytes)
4. Descifrado sin padding (AES-CBC directo) para ver si emergen fragmentos legibles
5. Pruebas cruzadas con Lucy, Duck-Rabbit, Jastrow
"""
import base64, hashlib, os, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

l1_b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
l2_b64 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"

b1 = base64.b64decode(l1_b64)
b2 = base64.b64decode(l2_b64)

SALT = b1[8:16] # 3ab585348552415d
CT1 = b1[16:]   # 32 bytes (2 bloques AES)
CT2 = b2        # 48 bytes (3 bloques AES)
CT_FULL = CT1 + CT2 # 80 bytes (5 bloques AES)

print(f"Línea 1 CT: {len(CT1)} bytes, Línea 2 CT: {len(CT2)} bytes, Total: {len(CT_FULL)} bytes")

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def decrypt_blocks(pw, ct_bytes, salt=SALT, allow_unpadded=False):
    passwords = {pw}
    h = hashlib.sha256(pw.encode("utf-8", errors="ignore")).hexdigest()
    passwords.add(h)

    hits = []
    for p_cand in passwords:
        for md in ("sha256", "md5"):
            k, iv = evp(p_cand, salt, md)
            d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
            try:
                p = d.update(ct_bytes) + d.finalize()
                # 1. Probar con PKCS7
                pad = p[-1]
                if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                    pt = p[:-pad]
                    pr = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13)) / max(1, len(pt))
                    if pr >= 0.60:
                        hits.append((p_cand, md, pt, pr, "PKCS7_PAD"))
                # 2. Probar sin padding (si allow_unpadded es True)
                if allow_unpadded:
                    pr_raw = sum(1 for b in p if 32 <= b < 127 or b in (10, 13)) / len(p)
                    if pr_raw >= 0.60:
                        hits.append((p_cand, md, p, pr_raw, "RAW_UNPADDED"))
            except: pass
    return hits

# Candidatos para Pieza 1: "our first hint is your last command"
HINTS_PART1 = [
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "firsthintisyourlastcommand",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "thewarning",
    "logic",
    "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "gobacktothefirstpuzzlepiece",
    "hushhush",
    "hashthetext",
    "returntothesourcecodes",
    "reinsertingtheprimebasics",
    "jastrow",
    "duckrabbit",
    "rabbitduck",
    "rabbit",
    "duck",
    "whiterabbit",
]

# Candidatos para Pieza 2: "anstoo" (respuestas de fases previas)
ANS_PART2 = [
    "anstoo",
    "answerstoo",
    "theseedisplanted",
    "causality",
    "theone",
    "ciaobella",
    "ciaobellao",
    "jacquefresco",
    "giveitjustonesecond",
    "heisenbergsuncertaintyprinciple",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "lucy",
    "17ucy1",
    "betterhalf",
    "the better half",
    "halfandbetterhalf",
    "theprivatekeysbelongtohalfandbetterhalf",
]

print("\n--- 1. Probando Línea 1 (32 bytes) como blob independiente ---")
hits_l1 = 0
for h in HINTS_PART1:
    res = decrypt_blocks(h, CT1, SALT, allow_unpadded=True)
    if res:
        print(f"¡HIT EN LÍNEA 1! Clave '{h}': {res}")
        hits_l1 += len(res)

print(f"Total hits en Línea 1: {hits_l1}")

print("\n--- 2. Probando Línea 2 (48 bytes) como blob independiente ---")
hits_l2 = 0
for a in ANS_PART2:
    res = decrypt_blocks(a, CT2, SALT, allow_unpadded=True)
    if res:
        print(f"¡HIT EN LÍNEA 2! Clave '{a}': {res}")
        hits_l2 += len(res)

print(f"Total hits en Línea 2: {hits_l2}")

print("\n--- 3. Probando combinaciones cruzadas de Parte 1 + Parte 2 sobre el blob completo (80 bytes) ---")
hits_full = 0
for h in HINTS_PART1[:10]:
    for a in ANS_PART2[:10]:
        for comb in [h + a, a + h, f"{h} {a}", hashlib.sha256(h.encode()).hexdigest() + hashlib.sha256(a.encode()).hexdigest()]:
            res = decrypt_blocks(comb, CT_FULL, SALT, allow_unpadded=False)
            if res:
                print(f"¡HIT EN BLOB COMPLETO! Comb: {res}")
                hits_full += len(res)

print(f"Total hits en Blob Completo: {hits_full}")

