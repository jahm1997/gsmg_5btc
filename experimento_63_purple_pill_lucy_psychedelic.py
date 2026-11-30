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

phrases = [
    # The Purple Pill (Cosmic Duality combining Red and Blue)
    "purple pill", "purplepill", "the purple pill", "thepurplepill",
    "purple", "Purple", "PURPLE",
    "paarse pil", "paarsepil", "de paarse pil", # Dutch
    
    # Psychedelics / Lucy
    "lucy in the sky with diamonds", "lucyintheskywithdiamonds",
    "Lucy in the Sky with Diamonds", "Lucy in the sky with diamonds",
    "lucy in the sky", "lucyinthesky",
    "lsd", "LSD", "candy flipping", "candyflipping", "Candy flipping",
    "geestverruimend",
    
    # Jefferson Airplane / White Rabbit
    "white rabbit", "whiterabbit", "White Rabbit", "WhiteRabbit",
    "feed your head", "feedyourhead", "Feed your head", "Feed Your Head",
    "go ask alice", "goaskalice", "Go ask Alice",
    "when she's ten feet tall", "whenshestenfeettall",
    "surrealistic pillow", "surrealisticpillow",
    "grace slick", "graceslick",
    
    # Red and Blue combinations
    "red pill blue pill", "redpillbluepill",
    "red and blue", "redandblue",
    "red blue", "redblue",
    "yellow and blue", "yellowblue",
    
    # Lucy and Rabbit together
    "lucy and the white rabbit", "lucy and white rabbit",
    "lucy and the rabbit", "lucy white rabbit",
    "lucy and rabbit", "lucy rabbit",
    "lucy konijn", "lucy en het witte konijn",
    "rabbit and lucy", "whiterabbit and lucy",
    
    # Cosmic Duality
    "cosmic duality", "cosmicduality",
    "the cosmic duality", "thecosmicduality",
    "duality", "Duality"
]

candidates = set(phrases)

# Also test combinations with previous phase answers
for p in ["purplepill", "lucyintheskywithdiamonds", "whiterabbit", "feedyourhead", "candyflipping"]:
    candidates.add(f"thematrixhasyou{p}")
    candidates.add(f"theone{p}")
    candidates.add(f"yinyang{p}")
    candidates.add(f"{p}yinyang")

print(f"Total candidate phrases: {len(candidates)}")

tests = []
for c in list(candidates):
    b = c.encode('utf-8')
    tests.append((c, "raw"))
    tests.append((c.upper(), "upper"))
    
    h1 = hashlib.sha256(b).hexdigest()
    h1_raw = hashlib.sha256(b).digest()
    tests.append((h1, "sha256_hex"))
    tests.append((h1_raw, "sha256_raw"))
    
    h2 = hashlib.sha256(h1_raw).hexdigest()
    h2_raw = hashlib.sha256(h1_raw).digest()
    tests.append((h2, "double_sha256_hex"))
    tests.append((h2_raw, "double_sha256_raw"))

print(f"Total passphrases to evaluate: {len(tests)}")

hits = 0
for pw, label in tests:
    for md in ['md5', 'sha256']:
        for tname, raw_ct in targets.items():
            res = decrypt_openssl(raw_ct, pw, md=md)
            if res is not None:
                pr = printable_ratio(res)
                if pr > 0.6:
                    print(f"\n[★★★ ¡CANDADO ABIERTO! ★★★] Target: {tname} | KDF: {md} | Type: {label}")
                    print(f"Password: {pw}")
                    print(f"Plaintext ({len(res)}B): {res}")
                    hits += 1

print(f"\nFin de la prueba. Aciertos: {hits}")

