import json, hashlib, base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# 1. 24 prime letters of dbbi
prime_24 = "bbbbbgaehgbhhfffccecebia"
url_24 = "gsmg.io/theseedisplanted"
mask_24 = "111101110011110110010010" # Blue=1, Yellow=0 en orden espiral

# Convert a..i to 1..9
M = {c: i+1 for i, c in enumerate("abcdefghi")}
nums_24 = [M[c] for c in prime_24]

print("Prime 24 letters:", prime_24)
print("Prime 24 numbers:", nums_24)
print("Sum of prime 24 numbers:", sum(nums_24))

# Filter prime_24 by mask_24 (Blue vs Yellow)
blue_chars = "".join(c for c, b in zip(prime_24, mask_24) if b == '1')
yellow_chars = "".join(c for c, b in zip(prime_24, mask_24) if b == '0')
print(f"Blue chars ({len(blue_chars)}): {blue_chars}")
print(f"Yellow chars ({len(yellow_chars)}): {yellow_chars}")

# Numbers sum
blue_sum = sum(M[c] for c in blue_chars)
yellow_sum = sum(M[c] for c in yellow_chars)
print(f"Blue sum: {blue_sum} | Yellow sum: {yellow_sum}")

# Test Beaufort between prime_24 and url_24
def beaufort(p, k):
    return "".join(chr(((ord(k[i]) - 97) - (ord(p[i]) - 97)) % 26 + 97) for i in range(len(p)))

def vigenere(p, k):
    return "".join(chr(((ord(p[i]) - 97) + (ord(k[i]) - 97)) % 26 + 97) for i in range(len(p)))

url_alpha = "".join(c for c in url_24 if 'a' <= c <= 'z') # 22 chars
p_alpha = prime_24[:len(url_alpha)]

b_res = beaufort(p_alpha, url_alpha)
v_res = vigenere(p_alpha, url_alpha)
print("Beaufort(p, url):", b_res)
print("Vigenere(p, url):", v_res)

# Targets
targets = {}
for fname, name in [("ct_salphaseion.txt", "salph_inner"), ("ct_p32_trailing.txt", "p32_trailing"), ("ct_cosmic.txt", "cosmic")]:
    raw = open(f"{BASE_DIR}/{fname}", "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    if b.startswith(b"Salted__"): targets[name] = (b[8:16], b[16:])

def evp(pw, salt, md="md5"):
    pw = pw.encode() if isinstance(pw, str) else pw
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt, kv = b"", b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

cands = [
    prime_24, blue_chars, yellow_chars,
    f"{blue_sum}{yellow_sum}", f"{yellow_sum}{blue_sum}",
    b_res, v_res,
    f"blue{blue_sum}yellow{yellow_sum}",
    f"yellow{yellow_sum}blue{blue_sum}",
]

hits = []
for c in cands:
    for h in [c, hashlib.sha256(c.encode()).hexdigest()]:
        for tname, (salt, ct) in targets.items():
            for md in ("md5", "sha256"):
                k, iv = evp(h, salt, md)
                dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                pt = dec.update(ct) + dec.finalize()
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad])*pad:
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126)
                    ratio = printable / len(clean) if clean else 0
                    if ratio > 0.6:
                        print(f"!!! HIT en {tname}! Ratio: {ratio:.1%} Desc: {c} [{md}]")
                        hits.append((tname, c, clean))

print(f"Total hits válidos: {len(hits)}")

