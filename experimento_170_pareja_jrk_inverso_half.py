#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 170: El Creador Invertido (Jrk Bgrt / SoWut) y el Arquetipo de la Pareja (Half & Better Half).
1. Variantes e inversiones del creador:
   - Jrk Bgrt (sin vocales): Jork Bogart, Jerk Bogart, Jurk Bogaert, etc.
   - Inversión de strings: krjbgrt, trgbkrj, tuwos, etc.
2. Historias clásicas de parejas en criptografía y mitología dual:
   - Alice & Bob (el par criptográfico universal desde 1978).
   - Neo & Trinity (The Matrix, omnipresente en el puzzle).
   - Fuxi & Nuwa (creadores míticos del Yin-Yang entrelazado con compás y escuadra).
   - Adam & Eve (la pareja primordial).
   - Jacques Fresco & Roxanne Meadows (del Venus Project, Fase 3).
   - Lucy & John / Lucy & Julian.
3. Frases literales de "Half and Better Half":
   - 'half and better half', 'my better half', 'halfandbetterhalf'.
4. Evaluación contra los 4 oráculos AES (salph_inner, p32_trailing, cosmic, urlblob).
"""
import base64
import hashlib
import os
import sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fn):
    p = os.path.join(BASE_DIR, fn)
    raw = open(p, "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt"),
}

B58_CHARS = set(b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_pw(pw, desc=""):
    passwords = {pw}
    try:
        h = hashlib.sha256(pw.encode()).hexdigest()
        passwords.add(h)
    except: pass

    for p_cand in passwords:
        for oname, (salt, ct) in ORACLES.items():
            for md in ("sha256", "md5"):
                k, iv = evp(p_cand, salt, md)
                d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                try:
                    p = d.update(ct) + d.finalize()
                    pad = p[-1]
                    if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                        pt = p[:-pad]
                        printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                        ratio = printable / max(1, len(pt))
                        
                        is_wif = False
                        if pt and pt[0:1] in (b"5", b"K", b"L") and len(pt) >= 51:
                            if all(c in B58_CHARS for c in pt[:51]):
                                is_wif = True

                        if ratio >= 0.70 or is_wif:
                            print(f"\n" + "="*50)
                            print(f"🎉🎉🎉 ¡¡¡HIT CONFIRMADO REAL EN {oname} ({md})!!! 🎉🎉🎉")
                            print(f"Desc: {desc}")
                            print(f"Clave: '{p_cand}'")
                            print(f"Ratio: {ratio:.2f} | Es WIF: {is_wif}")
                            print(f"Plaintext ({len(pt)} bytes): {pt[:120]}")
                            print("="*50 + "\n")
                            return True
                except: pass
    return False

cands = set()

# 1. Variantes e inversiones del Creador
creator_names = [
    "jrk", "bgrt", "jrkbgrt", "jrk bgrt", "jrk_bgrt",
    "krj", "trgb", "trgbkrj", "sowut", "so wut", "tuwos",
    "jork bogart", "jorkbogart", "jerk bogart", "jerkbogart",
    "johan bogaert", "johan bogaerts", "jork bogaert", "bogaert", "bogart"
]

for cn in creator_names:
    cands.add(cn)
    cands.add(cn.lower())
    cands.add(cn.upper())
    cands.add(cn.title())
    cands.add(cn[::-1])

# 2. Arquetipos de la Pareja (Half and Better Half)
couples = [
    # Criptografía
    "alice and bob", "aliceandbob", "alice & bob", "alice bob",
    "alice", "bob", "eve", "carol",
    # Matrix
    "neo and trinity", "neoandtrinity", "neo & trinity", "neo trinity",
    "trinity and neo", "trinity", "neo",
    # Mitología Yin-Yang
    "fuxi and nuwa", "fuxi and nüwa", "fuxinuwa", "fu hsi and nu kwa",
    "adam and eve", "adamandeve", "adam & eve",
    # Historia Venus Project
    "jacque and roxanne", "jacquefrescoandroxannemeadows", "jacque roxanne",
    # Canción Lucy
    "lucy and john", "lucy and julian",
    # Frases literales de pareja y Better Half
    "half and better half", "halfandbetterhalf", "the half and the better half",
    "better half", "betterhalf", "my better half", "mybetterhalf",
    "a couple", "the couple", "one couple", "two halves", "twohalves"
]

for cp in couples:
    cands.add(cp)
    cands.add(cp.lower())
    cands.add(cp.upper())
    cands.add(cp.title())

# 3. Cruce con las dos direcciones on-chain
cands.add("1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe+17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa")
cands.add("17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa+1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe")

# 4. Cruce de las parejas con la Receta Cósmica H8 como ingrediente yinyang
yellowblue = "51923711131723"
matrix = "6108766549978798108108736759668"
archichoice = "theone"

top_couples = [
    "alice and bob", "neo and trinity", "fuxi and nuwa", "half and better half",
    "better half", "betterhalf", "adam and eve", "jork bogart", "two halves"
]

for cp in top_couples:
    for sep in ["", " "]:
        cands.add(f"{yellowblue}{sep}{matrix}{sep}{archichoice}{sep}{cp}")
        cands.add(f"{cp}{sep}{yellowblue}{sep}{matrix}{sep}{archichoice}")

print(f"[*] Evaluando {len(cands)} candidatos de parejas, creador inverso y 'better half'...")
hits = 0
for cand in sorted(cands):
    if test_pw(cand, f"Couple_Test: {cand[:30]}"):
        hits += 1
        break

print(f"[+] Fin Experimento 170. Probados: {len(cands)}. Hits reales: {hits}")

