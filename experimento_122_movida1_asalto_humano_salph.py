# -*- coding: utf-8 -*-
"""
Experimento 122: Movida 1 - Asalto Humano Canónico sobre salph_inner y p32_trailing
Fundamento: La arquitectura del puzzle es 100% autocontenida ("no internet needed").
El marco textual de salph_inner dice:
  shabef our first hint is your last command [BLOB] enter [BLOB] shabef anstoo

Evaluamos exhaustivamente la cadena de descubrimientos históricos:
1. our first hint:
   - Msg #225 hash: 5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75
   - Preimage #225: theflowerblossomsthroughwhatseemstobeaconcretesurface
   - Phase 0 output / URL: theseedisplanted, the seed is planted
   - Genesis image title: follow the white rabbit, followthewhiterabbit
2. your last command:
   - HASHTHETEXT, hashthetext, hash the text
   - Hash genesis: 89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32
   - Preimage genesis: GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe
   - Phase 3.2 pw: 250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c
   - THEMATRIXHASYOU, thematrixhasyou
   - return to the source codes, reinserting the prime basics
3. anstoo:
   - IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE
   - HALF AND BETTER HALF, half and better half, halfandbetterhalf
   - BETTER HALF, better half, betterhalf
   - Lucy, lucy, 17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa
   - ciao bella o, ciaobellao, ciao bella, ciaobella
   - the one, theone
   - Directrices faed 100% VIC: POINT TO YIN, WRITTEN, NOT HURRYING, KNOW HINT, FOUR THEM
4. Integración con thispassword y enter (\n):
   - thispassword
   - enter (\n, \r\n, "enter")
5. Variantes Base64 auditadas:
   - E1BMl5HI8 (con 'l' minúscula)
   - E1BMI5HI8 (con 'I' mayúscula)
   - E1BM15HI8 (con '1' número)
"""

import base64
import hashlib
import os
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc")

def load_blob(fname):
    txt = (BASE_DIR / fname).read_text().strip()
    raw = base64.b64decode(txt)
    return raw[8:16], raw[16:]

# Cargar oráculos
salt_salph, ct_salph = load_blob("ct_salphaseion.txt")
salt_p32, ct_p32 = load_blob("ct_p32_trailing.txt")

# Variantes Base64 de salph_inner
b64_orig = (BASE_DIR / "ct_salphaseion.txt").read_text().strip()
salph_variants = [("orig (l)", salt_salph, ct_salph)]

for char_sub, label in [("I", "variant_I"), ("1", "variant_1")]:
    if "E1BMl5HI8" in b64_orig:
        b64_mod = b64_orig.replace("E1BMl5HI8", f"E1BM{char_sub}5HI8")
        try:
            raw_mod = base64.b64decode(b64_mod)
            salph_variants.append((label, raw_mod[8:16], raw_mod[16:]))
        except Exception:
            pass

def evp_md5(pwd_bytes: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + pwd_bytes + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(pwd_bytes: bytes, salt: bytes):
    d1 = hashlib.sha256(pwd_bytes + salt).digest()
    d2 = hashlib.sha256(d1 + pwd_bytes + salt).digest()
    return d1, d2[:16]

first_hints = [
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "the flower blossoms through what seems to be a concrete surface",
    "theseedisplanted",
    "the seed is planted",
    "follow the white rabbit",
    "followthewhiterabbit",
    "GSMG MEGANIGMA || 5 BTC",
    "GSMG MEGANIGMA",
    "Roses are White but often Red.",
    "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado.",
    "Roses are White",
]

last_commands = [
    "HASHTHETEXT",
    "hashthetext",
    "hash the text",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "return to the source codes",
    "returntothesourcecodes",
    "reinserting the prime basics",
    "reinsertingtheprimebasics",
    "causality",
    "giveitjustonesecond",
]

ans_candidates = [
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "HALF AND BETTER HALF",
    "half and better half",
    "halfandbetterhalf",
    "BETTER HALF",
    "better half",
    "betterhalf",
    "Lucy",
    "lucy",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "ciao bella o",
    "ciaobellao",
    "ciao bella",
    "ciaobella",
    "the one",
    "theone",
    "POINT TO YIN",
    "point to yin",
    "pointtoyin",
    "WRITTEN, NOT HURRYING",
    "written not hurrying",
    "KNOW HINT",
    "know hint",
    "FOUR THEM",
    "four them",
    "salvation",
    "Salvation",
    "SALVATION",
    "yinyang",
    "yin yang",
    "yingyang",
    "ying yang",
]

# Construir diccionario de claves candidatas
candidate_passwords = set()

# 1. Atómicos
for group in (first_hints, last_commands, ans_candidates):
    for s in group:
        candidate_passwords.add(s)

# 2. Parejas y ternas con "thispassword" y "enter"
for ans in ans_candidates:
    candidate_passwords.add(f"thispassword{ans}")
    candidate_passwords.add(f"{ans}thispassword")
    candidate_passwords.add(f"thispassword {ans}")
    candidate_passwords.add(f"{ans} thispassword")
    candidate_passwords.add(f"{ans}\n")
    candidate_passwords.add(f"{ans}\r\n")

for fh in first_hints:
    for lc in last_commands:
        candidate_passwords.add(f"{fh}{lc}")
        candidate_passwords.add(f"{fh} {lc}")
        candidate_passwords.add(f"{fh}:{lc}")
        candidate_passwords.add(f"{fh}\n{lc}")

for lc in last_commands:
    for ans in ans_candidates:
        candidate_passwords.add(f"{lc}{ans}")
        candidate_passwords.add(f"{lc} {ans}")
        candidate_passwords.add(f"{lc}\n{ans}")
        candidate_passwords.add(f"{ans}{lc}")

for fh in first_hints:
    for ans in ans_candidates:
        candidate_passwords.add(f"{fh}{ans}")
        candidate_passwords.add(f"{fh} {ans}")
        candidate_passwords.add(f"{fh}\n{ans}")

# Ternas completas: first_hint + last_command + anstoo
for fh in ["5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75", "theflowerblossomsthroughwhatseemstobeaconcretesurface", "theseedisplanted"]:
    for lc in ["HASHTHETEXT", "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32", "return to the source codes"]:
        for ans in ["HALF AND BETTER HALF", "ciaobellao", "POINT TO YIN", "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE"]:
            candidate_passwords.add(f"{fh}{lc}{ans}")
            candidate_passwords.add(f"{fh} {lc} {ans}")
            candidate_passwords.add(f"{fh}\n{lc}\n{ans}")
            candidate_passwords.add(f"{lc}{ans}{fh}")

print(f"Total contraseñas base generadas: {len(candidate_passwords)}")

hits = []
tested_keys = 0

# Evaluar contra todos los oráculos y variantes
for pwd_str in candidate_passwords:
    pwd_bytes = pwd_str.encode("utf-8", errors="ignore")
    h_sha256_hex = hashlib.sha256(pwd_bytes).hexdigest().encode("ascii")
    h_sha256_raw = hashlib.sha256(pwd_bytes).digest()
    h_double_hex = hashlib.sha256(h_sha256_hex).hexdigest().encode("ascii")

    test_modes = [
        ("raw", pwd_bytes),
        ("sha256_hex", h_sha256_hex),
        ("sha256_raw", h_sha256_raw),
        ("double_hex", h_double_hex),
    ]

    for mode_name, key_bytes in test_modes:
        for kdf_name, kdf_fn in [("sha256", evp_sha256), ("md5", evp_md5)]:
            # Probar variantes de salph_inner
            for vlabel, s_salt, s_ct in salph_variants:
                tested_keys += 1
                k, iv = kdf_fn(key_bytes, s_salt)
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(s_ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    clean = pt[:-pad]
                    pr = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13)) / len(clean)
                    if pr >= 0.65:
                        hits.append(("salph_" + vlabel, pwd_str, mode_name, kdf_name, pr, clean))
                        print(f"\n[!!! HIT SALPH ({vlabel}) !!!] pr={pr:.2f} | kdf={kdf_name} | mode={mode_name}")
                        print(f"  Clave: {pwd_str[:80]}")
                        print(f"  Plaintext: {clean[:100]}")

            # Probar p32_trailing
            k, iv = kdf_fn(key_bytes, salt_p32)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_p32)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                pr = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13)) / len(clean)
                if pr >= 0.65:
                    hits.append(("p32_trailing", pwd_str, mode_name, kdf_name, pr, clean))
                    print(f"\n[!!! HIT P32 !!!] pr={pr:.2f} | kdf={kdf_name} | mode={mode_name}")
                    print(f"  Clave: {pwd_str[:80]}")
                    print(f"  Plaintext: {clean[:100]}")

print(f"\nTotal pruebas de descifrado ejecutadas: {tested_keys}")
print(f"Total hits legibles encontrados: {len(hits)}")

