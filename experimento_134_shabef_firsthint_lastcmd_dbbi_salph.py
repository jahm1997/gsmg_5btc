#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 134: Asalto Integral a salph_inner con 'shabef our first hint is your last command' + anstoo + dbbi + rabbit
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

# Candidatos para first hint
first_hints = [
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "the flower blossoms through what seems to be a concrete surface",
    "Go back to the first puzzle piece without further ado.",
    "Go back to the first puzzle piece without further ado",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "beware that the rabbits nest may contain a whole lot more",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "theseedisplanted",
    "the seed is planted",
    "Nice to see you around! Good luck little bunny hunter ;)",
    "Nice to see you around! Good luck little bunny hunter",
    "little bunny hunter",
    "littlebunnyhunter",
    "follow the white rabbit",
    "followthewhiterabbit",
]

# Candidatos para last command
last_commands = [
    # Respuestas de fases previas
    "ciao bella o", "ciaobellao",
    "ciao bella", "ciaobella",
    "jacquefresco", "giveitjustonesecond", "heisenbergsuncertaintyprinciple",
    "causality",
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    # Comandos literales de openssl usados en walkthrough
    "openssl enc -d -aes-256-cbc",
    "openssl enc -d -aes-256-cbc -a -A",
    "python",
    "choice",
    "the problem is choice",
    "she is going to die",
    "trinity",
    "salvation",
    "zion",
]

# Respuestas / construcciones de dbbi
dbbi_tokens = [
    "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe",
    "bgfceabbaebhhffcci", # 18 letras sin ceros
    "bbaebhhffccibgfcea",
    "765", # producto de sumas
    "2669", "6926",
    "210555", "555210",
    "4582", "8245",
    "86", "64", "104", "127", "164", "163",
    "1812bit", "1812", "adu",
    "0000",
]

# Generación de candidatos con shabef
candidates = set()

# 1. First hint directos y con sha256
for fh in first_hints:
    candidates.add(fh)
    h_fh = hashlib.sha256(fh.encode()).hexdigest()
    candidates.add(h_fh)
    
    for lc in last_commands:
        candidates.add(lc)
        h_lc = hashlib.sha256(lc.encode()).hexdigest()
        candidates.add(h_lc)
        
        # shabef: sha(first_hint) + sha(last_command)
        candidates.add(f"{h_fh}{h_lc}")
        candidates.add(f"{h_lc}{h_fh}")
        candidates.add(f"{h_fh}\n{h_lc}")
        candidates.add(f"{h_lc}\n{h_fh}")
        candidates.add(f"{h_fh} {h_lc}")
        candidates.add(f"{h_fh}enter{h_lc}")
        
        # sha(first_hint + last_command)
        candidates.add(hashlib.sha256(f"{fh}{lc}".encode()).hexdigest())
        candidates.add(hashlib.sha256(f"{fh} {lc}".encode()).hexdigest())
        candidates.add(hashlib.sha256(f"{fh}\n{lc}".encode()).hexdigest())
        
        # Con anstoo (añadir respuesta)
        for dt in dbbi_tokens:
            h_dt = hashlib.sha256(dt.encode()).hexdigest()
            candidates.add(f"{h_fh}{h_lc}{h_dt}")
            candidates.add(f"{h_dt}")
            candidates.add(f"{h_fh}{h_dt}")
            candidates.add(hashlib.sha256(f"{fh}{lc}{dt}".encode()).hexdigest())

# 2. Las 13 palabras de dbbi y sus sumas
for dt in dbbi_tokens:
    candidates.add(dt)
    candidates.add(hashlib.sha256(dt.encode()).hexdigest())
    candidates.add(hashlib.sha256(hashlib.sha256(dt.encode()).digest()).hexdigest())

print(f"Total candidatos generados: {len(candidates)}")

hits = 0
for cand in candidates:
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
                        print(f"\n[★★★ HIT POSIBLE EN {tname} ({md}) ★★★]")
                        print(f"Password: {cand[:80]}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:100]}")
                        print(f"Hex: {clean.hex()}")
                        hits += 1
            except Exception:
                pass

print(f"\nExperimento 134 finalizado. Total hits: {hits}")

