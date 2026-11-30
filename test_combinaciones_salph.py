import base64
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

comb_b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
comb_bytes = base64.b64decode(comb_b64)
salt = comb_bytes[8:16]
ct = comb_bytes[16:]

def evp_bytes_to_key(password: bytes, salt: bytes, hash_func=hashlib.sha256, key_len=32, iv_len=16):
    d, d_i = b'', b''
    while len(d) < (key_len + iv_len):
        d_i = hash_func(d_i + password + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Combinations of thispassword, enter, shabef, commands
components = [
    "thispassword",
    "enter",
    "our first hint is your last command",
    "four first hint is your last command",
    "shabef",
    "anstoo",
    "HASHTHETEXT",
    "theseedisplanted",
    "fefefe",
    "FEFEFE",
    "point to yin",
    "POINT TO YIN",
    "bit here reverse",
    "BIT HERE REVERSE",
    "ciaobellao",
    "matrixsumlist",
    "6108766549978798108108736759668",
    "765",
    "4582",
    "8245",
    "2669",
    "6926",
    "210555",
    "555210"
]

candidates = set()

# 1. Singles
for c in components:
    candidates.add(c)
    candidates.add(c + "\n")

# 2. Pairs: A + B, A + " " + B, A + "\n" + B, A + ":" + B
for a in ["thispassword", "shabef", "our first hint is your last command"]:
    for b in components:
        if a != b:
            candidates.add(f"{a}{b}")
            candidates.add(f"{a} {b}")
            candidates.add(f"{a}\n{b}")
            candidates.add(f"{a}:{b}")
            candidates.add(f"{b}{a}")
            candidates.add(f"{b} {a}")
            candidates.add(f"{b}\n{a}")

# 3. Triples: thispassword + enter + X
for x in components:
    candidates.add(f"thispassword\n{x}")
    candidates.add(f"thispassword {x}")
    candidates.add(f"{x}\nenter")
    candidates.add(f"thispassword\nenter\n{x}")

print(f"Total candidates to test: {len(candidates)}")

hits = []
for cand in candidates:
    for pwd_bytes in [
        cand.encode('utf-8'),
        hashlib.sha256(cand.encode('utf-8')).digest(),
        hashlib.sha256(cand.encode('utf-8')).hexdigest().encode('utf-8')
    ]:
        for hfunc in [hashlib.sha256, hashlib.md5]:
            key, iv = evp_bytes_to_key(pwd_bytes, salt, hfunc)
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
            dec = cipher.decryptor()
            try:
                pt = dec.update(ct) + dec.finalize()
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.65:
                        hits.append((cand, hfunc.__name__, clean, ratio))
            except Exception:
                pass

print(f"Hits found: {len(hits)}")
for cand, hname, clean, ratio in hits:
    print(f"PWD: {cand[:40]} | KDF: {hname} | Ratio: {ratio:.2f}")
    print(f"   PT: {clean}")

