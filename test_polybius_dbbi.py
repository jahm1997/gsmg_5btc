import os
import hashlib
from collections import Counter
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

# Load Oracles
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

# Common English words/quadgrams to score substitution
# Letters in dbbi: a, b, c, d, e, f, g, h, i (9 unique letters)
# Can 9 letters spell English words?
# Notice: If dbbi only has 9 letters, then in the original text, only 9 unique letters were used,
# OR dbbi is written in a 9-letter alphabet (base-9 or a Polybius grid of pairs)!
print("Unique letters in dbbi:", sorted(set(dbbi)))

# What if dbbi is pairs of letters?
# 91 is an ODD number (91 = 7 x 13). It CANNOT be formed of pairs of letters (pairs require an EVEN number of letters, like 90 or 92)!
# UNLESS 1 letter is deleted or a marker (like 'a' at 17, 45, 89)!
# If 1 letter is deleted: 90 letters = 45 PAIRS!
# What if 90 letters / 2 = 45 letters (each pair in a..i x a..i is a Polybius coordinates 9x9 = 81 chars)?
print("\n--- Analizando Hipótesis de Pares Polybius (90 chars = 45 letras) ---")

# Let's test deleting each of the 3 'a's or index 1:
for del_idx, del_name in [(16, "delete 1st 'a' (pos 17)"), (44, "delete 2nd 'a' (pos 45)"), (88, "delete 3rd 'a' (pos 89)"), (0, "delete first char 'd' (pos 1)")]:
    s90 = dbbi[:del_idx] + dbbi[del_idx+1:]
    assert len(s90) == 90
    pairs = [s90[i:i+2] for i in range(0, 90, 2)]
    # Unique pairs
    c_pairs = Counter(pairs)
    print(f"{del_name}: {len(c_pairs)} pares únicos. Top 5: {c_pairs.most_common(5)}")

    # What if pairs are coordinates in a 9x9 Polybius square?
    # In a 9x9 Polybius square, rows 1..9, cols 1..9 (or a..i x a..i):
    # It can encode all 26 uppercase, 26 lowercase, 10 digits, and punctuation (81 cells)!

