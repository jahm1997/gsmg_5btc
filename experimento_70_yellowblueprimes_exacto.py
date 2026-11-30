import base64
import hashlib
import itertools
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

# Targets
targets = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt")
]:
    with open(f"puzzles/gsmg_5btc/{fname}", "r") as f:
        targets[name] = base64.b64decode(f.read().strip())

# The 11 primes of 8k+7:
# 7, 23, 31, 47, 71, 79, 103, 127, 151, 167, 191
# Colors: B B B Y B B B Y B B Y
yb_forms = [
    # Color strings
    "BBBYBBBYBBY", "bbbybbbybby",
    "YYYBYYYBYYB", "yyybyyybyyb",
    # Binary strings
    "11101110110", "00010001001",
    # Hex forms
    "776", "0x776", "0x0776", "89", "0x89", "0x089",
    # Prime numbers concatenation
    "72331477179103127151167191",
    "7,23,31,47,71,79,103,127,151,167,191",
    "7 23 31 47 71 79 103 127 151 167 191",
    # Just the 3 yellow primes: 47, 127, 191
    "47127191",
    # Just the 8 blue primes: 7, 23, 31, 71, 79, 103, 151, 167
    "723317179103151167",
    # Both: blue then yellow or yellow then blue
    "72331717910315116747127191",
    "47127191723317179103151167",
]

# Matrix sum list
ml = ["6108766549978798108108736759668", "610876654997879", "8108108736759668"]
# Last words
lw = ["lastwordsbeforearchichoice", "theone", "ciaobella", "ciaobellao"]
# YinYang forms (including Lucy, better half, purple pill)
yy = ["yinyang", "lucy", "Lucy", "betterhalf", "better half", "purplepill", "purple", "17ucy1"]

print(f"Total yellowblueprimes forms: {len(yb_forms)}")

hits = 0
# Test against Cosmic with the recipe
for yb_val, ml_val, lw_val, yy_val in itertools.product(yb_forms, ml, lw, yy):
    for combo in [yb_val + ml_val + lw_val + yy_val, yb_val + lw_val + ml_val + yy_val]:
        b = combo.encode('utf-8')
        for v in [combo, hashlib.sha256(b).hexdigest(), hashlib.sha256(hashlib.sha256(b).digest()).hexdigest()]:
            for md in ['md5', 'sha256']:
                res = decrypt_openssl(targets["cosmic"], v, md=md)
                if res is not None:
                    pr = printable_ratio(res)
                    if pr > 0.6:
                        print(f"\n[★★★ ¡CANDADO COSMIC ABIERTO! ★★★] KDF: {md}")
                        print(f"Password: {v}")
                        print(f"Plaintext: {res[:400]}")
                        hits += 1
                        break
            if hits > 0: break
        if hits > 0: break
    if hits > 0: break

# Also test yb_forms directly on salph_inner
for yb_val in yb_forms:
    for v in [yb_val, hashlib.sha256(yb_val.encode()).hexdigest()]:
        for md in ['md5', 'sha256']:
            res = decrypt_openssl(targets["salph_inner"], v, md=md)
            if res is not None:
                pr = printable_ratio(res)
                if pr > 0.6:
                    print(f"\n[★★★ ¡SALPH INNER ABIERTO! ★★★] KDF: {md} | Pw: {v}")
                    print(f"Plaintext: {res}")
                    hits += 1

print(f"Total aciertos: {hits}")

