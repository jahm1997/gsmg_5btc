import os
import sys
import hashlib
import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import coincurve

# Target addresses
# Half: 1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe
# Hash160: a9553269572a317e39f0f518cb87c1a0ee1dbae4
# Target uncompressed Q:
# X = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
# Y = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559

TARGET_H160_HALF = bytes.fromhex("a9553269572a317e39f0f518cb87c1a0ee1dbae4")
TARGET_PUB_UNCOMPRESSED = bytes.fromhex("04f4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a4649c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559")

# Lucy address: 17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa
# Let's decode Lucy base58 to get Hash160
def b58_decode(s):
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    num = 0
    for char in s:
        num = num * 58 + alphabet.index(char)
    combined = num.to_bytes(25, byteorder='big')
    return combined[1:21]

TARGET_H160_LUCY = b58_decode("17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa")
print(f"Target Half Hash160: {TARGET_H160_HALF.hex()}")
print(f"Target Lucy Hash160: {TARGET_H160_LUCY.hex()}")

# Load CTs
def load_ct(path):
    with open(path, 'rb') as f:
        raw_b64 = f.read().strip()
    raw = base64.b64decode(raw_b64)
    salt = raw[8:16]
    ct = raw[16:]
    return salt, ct

salt_salph, ct_salph = load_ct('puzzles/gsmg_5btc/ct_salphaseion.txt')
salt_p32, ct_p32 = load_ct('puzzles/gsmg_5btc/ct_p32_trailing.txt')
print(f"Loaded salph_inner: salt={salt_salph.hex()}, ct_len={len(ct_salph)}")
print(f"Loaded p32_trailing: salt={salt_p32.hex()}, ct_len={len(ct_p32)}")

def evp_kdf(pwd_bytes, salt, md_name, key_len=32, iv_len=16):
    md_cls = getattr(hashlib, md_name)
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = md_cls(d_i + pwd_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

SECP_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

def test_privkey(k_bytes):
    if len(k_bytes) != 32:
        return False, None
    k_int = int.from_bytes(k_bytes, 'big')
    if not (1 <= k_int < SECP_N):
        return False, None
    try:
        priv = coincurve.PrivateKey(k_bytes)
        # Check uncompressed pubkey
        pub_u = priv.public_key.format(compressed=False)
        if pub_u == TARGET_PUB_UNCOMPRESSED:
            return True, "HALF_UNCOMPRESSED_MATCH_JACKPOT"
        # Check compressed pubkey hash160
        pub_c = priv.public_key.format(compressed=True)
        h_u = hashlib.new('ripemd160', hashlib.sha256(pub_u).digest()).digest()
        h_c = hashlib.new('ripemd160', hashlib.sha256(pub_c).digest()).digest()
        if h_u == TARGET_H160_HALF or h_c == TARGET_H160_HALF:
            return True, "HALF_HASH160_MATCH_JACKPOT"
        if h_u == TARGET_H160_LUCY or h_c == TARGET_H160_LUCY:
            return True, "LUCY_HASH160_MATCH_JACKPOT"
    except Exception:
        pass
    return False, None

def evaluate_plaintext(pt, label, cand_str):
    # 1. Check if plaintext contains private keys (64 bytes = 2 x 32 bytes)
    if len(pt) >= 32:
        # Check first 32 bytes
        match, info = test_privkey(pt[:32])
        if match:
            print(f"\n🔥🔥🔥 [JACKPOT ON-CHAIN!] {label} ({info}): Key1 = {pt[:32].hex()} | cand='{cand_str}' 🔥🔥🔥\n")
            return True
        # Check second 32 bytes if len >= 64
        if len(pt) >= 64:
            match2, info2 = test_privkey(pt[32:64])
            if match2:
                print(f"\n🔥🔥🔥 [JACKPOT ON-CHAIN!] {label} ({info2}): Key2 = {pt[32:64].hex()} | cand='{cand_str}' 🔥🔥🔥\n")
                return True
                
    # 2. Check ASCII printable ratio
    printable = sum(1 for b in pt if 32 <= b <= 126 or b in (10, 13, 9))
    ratio = printable / len(pt) if pt else 0
    if ratio >= 0.70 and len(pt) >= 10:
        print(f"\n🎉🎉🎉 [TEXT REVEALED!] {label} | cand='{cand_str}' | ratio={ratio:.2f} | pt={pt} 🎉🎉🎉\n")
        return True
    return False

def check_candidate(cand, salt, ct, label):
    if isinstance(cand, str):
        pwd_bytes = cand.encode('utf-8')
    else:
        pwd_bytes = cand

    # Try both sha256 and md5 KDF
    for md_name in ['sha256', 'md5']:
        key, iv = evp_kdf(pwd_bytes, salt, md_name)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        dec = cipher.decryptor()
        try:
            pt_padded = dec.update(ct) + dec.finalize()
            pad = pt_padded[-1]
            if 1 <= pad <= 16 and pt_padded.endswith(bytes([pad]) * pad):
                pt = pt_padded[:-pad]
                if evaluate_plaintext(pt, f"{label} (KDF {md_name})", cand if isinstance(cand, str) else cand.hex()):
                    return True
        except Exception:
            pass

    # Also try Direct Key/IV if cand is 48 bytes (32B key + 16B iv)
    if len(pwd_bytes) == 48:
        key, iv = pwd_bytes[:32], pwd_bytes[32:48]
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        dec = cipher.decryptor()
        try:
            pt_padded = dec.update(ct) + dec.finalize()
            pad = pt_padded[-1]
            if 1 <= pad <= 16 and pt_padded.endswith(bytes([pad]) * pad):
                pt = pt_padded[:-pad]
                if evaluate_plaintext(pt, f"{label} (Direct 48B)", cand.hex() if isinstance(cand, bytes) else cand):
                    return True
        except Exception:
            pass
            
    # Also try Direct Key 32 bytes with salt-derived IV or zero IV
    if len(pwd_bytes) == 32:
        for iv in [b'\x00'*16, salt*2]:
            cipher = Cipher(algorithms.AES(pwd_bytes), modes.CBC(iv), backend=default_backend())
            dec = cipher.decryptor()
            try:
                pt_padded = dec.update(ct) + dec.finalize()
                pad = pt_padded[-1]
                if 1 <= pad <= 16 and pt_padded.endswith(bytes([pad]) * pad):
                    pt = pt_padded[:-pad]
                    if evaluate_plaintext(pt, f"{label} (Direct 32B)", cand.hex() if isinstance(cand, bytes) else cand):
                        return True
            except Exception:
                pass
    return False

print("Oracle ready. Generating candidate pool based on DESK, terminal, amigos, and historical cypherpunks...")

raw_candidates = set()

# 1. DESK and Workstation
desk_words = [
    "desk", "the desk", "DESK", "Desk", "desktop", "Desktop", "DESKTOP",
    "cd desktop", "cd Desktop", "cd ~/Desktop", "~/Desktop",
    "terminal", "Terminal", "bash", "sh", "terminal__line",
    "monitor", "screen", "keyboard", "mouse",
    "paint", "Paint", "mspaint", "mspaint.exe", "paint.exe", "MSPaint", "MS Paint",
    "desk go", "desk list", "desk help",
    "ydeskuob", "YDESKUOB", "deskuob", "DESKUOB"
]
for w in desk_words:
    raw_candidates.add(w)
    raw_candidates.add(w + "\n")
    raw_candidates.add(w.lower())
    raw_candidates.add(w.upper())

# 2. Friends / Amigos in Math and History
friends_words = [
    "friend", "friends", "Friend", "Friends", "amigo", "amigos", "Amigo", "Amigos",
    "my close friends", "myclosefriends", "close friends", "closefriends",
    "How so mate?", "how so mate?", "how so mate", "howsomate", "mate", "Mate",
    "amicable", "amicable numbers", "amicablenumbers", "Amicable",
    "220 284", "220284", "220, 284", "220,284", "220:284", "(220, 284)",
    "twin primes", "twinprimes",
    # Hal & Fran & Satoshi
    "Hal Finney", "hal finney", "halfinney", "HalFinney", "hal", "Hal", "HAL",
    "Fran Finney", "fran finney", "franfinney", "FranFinney", "fran", "Fran", "FRAN",
    "Lucy", "lucy", "LUCY",
    "Satoshi", "satoshi", "SATOSHI", "Satoshi Nakamoto", "satoshi nakamoto", "satoshinakamoto",
    "satoshi and hal", "Satoshi and Hal", "satoshi and halfinney", "Satoshi and Hal Finney",
    "half and better half", "half and betterhalf", "Half and Better Half", "halfandbetterhalf",
    "THE_HALF", "THE_BETTER_HALF", "the half", "the better half",
    # Other key developers
    "Martti Malmi", "martti malmi", "marttimalmi", "sirius", "Sirius", "sirius-m",
    "Gavin Andresen", "gavin andresen", "gavinandresen", "gavin",
    "Nick Szabo", "nick szabo", "nickszabo", "szabo",
    "Wei Dai", "wei dai", "weidai", "b-money", "bmoney",
    "Adam Back", "adam back", "adamback", "hashcash"
]
for w in friends_words:
    raw_candidates.add(w)
    raw_candidates.add(w.lower())
    raw_candidates.add(w.upper())

# 3. Genesis hints, First hints, and Commands
hints_and_commands = [
    "the seed is planted", "theseedisplanted", "The seed is planted", "The Seed Is Planted",
    "the flower blossoms through what seems to be a concrete surface",
    "Roses are White but often Red", "roses are white but often red", "rosesarewhitebutoftenred",
    "Yellow has a number and so does Blue", "yellow has a number and so does blue",
    "Go back to the first puzzle piece without further ado",
    "rabbits nest", "rabbitsnest", "the rabbits nest",
    "follow the white rabbit", "followthewhiterabbit", "whiterabbit",
    "puzzle.png", "puzzle", "HASHTHETEXT", "hashthetext", "hash the text",
    "our first hint", "ourfirsthint", "four first hint", "fourfirsthint",
    "our first hint is your last command", "ourfirsthintisyourlastcommand",
    "four first hint is your last command", "fourfirsthintisyourlastcommand",
    "last command", "lastcommand", "your last command", "yourlastcommand",
    "enter", "ENTER", "enter\n", "\n", "\r\n", "del", "DEL", "ascii 127", "127",
    "cat", "ls", "echo", "exit", "clear", "help", "history", "!!",
    "shabef", "anstoo", "shabefanstoo", "thispassword", "ciaobellao",
    "they also need funds to live", "THEY ALSO NEED FUNDS TO LIVE",
    "funds to live", "FUNDSTOLIVE", "dfundstolive", "DFUNDSTOLIVE",
    "salvation", "Salvation", "salphation", "Salphation",
    "yinyang", "yin yang", "yingyang", "ying yang", "cosmicduality", "Cosmic Duality"
]
for w in hints_and_commands:
    raw_candidates.add(w)
    raw_candidates.add(w.lower())

# 4. Beaufort s0 segments
s0_segments = [
    "VOZIJBDTIQBRGVEOMZNBCYOUWON", "YOUWON", "YOU WON", "youwon",
    "CPKWGBNA", "DGJGDUNNVMPABTAFPAA", "MJYLZBUWERDN",
    "YDESKUOB", "DESK", "desk", "CAMVDJLQTSGA", "UOBXCAMVDJLQTSGA",
    "ERDNXYDESKUOB", "VOZIJBDTIQBRGVEOMZNBCYOUWONXCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA",
    # head48: from pos 27 to 75
    "CPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESK",
    # tail64: pos 27 to 91
    "CPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA",
    "UOBXCAMVDJLQTSGA"
]
for s in s0_segments:
    raw_candidates.add(s)
    raw_candidates.add(s.lower())

# Combinations of First Hint + Last Command
firsts = ["the seed is planted", "theseedisplanted", "Roses are White but often Red", "roses are white but often red", "puzzle.png", "causality", "HASHTHETEXT", "hashthetext"]
lasts = ["enter", "\n", "DESK", "desk", "exit", "cat", "echo", "shabef", "anstoo", "ciaobellao", "127"]

for f in firsts:
    for l in lasts:
        for sep in ["", " ", "\n", ":", "-", "_"]:
            raw_candidates.add(f"{f}{sep}{l}")

# Generate hashes (SHA256 hex, SHA256 bytes, MD5 hex, double SHA256)
all_candidates = []
for c in raw_candidates:
    all_candidates.append(c)
    if isinstance(c, str):
        cb = c.encode('utf-8')
        h256 = hashlib.sha256(cb).hexdigest()
        all_candidates.append(h256)
        all_candidates.append(hashlib.sha256(cb).digest()) # 32B raw
        # double sha256
        h256_2 = hashlib.sha256(hashlib.sha256(cb).digest()).hexdigest()
        all_candidates.append(h256_2)
        all_candidates.append(hashlib.sha256(hashlib.sha256(cb).digest()).digest())

print(f"Total unique candidates generated: {len(all_candidates)}")

# Now evaluate on salph_inner and p32_trailing
print("\n--- EVALUATING CANDIDATES ON SALPH_INNER (80B) ---")
salph_hits = 0
for cand in all_candidates:
    if check_candidate(cand, salt_salph, ct_salph, "salph_inner"):
        salph_hits += 1

print(f"Salph_inner evaluation completed. Hits: {salph_hits}")

print("\n--- EVALUATING CANDIDATES ON P32_TRAILING (80B) ---")
p32_hits = 0
for cand in all_candidates:
    if check_candidate(cand, salt_p32, ct_p32, "p32_trailing"):
        p32_hits += 1

print(f"P32_trailing evaluation completed. Hits: {p32_hits}")
