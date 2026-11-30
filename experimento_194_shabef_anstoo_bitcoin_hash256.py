#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 194: "THE VERY LAST STEP IS A TRUE GIVE-AWAY; PROMISED" (H8)
'shabef our first hint is your last command' -> 'ans' -> 'shabef anstoo' = sha256(ans).
Doble SHA-256 sobre todas las variantes del primer hint.
"""
import hashlib, base64
from Crypto.Cipher import AES

def evp_bytes(password: bytes, salt: bytes, md: str, key_len=32, iv_len=16):
    out = b""
    prev = b""
    while len(out) < key_len + iv_len:
        h = hashlib.new(md)
        if prev:
            h.update(prev)
        h.update(password)
        h.update(salt)
        prev = h.digest()
        out += prev
    return out[:key_len], out[key_len:key_len + iv_len]

# Cargar oráculos
oracles = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt'),
    ('urlblob', 'ct_urlblob.txt')
]:
    with open(f'puzzles/gsmg_5btc/{fname}') as f:
        raw = base64.b64decode(f.read().strip())
        oracles[name] = (raw[16:], raw[8:16])

print("Oraculos cargados correctamente.")

# Lista de todos los 'first hint' posibles en el puzzle
first_hints = [
    # 1. El primer hint histórico de SoWut (MSG 225)
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    # 2. El primer hint del genesis grid (H1)
    "gsmg.io/theseedisplanted",
    "theseedisplanted",
    "the seed is planted",
    # 3. Hint 1 de las rosas (H4)
    "Roses are White but often Red",
    "roses are white but often red",
    "Yellow has a number and so does Blue",
    "yellow has a number and so does blue",
    "Go back to the first puzzle piece",
    "gobacktothefirstpuzzlepiece",
    # 4. El audio clue (H6)
    "HASHTHETEXT",
    "hashthetext",
    "hash the text",
    # 5. La frase literal
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand"
]

candidates = set()

for fh in first_hints:
    # ans = sha256(first hint)
    ans_hex = hashlib.sha256(fh.encode()).hexdigest()
    ans_bin = hashlib.sha256(fh.encode()).digest()
    
    # anstoo = sha256(ans) -> DOBLE SHA-256
    anstoo_hex = hashlib.sha256(ans_hex.encode()).hexdigest()
    anstoo_bin_from_hex = hashlib.sha256(ans_hex.encode()).digest()
    anstoo_double_bin = hashlib.sha256(ans_bin).digest().hex() # Bitcoin hash256
    
    candidates.add(ans_hex)
    candidates.add(anstoo_hex)
    candidates.add(anstoo_double_bin)
    
    # Con thispassword y matrixsumlist
    candidates.add(f"{ans_hex}thispassword")
    candidates.add(f"thispassword{ans_hex}")
    candidates.add(f"{anstoo_hex}thispassword")
    candidates.add(f"thispassword{anstoo_hex}")
    candidates.add(f"matrixsumlist{anstoo_hex}")
    candidates.add(f"{anstoo_hex}matrixsumlist")

# Combinación del hint con last command:
# Si el last command fue el hash de la semilla: 89727c59...
last_cmd = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
candidates.add(last_cmd)
candidates.add(hashlib.sha256(last_cmd.encode()).hexdigest())

# Cruces mutuos de first hint y last command
for fh in ["theflowerblossomsthroughwhatseemstobeaconcretesurface", "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75", "gsmg.io/theseedisplanted"]:
    candidates.add(f"{fh}{last_cmd}")
    candidates.add(f"{last_cmd}{fh}")
    candidates.add(hashlib.sha256(f"{fh}{last_cmd}".encode()).hexdigest())
    candidates.add(hashlib.sha256(f"{last_cmd}{fh}".encode()).hexdigest())

print(f"Total candidatos generados en Exp 194: {len(candidates)}")

hits = 0
for cand in candidates:
    pw_bytes = cand.encode('utf-8', errors='ignore')
    for oname, (ct_bytes, salt) in oracles.items():
        for md in ('md5', 'sha256'):
            try:
                key, iv = evp_bytes(pw_bytes, salt, md)
                cipher = AES.new(key, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct_bytes)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    unpad = pt[:-pad]
                    printable_ratio = sum(1 for b in unpad if 32 <= b < 127) / max(1, len(unpad))
                    if printable_ratio >= 0.70:
                        print(f"\n[★★★ HIT VERIFICADO ★★★]")
                        print(f"Oraculo: {oname} | KDF: {md} | Password: {cand[:60]}")
                        print("Contenido descifrado:")
                        print(unpad.decode('ascii', errors='replace'))
                        hits += 1
            except Exception:
                pass

print(f"\nFin Experimento 194. Hits verificados: {hits}")

