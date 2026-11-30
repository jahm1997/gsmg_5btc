import hashlib
from Crypto.Cipher import AES

def evp(passphrase_bytes, salt):
    key_iv = b''
    prev = b''
    while len(key_iv) < 48:
        prev = hashlib.md5(prev + passphrase_bytes + salt).digest()
        key_iv += prev
    return key_iv[:32], key_iv[32:48]

def decrypt_openssl(ciphertext, passphrase):
    if len(ciphertext) < 16 or ciphertext[:8] != b'Salted__':
        return None
    salt = ciphertext[8:16]
    ct = ciphertext[16:]
    if isinstance(passphrase, str):
        passphrase_bytes = passphrase.encode('utf-8')
    else:
        passphrase_bytes = passphrase
    key, iv = evp(passphrase_bytes, salt)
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

# Load ct_salphaseion.txt
with open("puzzles/gsmg_5btc/ct_salphaseion.txt", "rb") as f:
    ct_salph = f.read()

# Load targets
targets = {
    "salph_inner": ct_salph,
    "p32_trailing": open("puzzles/gsmg_5btc/ct_p32_trailing.txt", "rb").read(),
    "cosmic": open("puzzles/gsmg_5btc/ct_cosmic.txt", "rb").read()
}

# The building blocks
p0_ans = ["theseedisplanted", "gsmg.io/theseedisplanted", "the seed is planted"]
p1_ans = [
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75" # first hint sha256
]
p2_ans = [
    "causality",
    "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf"
]
p3_ans = [
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
]

soup_tokens = [
    "anstoo", "ans too", "ans_too", "ans-too", "ans2", "ans 2", "ans20", "ans 20", "ansto0", "ans to 0",
    "ourfirsthintisyourlastcommand", "our first hint is your last command",
    "thispassword", "this password", "enter", "matrixsumlist", "lastwordsbeforearchichoice"
]

# Generate candidate base strings
base_strings = set()
base_strings.update(soup_tokens)
base_strings.update(p0_ans)
base_strings.update(p1_ans)
base_strings.update(p2_ans)
base_strings.update(p3_ans)

# Combinations of anstoo with hints
for s in soup_tokens[:10]:
    for b in p0_ans + p1_ans + p2_ans + soup_tokens[10:]:
        base_strings.add(f"{s}{b}")
        base_strings.add(f"{b}{s}")
        base_strings.add(f"{s} {b}")
        base_strings.add(f"{b} {s}")

# OpenSSL command interpretations:
# "our first hint is your last command"
# Could the command be literally: "openssl enc -aes-256-cbc -d -a" or similar?
commands = [
    "openssl", "openssl enc", "openssl enc -aes-256-cbc -d", "openssl enc -aes-256-cbc -d -a",
    "openssl enc -d", "enc -aes-256-cbc -d", "enc -d"
]
for cmd in commands:
    base_strings.add(cmd)
    for a in ["anstoo", "ourfirsthintisyourlastcommand", "thispassword"]:
        base_strings.add(f"{cmd} {a}")
        base_strings.add(f"{a} {cmd}")

# Now build the full set of test keys:
# 1. Plain string
# 2. SHA256 hex
# 3. SHA256 raw bytes
# 4. Double SHA256 hex (shabef shabef)
# 5. Double SHA256 raw bytes
test_passphrases = []

for s in base_strings:
    b = s.encode('utf-8')
    test_passphrases.append((s, f"raw:{s[:30]}"))
    
    # SHA-256 hex & bytes
    h1 = hashlib.sha256(b).hexdigest()
    h1_bytes = hashlib.sha256(b).digest()
    test_passphrases.append((h1, f"sha256_hex:{s[:20]}"))
    test_passphrases.append((h1_bytes, f"sha256_bytes:{s[:20]}"))
    
    # Double SHA-256 (shabef ... shabef)
    h2 = hashlib.sha256(hashlib.sha256(b).digest()).hexdigest()
    h2_bytes = hashlib.sha256(hashlib.sha256(b).digest()).digest()
    test_passphrases.append((h2, f"sha256_sha256_hex:{s[:20]}"))
    test_passphrases.append((h2_bytes, f"sha256_sha256_bytes:{s[:20]}"))

    # SHA256 hex of SHA256 hex
    h2_hex_of_hex = hashlib.sha256(h1.encode('ascii')).hexdigest()
    test_passphrases.append((h2_hex_of_hex, f"sha256_hex_hex:{s[:20]}"))

print(f"Total passphrases to test: {len(test_passphrases)}")

hits = 0
for pw, label in test_passphrases:
    for tname, ct in targets.items():
        res = decrypt_openssl(ct, pw)
        if res is not None:
            pr = printable_ratio(res)
            if pr > 0.6:
                print(f"\n[!!! HIT !!!] Target: {tname} | Label: {label}")
                print(f"Password: {pw}")
                print(f"Plaintext: {res}")
                hits += 1

print(f"\nScan complete. Total hits: {hits}")

