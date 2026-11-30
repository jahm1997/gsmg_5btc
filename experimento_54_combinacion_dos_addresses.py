import sys
import hashlib
from Crypto.Cipher import AES

def decrypt_openssl(ciphertext, passphrase):
    if len(ciphertext) < 16 or ciphertext[:8] != b'Salted__':
        return None
    salt = ciphertext[8:16]
    ct = ciphertext[16:]
    passphrase_bytes = passphrase.encode('utf-8')
    key_iv = b''
    prev = b''
    while len(key_iv) < 48:
        prev = hashlib.md5(prev + passphrase_bytes + salt).digest()
        key_iv += prev
    key = key_iv[:32]
    iv = key_iv[32:48]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    pt = cipher.decrypt(ct)
    pad = pt[-1]
    if 1 <= pad <= 16:
        if pt[-pad:] == bytes([pad]) * pad:
            return pt[:-pad]
    return None

def printable_ratio(b):
    if not b:
        return 0.0
    return sum(1 for c in b if 32 <= c <= 126 or c in (9, 10, 13)) / len(b)

addr1 = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
addr2 = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"

# Load targets
targets = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt")
]:
    with open(f"puzzles/gsmg_5btc/{fname}", "rb") as f:
        targets[name] = f.read()

# Build candidate passwords from the combination of the two addresses
candidates = set()

# 1. Simple concatenations and variations
candidates.add(addr1 + addr2)
candidates.add(addr2 + addr1)
for sep in ["", " ", "-", "_", "+", "&", "/", ":", ",", "|", " and ", " & "]:
    candidates.add(f"{addr1}{sep}{addr2}")
    candidates.add(f"{addr2}{sep}{addr1}")

# 2. Interleaving characters
interleave1 = "".join(a + b for a, b in zip(addr1, addr2))
interleave2 = "".join(b + a for a, b in zip(addr1, addr2))
candidates.add(interleave1)
candidates.add(interleave2)

# 3. Vanity prefixes / suffixes
p1 = "1GSMG1"
p2 = "17ucy1"
candidates.add(p1 + p2)
candidates.add(p2 + p1)
candidates.add(f"{p1} {p2}")
candidates.add(f"{p2} {p1}")
candidates.add("GSMG7ucy")
candidates.add("7ucyGSMG")
candidates.add("GSMGLucy")
candidates.add("LucyGSMG")
candidates.add("GSMG Lucy")
candidates.add("Lucy GSMG")
candidates.add("GSMG and Lucy")
candidates.add("Lucy and GSMG")

# 4. Tails without the prefix 1GSMG1 / 17ucy1
t1 = addr1[6:]  # JC9wtdSwfwApgj2xcmJPAwx7prBe
t2 = addr2[6:]  # K9ZUAaoY6JVtM932W9jUp5LXfyHa
candidates.add(t1 + t2)
candidates.add(t2 + t1)
candidates.add(f"{t1}{t2}")
interleave_tails1 = "".join(a + b for a, b in zip(t1, t2))
interleave_tails2 = "".join(b + a for a, b in zip(t1, t2))
candidates.add(interleave_tails1)
candidates.add(interleave_tails2)

# 5. Base58 letter operations
b58_alpha = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
b58_idx1 = [b58_alpha.index(c) for c in addr1]
b58_idx2 = [b58_alpha.index(c) for c in addr2]

# Add mod 58
add58 = "".join(b58_alpha[(i1 + i2) % 58] for i1, i2 in zip(b58_idx1, b58_idx2))
sub58 = "".join(b58_alpha[(i1 - i2) % 58] for i1, i2 in zip(b58_idx1, b58_idx2))
sub58_rev = "".join(b58_alpha[(i2 - i1) % 58] for i1, i2 in zip(b58_idx1, b58_idx2))
candidates.add(add58)
candidates.add(sub58)
candidates.add(sub58_rev)

# 6. Raw Base58 bytes and Hash160 combinations
import base58
raw1 = base58.b58decode(addr1)
raw2 = base58.b58decode(addr2)
h160_1 = raw1[1:21]
h160_2 = raw2[1:21]

xor_h160 = bytes([a ^ b for a, b in zip(h160_1, h160_2)])
add_h160 = bytes([(a + b) % 256 for a, b in zip(h160_1, h160_2)])
sub_h160 = bytes([(a - b) % 256 for a, b in zip(h160_1, h160_2)])

candidates.add(xor_h160.hex())
candidates.add(add_h160.hex())
candidates.add(sub_h160.hex())

# Combinations with yinyang / duality words
for w in ["yinyang", "yin yang", "duality", "cosmic duality", "half and better half", "better half", "lucy", "rabbit", "konijn"]:
    candidates.add(f"{w} {addr1}")
    candidates.add(f"{w} {addr2}")
    candidates.add(f"{addr1} {w}")
    candidates.add(f"{addr2} {w}")
    candidates.add(f"{p1} {w}")
    candidates.add(f"{p2} {w}")
    candidates.add(f"{w} {p1}")
    candidates.add(f"{w} {p2}")

# Hashes of combinations
for c in list(candidates):
    candidates.add(hashlib.sha256(c.encode('utf-8')).hexdigest())
    candidates.add(hashlib.md5(c.encode('utf-8')).hexdigest())

print(f"Total candidate passwords to test: {len(candidates)}")

hits = 0
for cand in candidates:
    for tname, ct in targets.items():
        res = decrypt_openssl(ct, cand)
        if res is not None:
            pr = printable_ratio(res)
            if pr > 0.6:
                print(f"[!] HIT on {tname} with password: {cand}")
                print(f"    Plaintext: {res}")
                hits += 1
            else:
                # Padding valid but binary
                pass

print(f"Total valid readable decryptions: {hits}")

