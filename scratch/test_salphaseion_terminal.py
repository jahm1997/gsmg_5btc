import hashlib, base64
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Load ct_salphaseion.txt
raw = Path('ct_salphaseion.txt').read_bytes()
b64_clean = b"".join(raw.split())
ct_full = base64.b64decode(b64_clean)
assert ct_full.startswith(b"Salted__")
salt = ct_full[8:16]
ct_body = ct_full[16:]
print(f"SalPhaseIon CT Body Length: {len(ct_body)} bytes (Blocks: {len(ct_body)//16})")

def evp_kdf(pw: bytes, salt: bytes, md='sha256'):
    d = b""
    out = b""
    dg = hashlib.sha256 if md == 'sha256' else hashlib.md5
    while len(out) < 48:
        d = dg(d + pw + salt).digest()
        out += d
    return out[:32], out[32:48]

def try_decrypt(pw: bytes, md='sha256'):
    k, iv = evp_kdf(pw, salt, md)
    cipher = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend())
    dec = cipher.decryptor()
    pt = dec.update(ct_body) + dec.finalize()
    pad_len = pt[-1]
    if 1 <= pad_len <= 16 and pt[-pad_len:] == bytes([pad_len]) * pad_len:
        unpadded = pt[:-pad_len]
        return True, unpadded
    return False, pt

print("Testing direct candidates...")
# Test first hint phrases, answers, commands, terminal pipelines
candidates = [
    # First hint commands
    b"follow the white rabbit",
    b"followthewhiterabbit",
    b"Follow the white rabbit.",
    b"roses are white but often red",
    b"rosesarewhitebutoftenred",
    b"yellow has a number and so does blue",
    b"go back to the first puzzle piece without further ado",
    b"it might have shown you only one door",
    b"beware that the rabbits nest may contain a whole lot more",
    b"hush hush",
    b"hushhush",
    # Answer too / Salvation
    b"salvation",
    b"salphation",
    b"salphaseion",
    b"yinyang",
    b"yin yang",
    b"thispassword",
    b"enter",
    # Terminal pipeline: sha256(command) + enter + sha256(ans)
]

for c in candidates:
    for md in ['sha256', 'md5']:
        ok, pt = try_decrypt(c, md)
        if ok:
            print(f"HIT with {c} (md={md}) -> {pt}")
        # also try sha256 hex of c
        h_c = hashlib.sha256(c).hexdigest().encode()
        ok2, pt2 = try_decrypt(h_c, md)
        if ok2:
            print(f"HIT with sha256({c}) (md={md}) -> {pt2}")

print("Candidate test complete.")
