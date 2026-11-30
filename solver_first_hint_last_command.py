import base64
import hashlib
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Cargar ct_salphaseion
with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_salphaseion.txt', 'rb') as f:
    d = f.read().strip()
raw = base64.b64decode(d) if not d.startswith(b'Salted__') else d
salt = raw[8:16]
ct = raw[16:]

def evp_kdf(pwd, salt, hash_name='sha256', key_len=32, iv_len=16):
    h = hashlib.sha256 if hash_name == 'sha256' else hashlib.md5
    d, d_i = b'', b''
    while len(d) < (key_len + iv_len):
        d_i = h(d_i + pwd + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def try_decrypt(pwd_bytes, hname):
    key, iv = evp_kdf(pwd_bytes, salt, hname)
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
                return clean
    except Exception:
        pass
    return None

first_hints = [
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "the flower blossoms through what seems to be a concrete surface",
    "roses are white but often red",
    "yellow has a number and so does blue",
    "go back to the first puzzle piece without further ado",
    "it might have shown you only one door beware that the rabbits nest may contain a whole lot more",
    "beware that the rabbits nest may contain a whole lot more",
    "the rabbits nest may contain a whole lot more",
    "the rabbit nest may contain a whole lot more",
    "rabbits nest",
    "rabbit nest",
    "first puzzle piece",
    "the first puzzle piece"
]

last_commands = [
    "enter",
    "\n",
    "hashthetext",
    "hash the text",
    "hush hush",
    "hushhush",
    "hush",
    "point to yin",
    "pointtoyin",
    "bit here reverse",
    "bitherereverse",
    "choose wisely"
]

CANDIDATES = set()

# Combinaciones directas y con sha256 (shabef = sha before)
for fh in first_hints:
    for lc in last_commands:
        # direct concatenations
        CANDIDATES.add(f"{fh}{lc}")
        CANDIDATES.add(f"{fh} {lc}")
        CANDIDATES.add(f"{fh}\n{lc}")
        CANDIDATES.add(f"{lc}{fh}")
        CANDIDATES.add(f"{lc} {fh}")
        CANDIDATES.add(f"{lc}\n{fh}")
        
        # sha before (sha256 of first hint + last command)
        h_fh = hashlib.sha256(fh.encode('utf-8')).hexdigest()
        CANDIDATES.add(f"{h_fh}{lc}")
        CANDIDATES.add(f"{h_fh} {lc}")
        CANDIDATES.add(f"{h_fh}\n{lc}")
        CANDIDATES.add(f"{lc}{h_fh}")
        CANDIDATES.add(f"{lc}\n{h_fh}")
        
        # sha256 of entire combination
        CANDIDATES.add(hashlib.sha256(f"{fh}{lc}".encode('utf-8')).hexdigest())
        CANDIDATES.add(hashlib.sha256(f"{fh} {lc}".encode('utf-8')).hexdigest())
        CANDIDATES.add(hashlib.sha256(f"{fh}\n{lc}".encode('utf-8')).hexdigest())

        # wrapper thispassword
        CANDIDATES.add(f"thispassword\n{fh}{lc}")
        CANDIDATES.add(f"thispassword\n{h_fh}")
        CANDIDATES.add(f"thispassword\n{h_fh}\n")

print(f"Total combinaciones generadas: {len(CANDIDATES)}")

hits = []
for c in CANDIDATES:
    b = c.encode('utf-8')
    for hname in ['md5', 'sha256']:
        pt = try_decrypt(b, hname)
        if pt:
            hits.append((c, hname, pt))
            print(f"\n🔥🔥🔥 ¡HIT EN SALPH_INNER! 🔥🔥🔥")
            print(f"  Clave: {c} | Hash: {hname}")
            print(f"  Plaintext: {pt.decode('latin1', errors='replace')}\n")

if not hits:
    print("0 hits en este barrido de first hint x last command.")
else:
    print(f"¡Total hits: {len(hits)}!")

