import base64, hashlib, os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
PW = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"

raw = open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb").read().strip()
blob = base64.b64decode(raw)
salt = blob[8:16]
ct = blob[16:]

def evp(pw, salt, klen=32, ivlen=16, md="md5"):
    pw = pw.encode() if isinstance(pw, str) else pw
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < klen + ivlen:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:klen], kv[klen:klen+ivlen]

for md in ("md5", "sha256"):
    key, iv = evp(PW, salt, 32, 16, md)
    d = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
    p = d.update(ct) + d.finalize()
    pad = p[-1]
    if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
        p = p[:-pad]
        print(f"Decrypted successfully with {md}!")
        print(p.decode("latin1", errors="ignore"))
        break

