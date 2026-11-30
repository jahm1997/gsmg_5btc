#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Descifrar el blob SALPHASEION (96B) y chain4_unmasked.bin con las contraseñas
específicas de la fase Salphaseion (incluida 'our first hint is your last command')."""
import base64, hashlib
from gsmg_oracle import evaluar_candidato_aes

SALPHASEION_B64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"

base = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
chain4 = open(f"{base}\\chain4_unmasked.bin", "rb").read()

def try_blob(data, pw, label):
    if not data.startswith(b"Salted__"): return None
    pw_b = pw.encode()
    for md in ('md5', 'sha256'):
        res = evaluar_candidato_aes(data, pw_b, md=md)
        if res and res.get("valido"):
            print(f"\n  ★★ DESCIFRADO (gsmg_oracle) [{label} kdf={md}]: {res}")
            return res
    return None

seed = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
pws = [
    hashlib.sha256(seed.encode()).hexdigest(),          # 89727c59...  ('your last command')
    seed,
    "thispassword",
    "lastwordsbeforearchichoice",
    "lastwordsbeforearchichoicethispassword",
    "matrixsumlist", "enter",
    "matrixsumlistenterlastwordsbeforearchichoicethispassword",
    "matrixsumlistenterlastwordsbeforearchichoicethispasswordmatrixsumlistsha256theone",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "sha256",
    "theone",
    "hash the text", "hashthetext",
    "SalPhaseIon", "salphaseion", "cosmic duality", "cosmicduality",
    # sha256 de las candidatas (el puzzle usa sha256 como pass en fases previas)
    hashlib.sha256(b"thispassword").hexdigest(),
    hashlib.sha256(b"lastwordsbeforearchichoice").hexdigest(),
    hashlib.sha256(b"lastwordsbeforearchichoicethispassword").hexdigest(),
]
# también sha256 de la propia 89727c59 (doble)
pws.append(hashlib.sha256(pws[0].encode()).hexdigest())

for blob, bname in [(base64.b64decode(SALPHASEION_B64), "SALPHASEION(96B)"),
                    (chain4, "chain4_unmasked(1168B)")]:
    print(f"\n===== {bname} =====")
    for pw in pws:
        try_blob(blob, pw, pw[:40])

print("\nHecho. Si nada imprimió '★★', ninguna contraseña de esta lista descifra los blobs.")
