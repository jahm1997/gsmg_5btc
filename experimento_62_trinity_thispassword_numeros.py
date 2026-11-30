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

candidates = set()

# 1. Decimal strings of lastwords and thispassword
dec_lastwords = "174161018595377387932283725836301293648834223172419022725145445"
dec_thispass = "36026487402470099740341006948"
candidates.add(dec_lastwords)
candidates.add(dec_thispass)
candidates.add(dec_lastwords + dec_thispass)
candidates.add(dec_thispass + dec_lastwords)
candidates.add(f"{dec_lastwords} {dec_thispass}")

# 2. Raw letter strings in the soup
raw_lastwords = "agdafaoaheiecggchgicbbhcgbehcfoabicfdhhcdbbcagbdaiobbgbeadedde"
raw_thispass = "cfobfdhgdobdgooigdocdaofidh"
candidates.add(raw_lastwords)
candidates.add(raw_thispass)
candidates.add(raw_lastwords + raw_thispass)
candidates.add(raw_thispass + raw_lastwords)

# 3. Enter combinations
for base in ["thispassword", dec_thispass, raw_thispass, "lastwordsbeforearchichoice", "theone", "yinyang"]:
    candidates.add(f"{base}enter")
    candidates.add(f"enter{base}")
    candidates.add(f"{base} enter")
    candidates.add(f"enter {base}")
    candidates.add(f"{base}\n")
    candidates.add(f"{base}\r\n")

# 4. Matrix & Rabbit & Lucy & Trinity themes
matrix_terms = [
    "trinity", "Trinity", "TRINITY",
    "follow the white rabbit", "followthewhiterabbit", "Follow the white rabbit",
    "follow the white rabbit.", "follow the rabbit", "followtherabbit",
    "white rabbit", "whiterabbit", "the white rabbit", "thewhiterabbit",
    "the rabbit", "therabbit",
    "lucy and the rabbit", "lucy and the white rabbit",
    "lucy rabbit", "lucy_rabbit", "rabbit lucy",
    "dujour", "Dujour", "knock knock", "knockknock",
    "the matrix has you", "thematrixhasyou", "The Matrix has you",
    "wake up neo", "wakeupneo", "Wake up, Neo", "wake up you", "wakeupyou",
    "choice is an illusion", "choiceisanillusion",
    "the problem is choice", "theproblemischoice",
    "one for one four for one", "oneforonefourforone"
]
candidates.update(matrix_terms)

# Add hex strings
hex_lastwords = "6c617374776f7264736265666f7265617263686963686f696365"
hex_thispass = "7468697370617373776f7264"
candidates.add(hex_lastwords)
candidates.add(hex_thispass)
candidates.add(hex_lastwords + hex_thispass)
candidates.add(hex_thispass + hex_lastwords)

print(f"Total candidate phrases: {len(candidates)}")

# Generate full list: raw, uppercase, sha256_hex, sha256_raw, double_sha256
full_tests = []
for c in list(candidates):
    b = c.encode('utf-8')
    full_tests.append((c, "raw"))
    full_tests.append((c.upper(), "upper"))
    
    h1 = hashlib.sha256(b).hexdigest()
    h1_raw = hashlib.sha256(b).digest()
    full_tests.append((h1, "sha256_hex"))
    full_tests.append((h1_raw, "sha256_raw"))
    
    h2 = hashlib.sha256(h1_raw).hexdigest()
    h2_raw = hashlib.sha256(h1_raw).digest()
    full_tests.append((h2, "double_sha256_hex"))
    full_tests.append((h2_raw, "double_sha256_raw"))

print(f"Total passphrases to evaluate: {len(full_tests)}")

hits = 0
for pw, label in full_tests:
    for md in ['md5', 'sha256']:
        for tname, raw_ct in targets.items():
            res = decrypt_openssl(raw_ct, pw, md=md)
            if res is not None:
                pr = printable_ratio(res)
                if pr > 0.6:
                    print(f"\n[★★★ HIT ABIERTO ★★★] Target: {tname} | KDF: {md} | Type: {label}")
                    print(f"Password: {pw}")
                    print(f"Plaintext ({len(res)}B): {res}")
                    hits += 1

print(f"\nFin de la prueba. Aciertos: {hits}")

