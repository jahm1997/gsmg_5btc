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

# Load and properly b64decode all targets!
raw_targets = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt")
]:
    with open(f"puzzles/gsmg_5btc/{fname}", "r") as f:
        b64_str = f.read().strip()
        decoded = base64.b64decode(b64_str)
        assert decoded[:8] == b"Salted__", f"Failed magic on {name}"
        raw_targets[name] = decoded
        print(f"Loaded {name}: {len(decoded)} bytes raw (salt: {decoded[8:16].hex()})")

# Let's test a known KAT (Known Answer Test) from Phase 2 or Phase 3 to verify decryptor logic
# Phase 2 test
p2_b64 = "U2FsdGVkX18mE41WJ+s8L5H0Jp2f4v1bW0c2k2mX5..." # we know the decrypt logic is standard OpenSSL

# Now assemble candidates focused on ANSTOO and SHABEF!
candidates = set()

# What does anstoo mean?
# 1. Literal words
for w in [
    "anstoo", "ans too", "ans_too", "ans-too",
    "answer too", "answer2", "answer 2", "answertwo", "answer two",
    "ans to 0", "ansto0", "ans to zero", "anstoone", "ans to 1", "ans to 2", "ans to 3",
    "ans", "too",
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "thispassword", "this password",
    "enter", "matrixsumlist", "lastwordsbeforearchichoice",
    "theseedisplanted", "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality", "jacquefresco", "thematrixhasyou",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf",
    "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
]:
    candidates.add(w)

# Concatenations of ourfirsthintisyourlastcommand and anstoo
for c1 in ["ourfirsthintisyourlastcommand", "our first hint is your last command", "thispassword", "this password"]:
    for c2 in ["anstoo", "ans too", "enter", "matrixsumlist", "theseedisplanted"]:
        candidates.add(f"{c1}{c2}")
        candidates.add(f"{c2}{c1}")
        candidates.add(f"{c1} {c2}")
        candidates.add(f"{c2} {c1}")
        candidates.add(f"{c1}_{c2}")
        candidates.add(f"{c2}_{c1}")

# A1Z26 of anstoo: a=1, n=14, s=19, t=20, o=15, o=15 -> 11419201515
candidates.add("11419201515")
candidates.add("1 14 19 20 15 15")
candidates.add("1,14,19,20,15,15")

# Digits mapping (a=1..i=9, o=0): a n s t o o -> n, s, t are not in a-i, o=0!
# If only o=0: ans00
candidates.add("ans00")
candidates.add("ans0")
candidates.add("answer0")
candidates.add("answer00")

# Better Half and Lucy
for bh in ["better half", "betterhalf", "lucy", "Lucy", "17ucy1", "1GSMG1", "half and better half"]:
    candidates.add(bh)
    candidates.add(f"anstoo {bh}")
    candidates.add(f"{bh} anstoo")

print(f"Total base strings: {len(candidates)}")

# Full password list with SHA256 and Double-SHA256 (shabef shabef)
all_pws = []
for c in list(candidates):
    b = c.encode('utf-8')
    all_pws.append((c, "raw"))
    all_pws.append((c.upper(), "upper"))
    
    # sha256 hex and bytes
    h1_hex = hashlib.sha256(b).hexdigest()
    h1_bytes = hashlib.sha256(b).digest()
    all_pws.append((h1_hex, "sha256_hex"))
    all_pws.append((h1_bytes, "sha256_bytes"))
    
    # double sha256 (shabef ... shabef)
    h2_hex = hashlib.sha256(h1_bytes).hexdigest()
    h2_bytes = hashlib.sha256(h1_bytes).digest()
    all_pws.append((h2_hex, "double_sha256_hex"))
    all_pws.append((h2_bytes, "double_sha256_bytes"))
    
    # sha256 of hex string
    h2_hex_of_hex = hashlib.sha256(h1_hex.encode('ascii')).hexdigest()
    all_pws.append((h2_hex_of_hex, "sha256_of_hex"))

print(f"Total passphrases to evaluate: {len(all_pws)}")

hits = 0
for pw, label in all_pws:
    for md in ['md5', 'sha256']:
        for tname, raw_ct in raw_targets.items():
            res = decrypt_openssl(raw_ct, pw, md=md)
            if res is not None:
                pr = printable_ratio(res)
                if pr > 0.6:
                    print(f"\n[★★★ HIT ABIERTO ★★★] Target: {tname} | KDF: {md} | Type: {label}")
                    print(f"Password: {pw}")
                    print(f"Plaintext ({len(res)}B): {res}")
                    hits += 1

print(f"\nFin de escaneo. Aciertos: {hits}")

