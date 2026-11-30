import os
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# 1. Load Oracles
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

def evp_sha256(password_bytes, salt, key_len=32, iv_len=16):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.sha256(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def test_key_strict(cand_str):
    if not cand_str:
        return False
    pwd = cand_str.encode('utf-8')
    for kdf_name, kdf_func in [("md5", evp_bytes_to_key), ("sha256", evp_sha256)]:
        for name, raw in ORACLES.items():
            salt = raw[8:16]
            ct = raw[16:]
            key, iv = kdf_func(pwd, salt)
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
                        print(f"\n🎉🎉🎉 GENUINE HIT! Oracle: {name} (KDF: {kdf_name}) | Key: '{cand_str}' | Plaintext: {clean} 🎉🎉🎉")
                        return True
            except Exception:
                pass
    return False

# Primes derived from the 18 surviving and 6 discordant elements
yellow_primes = [11, 29, 47, 61, 67, 89]
blue_primes = [2, 5, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83]

yellow_str = "".join(str(p) for p in yellow_primes)
blue_str = "".join(str(p) for p in blue_primes)

yellow_chars = "bgfcea"
blue_chars = "bbaebhhffcci"

disc_yellow_primes = [23, 73, 79]
disc_blue_primes = [3, 7, 13]
disc_yellow_str = "".join(str(p) for p in disc_yellow_primes)
disc_blue_str = "".join(str(p) for p in disc_blue_primes)

# Known tokens for cosmic formula
# yellowblueprimes . matrixsumlist . lastwordsbeforearchichoice . yinyang
m_list = "6108766549978798108108736759668"
m_list_short = "610876654997879 8108108736759668"
lw = "lastwordsbeforearchichoice"
lw_speech = "Hope, it is the quintessential human delusion, simultaneously the source of your greatest strength, and your greatest weakness."

ybp_candidates = [
    # Numbers
    yellow_str + blue_str,
    blue_str + yellow_str,
    yellow_str,
    blue_str,
    f"{yellow_str} {blue_str}",
    f"{blue_str} {yellow_str}",
    disc_yellow_str + disc_blue_str,
    disc_blue_str + disc_yellow_str,
    # Characters
    yellow_chars + blue_chars,
    blue_chars + yellow_chars,
    yellow_chars,
    blue_chars,
    "bbbaegbhhfffccecia",
    "bbgheb",
    # Sums
    "26", "24", "45", "82", "127", "95", "32",
    "4582", "8245", "4582127", "8245127"
]

print(f"Probando {len(ybp_candidates)} candidatos directos de YBP...")
direct_hits = 0
for cand in ybp_candidates:
    if test_key_strict(cand):
        direct_hits += 1

print(f"Hits directos: {direct_hits}")

# Now test combinations in the Cosmic Master Formula against 'cosmic'
print("\nProbando combinaciones cósmicas con los nuevos candidatos de YBP...")
seps = ["", " ", ".", ":", "-"]
cosmic_hits = 0

for ybp in ybp_candidates:
    for m in [m_list, "matrixsumlist"]:
        for l in [lw, "choice"]:
            for yy in ["yinyang", "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe", "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"]:
                for sep in seps:
                    formula = f"{ybp}{sep}{m}{sep}{l}{sep}{yy}"
                    if test_key_strict(formula):
                        cosmic_hits += 1

print(f"Hits en fórmula cósmica: {cosmic_hits}")

