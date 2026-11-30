import base64
import hashlib
import os
import itertools
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# 1. Load the 4 oracles
ORACLES = {}
def load_oracle(name, path):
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

print(f"Oráculos cargados: {list(ORACLES.keys())}")
for name, raw in ORACLES.items():
    print(f"  {name:15s}: salt={raw[8:16].hex()} | CT len={len(raw)-16} bytes")

# 2. EVP KDF functions
def evp_md5(password_bytes, salt, key_len=32, iv_len=16):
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

# H8 Bit-reversal involution
def h8_reverse(b: bytes) -> bytes:
    # reverse bits per byte, then reverse whole byte sequence
    rev_bytes = []
    for byte in b:
        # reverse 8 bits
        rb = int(f'{byte:08b}'[::-1], 2)
        rev_bytes.append(rb)
    return bytes(rev_bytes[::-1])

# 3. Build candidate key phrases
CANDIDATES = set()

def add_cand(s):
    if not s: return
    if isinstance(s, str):
        CANDIDATES.add(s)
        CANDIDATES.add(s.lower())
        CANDIDATES.add(s.upper())
    elif isinstance(s, bytes):
        try:
            st = s.decode('utf-8', errors='ignore')
            CANDIDATES.add(st)
        except Exception:
            pass

# A) Point to Yin & Pointers
yin_bases = [
    "pointtoyin", "point toyin", "point to yin", "point2yin", "pointingtoyin",
    "point to the yin", "pointto theyin", "yin", "yinyang", "yin yang", "yin-yang",
    "yingyang", "ying yang", "ying-yang", "yang", "yangtoyin", "yang to yin",
    "g", "11", "82", "45", "127", "254", "fefefe", "#fefefe", "fe",
    "82toyin", "82toyang", "point82", "point45"
]
for y in yin_bases:
    add_cand(y)

# B) Salvation & Feeling of Phase Name
salv_bases = [
    "salvation", "salphaseion", "salphation", "salvationfeeling",
    "feeling of salvation", "feelingofsalvation", "the feeling of salvation",
    "thefeelingofsalvation", "thefeelingofthephasesname", "feelingofthephasesname",
    "the feeling of the phase name", "the feeling of the phases name",
    "breaking salphation", "breakingsalphation", "psilocybe", "5-meo-dmt",
    "salvation is reached", "salvationisreached", "when yinyang is reached",
    "whenyinyangisreached", "when yingyang is reached", "whenyingyangisreached"
]
for s in salv_bases:
    add_cand(s)

# C) Soviet VIC phrases
soviet_bases = [
    "for here even soviet", "forhereevensoviet", "for here, even soviet",
    "even soviet", "evensoviet", "soviet", "rudolf abel", "rudolfabel",
    "reino hayhanen", "reinohayhanen", "bit here reverse", "bitherereverse",
    "reverse the bits", "reversethebits", "1812 bit", "1812bit", "1812"
]
for sb in soviet_bases:
    add_cand(sb)

# D) Blue & Yellow Prime lists
dbbi_blues = "bbaebhhffcci"
dbbi_yellows = "bgfcea"
dbbi_discord = "bbgheb"
dbbi_surviving = "bbbaegbhhfffccecia"
dbbi_all24 = "bbbbaegbhhebbhfffcccecia"
add_cand(dbbi_blues)
add_cand(dbbi_yellows)
add_cand(dbbi_discord)
add_cand(dbbi_surviving)
add_cand(dbbi_all24)

# E) Wrapper with thispassword and enter (\n)
# cfob = thispassword
# abba2 = enter (\n)
wrappers = ["thispassword", "thispassword\n", "enter", ""]
yin_top = ["pointtoyin", "point to yin", "yin", "yinyang", "salvation", "82", "g", "bbaebhhffcci", "bgfcea"]

for w in wrappers:
    for yt in yin_top:
        add_cand(f"{w}{yt}")
        add_cand(f"{w} {yt}")
        add_cand(f"{yt}{w}")
        add_cand(f"thispassword\n{yt}")
        add_cand(f"{yt}\nthispassword")
        add_cand(f"{yt}\nenter")

# F) Add SHA256 of candidates
extra_hashes = []
for c in list(CANDIDATES):
    b = c.encode('utf-8')
    h_hex = hashlib.sha256(b).hexdigest()
    extra_hashes.append(h_hex)
    extra_hashes.append(hashlib.md5(b).hexdigest())

for h in extra_hashes:
    CANDIDATES.add(h)

print(f"Total contraseñas candidatas generadas: {len(CANDIDATES)}")

# 4. Decryption loop
hits = []
total_tests = 0

for pwd in CANDIDATES:
    pwd_bytes = pwd.encode('utf-8')
    # Test raw and H8
    pwd_variants = [pwd_bytes]
    try:
        pwd_variants.append(h8_reverse(pwd_bytes))
    except Exception:
        pass

    for pb in pwd_variants:
        for kdf_name, kdf_func in [("md5", evp_md5), ("sha256", evp_sha256)]:
            for oname, raw in ORACLES.items():
                total_tests += 1
                salt = raw[8:16]
                ct = raw[16:]
                key, iv = kdf_func(pb, salt)
                cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
                dec = cipher.decryptor()
                try:
                    pt = dec.update(ct) + dec.finalize()
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                        clean = pt[:-pad]
                        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                        ratio = printable / len(clean)
                        if ratio >= 0.75:
                            hit_info = {
                                'oracle': oname,
                                'kdf': kdf_name,
                                'pwd': pwd,
                                'ratio': ratio,
                                'plaintext': clean.decode('latin1', errors='replace')
                            }
                            hits.append(hit_info)
                            print(f"\n🔥🔥🔥 ¡¡¡BOOM HIT EN {oname.upper()}!!! 🔥🔥🔥")
                            print(f"  Password: {pwd}")
                            print(f"  KDF: {kdf_name} | Ratio imprimible: {ratio:.2f}")
                            print(f"  Plaintext:\n{hit_info['plaintext']}\n")
                except Exception:
                    pass

print(f"Pruebas ejecutadas: {total_tests} descifrados.")
if not hits:
    print("No se encontraron descifrados válidos en esta primera batería.")
else:
    print(f"¡Se registraron {len(hits)} descifrados exitosos!")
    for h in hits:
        print(h)

