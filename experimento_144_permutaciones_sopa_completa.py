#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 144: Batería exhaustiva de permutaciones de los 6 tokens de la sopa
(literal y valores reales) contra salph_inner, p32_trailing, cosmic y urlblob.
Tokens:
- matrixsumlist (literal y valor numerico 6108766549978798108108736759668)
- lastwordsbeforearchichoice (literal, theone, ciaobella, ciaobellao)
- thispassword (literal)
- ourfirsthintisyourlastcommand (y variantes fourfirsthint..., firsthint...)
- enter (literal, '\n', '')
- anstoo (literal, answerstoo, ansto, answers)
"""
import base64, hashlib, itertools, os, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

ORACLES = {}
for fn in ["ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt", "ct_urlblob.txt"]:
    path = os.path.join(BASE_DIR, fn)
    if os.path.exists(path):
        raw = open(path, "rb").read().strip()
        try: blob = base64.b64decode(raw)
        except Exception: blob = raw
        if blob.startswith(b"Salted__") and len(blob) >= 32:
            salt = blob[8:16]
            ct = blob[16:]
            ORACLES[fn] = (salt, ct)

print(f"Oraculos cargados: {list(ORACLES.keys())}")

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""
    kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def try_candidate(pw_candidate):
    # Genera dos formas de password: el string directo, y su sha256 hex
    passwords_to_try = set()
    passwords_to_try.add(pw_candidate)
    h = hashlib.sha256(pw_candidate.encode("utf-8", errors="ignore")).hexdigest()
    passwords_to_try.add(h)
    # y doble sha256
    h2 = hashlib.sha256(h.encode("utf-8")).hexdigest()
    passwords_to_try.add(h2)

    hits = []
    for pw in passwords_to_try:
        for fn, (salt, ct) in ORACLES.items():
            for md in ("sha256", "md5"):
                k, iv = evp(pw, salt, md)
                d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                try:
                    p = d.update(ct) + d.finalize()
                    pad = p[-1]
                    if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                        pt = p[:-pad]
                        # Validacion de texto o clave privada
                        printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                        ratio = printable / max(1, len(pt))
                        if ratio > 0.6 or b"5" in pt[:2] or b"K" in pt[:2] or b"L" in pt[:2]:
                            hits.append((fn, pw, md, pt[:100], ratio))
                except Exception:
                    pass
    return hits

# Definicion de tokens literales y variantes
T_MATRIX = ["matrixsumlist", "6108766549978798108108736759668", "610876654997879.8108108736759668"]
T_LAST = ["lastwordsbeforearchichoice", "theone", "ciaobella", "ciaobellao"]
T_THIS = ["thispassword"]
T_HINT = ["ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand", "firsthintisyourlastcommand"]
T_ENTER = ["enter", ""]
T_ANS = ["anstoo", "answerstoo", "ans too", "answers too"]

# 1. Bateria A: Tokens literales puros (los 6 nombres)
tokens_literales = [
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "thispassword",
    "ourfirsthintisyourlastcommand",
    "enter",
    "anstoo"
]

print("\n--- Fase 1: Permutaciones de tokens literales de la sopa ---")
total_tested = 0
found_hits = []

# Subconjuntos de tamaño 1 a 6
for k in range(1, 7):
    perms = list(itertools.permutations(tokens_literales, k))
    print(f"Probando subconjuntos de tamaño {k}: {len(perms)} permutaciones...")
    for p in perms:
        # Concatenado directo
        s1 = "".join(p)
        total_tested += 1
        h = try_candidate(s1)
        if h:
            print(f"HIT! {h}")
            found_hits.extend(h)
        # Con espacios
        s2 = " ".join(p)
        total_tested += 1
        h = try_candidate(s2)
        if h:
            print(f"HIT! {h}")
            found_hits.extend(h)

print(f"Fase 1 completada. Total testeado: {total_tested}")

# 2. Bateria B: Variantes de four/our y answers
tokens_lit_v2 = [
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "thispassword",
    "fourfirsthintisyourlastcommand",
    "enter",
    "answerstoo"
]
print("\n--- Fase 2: Con 'fourfirsthintisyourlastcommand' y 'answerstoo' ---")
for k in (2, 3, 4, 5, 6):
    perms = list(itertools.permutations(tokens_lit_v2, k))
    for p in perms:
        s1 = "".join(p)
        total_tested += 1
        h = try_candidate(s1)
        if h:
            print(f"HIT! {h}")
            found_hits.extend(h)

# 3. Bateria C: Reemplazando por valores reales
# matrixsumlist -> 6108766549978798108108736759668
# lastwords -> theone / ciaobella
print("\n--- Fase 3: Permutaciones con valores reales ---")
val_tokens = [
    "6108766549978798108108736759668",
    "theone",
    "thispassword",
    "ourfirsthintisyourlastcommand",
    "enter",
    "anstoo"
]
for k in (2, 3, 4, 5, 6):
    perms = list(itertools.permutations(val_tokens, k))
    for p in perms:
        s1 = "".join(p)
        total_tested += 1
        h = try_candidate(s1)
        if h:
            print(f"HIT! {h}")
            found_hits.extend(h)

val_tokens_cb = [
    "6108766549978798108108736759668",
    "ciaobella",
    "thispassword",
    "ourfirsthintisyourlastcommand",
    "enter",
    "anstoo"
]
for k in (2, 3, 4, 5, 6):
    perms = list(itertools.permutations(val_tokens_cb, k))
    for p in perms:
        s1 = "".join(p)
        total_tested += 1
        h = try_candidate(s1)
        if h:
            print(f"HIT! {h}")
            found_hits.extend(h)

# 4. Bateria D: Parejas directas alrededor de salph_inner
# En la sopa: "shabef ourfirsthintisyourlastcommand [salph_inner con enter] shabef anstoo"
print("\n--- Fase 4: Estructuras locales de salph_inner ---")
local_candidates = [
    "ourfirsthintisyourlastcommand",
    "ourfirsthintisyourlastcommandanstoo",
    "ourfirsthintisyourlastcommandenteranstoo",
    "ourfirsthintisyourlastcommandenter",
    "enteranstoo",
    "fourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommandanstoo",
    "fourfirsthintisyourlastcommandanswerstoo",
    "ourfirsthintisyourlastcommandanswerstoo",
    "firsthintisyourlastcommand",
    "firsthintisyourlastcommandanstoo",
    "thispasswordenter",
    "thispasswordenteranstoo",
    "thispasswordourfirsthintisyourlastcommand",
    "thispasswordourfirsthintisyourlastcommandanstoo",
    "shabefourfirsthintisyourlastcommand",
    "shabefanstoo",
    "shabefourfirsthintisyourlastcommandshabefanstoo",
    # sha256 de las respuestas de fases anteriores
    # Fase 1: theseedisplanted
    # Fase 2: causality
    # Fase 3: jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple
    "theseedisplantedcausalityjacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "causalityjacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "theseedisplantedcausality",
    "theseedisplanted",
    "causality",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    # combinadas con "ourfirsthintisyourlastcommand"
    "theseedisplantedourfirsthintisyourlastcommand",
    "causalityourfirsthintisyourlastcommand",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprincipleourfirsthintisyourlastcommand",
]

for c in local_candidates:
    total_tested += 1
    h = try_candidate(c)
    if h:
        print(f"HIT! {h}")
        found_hits.extend(h)

print(f"\nTotal pruebas completadas: {total_tested}")
if found_hits:
    print(f"\n=============================")
    print(f"¡EXITOS ENCONTRADOS! {len(found_hits)}")
    for hit in found_hits:
        print(hit)
    print(f"=============================")
else:
    print("\nCero aciertos en esta batería. Todos los candidatos fallaron PKCS7 o ratio legible.")

