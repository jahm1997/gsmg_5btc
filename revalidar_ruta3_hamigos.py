#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REVALIDACIÓN RUTA #3 (MAPA_GSMG #hamigos):
Re-evalúa con gsmg_oracle.py todos los candidatos de:
- Exp 42 (duality / amigo / half-betterhalf / yinyang)
- Exp 208 (ataque humano / amigos / GSMG / creador / SoWut / Saber)
- Exp 157 (números amigos, primos gemelos, primos, sexys, neerlandés)
- Exp 157 (Jastrow rabbit/duck, Lucy, 17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa, Salvation)
contra los 4 blobs oficiales (salph, p32, cosmic, urlblob) con SHA256 y MD5.
"""

import base64
import hashlib
import os
import time
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BLOBS = {}
for name, fname in [
    ("salph", "ct_salphaseion.txt"),
    ("p32", "ct_p32_trailing.txt"),
    ("cosmic", "ct_cosmic.txt"),
    ("urlblob", "ct_urlblob.txt"),
]:
    with open(os.path.join(BASE_DIR, fname), "rb") as f:
        raw = f.read().strip()
        if not raw.startswith(b"Salted__"):
            raw = base64.b64decode(raw)
        BLOBS[name] = raw

cands: set[bytes] = set()

def add_str(s: str, with_sha: bool = True):
    b = s.encode("utf-8", errors="ignore")
    cands.add(b)
    if with_sha:
        cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))

# 1. Exp 208: frases humanas, GSMG, creador, amigos
exp208_phrases = [
    "Nice to see you around! Good luck little bunny hunter ;)",
    "Nice to see you around! Good luck little bunny hunter",
    "Nice to see you around!",
    "Good luck little bunny hunter ;)",
    "Good luck little bunny hunter",
    "little bunny hunter", "littlebunnyhunter", "bunny hunter", "bunnyhunter",
    "WARNING: carrier anomaly", "carrier anomaly", "carrieranomaly",
    "Trace program: running", "Trace program running", "traceprogramrunning",
    "SYSTEM FAILURE", "system failure", "systemfailure",
    "The lights are off.", "The lights are off", "thelightsareoff",
    "Nine years of chaos ended. One mystery remains.",
    "Nine years of chaos ended", "nineyearsofchaosended",
    "One mystery remains.", "One mystery remains", "onemysteryremains",
    "Follow the white rabbit", "followthewhiterabbit",
    "A fully automated crypto trading bot", "afullyautomatedcryptotradingbot",
    "2017 — 2026", "2017 - 2026", "2017-2026", "20172026",
    "Globally Supporting My Generation", "globallysupportingmygeneration",
    "SoWut", "sowut", "@SoWut",
    "Jrk Bgrt", "jrkbgrt", "Jeroen Bogers", "jeroenbogers",
    "Jeroen", "Bogers", "Jurek Bogert", "jurek",
    "Saber", "sabertooth", "Saberto_0th",
    "The Warning", "thewarning", "Inner Mix", "innermix",
    "The Warning (Inner Mix)", "Logic - The Warning",
    "our first hint is your last command", "ourfirsthintisyourlastcommand",
    "anstoo", "ans too", "ans2", "ans two",
    "logo_GSMG.png", "logo_GSMG_restored.png",
    "theseedisplanted", "the seed is planted",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
]
for p in exp208_phrases:
    add_str(p)
    add_str(p.lower())
    cands.add(hashlib.sha256(p.encode()).digest())

# 2. Exp 42: duality / yinyang / half & better half
yy_words = [
    "yinyang", "yin-yang", "yin_yang", "yin yang", "yingyang", "taijitu", "taiji",
    "yinandyang", "halfandbetterhalf", "half and better half", "half_and_better_half",
    "half&betterhalf", "half & better half", "betterhalf", "thebetterhalf",
    "twohalves", "two halves", "twohemispheres", "two better hemispheres",
    "eachhathoneandisone", "each hath one, and is one", "thegoodmorrow", "johndonne",
    "plato", "aristophanes", "symposium", "androgynous", "chymicalwedding",
    "christianrosenkreutz", "salphaseion", "cosmicduality", "cosmic duality",
    "solandluna", "sunandmoon", "sulfurandmercury", "coincidentiaoppositorum",
    "hierosgamos", "salvation",
]
for w in yy_words:
    add_str(w, with_sha=False)
    add_str(w.upper(), with_sha=False)
    add_str(w.capitalize(), with_sha=False)

# 3. Exp 157 (Amicable numbers, twin/cousin/sexy primes, Dutch & English close friends)
amicable_pairs = [
    (220, 284), (1184, 1210), (2620, 2924), (5020, 5564), (6232, 6368),
    (10744, 10856), (12285, 14595), (17296, 18416), (63020, 76084),
    (66928, 66992), (67095, 71145), (69615, 87633), (79750, 88730),
]
for a, b in amicable_pairs:
    for sep in ["", " ", ",", ":", "-", "_", "+"]:
        add_str(f"{a}{sep}{b}")
        add_str(f"{b}{sep}{a}")
    add_str(str(a + b))
    add_str(str(abs(a - b)))
    add_str(str(a * b))

twin_primes = [
    (3, 5), (5, 7), (11, 13), (17, 19), (29, 31), (41, 43),
    (59, 61), (71, 73), (101, 103), (107, 109), (137, 139),
    (149, 151), (179, 181), (191, 193), (197, 199),
]
for p1, p2 in twin_primes:
    for sep in ["", " ", ",", ":", "-"]:
        add_str(f"{p1}{sep}{p2}", with_sha=False)
    add_str(str(p1 + p2), with_sha=False)

ulam_twins = [(5, 7), (29, 31), (71, 73), (101, 103), (149, 151), (191, 193)]
add_str("".join(f"{p1}{p2}" for p1, p2 in ulam_twins))
add_str("".join(f"{p2}" for _, p2 in ulam_twins))
add_str("".join(f"{p1}{p2}" for p1, p2 in twin_primes))

friend_phrases = [
    "close friends", "closefriends", "CloseFriends", "CLOSE FRIENDS",
    "close friend", "closefriend", "my close friends", "myclosefriends",
    "friends", "amicable", "amicable numbers", "amicablenumbers",
    "friendly numbers", "twin primes", "twinprimes", "prime basics",
    "reinserting the prime basics", "reinsertingtheprimebasics",
    "vrienden", "goede vrienden", "goedevrienden", "beste vrienden", "bestevrienden",
    "hechte vrienden", "hechtevrienden", "mijn vrienden", "mijnvrienden",
    "amicale getallen", "tweelingpriemen", "tweelingpriemgetallen",
    "lucy", "Lucy", "LUCY", "hal", "Hal", "HAL",
    "hal and lucy", "halandlucy", "lucy and hal", "lucyandhal",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
]
for fp in friend_phrases:
    add_str(fp)

# 4. Exp 157 (Jastrow rabbit/duck + Lucy)
jastrow = [
    "jastrow", "josephjastrow", "joseph jastrow",
    "wittgenstein", "ludwigwittgenstein",
    "duckrabbit", "duck rabbit", "duck-rabbit",
    "rabbitduck", "rabbit duck", "rabbit-duck",
    "kaninchenente", "eendkonijn", "konijneend",
    "aspectperception", "gestaltswitch", "duckworth",
    "whiterabbit", "downtherabbithole", "alice", "lewiscarroll",
    "luckyduck", "lucky duck", "lucyduck", "lucy duck",
    "lucyinthesky", "lucyintheskywithdiamonds", "lucybetterhalf",
    "rabbitcipher", "rabbitstreamcipher", "luccipher", "rfc4503",
]
for j in jastrow:
    add_str(j, with_sha=False)
    add_str(j.upper(), with_sha=False)
add_str("rabbitduck")
add_str("duckrabbit")
add_str("1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa")
add_str("17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe")

t0 = time.time()
ops = 0
pkcs7_rand = 0
hits = []

for bname, ct_raw in BLOBS.items():
    for cand in cands:
        for md in ("sha256", "md5"):
            ops += 1
            res = evaluar_candidato_aes(ct_raw, cand, md=md)
            if res is not None:
                if res.get("pkcs7"):
                    pkcs7_rand += 1
                if res.get("valido"):
                    hits.append((bname, md, cand, res))
                    print(f"[HIT!] {bname} ({md}) pw={cand[:50]!r} -> {res}")

elapsed = time.time() - t0
print(f"Revalidacion Ruta #3 (hamigos) completada en {elapsed:.2f}s")
print(f"Candidatos unicos: {len(cands)} | Ops AES: {ops} | PKCS7 aleatorios: {pkcs7_rand} | Hits validos (gsmg_oracle): {len(hits)}")
