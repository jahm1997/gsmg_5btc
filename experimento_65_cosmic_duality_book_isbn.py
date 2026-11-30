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

# Book data: Cosmic Duality (Time-Life Books, Mysteries of the Unknown, 1991)
book_tokens = [
    # ISBN-10
    "0809465167", "0-8094-6516-7",
    "0809465175", "0-8094-6517-5",
    
    # ISBN-13
    "9780809465163", "978-0809465163", "978-0-8094-6516-3",
    "9780809465170", "978-0809465170", "978-0-8094-6517-0",
    
    # Titles & Series
    "cosmic duality", "cosmicduality", "Cosmic Duality",
    "mysteries of the unknown", "mysteriesoftheunknown", "Mysteries of the Unknown",
    "time life books", "timelifebooks", "time-life books", "time life", "timelife",
    "jim hicks", "jimhicks", "Jim Hicks",
    "1991", "144",
    
    # Combinations
    "cosmic duality 1991", "cosmicduality1991",
    "cosmic duality 0809465167", "cosmicduality0809465167",
    "cosmic duality 9780809465163",
    "time life cosmic duality", "timelifecosmicduality"
]

print("--- TEST 1: Direct book tokens on all 4 targets ---")
hits = 0
for tok in book_tokens:
    variations = [
        tok, tok.lower(), tok.upper(),
        hashlib.sha256(tok.encode('utf-8')).hexdigest(),
        hashlib.sha256(hashlib.sha256(tok.encode('utf-8')).digest()).hexdigest()
    ]
    for v in variations:
        for md in ['md5', 'sha256']:
            for tname, raw_ct in targets.items():
                res = decrypt_openssl(raw_ct, v, md=md)
                if res is not None:
                    pr = printable_ratio(res)
                    if pr > 0.6:
                        print(f"\n[★★★ ¡CANDADO ABIERTO DIRECTO! ★★★] Target: {tname} | KDF: {md}")
                        print(f"Password: {v}")
                        print(f"Plaintext: {res}")
                        hits += 1

print(f"Test 1 completado. Hits: {hits}")

# Test 2: Cosmic Recipe using book tokens as yinyang
print("\n--- TEST 2: Cosmic Recipe with Book Tokens as yinyang ---")
yb_list = ["yellowblueprimes", "72331477179103127151167191", "233147127", "23571113171923"]
ml_list = ["610876654997879", "8108108736759668", "thegreatestvictoryisthatwhichrequiresnostruggle"]
lw_list = ["lastwordsbeforearchichoice", "theone", "ciaobella"]

cosmic_hits = 0
for yb, ml, lw, yy in itertools.product(yb_list, ml_list, lw_list, book_tokens):
    for combo in [yb + ml + lw + yy, yb + lw + ml + yy, yy + yb + ml + lw]:
        b = combo.encode('utf-8')
        c_vars = [
            combo,
            hashlib.sha256(b).hexdigest(),
            hashlib.sha256(hashlib.sha256(b).digest()).hexdigest()
        ]
        for cv in c_vars:
            for md in ['md5', 'sha256']:
                res = decrypt_openssl(targets["cosmic"], cv, md=md)
                if res is not None:
                    pr = printable_ratio(res)
                    if pr > 0.6:
                        print(f"\n[★★★ ¡COSMIC CANDADO ABIERTO! ★★★] KDF: {md}")
                        print(f"Password: {cv}")
                        print(f"Plaintext ({len(res)}B): {res[:300]}")
                        cosmic_hits += 1
                        break
        if cosmic_hits > 0:
            break
    if cosmic_hits > 0:
        break

print(f"Test 2 completado. Hits en Cosmic: {cosmic_hits}")

