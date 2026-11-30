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

candidates = set()

# Partner names related to Lucy / Dutch variants
names = [
    "lucy", "Lucy", "LUCY",
    "lucia", "Lucia", "LUCIA",
    "loes", "Loes", "LOES",
    "luus", "Luus", "LUUS",
    "luz", "Luz",
    "lucie", "Lucie",
    "7ucy", "17ucy", "17ucy1"
]

# Affection / couple terms
nouns = [
    "better half", "betterhalf", "my better half", "mybetterhalf", "the better half", "thebetterhalf",
    "wederhelft", "mijn wederhelft", "de wederhelft",
    "half and better half", "halfandbetterhalf",
    "half", "my half", "mijn helft",
    "cosmic duality", "duality", "cosmicduality",
    "yin yang", "yinyang", "ying yang", "yingyang",
    "love", "liefde", "couple", "together", "samen"
]

# Creators handle / name
creators = ["jrk", "bgrt", "jrk bgrt", "jrk_bgrt", "jrkbgrt", "sowut", "@sowut", "gsmg", "1gsmg1"]

for n in names:
    candidates.add(n)
    for w in nouns:
        candidates.add(f"{n} {w}")
        candidates.add(f"{w} {n}")
        candidates.add(f"{n}_{w}")
        candidates.add(f"{w}_{n}")
        candidates.add(f"{n}{w}")
        candidates.add(f"{w}{n}")
    for c in creators:
        candidates.add(f"{c} {n}")
        candidates.add(f"{n} {c}")
        candidates.add(f"{c}_{n}")
        candidates.add(f"{n}_{c}")
        candidates.add(f"{c}{n}")
        candidates.add(f"{n}{c}")
        candidates.add(f"{c} and {n}")
        candidates.add(f"{n} and {c}")
        candidates.add(f"{c} en {n}")
        candidates.add(f"{n} en {c}")
        candidates.add(f"{c}&{n}")
        candidates.add(f"{n}&{c}")

# What if combined with "the private keys belong to half and better half"?
candidates.add("lucy and jrk")
candidates.add("jrk and lucy")
candidates.add("jrk bgrt and lucy")
candidates.add("lucy and jrk bgrt")
candidates.add("jrk en lucy")
candidates.add("lucy en jrk")

# Add SHA256 hashes of all candidates
for c in list(candidates):
    candidates.add(hashlib.sha256(c.encode('utf-8')).hexdigest())

print(f"Total candidates to test: {len(candidates)}")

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

print(f"Finished. Total hits: {hits}")

