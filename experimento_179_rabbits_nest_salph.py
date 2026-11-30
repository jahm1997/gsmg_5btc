#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 179: El Nido del Conejo (Rabbit's Nest) y Tile 164 (#FEFEFE) como Respuesta de salph_inner.
Basado en:
1. Hint 1: "Go back to the first puzzle piece without further ado... beware that the rabbits nest may contain a whole lot more."
2. Coordenadas del nido: (6,6), (7,6), (7,7), (6,7) en la matriz 14x14.
3. Bits sobrantes de la espiral: 0000 (índices 193..196).
4. Colores del nido: (255,242,0) amarillo, (0,0,0) negro, (255,255,255) blanco, (255,255,255) blanco.
5. Tile 164 (#FEFEFE, pata del conejo): fila 8, col 5 (índice plano 102/103/163/164).
6. Wrappers con shabef (SHA256), enter (\n), y combinaciones EVP / Raw.
"""

import os, sys, hashlib, base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

targets = {}
for fname, name in [
    ("ct_salphaseion.txt", "salph_inner"),
    ("ct_p32_trailing.txt", "p32_trailing"),
    ("ct_cosmic.txt", "cosmic")
]:
    p = os.path.join(BASE_DIR, fname)
    if os.path.exists(p):
        raw = open(p, "rb").read().strip()
        try: blob = base64.b64decode(raw)
        except Exception: blob = raw
        if blob.startswith(b"Salted__"):
            targets[name] = (blob[8:16], blob[16:])

def evp(pw, salt, klen=32, ivlen=16, md="md5"):
    pw = pw.encode('utf-8') if isinstance(pw, str) else pw
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < klen + ivlen:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:klen], kv[klen:klen+ivlen]

def sha256_hex(s):
    if isinstance(s, str): s = s.encode('utf-8')
    return hashlib.sha256(s).hexdigest()

def sha256_bytes(s):
    if isinstance(s, str): s = s.encode('utf-8')
    return hashlib.sha256(s).digest()

hits_found = []

def check_plain(pt, cand_desc, target_name):
    pad = pt[-1]
    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad])*pad:
        clean = pt[:-pad]
        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
        ratio = printable / len(clean) if clean else 0
        if ratio > 0.65 or (len(clean) in (51, 52) and clean[0:1] in (b"5", b"K", b"L")):
            print(f"!!! HIT REAL en {target_name}! Ratio: {ratio:.1%}")
            print(f"    Desc: {cand_desc}")
            print(f"    Plaintext ({len(clean)} bytes): {clean}")
            hits_found.append((target_name, cand_desc, clean))
            return True
    return False

# =========================================================================
# CANDIDATOS: RABBIT'S NEST & FEFEFE SQUARE
# =========================================================================

hints = [
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "Go back to the first puzzle piece without further ado.",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "beware that the rabbits nest may contain a whole lot more",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "followthewhiterabbit",
    "follow the white rabbit",
    "hushhush",
    "hush hush",
    "HASHTHETEXT",
]

# Respuestas derivadas del Nido y Tile 164:
rabbit_answers = [
    # 1. Nido literal y términos
    "rabbitsnest", "rabbits nest", "the rabbits nest", "therabbitsnest",
    "rabbit nest", "rabbitnest", "rabbit", "white rabbit", "whiterabbit",
    
    # 2. Coordenadas y bits del nido
    "0000", "0 0 0 0",
    "(6,6)(7,6)(7,7)(6,7)", "66767767", "6,6,7,6,7,7,6,7",
    "(7,7)(8,7)(8,8)(7,8)", "77878878", "7,7,8,7,8,8,7,8", # 1-based
    
    # 3. Colores del nido
    "yellow black white white", "yellowblackwhitewhite",
    "YBWW", "ybww",
    "fff200000000ffffffffffff",
    
    # 4. Tile 164 / Pata del conejo (#FEFEFE)
    "fefefe", "#fefefe", "FEFEFE", "#FEFEFE",
    "tile 164", "tile164", "164", "163",
    "fefefesquare", "the fefefe square", "thefefefesquare",
    "254 254 254", "254,254,254", "254254254",
    
    # 5. Ojo del conejo (Tile 104)
    "tile 104", "tile104", "104",
    "eye of the rabbit", "rabbitseye",
    
    # 6. Fusión Nido + Ojo + Pata
    "104 64 40", "104-64=40", "1046440",
    "jb", "jrk bgrt", "jork bogart",
    
    # 7. La segunda puerta
    "second door", "seconddoor", "another door", "anotherdoor",
    "door to the source", "the source", "thesource", "zion", "salvation",
    
    # 8. Combinaciones directas de la pista
    "hush hush", "hushhush", "hush",
]

print(f"Total hints: {len(hints)} | Total rabbit answers: {len(rabbit_answers)}")

# TEST 1: EVP con combinaciones Hint + Enter + Answer
tested_evp = 0
for h in hints:
    for a in rabbit_answers:
        h_hex = sha256_hex(h)
        a_hex = sha256_hex(a)
        
        cands = [
            # A. Hashes unidos
            (f"{h_hex}{a_hex}", "sha(h) + sha(a)"),
            (f"{h_hex}\n{a_hex}", "sha(h) + \\n + sha(a)"),
            (f"{h_hex}enter{a_hex}", "sha(h) + enter + sha(a)"),
            (f"{a_hex}{h_hex}", "sha(a) + sha(h)"),
            
            # B. Hash de la unión
            (sha256_hex(f"{h}{a}"), "sha(h+a)"),
            (sha256_hex(f"{h}\n{a}"), "sha(h+\\n+a)"),
            (sha256_hex(f"{h}enter{a}"), "sha(h+enter+a)"),
            
            # C. Solo la respuesta del nido
            (a, "ans literal"),
            (a_hex, "sha256(ans)"),
            (f"enter{a}", "enter + ans"),
            (f"{a}enter", "ans + enter"),
            (sha256_hex(f"enter{a}"), "sha256(enter+ans)"),
            (sha256_hex(f"{a}enter"), "sha256(ans+enter)"),
        ]
        
        for cand_pw, desc in cands:
            for tname, (salt, ct) in targets.items():
                for md in ("md5", "sha256"):
                    try:
                        k, iv = evp(cand_pw, salt, 32, 16, md)
                        dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                        pt = dec.update(ct) + dec.finalize()
                        check_plain(pt, f"{desc} [EVP {md}]", tname)
                    except Exception:
                        pass
            tested_evp += 1

print(f"Test 1 (EVP): {tested_evp} combinaciones probadas.")

# TEST 2: Raw Key (-K) y Raw IV (-iv)
tested_raw = 0
for h in hints:
    for a in rabbit_answers:
        k1 = sha256_bytes(h)
        k2 = sha256_bytes(a)
        
        raw_pairs = [
            (k1, k2[:16], "Key=sha(h), IV=sha(a)[:16]"),
            (k2, k1[:16], "Key=sha(a), IV=sha(h)[:16]"),
            (k1, k2[16:], "Key=sha(h), IV=sha(a)[16:]"),
            (k2, k1[16:], "Key=sha(a), IV=sha(h)[16:]"),
        ]
        
        for k, iv, desc in raw_pairs:
            for tname, (salt, ct) in targets.items():
                try:
                    dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                    pt = dec.update(ct) + dec.finalize()
                    check_plain(pt, desc, tname)
                except Exception:
                    pass
            tested_raw += 1

print(f"Test 2 (Raw Key/IV): {tested_raw} pares probados.")

print(f"\n==========================================")
print(f"TOTAL DE HITS VÁLIDOS ENCONTRADOS: {len(hits_found)}")
if hits_found:
    for tname, desc, pt in hits_found:
        print(f"  [{tname}] {desc} -> {pt[:60]}")

