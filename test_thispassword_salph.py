import hashlib
import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_salphaseion.txt', 'rb') as f:
    raw_b64 = f.read().strip()
raw_bytes = base64.b64decode(raw_b64)
salt = raw_bytes[8:16]
ct = raw_bytes[16:]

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

def check(pwd):
    if not pwd: return False
    p = pwd.encode('utf-8') if isinstance(pwd, str) else pwd
    for kdf_name, fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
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
                    print(f"🎉 HIT! {kdf_name} | Key: '{pwd}' | Text: {clean}")
                    return True
        except Exception:
            pass
    return False

cands = [
    "thispassword", "this password", "ThisPassword", "THISPASSWORD",
    "enter thispassword", "enter this password", "enter_thispassword",
    "thispassword enter", "this password enter",
    "enter\nthispassword", "thispassword\nentre",
    "shabef thispassword", "shabefthispassword",
    "shabef(thispassword)", "sha256(thispassword)",
    "thispassword anstoo", "thispasswordanstoo",
    "our first hint is your last command thispassword",
    "thispassword our first hint is your last command",
    "lastwordsbeforearchichoice",
    "matrixsumlist",
    "matrixsumlist thispassword",
    "thispassword matrixsumlist",
    "yellowblueprimes thispassword",
    "thispassword yellowblueprimes",
    "salvation", "Salvation", "salphaseion", "SalPhaseIon"
]

print(f"Probando {len(cands)} variantes...")
hits = 0
for c in cands:
    if check(c): hits += 1
    # also sha256
    if isinstance(c, str):
        h = hashlib.sha256(c.encode('utf-8')).hexdigest()
        if check(h): hits += 1
        if check(hashlib.sha256(c.encode('utf-8')).digest()): hits += 1

print(f"Total hits: {hits}")

