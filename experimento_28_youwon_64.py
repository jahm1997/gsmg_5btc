"""
Experimento 28: Pruebas con el tail de 64 caracteres de YOUWON y la relacion con salph_inner
"""
import base64
import hashlib
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
incase = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

# Diff mod 26: (dbbi - incase)
tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
head_21 = "VOZIJBDTIQBRGVEOMZNBC"
full_diff = head_21 + "YOUWON" + tail_64

# Tambien suma mod 26: (dbbi + incase)
plus_mod26 = "".join(chr(ord('A') + ((ord(c_d)-ord('a')) + (ord(c_i)-ord('A'))) % 26) for c_d, c_i in zip(dbbi, incase))
# Y (incase - dbbi) mod 26
rev_diff = "".join(chr(ord('A') + ((ord(c_i)-ord('A')) - (ord(c_d)-ord('a'))) % 26) for c_d, c_i in zip(dbbi, incase))

# Cargar los 4 oraculos
def load_blob(filename: str):
    b64 = "".join((BASE_DIR / filename).read_text(encoding="utf-8").split())
    raw = base64.b64decode(b64)
    return raw[8:16], raw[16:]

SALPH_SALT, SALPH_CT = load_blob("ct_salphaseion.txt")
P32_SALT, P32_CT     = load_blob("ct_p32_trailing.txt")
COS_SALT, COS_CT     = load_blob("ct_cosmic.txt")

def evp_sha256(pw: bytes, salt: bytes):
    d1 = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d1 + pw + salt).digest()
    return d1, d2[:16]

def evp_md5(pw: bytes, salt: bytes):
    d1 = hashlib.md5(pw + salt).digest()
    d2 = hashlib.md5(d1 + pw + salt).digest()
    d3 = hashlib.md5(d2 + pw + salt).digest()
    return d1 + d2, d3

def check_dec(key: bytes, iv: bytes, ct: bytes) -> bytes | None:
    dec = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
    last = dec.update(ct[-32:]) + dec.finalize()
    pad = last[-1]
    if not (1 <= pad <= 16) or last[-pad:] != bytes([pad]) * pad:
        return None
    full = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
    pt = (full.update(ct) + full.finalize())[:-pad]
    if not pt:
        return None
    pr = sum(1 for b in pt if 32 <= b <= 126 or b in (9, 10, 13)) / len(pt)
    if pr >= 0.80 or b"Salted__" in pt:
        return pt
    return None

cands = [
    tail_64, tail_64.lower(),
    head_21, head_21.lower(),
    full_diff, full_diff.lower(),
    "YOUWON", "youwon",
    plus_mod26, plus_mod26.lower(),
    rev_diff, rev_diff.lower(),
    # Y si la cola de 64 caracteres se mapea a base64 o hex?
]

print(f"Probando {len(cands)} candidatos derivados de YOUWON / INCASE...")

hits = 0
for cand in cands:
    pw = cand.encode()
    h1 = hashlib.sha256(pw).hexdigest().encode()
    h2 = hashlib.sha256(h1).hexdigest().encode()
    for p in (pw, h1, h2):
        for name, salt, ct in [("SALPH", SALPH_SALT, SALPH_CT), ("P32", P32_SALT, P32_CT), ("COSMIC", COS_SALT, COS_CT)]:
            for kdf in (evp_sha256, evp_md5):
                k, iv = kdf(p, salt)
                res = check_dec(k, iv, ct)
                if res:
                    hits += 1
                    print(f"[¡¡¡HIT EN {name}!!!] ({cand[:20]}): {res}")

print(f"Fin Experimento 28. Hits: {hits}")

