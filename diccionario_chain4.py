#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ATAQUE DE DICCIONARIO DIRIGIDO a chain4 (AES-256-CBC, salt 5bbd88ac32481bca).
Temática: Matrix Reloaded + Logic (rapero) + frases del propio puzzle.
Cada candidato se prueba como: crudo, lowercase, sin espacios, sin puntuación,
y sus SHA-256 (hex). KDF: EVP_BytesToKey con MD5 y SHA-256.
"""
import hashlib, itertools
from gsmg_oracle import evaluar_candidato_aes

base = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
raw = open(f"{base}\\chain4_unmasked.bin", "rb").read()
salt = raw[8:16]
assert raw[:8] == b"Salted__" and salt.hex() == "5bbd88ac32481bca", "salt no coincide"

def try_pw(pw_bytes, label):
    for md in ('md5', 'sha256'):
        res = evaluar_candidato_aes(raw, pw_bytes, md=md)
        if res and res.get("valido"):
            print(f"\n  ★★★ ¡DESCIFRADO (gsmg_oracle)! pass={label} kdf={md} -> {res}")
            return True
    return False

def norm(s):
    return ''.join(ch for ch in s.lower() if ch.isalnum())

# ---- diccionario base ----
matrix = [
    "causality", "choice is an illusion created between those with power and those without",
    "everything begins with choice", "the one", "the keymaker", "the merovingian",
    "the architect", "the oracle", "persephone", "seraph", "the source", "reloaded",
    "the matrix reloaded", "revolutions", "the matrix revolutions", "zion", "neo",
    "trinity", "morpheus", "the matrix has you", "wake up neo", "there is no spoon",
    "the door to your right", "the door to your left", "you have many questions",
    "you remain irrevocably human", "the sum of a remainder of an unbalanced equation",
    "you are the eventuality of an anomaly", "harmony of mathematical precision",
    "the problem is choice", "concordantly", "ergo", "the frenchman", "chance",
    "free will", "the matrix", "matrix", "oracle", "architect", "the warning",
]
logic = [
    "the warning", "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "1-800-273-8255", "1 800 273 8255", "everybody", "homicide",
    "confessions of a dangerous mind", "confessionsofadangerousmind",
    "under pressure", "underpressure", "the incredible true story",
    "theincredibletruestory", "bobby tarantino", "bobbytarantino", "44 more",
    "44more", "everyday", "black spiderman", "blackspiderman", "soul food",
    "soulfood", "gang related", "gangrelated", "fade away", "fadeaway",
    "as i am", "asiam", "city of stars", "cityofstars", "stainless", "amen",
    "young jesus", "youngjesus", "flexicution", "welcome to forever",
    "welcometoforever", "ballin", "nikki", "logic", "bobby", "supermarket",
    "keanu reeves", "the comeback",
]
puzzle = [
    "theseedisplanted", "gsmg", "gsmg.io",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "the answer is women", "theansweriswomen", "women", "woman", "mother",
    "happy late mothers day", "happylatemothersday", "halving",
    "redpill", "entertherabbithole", "leavethematrix", "iamtheone", "theone",
    "salphaseion", "SalPhaseIon", "alphanoises", "ALPHANOISES",
    "cosmic duality", "cosmicduality", "duality", "hereismysecret",
    "secondanswer", "yourlastcommand", "matrixsumlist", "enter",
    "lastwordsbeforearchichoice", "thispassword", "sha256", "fanstoo",
    "isolveditwithanabacus", "turing complete", "turingcomplete",
    "causality transcended", "causalitytranscended",
    "it is only with the heart that one sees rightly",
    "what is essential is invisible to the eye",
    "the private keys belong to half and better half",
    "half and better half", "halfandbetterhalf", "better half", "betterhalf",
    "half", "bella ciao", "bellaciao", "ciao bella", "ciabella",
    "happy xmas", "everything that has a beginning has an end",
    "everythingthathasabeginninghasanend", "from neo", "fromneo", "n0e",
    "matrix sum list", "the flower blossoms through what seems to be a concrete surface",
    "last words before archi choice", "our first hint is your last command",
    "four first hint is your last command", "salt phase ion", "alpha noises",
]
# concatenaciones de tokens (la clave maestra / 7 tokens)
tokens = ["matrixsumlist","enter","lastwordsbeforearchichoice","thispassword","matrixsumlist","sha256","theone"]
puzzle += [
    "".join(tokens),
    "".join(dict.fromkeys(tokens)),  # sin duplicado
    "matrixsumlistenterlastwordsbeforearchichoicethispassword",
    "lastwordsbeforearchichoicethispassword",
    "enterlastwordsbeforearchichoicethispassword",
    "matrixsumlistentersha256theone",
]

base_words = list(dict.fromkeys(matrix + logic + puzzle))

# ---- generar variantes ----
candidates = set()
for w in base_words:
    variants = {w, w.lower(), norm(w), w.upper(), w.title()}
    for v in variants:
        if not v: continue
        candidates.add(v)
        candidates.add(hashlib.sha256(v.encode()).hexdigest())
        candidates.add(hashlib.sha256(v.encode()).digest().hex())  # mismo, redundante
        candidates.add(hashlib.sha256(hashlib.sha256(v.encode()).digest()).hexdigest())

# sha256 de las concatenaciones (clave tipo master key)
for c in ["".join(tokens), "".join(dict.fromkeys(tokens))]:
    candidates.add(hashlib.sha256(c.encode()).hexdigest())

# el hash 89727c59... (primera pista) y su doble
candidates.add("89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32")
candidates.add(hashlib.sha256("89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32".encode()).hexdigest())
# clave maestra XOR
candidates.add("818af53daa3028449f125a2e4f47259ddf9b9d86e59ce6c4993a67ffd76bb402")

candidates = sorted(candidates)
print(f"Probando {len(candidates)} candidatos contra chain4 (salt 5bbd88ac32481bca)...")
found = False
for i, c in enumerate(candidates):
    if try_pw(c.encode(), c[:50]):
        found = True
        break
    if (i+1) % 2000 == 0:
        print(f"  ...{i+1}/{len(candidates)} probados")

if not found:
    print(f"\nNinguno de los {len(candidates)} candidatos descifró chain4.")
    print("(El password no está en el diccionario Matrix/Logic/frases-obvias;")
    print(" puede ser un lyric exacto más raro o una combinación de 2+ partes.)")
