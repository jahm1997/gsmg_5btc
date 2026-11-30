#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 157: Hipótesis de la Ilusión de Jastrow (Conejo / Pato), Lucy y la Dualidad Cósmica.
Prueba variaciones léxicas, ambigramas, idiomas (inglés, holandés, alemán) y cruces con Lucy/GSMG
contra los 4 oráculos AES (salph_inner, p32_trailing, cosmic, urlblob) bajo MD5 y SHA256 KDF.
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
                        if ratio >= 0.65 or any(pt.startswith(pfx) for pfx in [b"5", b"K", b"L"]):
                            print(f"\n" + "="*50)
                            print(f"🎉🎉🎉 ¡¡¡DESCIFRADO EXITOSO EN {oname} ({md})!!! 🎉🎉🎉")
                            print(f"Desc: {desc}")
                            print(f"Clave: '{p_cand}'")
                            print(f"Plaintext ({len(pt)} bytes): {pt[:120]}")
                            print("="*50 + "\n")
                            return True
                except: pass
    return False

# Construcción del conjunto de claves de Jastrow, Pato/Conejo y Lucy
bases = [
    # Jastrow y Wittgenstein
    "jastrow", "josephjastrow", "joseph jastrow",
    "wittgenstein", "ludwigwittgenstein", "ludwig wittgenstein",
    "duckrabbit", "duck rabbit", "duck-rabbit",
    "rabbitduck", "rabbit duck", "rabbit-duck",
    "kaninchenente", "kaninchen und ente",
    "eendkonijn", "eend en konijn", "konijneend",
    "aspectperception", "gestaltswitch", "duckworth",
    "reverendduckworth", "robinsonduckworth",
    
    # Alicia / Matrix / Carroll
    "whiterabbit", "followthewhiterabbit", "downtherabbithole",
    "alice", "lewiscarroll", "charleslutwidgedodgson",
    
    # Lucy y juegos fonéticos (Lucky Duck / Lucho)
    "luckyduck", "lucky duck", "luckyducky", "lucky ducky",
    "lucyduck", "lucy duck", "lucyandduck", "lucy and duck",
    "luchoduck", "lucho duck", "lucy", "lucyinthesky", "lucyintheskywithdiamonds",
    "betterhalf", "thebetterhalf", "lucybetterhalf", "halfandbetterhalf",
    
    # Ambigramas / Criptografía dual
    "ambigram", "opticalillusion", "duality", "cosmicduality",
    "salphaseion", "salvation",
    
    # Rabbit Stream Cipher / LUC
    "rabbitcipher", "rabbitstreamcipher", "luccipher", "lucassequence",
    "rfc4503", "rfc 4503"
]

# Modificadores de mayúsculas y formatos
all_cands = set()
for b in bases:
    all_cands.add(b)
    all_cands.add(b.lower())
    all_cands.add(b.upper())
    all_cands.add(b.title())
    all_cands.add(b.replace(" ", ""))

# Combinaciones cruzadas: [Rabbit/Duck] + [Lucy/GSMG]
duals = [
    ("rabbit", "duck"), ("duck", "rabbit"),
    ("konijn", "eend"), ("eend", "konijn"),
    ("half", "betterhalf"), ("gsmg", "lucy"),
    ("1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe", "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"),
    ("yin", "yang"), ("yinyang", "duckrabbit")
]

for d1, d2 in duals:
    for sep in ["", " ", "_", "-", "+", ":", "/"]:
        all_cands.add(f"{d1}{sep}{d2}")
        all_cands.add(f"{d2}{sep}{d1}")
        all_cands.add(f"{d1.lower()}{sep}{d2.lower()}")
        all_cands.add(f"{d1.upper()}{sep}{d2.upper()}")

print(f"[*] Evaluando {len(all_cands)} candidatos de la Ilusión de Jastrow, Conejo-Pato y Lucy...")
tested = 0
hits = 0
for cand in sorted(all_cands):
    tested += 1
    if test_pw(cand, f"Jastrow_Duck_Rabbit: {cand}"):
        hits += 1
        break

print(f"[+] Finalizado: {tested} candidatos evaluados. Hits reales: {hits}")

