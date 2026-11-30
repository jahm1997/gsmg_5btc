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

# 1. Neo passport expiry dates
dates = [
    "11sep2001", "11sep01", "11september2001", "11-sep-2001", "11-09-2001", "11/09/2001",
    "09-11-2001", "09/11/2001", "2001-09-11", "20010911", "11092001", "09112001",
    "11 sep 2001", "11 september 2001", "sep 11 2001", "september 11 2001",
    "11SEP2001", "11SEP01", "11SEPTEMBER2001", "11-SEP-2001",
    "2001-SEP-11", "2001SEP11"
]
for d in dates:
    candidates.add(d)
    candidates.add(f"neo{d}")
    candidates.add(f"passport{d}")
    candidates.add(f"neopassport{d}")

# 2. GSMG full name
candidates.add("globallysupportingmygeneration")
candidates.add("Globally supporting my generation")
candidates.add("Globally Supporting My Generation")
candidates.add("globally supporting my generation")
candidates.add("globally-supporting-my-generation")

# 3. Half and Better Half combinations
h_bh = [
    "half and better half",
    "half and the better half",
    "half and betterhalf",
    "halfandbetterhalf",
    "half/better half",
    "half & better half",
    "half&betterhalf",
    "halfbetterhalf",
    "better half",
    "betterhalf",
    "the better half",
    "thebetterhalf",
    "the private keys belong to half and better half",
    "theprivatekeysbelongtohalfandbetterhalf",
    "private keys belong to half and better half",
    "privatekeysbelongtohalfandbetterhalf",
    "my better half",
    "mybetterhalf"
]
candidates.update(h_bh)

# 4. Variations with Lucy and GSMG
for h in ["1GSMG1", "GSMG", "half"]:
    for b in ["17ucy1", "7ucy", "Lucy", "lucy", "betterhalf", "better half"]:
        candidates.add(f"{h}{b}")
        candidates.add(f"{b}{h}")
        candidates.add(f"{h} {b}")
        candidates.add(f"{b} {h}")
        candidates.add(f"{h} and {b}")
        candidates.add(f"{b} and {h}")
        candidates.add(f"{h}&{b}")

# 5. Rabbit hints: R=18 A=1 B=2 -> RABBIT = 18-1-2-2-9-20 -> 18122920 or 1812
rabbit_nums = [
    "1812", "1812bit", "21bit", "18122920", "18122920bit",
    "18 1 2 2 9 20", "18-1-2-2-9-20", "18,1,2,2,9,20",
    "rabbit1812", "1812rabbit"
]
candidates.update(rabbit_nums)

# Add uppercase and lowercased
for c in list(candidates):
    candidates.add(c.lower())
    candidates.add(c.upper())
    candidates.add(hashlib.sha256(c.encode('utf-8')).hexdigest())

print(f"Total candidate passwords: {len(candidates)}")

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

print(f"Finished. Total valid hits: {hits}")

