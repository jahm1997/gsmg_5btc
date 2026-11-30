import base64
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

def openssl_kdf(password: bytes, salt: bytes, md="sha256", key_len=32, iv_len=16):
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

with open("puzzles/gsmg_5btc/ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

cand = "FUBCDORALETHINRZFFOIEXAXPB"
b_cand = cand.encode("utf-8")
h_sha = hashlib.sha256(b_cand).hexdigest()

passwords = [
    ("h_sha_lower", h_sha.lower().encode("ascii")),
    ("h_sha_upper", h_sha.upper().encode("ascii")),
    ("raw_sha", hashlib.sha256(b_cand).digest()),
    ("raw_cand", b_cand),
]

salt = ct_cosmic[8:16]
ciphertext = ct_cosmic[16:]

for name, pw in passwords:
    for md in ["sha256", "md5"]:
        key, iv = openssl_kdf(pw, salt, md=md)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        try:
            pt = decryptor.update(ciphertext) + decryptor.finalize()
            # Find longest run of ascii
            racha = 0
            max_racha = 0
            best_chunk = b""
            cur_chunk = b""
            for b in pt:
                if 32 <= b <= 126 or b in (9, 10, 13):
                    racha += 1
                    cur_chunk += bytes([b])
                    if racha > max_racha:
                        max_racha = racha
                        best_chunk = cur_chunk
                else:
                    racha = 0
                    cur_chunk = b""
            
            # Check padding
            pad_len = pt[-1]
            valid_pad = False
            if 1 <= pad_len <= 16:
                if pt[-pad_len:] == bytes([pad_len] * pad_len):
                    valid_pad = True
            
            print(f"[{name} / {md}] max_racha={max_racha} valid_pad={valid_pad}")
            if max_racha >= 20:
                print(f"   Best ASCII chunk: {best_chunk}")
                print(f"   First 64 bytes: {pt[:64]}")
                print(f"   Last 32 bytes: {pt[-32:]}")
        except Exception as e:
            print(f"[{name} / {md}] Error: {e}")
