import hashlib
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

ORACLES = {}
def load_oracle(name, path):
    if os.path.exists(path):
        with open(path, 'rb') as f:
            data = f.read().strip()
            if data.startswith(b'Salted__'):
                ORACLES[name] = data
            else:
                import base64
                try:
                    b = base64.b64decode(data)
                    if b.startswith(b'Salted__'):
                        ORACLES[name] = b
                except Exception:
                    pass

load_oracle('salph_inner', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_salphaseion.txt')
load_oracle('cosmic', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_cosmic.txt')
load_oracle('p32_trailing', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_p32_trailing.txt')
load_oracle('urlblob', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_urlblob.txt')

def evp_bytes_to_key(password_bytes, salt, key_len=32, iv_len=16):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.md5(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Also OpenSSL -md sha256
def evp_sha256(password_bytes, salt, key_len=32, iv_len=16):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.sha256(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def test_password(pwd_str):
    pwd_bytes = pwd_str.encode('utf-8')
    for kdf_name, kdf_func in [("md5", evp_bytes_to_key), ("sha256", evp_sha256)]:
        for name, raw in ORACLES.items():
            salt = raw[8:16]
            ct = raw[16:]
            key, iv = kdf_func(pwd_bytes, salt)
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
                        print(f"\n🎉🎉🎉 BOOM! Oracle: {name} (KDF: {kdf_name}) | Key: '{pwd_str}' | Plaintext: {clean} 🎉🎉🎉")
                        return True
            except Exception:
                pass
    return False

cands = [
    "thispassword", "this password", "THISPASSWORD",
    "enter", "ENTER",
    "thispassword enter", "enter thispassword",
    "thispassword\nenter", "enter\nthispassword",
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "OUR FIRST HINT IS YOUR LAST COMMAND",
    "theseedisplanted",
    "the seed is planted",
    "follow the white rabbit",
    "followthewhiterabbit",
    "salvation", "Salvation", "SALVATION",
    "salphaseion", "SalPhaseIon",
    "del", "DEL", "ascii 127", "ASCII 127",
    "82", "45", "127", "8245", "4582", "8245127",
    "yellowblueprimes", "matrixsumlist", "lastwordsbeforearchichoice",
    "bhgfceeba", "bbbbgaebhhffcci",
    "519", "23711131723", "51923711131723"
]

print(f"Probando {len(cands)} frases clave contra los 4 oráculos AES con MD5 y SHA256...")
hits = 0
for c in cands:
    if test_password(c):
        hits += 1

print(f"Pruebas finalizadas. Hits: {hits}")

