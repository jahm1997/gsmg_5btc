#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 145: 'our first hint is your last command' + 'anstoo' (answers too)
Probando combinaciones de:
- Primer hint: el poema de 2020 completo, por lineas, hash #225 (5ac40783...),
  comandos ('gobacktothefirstpuzzlepiece', 'hushhush', 'yellowhasanumberandsodoesblue')
- Respuestas anteriores ('anstoo'):
  'theseedisplanted', 'causality', 'theone', 'ciaobella',
  'jacquefresco', 'giveitjustonesecond', 'heisenbergsuncertaintyprinciple',
  'thematrixhasyou', 'hashthetext'
- Combinaciones: A + B, sha256(A + B), sha256(A) + sha256(B), sha256(sha256(A)+sha256(B))
"""
import base64, hashlib, os, sys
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

def test_pw(pw_candidate):
    passwords = {pw_candidate}
    h = hashlib.sha256(pw_candidate.encode("utf-8", errors="ignore")).hexdigest()
    passwords.add(h)
    passwords.add(hashlib.sha256(h.encode("utf-8")).hexdigest())

    for pw in passwords:
        for fn, (salt, ct) in ORACLES.items():
            for md in ("sha256", "md5"):
                k, iv = evp(pw, salt, md)
                d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                try:
                    p = d.update(ct) + d.finalize()
                    pad = p[-1]
                    if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                        pt = p[:-pad]
                        # Estricto: al menos 70% legible ascii imprimible y que no sea ruido
                        printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                        ratio = printable / max(1, len(pt))
                        if ratio >= 0.70:
                            print(f"\n*** ¡EXITO LEGIBLE! Oracle: {fn}, md: {md}, pw: {pw[:32]}... ***")
                            print(f"Plaintext: {pt.decode('utf-8', errors='replace')}")
                            return True
                        elif b"5" in pt[:2] or b"K" in pt[:2] or b"L" in pt[:2]:
                            # Verificar si es WIF valido
                            if any(pt.startswith(pfx) for pfx in [b"5", b"K", b"L"]):
                                print(f"\n*** ¡CANDIDATO WIF! Oracle: {fn}, pt: {pt} ***")
                except Exception:
                    pass
    return False

# Grupo A: Pistas / Comandos del primer hint
HINTS_A = [
    # Comandos literales del poema
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "gobacktothefirstpuzzlepiece",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "yellowhasanumberandsodoesblue",
    "rosesarewhitebutoftenred",
    "hushhush",
    "hush",
    # Hash 225
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "theflowerblossoms",
    # El poema completo normalizado
    "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradobewarethattherabbitsnestmaycontainawholelotmorehushhush",
    # La frase literal
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "firsthintisyourlastcommand",
    # Last command
    "hashthetext",
]

# Grupo B: Respuestas (anstoo = "answers too")
ANSWERS_B = [
    # Por fase
    "theseedisplanted",
    "causality",
    "theone",
    "ciaobella",
    "ciaobellao",
    "thematrixhasyou",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    # Todas las respuestas encadenadas
    "theseedisplantedcausality",
    "causalitytheone",
    "theseedisplantedcausalitytheone",
    "theseedisplantedcausalityciaobella",
    "theseedisplantedcausalityjacquefresco",
    # VIC sentence
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "theprivatekeysbelongtohalfandbetterhalf",
    "halfandbetterhalf",
    "thebetterhalf",
    "betterhalf",
    "lucy",
    # Tokens de SalPhaseIon
    "matrixsumlist",
    "6108766549978798108108736759668",
    "lastwordsbeforearchichoice",
    "thispassword",
    "enter",
    "anstoo",
    "answerstoo",
]

print(f"Probando {len(HINTS_A)} pistas A x {len(ANSWERS_B)} respuestas B...")
tested = 0
for a in HINTS_A:
    for b in ANSWERS_B:
        # 1. a + b
        test_pw(a + b)
        # 2. b + a
        test_pw(b + a)
        # 3. a + " " + b
        test_pw(f"{a} {b}")
        # 4. sha256(a) + sha256(b)
        ha = hashlib.sha256(a.encode()).hexdigest()
        hb = hashlib.sha256(b.encode()).hexdigest()
        test_pw(ha + hb)
        test_pw(hb + ha)
        # 5. sha256(a) + b y a + sha256(b)
        test_pw(ha + b)
        test_pw(a + hb)
        tested += 7

print(f"Bateria completada: {tested} combinaciones evaluadas.")

