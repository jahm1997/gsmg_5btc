import itertools
import os
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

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
                # STRICT check: at least 80% printable ASCII characters
                printable_count = sum(1 for b in clean_pt if 32 <= b <= 126 or b in (10, 13))
                if printable_count / len(clean_pt) >= 0.8:
                    print(f"\n🎉🎉🎉 GENUINE HIT! Oracle: {name} | Key: '{cand_str}' | Plaintext: {clean_pt} 🎉🎉🎉")
                    return True
        except Exception:
            pass
    return False

# Morse code dictionary
MORSE_MAP = {
    '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F',
    '--.': 'G', '....': 'H', '..': 'I', '.---': 'J', '-.-': 'K', '.-..': 'L',
    '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P', '--.-': 'Q', '.-.': 'R',
    '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X',
    '-.--': 'Y', '--..': 'Z',
    '-----': '0', '.----': '1', '..---': '2', '...--': '3', '....-': '4',
    '.....': '5', '-....': '6', '--...': '7', '---..': '8', '----.': '9'
}

# The tokens separated by space:
# ['b', 'b', 'b', 'ae', 'gbhhfffccec', '', 'ia']
# Note: 'b' repeated 3 times. What if 'b' is '.' or '-'?
# What if Blue is '.' and Yellow is '-'?
primes_24 = [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89]
genesis_colors_24 = 'BBBBYBBBYYBBBBYBBYYBYYBY'
dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'
prime_chars = [dbbi[p-1] for p in primes_24]

# Let's inspect the Genesis colors on the 24 prime positions:
# BBBBYBBBYYBBBBYBBYYBYYBY
# What if B is . and Y is -?
# BBBB Y BBB YY BBBB Y BB YY B YY B Y
# Morse:
# BBBB (?) Y(-) BBB(S) YY(M) BBBB(?) Y(-) BB(I) YY(M) B(E) YY(M) B(E) Y(-)

print("Evaluating Morse on Genesis colors...")
morse_str_1 = genesis_colors_24.replace('B', '.').replace('Y', '-')
morse_str_2 = genesis_colors_24.replace('B', '-').replace('Y', '.')
print("B=., Y=- :", morse_str_1)
print("B=-, Y=. :", morse_str_2)

# Now evaluate the 18 surviving characters and 6 discordants:
surviving_18 = "bbbaegbhhfffccecia"
discordant_6 = "bbgheb"

# Test combinations of surviving characters and English words
candidates = []

# Base tokens
for tok in [surviving_18, discordant_6, "bbbaegbhhfffccecia", "gbhhfffccec", "ae", "ia"]:
    candidates.append(tok)
    candidates.append(tok.upper())

# Test Bacon Cipher (5-bit)
# 18 chars can't be divided by 5, but 24 can't either (20 chars = 4 letters).
# What about 7-bit ASCII?
# What if the values: [1, 1, 1, 0, 5, 11, 1, 13, 13, 7, 7, 7, 2, 2, 5, 2, 17, 0]
# Can be grouped or converted to ASCII?

# Test with Salvation and Matrix words:
salvation_phrases = [
    "salvation", "salphaseion", "sos", "save our souls", "the feeling of salvation",
    "enter salvation", "thispassword salvation", "matrixsumlist salvation",
    "yellowblueprimes salvation", "yinyang salvation", "salvation yinyang",
    "the seed is planted", "follow the white rabbit", "white rabbit",
    "rabbit", "rab", "1812", "1812bit", "bit", "rabbitsnest",
    "zero out", "ascii 127", "del", "delete", "zeroed out",
    "die", "dead", "alive", "heaven", "grace"
]
for p in salvation_phrases:
    candidates.append(p)
    candidates.append(p.replace(" ", ""))
    candidates.append(p.upper())
    candidates.append(p.title())

# Let's test all candidates
print(f"Testing {len(candidates)} candidates strictly against AES oracles...")
hits = 0
for cand in candidates:
    if test_key_strict(cand):
        hits += 1

print(f"Total true hits: {hits}")

