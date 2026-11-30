import base64
import hashlib
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Load all 4 oracles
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

# Yellow and Blue candidate values
YELLOW_BLUE_CANDS = [
    # 45 and 82
    "4582", "8245", "45 82", "82 45", "45,82", "82,45",
    "yellow45blue82", "blue82yellow45", "45yellow82blue", "82blue45yellow",
    # 479 and 485
    "479485", "485479", "479 485", "485 479",
    "yellow479blue485", "blue485yellow479",
    # 9 and 15
    "915", "159", "9 15", "15 9", "yellow9blue15", "blue15yellow9",
    # 24 and 76
    "2476", "7624", "24 76", "76 24",
    # Primes sequences
    "51923711131723", "23711131723519",
    "bbaebhhffccibgfcea", "bgfceabbaebhhffcci",
    "bbbaegbhhfffccecia", "bbbbaegbhhebbhfffcccecia",
    # 24 decimal digits of "yellowblue"
    "573277278320683859604837",
    # Literals
    "yellowblueprimes", "yellowblue", "yellowhasanumberandsodoesblue"
]

MATRIXSUMLIST_CANDS = [
    "matrixsumlist",
    "6108766549978798108108736759668",
    "610876654997879 8108108736759668"
]

LASTWORDS_CANDS = [
    "lastwordsbeforearchichoice",
    "ciaobella",
    "ciaobellao",
    "theone",
    "goodluckneverthelessireallyhopeyouretheoneciaobellao"
]

YINYANG_CANDS = [
    "yinyang",
    "yin yang",
    "yingyang",
    "pointtoyin",
    "point to yin",
    "salvation",
    "salphaseion",
    "forhereevensoviet",
    "cosmicduality",
    "cosmic duality"
]

SEPARATORS = ["", " ", "\n", "."]

hits = []
total = 0

for yb in YELLOW_BLUE_CANDS:
    for ms in MATRIXSUMLIST_CANDS:
        for lw in LASTWORDS_CANDS:
            for yy in YINYANG_CANDS:
                for sep in SEPARATORS:
                    passphrase = f"{yb}{sep}{ms}{sep}{lw}{sep}{yy}"
                    pb = passphrase.encode('utf-8')
                    
                    # Test raw and sha256
                    forms = [pb, hashlib.sha256(pb).hexdigest().encode('utf-8')]
                    
                    for f_bytes in forms:
                        for kdf_name, kdf_func in [("md5", evp_md5), ("sha256", evp_sha256)]:
                            for oname, raw in ORACLES.items():
                                total += 1
                                salt = raw[8:16]
                                ct = raw[16:]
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
                                            hit = {
                                                'oracle': oname,
                                                'kdf': kdf_name,
                                                'passphrase': passphrase,
                                                'ratio': ratio,
                                                'pt': clean[:100].decode('latin1', errors='replace')
                                            }
                                            hits.append(hit)
                                            print(f"\n🔥🔥🔥 ¡¡¡BOOM HIT EN {oname.upper()}!!! 🔥🔥🔥")
                                            print(f"  Passphrase: {passphrase}")
                                            print(f"  KDF: {kdf_name}")
                                            print(f"  Plaintext: {hit['pt']}\n")
                                except Exception:
                                    pass

print(f"Batería concluida: {total} descifrados evaluados.")
if not hits:
    print("0 hits en esta ronda ampliada de 4 ingredientes.")
else:
    print(f"¡{len(hits)} hits encontrados!")

