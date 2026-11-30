#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 146: Asalto Temático de Salvación (SalPhaseIon ≈ Salvation) y Elección del Arquitecto
Cruces sistemáticos de frases de salvación de Zion/Matrix con shabef y tokens de dbbi.
"""
import base64
import hashlib
from Crypto.Cipher import AES

def evp_openssl(passphrase: bytes, salt: bytes, md='sha256', key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i: h.update(d_i)
        h.update(passphrase); h.update(salt)
        d_i = h.digest(); d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Cargar oráculos
targets = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt')
]:
    with open(f'puzzles/gsmg_5btc/{fname}', 'rb') as f:
        raw = base64.b64decode(f.read().strip())
        targets[name] = (raw[8:16], raw[16:])

# Frases y conceptos de salvación de Matrix Reloaded y SalPhaseIon
salvation_phrases = [
    # 1. Conceptos nucleares
    "salvation", "Salvation", "SALVATION",
    "salvation of zion", "salvationofzion", "the salvation of zion", "thesalvationofzion",
    "Salvation of Zion", "SalvationOfZion", "The Salvation of Zion",
    "salvation of mankind", "salvationofmankind",
    "zion", "Zion", "ZION", "zion is saved", "zionissaved",
    "the source", "thesource", "The Source", "TheSource",
    "door to the source", "doortothesource", "the door to the source", "thedoortothesource",
    "door to your right", "doortoyourright", "the door to your right", "thedoortoyourright",
    "door to your left", "doortoyourleft", "the door to your left", "thedoortoyourleft",
    "two doors", "twodoors",
    # 2. Las frases clave del Arquitecto
    "choice", "Choice", "CHOICE",
    "the problem is choice", "theproblemischoice", "The problem is choice.", "The problem is choice",
    "TheProblemIsChoice", "THE PROBLEM IS CHOICE",
    "she is going to die", "sheisgoingtodie", "She is going to die", "She is going to die.",
    "and there is not a damn thing you can do about it",
    "andthereisnotadamnthingyoucandoaboutit",
    "hope is the quintessential human delusion",
    "hopeisthequintessentialhumandelusion",
    "trinity", "Trinity", "TRINITY",
    "neo", "Neo", "NEO",
    "morpheus", "Morpheus",
    "architect", "Architect", "THE ARCHITECT", "thearchitect",
    # 3. Frases cruzadas con SalPhaseIon
    "salphaseion", "SalPhaseIon", "SALPHASEION",
    "salphaseion salvation", "salphaseionsalvation",
    "salvation salphaseion", "salvationsalphaseion",
]

# Modificadores de dbbi y shabef
dbbi_mods = [
    "",
    "bgfceabbaebhhffcci",
    "765",
    "210555",
    "4582",
    "86", "64", "104", "127",
    "thispassword",
    "enter",
    "yinyang",
]

candidates = set()

for sp in salvation_phrases:
    candidates.add(sp)
    candidates.add(sp.lower())
    candidates.add(sp.upper())
    candidates.add(sp.replace(" ", ""))
    
    # Hash sha256 directo (shabef)
    h_sp = hashlib.sha256(sp.encode()).hexdigest()
    candidates.add(h_sp)
    candidates.add(hashlib.sha256(sp.lower().encode()).hexdigest())
    candidates.add(hashlib.sha256(sp.replace(" ", "").encode()).hexdigest())
    
    # Cruces con dbbi y palabras clave
    for dm in dbbi_mods:
        if dm:
            candidates.add(f"{sp}{dm}")
            candidates.add(f"{dm}{sp}")
            candidates.add(f"{sp} {dm}")
            candidates.add(hashlib.sha256(f"{sp}{dm}".encode()).hexdigest())
            candidates.add(hashlib.sha256(f"{sp} {dm}".encode()).hexdigest())
            candidates.add(f"{h_sp}{dm}")
            candidates.add(f"{dm}{h_sp}")

# Añadir dobles hashes
sha_candidates = set()
for c in candidates:
    sha_candidates.add(hashlib.sha256(c.encode()).hexdigest())

all_candidates = candidates.union(sha_candidates)
print(f"Total candidatos de salvación en Exp 146: {len(all_candidates)}")

hits = 0
for cand in all_candidates:
    pw = cand.encode('utf-8')
    for tname, (salt, ct) in targets.items():
        for md in ('sha256', 'md5'):
            try:
                k, iv = evp_openssl(pw, salt, md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.70 or len(clean) in (32, 64):
                        print(f"\n[★★★ ¡¡¡HIT CONFIRMADO EN {tname} ({md})!!! ★★★]")
                        print(f"Password: {cand}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean}")
                        hits += 1
            except Exception:
                pass

print(f"Experimento 146 finalizado. Total hits: {hits}")

