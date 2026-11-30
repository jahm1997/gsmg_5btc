import os, sys, base64, hashlib
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

def openssl_kdf(password_bytes, salt, key_len=32, iv_len=16):
    d = b""
    d_i = b""
    while len(d) < (key_len + iv_len):
        d_i = hashlib.md5(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def sha256_kdf(password_bytes, salt, key_len=32, iv_len=16):
    derived = hashlib.sha256(password_bytes + salt).digest()
    derived2 = hashlib.sha256(derived + password_bytes + salt).digest()
    full = derived + derived2
    return full[:key_len], full[key_len:key_len + iv_len]

def load_blob(fpath):
    with open(fpath, 'r', encoding='utf-8') as f:
        data = base64.b64decode(f.read().strip())
    assert data[:8] == b"Salted__"
    return data[8:16], data[16:]

salph_salt, salph_ct = load_blob("puzzles/gsmg_5btc/ct_salphaseion.txt")
cosmic_salt, cosmic_ct = load_blob("puzzles/gsmg_5btc/ct_cosmic.txt")

p32_raw = base64.b64decode("U2FsdGVkX1+0Wl49gnWTyiimluu7V3+vl7st0gUt9sWDzNLxDmlPMsDSiuW2a46zgKlIi8aaqY5gpJPPEzW1n9n3/26qs4zstWtPKF8Zs/BTNN4IiEh4qu18mdC0NAv4")
p32_salt, p32_ct = p32_raw[8:16], p32_raw[16:]

print(f"Salph CT: {len(salph_ct)}B, salt: {salph_salt.hex()}")
print(f"Cosmic CT: {len(cosmic_ct)}B, salt: {cosmic_salt.hex()}")
print(f"P32 CT: {len(p32_ct)}B, salt: {p32_salt.hex()}")

# Base candidates related to:
# 1. HTML source code of theseedisplanted:
#    - <!-- Nice to see you around! Good luck little bunny hunter ;) -->
#    - Form action: /phase1verification, input password
# 2. Images of Phase 1:
#    - black_banking - war.png, blue_ca.png, blue_dig_i.png, blue_lock_lo.png,
#      red_crypto_gic.png, red_n_you.png, red_open_lock_n_ing.png, red_t.png
# 3. Lyrics of "The Warning" (Wayne Gardiner / Edwin Maduro, Strictly Rhythm 1990):
#    - "The seed is planted when opposites attract"
#    - "Can you dig it?"
#    - "It takes the physical to create the physical"
#    - "The flower blossoms through what seems to be a concrete surface"
#    - "Red rose or black rose; no in-between"
#    - "If it were to fall upon you today, which flower would you be?"
#    - "The red rose or the black?"
# 4. Rabbit & Red Line from Genesis:
#    - "follow the white rabbit", "followthewhiterabbit", "whiterabbit", "bunny hunter"
#    - "red line", "redline", "#ed1c24", "ed1c24", "15px", "15705"
# 5. Architect Speech direct clues:
#    - "return to the source codes", "returntothesourcecodes", "returntothesource"
#    - "reinserting the prime basics", "reinsertingtheprimebasics", "prime basics"
#    - "temporary dissemination of the code you carry"
#    - "beautiful strategic position", "one for one, four for one", "1141"
#    - "twenty-three ciphers, sixteen encryptions and/or seven intertwined passwords"
#    - "twenty-three ciphers, sixteen encryptions"
#    - "23 ciphers 16 encryptions 7 passwords"

raw_phrases = [
    # Bunny / HTML comments
    "Nice to see you around! Good luck little bunny hunter ;)",
    "Nice to see you around! Good luck little bunny hunter",
    "Good luck little bunny hunter ;)",
    "Good luck little bunny hunter",
    "little bunny hunter",
    "bunny hunter",
    "bunny",
    "rabbit",
    "white rabbit",
    "whiterabbit",
    "follow the white rabbit",
    "followthewhiterabbit",
    "follow the rabbit",
    "followtherabbit",
    # Lyrics of The Warning
    "The seed is planted when opposites attract",
    "theseedisplantedwhenoppositesattract",
    "opposites attract",
    "oppositesattract",
    "Can you dig it?",
    "Can you dig it",
    "canyoudigit",
    "It takes the physical to create the physical",
    "ittakesthephysicaltocreatethephysical",
    "The flower blossoms through what seems to be a concrete surface",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "Red rose or black rose; no in-between",
    "red rose or black rose",
    "redroseorblackrose",
    "redroseorblackrosenoinbetween",
    "no in-between",
    "noinbetween",
    "The red rose or the black?",
    "theredroseortheblack",
    "The red rose or the black",
    "The Judgement",
    "thejudgement",
    "the judgment",
    "thejudgment",
    "This is the warning",
    "thisisthewarning",
    "the warning",
    "thewarning",
    "logic",
    "Wayne Gardiner",
    "Edwin Maduro",
    "Eddie Maduro",
    "Strictly Rhythm",
    "strictlyrhythm",
    # Images
    "black banking",
    "black_banking",
    "banking - war",
    "banking-war",
    "blue ca",
    "blue_ca",
    "blue dig i",
    "blue_dig_i",
    "blue lock lo",
    "blue_lock_lo",
    "red crypto gic",
    "red_crypto_gic",
    "red n you",
    "red_n_you",
    "red open lock n ing",
    "red_open_lock_n_ing",
    "red t",
    "red_t",
    "phase1verification",
    # Red line and colors
    "red line",
    "redline",
    "#ed1c24",
    "ed1c24",
    "15705",
    "15 pixels",
    "red line at the bottom",
    "redlineatthebottom",
    "linea roja",
    "linearoja",
    "el conejo con la linea roja",
    "the rabbit with the red line",
    # Source codes
    "return to the source codes",
    "returntothesourcecodes",
    "return to the source code",
    "returntothesourcecode",
    "return to the source",
    "returntothesource",
    "regresar a los codigos fuente",
    "regresar a los codigos fuentes",
    "source code",
    "source codes",
    "sourcecode",
    "sourcecodes",
    "the source code",
    "the source codes",
    "thesourcecodes",
    # Prime basics
    "prime basics",
    "primebasics",
    "the prime basics",
    "theprimebasics",
    "reinserting the prime basics",
    "reinsertingtheprimebasics",
    "reinserting the prime basic",
    "reinsert the prime basics",
    "reinserttheprimebasics",
    "temporary dissemination",
    "temporary dissemination of the code",
    "temporarydisseminationofthecode",
    # 23 / 16 / 7
    "twenty-three ciphers, sixteen encryptions and/or seven intertwined passwords",
    "twenty-three ciphers, sixteen encryptions",
    "twenty-three ciphers sixteen encryptions",
    "twenty-three ciphers",
    "sixteen encryptions",
    "seven intertwined passwords",
    "7 intertwined passwords",
    "23 ciphers 16 encryptions 7 passwords",
    "23 ciphers 16 encryptions",
    "23 ciphers",
    "16 encryptions",
    "7 passwords",
    "23 16 7",
    "23167",
    # STEG & DUALITY
    "steg",
    "STEG",
    "steganography",
    "Steganography",
    "dtyd",
    "DTYD",
    "duality",
    "Duality",
    "cosmic duality",
    "Cosmic Duality",
    "cosmicduality",
    # Uno por uno, cuatro por uno
    "uno por uno, cuatro por uno",
    "uno por uno",
    "cuatro por uno",
    "one for one, four for one",
    "one by one, four by one",
    "one by one",
    "four by one",
    "1141",
    "1:1 4:1",
    "1 for 1 4 for 1",
    "1 by 1 4 by 1"
]

# Generate variations: lower, upper, title, sha256hex, sha256bytes
candidates = set()
for p in raw_phrases:
    p_clean = p.strip()
    candidates.add(p_clean)
    candidates.add(p_clean.lower())
    candidates.add(p_clean.upper())
    candidates.add(p_clean.title())
    candidates.add(p_clean.replace(" ", ""))
    candidates.add(p_clean.lower().replace(" ", ""))
    candidates.add(p_clean.upper().replace(" ", ""))

# Add SHA-256 hex variants of each
hex_hashes = set()
for c in candidates:
    h = hashlib.sha256(c.encode('utf-8')).hexdigest()
    hex_hashes.add(h)

all_passwords = list(candidates) + list(hex_hashes)
print(f"Total unique candidate passwords to test: {len(all_passwords)}")

# Oracles to test:
# 1. salph_inner (80B CT -> 64B PT)
# 2. p32_trailing (80B CT -> 64B PT)
# 3. cosmic (1328B CT -> 1312B PT)

targets = [
    ("salph_inner", salph_salt, salph_ct),
    ("p32_trailing", p32_salt, p32_ct),
    ("cosmic", cosmic_salt, cosmic_ct)
]

PRINTABLE = set(range(32, 127)) | {9, 10, 13}

hits = []
total_ops = 0

for name, salt, ct in targets:
    print(f"\n--- Testing Target: {name} ---")
    for pwd_str in all_passwords:
        pwd_bytes = pwd_str.encode('utf-8')
        for kdf_name, kdf_fn in [("OpenSSL-MD5", openssl_kdf), ("SHA256", sha256_kdf)]:
            total_ops += 1
            key, iv = kdf_fn(pwd_bytes, salt)
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt_raw = cipher.decrypt(ct)
            
            # Check padding
            pad_len = pt_raw[-1]
            if 1 <= pad_len <= 16:
                pad_block = pt_raw[-pad_len:]
                if pad_block == bytes([pad_len]) * pad_len:
                    pt = pt_raw[:-pad_len]
                    printable_count = sum(1 for b in pt if b in PRINTABLE)
                    ratio = printable_count / len(pt) if len(pt) > 0 else 0
                    if ratio >= 0.70:
                        hits.append((name, kdf_name, pwd_str, pt, ratio))
                        print(f"!!! HIT [{name}] [{kdf_name}] pwd: '{pwd_str[:30]}' ratio: {ratio:.3f}")
                        print(f"Plaintext: {pt[:100]}")

print(f"\nTotal operations executed: {total_ops}")
print(f"Total hits with ratio >= 0.70: {len(hits)}")
if not hits:
    print("No valid decryptions found with this corpus.")

