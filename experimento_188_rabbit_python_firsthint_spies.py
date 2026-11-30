#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 188:
1. EL CONEJO COMO PRESA DE PYTHON / DUALIDAD YIN-YANG
2. EL PRIMER HINT REAL ('theflowerblossomsthroughwhatseemstobeaconcretesurface' y su hash 5ac40783...)
3. EL MENSAJE DE ESPIAS: CELDAS RESALTADAS, INFRARROJO, INICIALES DE COLUMNAS/FILAS
4. LAS ULTIMAS PALABRAS DEL ARQUITECTO ("She is going to die", "The problem is choice", "Trinity")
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

candidates = set()

# 1. Conejo y Python (Presa / Depredador / Yin Yang)
rabbit_python = [
    "rabbit", "whiterabbit", "thewhiterabbit", "followthewhiterabbit",
    "python", "pythonrabbit", "rabbitpython", "pythonandeabbit", "thepythonandthewhiterabbit",
    "prey", "predator", "preyandpredator", "predatorandprey",
    "pythonprey", "rabbitprey", "preyofthepython",
    "yinyang", "yingyang", "yin yang", "ying yang",
    "the python and the rabbit", "rabbit is python prey"
]
for rp in rabbit_python:
    candidates.add(rp)
    candidates.add(rp.replace(" ", ""))
    candidates.add(hashlib.sha256(rp.encode()).hexdigest())

# 2. El primer hint real (MSG 225) y su interacción con 'our first hint is your last command'
first_hint_raw = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
first_hint_hash = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
last_cmd_hash = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"

candidates.add(first_hint_raw)
candidates.add(first_hint_hash)
candidates.add(hashlib.sha256(first_hint_raw.encode()).hexdigest())
candidates.add(hashlib.sha256(first_hint_hash.encode()).hexdigest())
# Combinaciones con thispassword y anstoo
candidates.add(f"{first_hint_raw}thispassword")
candidates.add(f"{first_hint_hash}thispassword")
candidates.add(f"thispassword{first_hint_raw}")
candidates.add(f"thispassword{first_hint_hash}")
candidates.add(f"{first_hint_raw}anstoo")
candidates.add(f"{first_hint_hash}anstoo")

# 3. El mensaje de espías: Iniciales de columnas y filas de finalGrid
grid_lines = [
    "00110100101100",
    "11110011101011",
    "11011101001001",
    "01101000011101",
    "01100011000110",
    "10011000100011",
    "10011100010000",
    "11100000001000",
    "00011101111101",
    "11111100110001",
    "11010000011011",
    "11110010101100",
    "01011101000110",
    "01101101101011"
]

# Iniciales de filas (col 0) y finales (col 13)
row_first = "".join(r[0] for r in grid_lines)
row_last = "".join(r[-1] for r in grid_lines)
col_first = grid_lines[0]
col_last = grid_lines[-1]

for b_seq in [row_first, row_last, col_first, col_last]:
    candidates.add(b_seq)
    # Convertir a entero decimal
    candidates.add(str(int(b_seq, 2)))
    # Convertir a hex
    candidates.add(hex(int(b_seq, 2))[2:])

# 4. Palabras literales del Arquitecto antes de la elección
arch_words = [
    "she is going to die",
    "sheisgoingtodie",
    "the problem is choice",
    "theproblemischoice",
    "choice",
    "trinity",
    "salvation of zion",
    "salvationofzion",
    "the source",
    "thesource",
    "she is",
    "sheis",
    "and there is not a damn thing you can do about it",
    "andthereisnotadamnthingyoucandoaboutit",
    "two doors",
    "twodoors",
    "the door to your right",
    "thedoortoyourright",
    "the door to your left",
    "thedoortoyourleft"
]

for w in arch_words:
    candidates.add(w)
    candidates.add(w.replace(" ", ""))
    candidates.add(hashlib.sha256(w.encode()).hexdigest())

print(f"Total candidatos unicos a probar: {len(candidates)}")

# Testeo estricto anti falsos positivos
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
                        print(f"Oraculo: {oname} | KDF: {md} | Password: {cand}")
                        print("Contenido descifrado:")
                        print(unpad.decode('ascii', errors='replace'))
                        hits += 1
            except Exception:
                pass

print(f"\nFinalizado Experimento 188. Hits verificados: {hits}")

