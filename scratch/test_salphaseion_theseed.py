import hashlib, base64, itertools
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

raw = Path('ct_salphaseion.txt').read_bytes()
b64_clean = b"".join(raw.split())
ct_full = base64.b64decode(b64_clean)
assert ct_full.startswith(b"Salted__")
salt = ct_full[8:16]
ct_body = ct_full[16:]

def evp_kdf(pw: bytes, salt: bytes, md='sha256'):
    d = b""
    out = b""
    dg = hashlib.sha256 if md == 'sha256' else hashlib.md5
    while len(out) < 48:
        d = dg(d + pw + salt).digest()
        out += d
    return out[:32], out[32:48]

def racha_printable(data: bytes) -> int:
    max_r = r = 0
    for b in data:
        if 32 <= b <= 126 or b in (9, 10, 13):
            r += 1
            if r > max_r: max_r = r
        else:
            r = 0
    return max_r

def test_key(pw: bytes, label: str):
    for md in ['sha256', 'md5']:
        k, iv = evp_kdf(pw, salt, md)
        cipher = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend())
        dec = cipher.decryptor()
        pt = dec.update(ct_body) + dec.finalize()
        r = racha_printable(pt)
        # Check PKCS#7
        pad_len = pt[-1]
        valid_pad = (1 <= pad_len <= 16 and pt[-pad_len:] == bytes([pad_len]) * pad_len)
        if valid_pad and r >= 16:
            unpadded = pt[:-pad_len]
            print(f"!!! HIT (valid pad, racha={r}) !!! Label: {label} (md={md}) -> {unpadded}")
            return True
        elif r >= 24:
            print(f"!!! PRINTABLE STREAK (racha={r}) !!! Label: {label} (md={md}) -> {pt[:60]}")
            return True
    return False

# Generate rich candidate pool from Phase 0 / Phase 1 / SalPhaseIon / Commands
base_tokens = [
    "theseedisplanted",
    "the seed is planted",
    "gsmg.io/theseedisplanted",
    "https://gsmg.io/theseedisplanted",
    "theseedisplanted.",
    "theseed",
    "the seed",
    "planted",
    "HASHTHETEXT",
    "hashthetext",
    "HashTheText",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "follow the white rabbit",
    "follow the white rabbit.",
    "Follow the white rabbit.",
    "followthewhiterabbit",
    "white rabbit",
    "whiterabbit",
    "rabbit",
    "thispassword",
    "this password",
    "thispassword\n",
    "salvation",
    "Salvation",
    "salphation",
    "SalPhaseIon",
    "salphaseion",
    "yinyang",
    "yin yang",
    "YinYang",
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "first hint is your last command",
    "firsthintisyourlastcommand",
    "anstoo",
    "ans too",
    "answer too",
    "answertoo",
    "1nst00",
    "anst00",
]

print(f"Testing {len(base_tokens)} base tokens directly...")
hits = 0
for t in base_tokens:
    b = t.encode('utf-8')
    if test_key(b, t): hits += 1
    # also try sha256 hex
    h = hashlib.sha256(b).hexdigest().encode('ascii')
    if test_key(h, f"sha256({t})"): hits += 1
    # also try raw sha256 digest
    d = hashlib.sha256(b).digest()
    if test_key(d, f"sha256_raw({t})"): hits += 1

print(f"Direct base tokens complete. Hits: {hits}")

# Test combinations of 2 tokens with separators: "", " ", "\n", ":"
print("Testing pairwise combinations...")
comb_count = 0
for t1 in ["thispassword", "theseedisplanted", "HASHTHETEXT", "enter", "anstoo", "salvation"]:
    for t2 in base_tokens:
        for sep in ["", " ", "\n", ":"]:
            pw = f"{t1}{sep}{t2}".encode('utf-8')
            comb_count += 1
            if test_key(pw, f"{t1}{sep}{t2}"): hits += 1
            h = hashlib.sha256(pw).hexdigest().encode('ascii')
            if test_key(h, f"sha256({t1}{sep}{t2})"): hits += 1

print(f"Tested {comb_count} combinations. Total hits: {hits}")
