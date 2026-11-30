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

# Duck-Rabbit Illusion vocabulary
duck_rabbit_words = [
    # English
    "duck", "Duck", "DUCK",
    "duck rabbit", "duck-rabbit", "duckrabbit", "Duck Rabbit", "Duck-Rabbit",
    "rabbit duck", "rabbit-duck", "rabbitduck", "Rabbit Duck", "Rabbit-Duck",
    "duck or rabbit", "duck or a rabbit", "rabbit or duck", "rabbit or a duck",
    "duck and rabbit", "rabbit and duck",
    "jastrow", "Jastrow", "joseph jastrow", "josephjastrow",
    "wittgenstein", "Wittgenstein", "ludwig wittgenstein", "ludwigwittgenstein",
    "philosophical investigations", "philosophicalinvestigations",
    
    # Dutch
    "eend", "Eend", "EEND",
    "konijn eend", "konijn-eend", "konijneend",
    "eend konijn", "eend-konijn", "eendkonijn",
    "eend of konijn", "konijn of eend",
    "witte eend", "witteeend",
    
    # German (original Fliegende Blätter 1892)
    "kaninchen und ente", "kaninchenundente",
    "ente und kaninchen", "enteundkaninchen",
    "welche thiere gleichen einander am meisten",
    
    # Birds / Poultry suggested by user (pollo, gallo, pato)
    "pato", "Pato", "pato conejo", "pato o conejo",
    "pollo", "gallo", "chicken", "rooster", "hen", "bird",
    
    # Rotated perspective / Gestalt
    "gestalt", "Gestalt", "aspect perception", "seeing as", "seeing-as",
    "optical illusion", "opticalillusion", "ambiguous figure", "ambiguousfigure",
    
    # Combined with Lucy / Better half / Duality
    "duck lucy", "lucy duck", "eend lucy", "lucy eend",
    "cosmic duck", "cosmicduck", "the duck", "theduck"
]

print(f"Total candidate words: {len(duck_rabbit_words)}")

full_list = []
for c in duck_rabbit_words:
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
                    print(f"\n[★★★ ¡CANDADO ABIERTO POR PATO/CONEJO! ★★★] Target: {tname} | KDF: {md} | Type: {label}")
                    print(f"Password: {pw}")
                    print(f"Plaintext ({len(res)}B): {res[:300]}")
                    hits += 1

print(f"\nFin de la prueba. Aciertos: {hits}")

