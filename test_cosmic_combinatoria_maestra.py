import base64
import hashlib
import os
import itertools
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# 1. Load ct_cosmic.txt
with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_cosmic.txt', 'rb') as f:
    raw = f.read().strip()

if not raw.startswith(b'Salted__'):
    raw = base64.b64decode(raw)

assert raw.startswith(b'Salted__')
salt = raw[8:16]
ct = raw[16:]
print(f"Cosmic Oracle cargado: salt={salt.hex()} | CT len={len(ct)} bytes ({len(ct)//16} bloques)")

# 2. EVP KDF
def evp_md5(password_bytes, salt, key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.md5(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def evp_sha256(password_bytes, salt, key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.sha256(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def h8_reverse(b: bytes) -> bytes:
    rev = []
    for byte in b:
        rb = int(f'{byte:08b}'[::-1], 2)
        rev.append(rb)
    return bytes(rev[::-1])

# 3. Candidates for each of the 4 ingredients:
# A) yellowblueprimes
yb_cands = [
    "yellowblueprimes",
    "bbaebhhffccibgfcea",
    "bgfceabbaebhhffcci",
    "bbbaegbhhfffccecia",
    "bbbbaegbhhebbhfffcccecia",
    "4582", "8245", "yellow45blue82", "blue82yellow45",
    "159", "915", "15blue9yellow", "9yellow15blue",
    "573277278320683859604837", # 24 decimal digits of "yellowblue"
    "24", "127"
]

# B) matrixsumlist
ms_cands = [
    "matrixsumlist",
    "6108766549978798108108736759668",
    "610876654997879 8108108736759668",
    "610876654997879\n8108108736759668",
    "101", "104"
]

# C) lastwordsbeforearchichoice
lw_cands = [
    "lastwordsbeforearchichoice",
    "ciaobella",
    "ciaobellao",
    "theone",
    "youretheone",
    "hopeyouretheone",
    "goodluckneverthelessireallyhopeyouretheoneciaobellao"
]

# D) yinyang
yy_cands = [
    "yinyang",
    "yin yang",
    "yingyang",
    "pointtoyin",
    "point to yin",
    "salvation",
    "salphaseion",
    "cosmicduality",
    "cosmic duality",
    "forhereevensoviet",
    "bitherereverse",
    "g", "11", "82"
]

separators = ["", " ", "\n", ".", ":", "-"]

print(f"Combinatoria: {len(yb_cands)} YB x {len(ms_cands)} MS x {len(lw_cands)} LW x {len(yy_cands)} YY x {len(separators)} SEPS")
total_combos = len(yb_cands) * len(ms_cands) * len(lw_cands) * len(yy_cands) * len(separators)
print(f"Total combinaciones base: {total_combos}")

# Test execution
hits = []
tested = 0

for yb in yb_cands:
    for ms in ms_cands:
        for lw in lw_cands:
            for yy in yy_cands:
                for sep in separators:
                    passphrase = f"{yb}{sep}{ms}{sep}{lw}{sep}{yy}"
                    pb = passphrase.encode('utf-8')
                    
                    # Test forms: raw, sha256 hex, sha256 raw bytes
                    forms = [pb]
                    h_hex = hashlib.sha256(pb).hexdigest().encode('utf-8')
                    forms.append(h_hex)
                    
                    for f_bytes in forms:
                        for kdf_name, kdf_func in [("md5", evp_md5), ("sha256", evp_sha256)]:
                            tested += 1
                            key, iv = kdf_func(f_bytes, salt)
                            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
                            dec = cipher.decryptor()
                            try:
                                pt = dec.update(ct) + dec.finalize()
                                pad = pt[-1]
                                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                                    clean = pt[:-pad]
                                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                                    ratio = printable / len(clean)
                                    if ratio >= 0.70:
                                        print(f"\n🔥🔥🔥 ¡¡¡BINGO HIT EN COSMIC!!! 🔥🔥🔥")
                                        print(f"  Passphrase: {passphrase}")
                                        print(f"  KDF: {kdf_name} | Form len: {len(f_bytes)}")
                                        print(f"  Plaintext (first 100): {clean[:100]}")
                                        hits.append((passphrase, kdf_name, clean))
                            except Exception:
                                pass

print(f"Batería finalizada: {tested} descifrados evaluados.")
if not hits:
    print("0 hits en esta primera batería combinatoria.")
else:
    print(f"¡{len(hits)} ÉXITOS ENCONTRADOS!")

