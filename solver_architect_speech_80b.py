import base64
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Cargar los dos oráculos gemelos de 80 bytes
def load_ct(path):
    with open(path, 'rb') as f:
        d = f.read().strip()
    return base64.b64decode(d) if not d.startswith(b'Salted__') else d

salph_inner = load_ct('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_salphaseion.txt')
p32_trailing = load_ct('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_p32_trailing.txt')

ORACLES = {
    'salph_inner (80B)': salph_inner,
    'p32_trailing (80B)': p32_trailing
}

def evp_kdf(pwd, salt, hash_name='sha256', key_len=32, iv_len=16):
    h = hashlib.sha256 if hash_name == 'sha256' else hashlib.md5
    d, d_i = b'', b''
    while len(d) < (key_len + iv_len):
        d_i = h(d_i + pwd + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def try_decrypt(raw_ct, pwd_bytes, hname):
    salt = raw_ct[8:16]
    ct = raw_ct[16:]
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
            if ratio >= 0.65 or len(clean) == 64 or len(clean) == 32:
                return clean, ratio
    except Exception:
        pass
    return None, 0

speech_phrases = [
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF",
    "HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "HALF AND BETTER HALF",
    "HALF AND THE BETTER HALF",
    "THE BETTER HALF",
    "BETTER HALF",
    "HALF",
    "THEY ALSO NEED FUNDS TO LIVE",
    "FUNDS TO LIVE",
    "CIAO BELLA O",
    "CIAO BELLA",
    "CIAOBELLAO",
    "CIAOBELLA",
    "RETURN TO THE SOURCE CODES",
    "REINSERTING THE PRIME BASICS",
    "THE DOOR TO YOUR RIGHT",
    "THE DOOR TO YOUR LEFT",
    "SALVATION OF ZION",
    "THE SALVATION OF ZION"
]

CANDIDATES = set()
for sp in speech_phrases:
    CANDIDATES.add(sp)
    CANDIDATES.add(sp.lower())
    CANDIDATES.add(sp.replace(" ", ""))
    CANDIDATES.add(sp.lower().replace(" ", ""))
    # hasheados sha256
    CANDIDATES.add(hashlib.sha256(sp.encode()).hexdigest())
    CANDIDATES.add(hashlib.sha256(sp.lower().encode()).hexdigest())
    CANDIDATES.add(hashlib.sha256(sp.replace(" ", "").encode()).hexdigest())
    CANDIDATES.add(hashlib.sha256(sp.lower().replace(" ", "").encode()).hexdigest())

print(f"Total candidatos de discurso: {len(CANDIDATES)}")

hits = []
for oname, oct_data in ORACLES.items():
    for c in CANDIDATES:
        b = c.encode('utf-8')
        for hname in ['md5', 'sha256']:
            pt, r = try_decrypt(oct_data, b, hname)
            if pt:
                hits.append((oname, c, hname, r, pt))
                print(f"\n🔥🔥🔥 ¡HIT EN {oname}! 🔥🔥🔥")
                print(f"  Clave: {c} | Hash: {hname} | Ratio: {r:.2f}")
                print(f"  Longitud texto limpio: {len(pt)} bytes")
                print(f"  Plaintext:\n{pt}\n")

if not hits:
    print("0 hits en este barrido sobre los candados gemelos de 80B.")
else:
    print(f"¡Total hits: {len(hits)}!")

