import base64
import hashlib
from Crypto.Cipher import AES

def evp(passphrase_bytes, salt, md='md5'):
    key_iv = b''
    prev = b''
    while len(key_iv) < 48:
        prev = hashlib.new(md, prev + passphrase_bytes + salt).digest()
        key_iv += prev
    return key_iv[:32], key_iv[32:48]

def decrypt_openssl(raw_ct, passphrase, md='md5'):
    if len(raw_ct) < 16 or raw_ct[:8] != b'Salted__':
        return None
    salt = raw_ct[8:16]
    ct = raw_ct[16:]
    if isinstance(passphrase, str):
        passphrase_bytes = passphrase.encode('utf-8')
    else:
        passphrase_bytes = passphrase
    key, iv = evp(passphrase_bytes, salt, md)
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

# Load properly base64-decoded targets
targets = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt")
]:
    with open(f"puzzles/gsmg_5btc/{fname}", "r") as f:
        targets[name] = base64.b64decode(f.read().strip())

# Linguistic Hypotheses for ANSTOO:

# Hypothesis 1: Dutch "aanstoot" (stumbling block) / biblical theme of Salvation
dutch_hypotheses = [
    "aanstoot", "aanstootnemen", "steendesaanstoots", "steen des aanstoots",
    "rots der ergernis", "rotsderergernis", "struikelblok", "salvation",
    "verlossing", "wedergeboorte", "genade"
]

# Hypothesis 2: "ans to 0" (Answer to Phase 0)
# Phase 0 answer: theseedisplanted
p0_hypotheses = [
    "theseedisplanted",
    "the seed is planted",
    "gsmg.io/theseedisplanted",
    "theseedisplanted enter",
    "enter theseedisplanted",
    "theseedisplantedenter",
    "entertheseedisplanted"
]

# Hypothesis 3: "ans too" = Answer 2 (causality) or Answer also
p2_hypotheses = [
    "causality",
    "causality enter",
    "causalityenter",
    "entercausality",
    "causality theseedisplanted",
    "theseedisplanted causality"
]

# Hypothesis 4: "our first hint is your last command" + "ans too"
# If "our first hint is your last command" tells you to apply the command from hint 1 to answer 2 (or answer to 0):
combo_hypotheses = [
    # Command was openssl enc -aes-256-cbc -d -a ...
    "openssl",
    "sha256 theseedisplanted",
    "sha256 causality",
    "sha256(theseedisplanted)",
    "sha256(causality)",
    "sha256(theflowerblossomsthroughwhatseemstobeaconcretesurface)",
    # Combined with enter
    "ourfirsthintisyourlastcommandanstoo",
    "ourfirsthintisyourlastcommand anstoo",
    "our first hint is your last command anstoo",
    "our first hint is your last command ans too",
    "anstoo ourfirsthintisyourlastcommand",
    "anstoo our first hint is your last command"
]

# Hypothesis 5: "anstoo" as an anagram or Caesar cipher
# Shift anstoo by 1..25
caesar_anstoo = []
for shift in range(1, 26):
    shifted = "".join(chr((ord(c) - 97 + shift) % 26 + 97) for c in "anstoo")
    caesar_anstoo.append(shifted)

all_words = dutch_hypotheses + p0_hypotheses + p2_hypotheses + combo_hypotheses + caesar_anstoo

print(f"Total hypothesis words: {len(all_words)}")

# Test plain, uppercase, sha256 hex, sha256 raw bytes, double sha256 (shabef shabef)
tests = []
for w in all_words:
    tests.append((w, "raw"))
    tests.append((w.upper(), "upper"))
    b = w.encode('utf-8')
    h1 = hashlib.sha256(b).hexdigest()
    h1_raw = hashlib.sha256(b).digest()
    tests.append((h1, "sha256_hex"))
    tests.append((h1_raw, "sha256_raw"))
    h2 = hashlib.sha256(h1_raw).hexdigest()
    h2_raw = hashlib.sha256(h1_raw).digest()
    tests.append((h2, "double_sha256_hex"))
    tests.append((h2_raw, "double_sha256_raw"))

print(f"Total passphrases to check: {len(tests)}")

hits = 0
for pw, label in tests:
    for md in ['md5', 'sha256']:
        for tname, raw_ct in targets.items():
            res = decrypt_openssl(raw_ct, pw, md=md)
            if res is not None:
                pr = printable_ratio(res)
                if pr > 0.6:
                    print(f"\n[★★★ HIT ENCONTRADO ★★★] Target: {tname} | KDF: {md} | Type: {label}")
                    print(f"Password: {pw}")
                    print(f"Plaintext ({len(res)}B): {res}")
                    hits += 1

print(f"\nFin de la prueba. Total aciertos: {hits}")

