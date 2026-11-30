import hashlib
import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# 1. Load Oracles
ORACLES = {}
def load_oracle(name, path):
    import os
    if os.path.exists(path):
        with open(path, 'rb') as f:
            data = f.read().strip()
            if data.startswith(b'Salted__'):
                ORACLES[name] = data
            else:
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

def check_key(cand):
    if not cand: return False
    p = cand.encode('utf-8') if isinstance(cand, str) else cand
    for kdf_name, fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
        for name, raw in ORACLES.items():
            salt = raw[8:16]
            ct = raw[16:]
            k, iv = fn(p, salt)
            cipher = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend())
            dec = cipher.decryptor()
            try:
                pt = dec.update(ct) + dec.finalize()
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    if printable / len(clean) >= 0.7:
                        print(f"\n🎉🎉🎉 GENUINE HIT! Oracle: {name} (KDF: {kdf_name}) | Key: '{cand}' | Plaintext: {clean} 🎉🎉🎉")
                        return True
            except Exception:
                pass
    return False

s104 = "aegecdhgcfgagacdabebgffegegbcdgfgegcbfggbgebacgiiigcgebfdhgbiaiciifaggfghiheiaigcefgbbdeeidichdbdggciafi"
s56 = "egcdgfgdbebfegbgegbggebaigcbfhgbacifgggihiaefbeididbggca"
s48 = "aehcagacagfegcdfgcfgbcgiigediiiafheigcgbdechdifi"

candidates = [
    s104, s56, s48,
    s104[::-1], s56[::-1], s48[::-1],
    s104.upper(), s56.upper(), s48.upper(),
    # Words involving yinyang
    "yinyang", "yin yang", "yin-yang", "ying yang", "yingyang",
    "yin", "yang",
    "yinyang " + s56,
    s56 + " yinyang",
    "yinyang " + s48,
    s48 + " yinyang",
    "salvation yinyang",
    "yinyang salvation",
    "follow the white rabbit yinyang"
]

print(f"Probando {len(candidates)} candidatos de faed contra los 4 oráculos...")
hits = 0
for c in candidates:
    if check_key(c):
        hits += 1
    # also sha256
    if isinstance(c, str):
        h = hashlib.sha256(c.encode('utf-8')).hexdigest()
        if check_key(h): hits += 1

print(f"Evaluación completada. Hits: {hits}")

