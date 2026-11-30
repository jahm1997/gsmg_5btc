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

# Load targets
targets = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt")
]:
    with open(f"puzzles/gsmg_5btc/{fname}", "r") as f:
        targets[name] = base64.b64decode(f.read().strip())

# Psychedelic lyrics and themes
psychedelic_keys = [
    # Lucy in the Sky with Diamonds
    "kaleidoscope eyes", "kaleidoscopeeyes", "kaleidoscope",
    "girl with kaleidoscope eyes", "the girl with kaleidoscope eyes",
    "tangerine trees", "tangerinetrees",
    "marmalade skies", "marmaladeskies",
    "cellophane flowers", "cellophaneflowers",
    "newspaper taxis", "newspapertaxis",
    "lucy in the sky with diamonds", "lucyintheskywithdiamonds",
    "lucy in the sky", "lucyinthesky",
    
    # White Rabbit (Jefferson Airplane)
    "feed your head", "feedyourhead",
    "remember what the dormouse said", "rememberwhatthedormousesaid",
    "dormouse", "the dormouse",
    "go ask alice", "goaskalice",
    "surrealistic pillow", "surrealisticpillow",
    "grace slick", "graceslick",
    "one pill makes you larger", "onepillmakesyoularger",
    
    # The Matrix / Cosmic Duality
    "purple pill", "purplepill", "the purple pill", "thepurplepill",
    "paarse pil", "paarsepil",
    "candy flipping", "candyflipping",
    "geestverruimend",
    
    # Couple / Romance
    "jorik and lucy", "jorikenlucy", "jorik & lucy",
    "jrk and lucy", "jrkenlucy", "jrk & lucy",
    "lucy and jorik", "lucyenjorik",
    "lucy and jrk", "lucyenjrk",
    "half and better half", "halfandbetterhalf",
    "the private keys belong to half and better half"
]

# Test 1: Direct on all targets
print("--- TEST 1: Direct phrases on all 4 targets ---")
hits = 0
for pk in psychedelic_keys:
    variations = [
        pk, pk.lower(), pk.upper(),
        hashlib.sha256(pk.encode('utf-8')).hexdigest(),
        hashlib.sha256(hashlib.sha256(pk.encode('utf-8')).digest()).hexdigest()
    ]
    for v in variations:
        for md in ['md5', 'sha256']:
            for tname, raw_ct in targets.items():
                res = decrypt_openssl(raw_ct, v, md=md)
                if res is not None:
                    pr = printable_ratio(res)
                    if pr > 0.6:
                        print(f"\n[★★★ HIT ABIERTO DIRECTO ★★★] Target: {tname} | KDF: {md}")
                        print(f"Password: {v}")
                        print(f"Plaintext: {res}")
                        hits += 1

print(f"Test 1 completado. Hits directos: {hits}")

# Test 2: Cosmic Recipe with psychedelic words as the 4th element (yinyang)
print("\n--- TEST 2: Cosmic Recipe con psychedelic words como yinyang ---")
yb_list = ["yellowblueprimes", "72331477179103127151167191", "233147127", "23571113171923"]
ml_list = ["610876654997879", "8108108736759668", "thegreatestvictoryisthatwhichrequiresnostruggle"]
lw_list = ["lastwordsbeforearchichoice", "theone", "ciaobella"]

cosmic_hits = 0
for yb, ml, lw, yy in itertools.product(yb_list, ml_list, lw_list, psychedelic_keys):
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

