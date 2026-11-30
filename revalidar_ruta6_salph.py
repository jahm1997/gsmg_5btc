#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REVALIDACIÓN RUTA #6 (MAPA_GSMG #salph — ct_salphaseion / salph_inner):
Re-evalúa con gsmg_oracle.py los candidatos de Exp 131, Exp 153 y Exp 163
(shabef + thispassword + our first hint is your last command + enter + anstoo)
sobre ct_salphaseion.txt (80B, salt 3ab585348552415d) con SHA256 y MD5.
"""

import base64
import hashlib
import os
import time
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "rb") as f:
    raw = f.read().strip()
CT_SALPH = base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw

cands: set[bytes] = set()

def add_str(s: str):
    b = s.encode("utf-8", errors="ignore")
    cands.add(b)
    cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))

# 1. Tokens individuales de Exp 131 / Exp 153 / Exp 163
first_hints = [
    "gsmg.io/theseedisplanted", "theseedisplanted", "The seed is planted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "Nice to see you around! Good luck little bunny hunter ;)",
    "HASHTHETEXT", "hashthetext",
    "Roses are White but often Red.", "rosesarewhitebutoftenred",
    "Go back to the first puzzle piece without further ado.",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "our first hint is your last command", "ourfirsthintisyourlastcommand",
    "479484", "479_484", "yellowhasanumberandsodoesblue",
    "theseedisplantedwhenoppositesattract",
]

last_commands = [
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "HASHTHETEXT", "hashthetext", "openssl enc -aes-256-cbc -d -a", "openssl",
    "ciaobellao", "ciao bella o", "theone", "THEMATRIXHASYOU", "thematrixhasyou",
    "giveitjustonesecond", "enter", "thispassword", "anstoo",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
]

answers = [
    "", "ciaobellao", "theone", "halfandbetterhalf", "causality",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
]

enters = ["", "\n", " ", "_", "enter"]

for x in first_hints + last_commands + [a for a in answers if a]:
    add_str(x)

# 2. Sintaxis Exp 163 / Exp 153 (shabef + first_hint + enter + last_cmd + anstoo)
for fh in (
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theseedisplanted",
    "479484",
    "yellowhasanumberandsodoesblue",
    "rosesarewhitebutoftenred",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
):
    fh_sha = hashlib.sha256(fh.encode()).hexdigest()
    for lc in (
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "HASHTHETEXT",
        "hashthetext",
        "ciaobellao",
        "thispassword",
    ):
        lc_sha = hashlib.sha256(lc.encode()).hexdigest()
        for ent in enters:
            for ans in ("", "ciaobellao", "theone", "halfandbetterhalf"):
                sfx = f"{ent}{ans}" if ans else ""
                add_str(f"{fh}{ent}{lc}{sfx}")
                add_str(f"{fh_sha}{ent}{lc}{sfx}")
                add_str(f"{fh_sha}{ent}{lc_sha}{sfx}")
                add_str(f"{fh}{ent}{lc_sha}{sfx}")

# 3. Exp 131 atomicos y comandos de faed
for tok in (
    "6108766549978798108108736759668", "matrixsumlist",
    "lastwordsbeforearchichoice", "210555", "555210", "2669", "6926", "4582", "8245",
    "bgfceabbaebhhffcci", "765", "POINT TO YIN", "pointtoyin", "KNOW HINT", "knowhint",
    "NOTE B", "noteb", "FOR HERE EVEN SOVIET", "forhereevensoviet",
):
    add_str(tok)

t0 = time.time()
ops = 0
pkcs7_rand = 0
hits = []

for cand in cands:
    for md in ("sha256", "md5"):
        ops += 1
        res = evaluar_candidato_aes(CT_SALPH, cand, md=md)
        if res is not None:
            if res.get("pkcs7"):
                pkcs7_rand += 1
            if res.get("valido"):
                hits.append((md, cand, res))
                print(f"[HIT!] ({md}) pw={cand[:50]!r} -> {res}")

elapsed = time.time() - t0
print(f"Revalidacion Ruta #6 (salph) completada en {elapsed:.2f}s")
print(f"Candidatos unicos: {len(cands)} | Ops AES: {ops} | PKCS7 aleatorios: {pkcs7_rand} | Hits validos (gsmg_oracle): {len(hits)}")
