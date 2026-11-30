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

# Dutch surnames for Jrk Bgrt and Lucy
surnames = [
    # Bgrt expansions
    "Bogaert", "bogaert", "Bogaart", "bogaart", "Bogart", "bogart", "Bogaerts", "bogaerts",
    "Boomgaert", "boomgaert", "Boomgaard", "boomgaard", "Borger", "borger",
    # Rabbit surnames (Dutch)
    "de Haas", "de haas", "deHaas", "dehaas", "Haas", "haas", "Haasnoot", "haasnoot",
    "Konijn", "konijn", "Konijnenburg", "konijnenburg", "Konings", "konings",
    "Vermeer", "vermeer", "de Jong", "dejong"
]

first_names = ["Lucy", "lucy", "Lucie", "lucie", "Lucia", "lucia", "Loes", "loes", "Luus", "luus"]

candidates = set()

for fn in first_names:
    for sn in surnames:
        candidates.add(f"{fn} {sn}")
        candidates.add(f"{fn}{sn}")
        candidates.add(f"{fn}_{sn}")
        candidates.add(f"{fn}-{sn}")
        candidates.add(f"{fn.lower()}{sn.lower()}")
        candidates.add(f"{fn.lower()} {sn.lower()}")

# Hex meanings of FAED and FEFEFE
hex_words = [
    "faed", "FAED", "0xfaed", "0xFAED", "64237",
    "fefefe", "FEFEFE", "#fefefe", "#FEFEFE", "0xfefefe", "0xFEFEFE",
    "fefefe faed", "faed fefefe", "faed_fefefe", "fefefe_faed",
    "faed lucy", "lucy faed", "faed_lucy", "lucy_faed",
    "fefefe lucy", "lucy fefefe", "fefefe_lucy", "lucy_fefefe",
    "difcidb", "difc", "difcidb lucy", "lucy difcidb"
]
candidates.update(hex_words)

# Dates of the puzzle:
# Phase 0 launched: 2019-04-20
# Bitcoin Genesis: 2009-01-03
# Halving 1: 2020-05-11
dates = [
    "20042019", "20-04-2019", "20190420", "2019-04-20", "200419", "20-04-19",
    "11052020", "11-05-2020", "20200511", "2020-05-11", "110520", "11-05-20",
    "03012009", "03-01-2009", "20090103", "2009-01-03"
]

for d in dates:
    candidates.add(d)
    for fn in ["lucy", "Lucy"]:
        candidates.add(f"{fn}{d}")
        candidates.add(f"{fn} {d}")
        candidates.add(f"{fn}_{d}")
        candidates.add(f"{d}{fn}")
        candidates.add(f"{d} {fn}")

print(f"Total candidate phrases: {len(candidates)}")

full_list = []
for c in list(candidates):
    b = c.encode('utf-8')
    full_list.append((c, "raw"))
    full_list.append((c.upper(), "upper"))
    
    h1 = hashlib.sha256(b).hexdigest()
    h1_raw = hashlib.sha256(b).digest()
    full_list.append((h1, "sha256_hex"))
    full_list.append((h1_raw, "sha256_raw"))
    
    h2 = hashlib.sha256(h1_raw).hexdigest()
    h2_raw = hashlib.sha256(h1_raw).digest()
    full_list.append((h2, "double_sha256_hex"))
    full_list.append((h2_raw, "double_sha256_raw"))

print(f"Total passphrases to evaluate: {len(full_list)}")

hits = 0
for pw, label in full_list:
    for md in ['md5', 'sha256']:
        for tname, raw_ct in targets.items():
            res = decrypt_openssl(raw_ct, pw, md=md)
            if res is not None:
                pr = printable_ratio(res)
                if pr > 0.6:
                    print(f"\n[★★★ ¡CANDADO ABIERTO! ★★★] Target: {tname} | KDF: {md} | Type: {label}")
                    print(f"Password: {pw}")
                    print(f"Plaintext ({len(res)}B): {res[:300]}")
                    hits += 1

print(f"\nFin de la prueba. Aciertos: {hits}")

