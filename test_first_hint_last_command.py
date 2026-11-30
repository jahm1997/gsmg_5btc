import os
import hashlib
import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Load salph_inner
with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_salphaseion.txt', 'rb') as f:
    raw_b64 = f.read().strip()
raw_bytes = base64.b64decode(raw_b64)
assert raw_bytes.startswith(b'Salted__')
salt = raw_bytes[8:16]
ct = raw_bytes[16:]
print(f"Loaded salph_inner. Salt: {salt.hex()}, CT: {len(ct)} bytes")

def evp_md5(pwd_bytes, s, key_len=32, iv_len=16):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.md5(d_i + pwd_bytes + s).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def evp_sha256(pwd_bytes, s, key_len=32, iv_len=16):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.sha256(d_i + pwd_bytes + s).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def check_salph(key_cand):
    if not key_cand:
        return False
    # If bytes or str
    if isinstance(key_cand, str):
        pwd_bytes = key_cand.encode('utf-8')
    else:
        pwd_bytes = key_cand
        
    for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
        key, iv = kdf_fn(pwd_bytes, salt)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        dec = cipher.decryptor()
        try:
            pt = dec.update(ct) + dec.finalize()
            pad = pt[-1]
            if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                clean = pt[:-pad]
                printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                ratio = printable / len(clean)
                if ratio >= 0.7:
                    print(f"\n🎉🎉🎉 SALPHASEION UNLOCKED! KDF: {kdf_name} | Key: '{key_cand}' | Plaintext: {clean} 🎉🎉🎉")
                    return True
        except Exception:
            pass
    return False

first_hints = [
    "gsmg.io/theseedisplanted",
    "theseedisplanted",
    "the seed is planted",
    "The seed is planted",
    "the_seed_is_planted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "the flower blossoms through what seems to be a concrete surface",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "puzzle.png",
    "puzzle",
    "follow_the_white_rabbit.png",
    "follow_the_white_rabbit",
    "follow the white rabbit",
    "followthewhiterabbit",
    "white rabbit",
    "whiterabbit",
    "Roses are White but often Red",
    "roses are white but often red",
    "rosesarewhitebutoftenred",
    "our first hint",
    "ourfirsthint",
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "four first hint is your last command"
]

last_commands = [
    "",
    "enter",
    "ENTER",
    "enter\n",
    "\n",
    "del",
    "DEL",
    "ascii 127",
    "127",
    "cat",
    "exit",
    "shabef",
    "anstoo",
    "choice",
    "salvation"
]

separators = ["", " ", "\n", ":", "-", "_"]

candidates = []

# 1. Direct and combined
for fh in first_hints:
    for lc in last_commands:
        for sep in separators:
            cand = f"{fh}{sep}{lc}".strip()
            if cand:
                candidates.append(cand)
                # Also sha256 hex
                h = hashlib.sha256(cand.encode('utf-8')).hexdigest()
                candidates.append(h)
                # sha256 bytes
                candidates.append(hashlib.sha256(cand.encode('utf-8')).digest())

# 2. sha256 of first hints alone
for fh in first_hints:
    candidates.append(fh)
    h = hashlib.sha256(fh.encode('utf-8')).hexdigest()
    candidates.append(h)
    candidates.append(hashlib.sha256(fh.encode('utf-8')).digest())

print(f"Total de candidatos a evaluar contra salph_inner: {len(candidates)}")

hits = 0
for c in candidates:
    if check_salph(c):
        hits += 1

print(f"Evaluación concluida. Hits en salph_inner: {hits}")

