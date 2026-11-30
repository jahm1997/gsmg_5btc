import string
import os
import hashlib
from collections import Counter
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

def test_key_strict(cand_str):
    if not cand_str:
        return False
    pwd = cand_str.encode('utf-8')
    for name, raw in ORACLES.items():
        salt = raw[8:16]
        ct = raw[16:]
        key, iv = evp_bytes_to_key(pwd, salt)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        try:
            pt = decryptor.update(ct) + decryptor.finalize()
            pad = pt[-1]
            if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                clean_pt = pt[:-pad]
                printable_count = sum(1 for b in clean_pt if 32 <= b <= 126 or b in (10, 13))
                if printable_count / len(clean_pt) >= 0.8:
                    print(f"\n🎉🎉🎉 GENUINE HIT! Oracle: {name} | Key: '{cand_str}' | Plaintext: {clean_pt} 🎉🎉🎉")
                    return True
        except Exception:
            pass
    return False

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

# Remove pos 45 ('a') -> 90 chars -> 45 pairs
s90 = dbbi[:44] + dbbi[45:]
pairs = [s90[i:i+2] for i in range(0, 90, 2)]

LETTERS_9 = "abcdefghi"

# Build 9x9 grids
def make_grid(keyword, alphabet_source):
    # deduplicate keyword
    seen = set()
    grid_chars = []
    for ch in keyword:
        if ch not in seen and ch in alphabet_source:
            seen.add(ch)
            grid_chars.append(ch)
    for ch in alphabet_source:
        if ch not in seen:
            seen.add(ch)
            grid_chars.append(ch)
    # truncate or pad to 81
    return grid_chars[:81]

# Base 81 alphabet
# 26 lowercase + 26 uppercase + 10 digits + 19 symbols
base_81 = string.ascii_lowercase + string.digits + string.ascii_uppercase + " .,;:!?-_/()[]{}@#%"
base_81_simple = string.ascii_lowercase + " " + string.digits + string.ascii_uppercase
# pad to 81
while len(base_81_simple) < 81:
    base_81_simple += "?"

keywords = [
    "", "matrixsumlist", "theseedisplanted", "salvation", "genesis", "gsmg",
    "followthewhiterabbit", "whiterabbit", "rab", "1812bit", "yinyang",
    "yellowblueprimes", "lastwordsbeforearchichoice", "thispassword", "enter"
]

print("Probando descifrado Polybius 9x9 con palabras clave conocidas...")
tested_keys = set()
hits = 0

for kw in keywords:
    for src in [base_81, base_81_simple, string.ascii_lowercase * 3 + string.digits + "     "]:
        grid = make_grid(kw, src)
        if len(grid) < 81:
            grid += [" "] * (81 - len(grid))
        
        # Mode 1: row = first letter, col = second letter
        dec1 = []
        # Mode 2: col = first letter, row = second letter
        dec2 = []
        
        for p in pairs:
            r = LETTERS_9.find(p[0])
            c = LETTERS_9.find(p[1])
            if r != -1 and c != -1:
                dec1.append(grid[r * 9 + c])
                dec2.append(grid[c * 9 + r])
        
        txt1 = "".join(dec1).strip()
        txt2 = "".join(dec2).strip()
        
        for txt in [txt1, txt2]:
            if txt and txt not in tested_keys:
                tested_keys.add(txt)
                if test_key_strict(txt):
                    hits += 1

print(f"Probados {len(tested_keys)} textos Polybius generados. Hits auténticos: {hits}")

# Print sample text for inspection
sample_grid = make_grid("matrixsumlist", base_81)
sample_dec = "".join([sample_grid[LETTERS_9.find(p[0]) * 9 + LETTERS_9.find(p[1])] for p in pairs])
print(f"Muestra de texto con 'matrixsumlist':\n  '{sample_dec}'")

