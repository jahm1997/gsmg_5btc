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

# The elements of "our first hint is your last command. ans too."
h_salph = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
t_genesis = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
first_hint_sha = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
first_hint_pre = "theflowerblossomsthroughwhatseemstobeaconcretesurface"

candidates = set()

# Direct pairings
for a in [h_salph, t_genesis, first_hint_sha, first_hint_pre]:
    candidates.add(a)
    for b in [h_salph, t_genesis, first_hint_sha, first_hint_pre]:
        if a != b:
            candidates.add(f"{a}{b}")
            candidates.add(f"{a} {b}")
            candidates.add(f"{a}:{b}")
            candidates.add(f"{a}_{b}")

# What if "your last command" is "echo -n ... | openssl sha256" or "sha256"?
for cmd in ["sha256", "shabef", "openssl dgst -sha256"]:
    candidates.add(f"{cmd} {t_genesis}")
    candidates.add(f"{cmd} {h_salph}")
    candidates.add(f"{t_genesis} {cmd}")
    candidates.add(f"{h_salph} {cmd}")

# What if "ans too" is "ans2" (Phase 2 answer: causality)?
for p2 in ["causality", "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf"]:
    candidates.add(f"{h_salph}{p2}")
    candidates.add(f"{p2}{h_salph}")
    candidates.add(f"{t_genesis}{p2}")
    candidates.add(f"{first_hint_pre}{p2}")

print(f"Total candidate strings: {len(candidates)}")

hits = 0
for cand in list(candidates):
    b_cand = cand.encode('utf-8')
    # Test plain, sha256 hex, double sha256 hex
    variations = [
        cand,
        hashlib.sha256(b_cand).hexdigest(),
        hashlib.sha256(hashlib.sha256(b_cand).digest()).hexdigest()
    ]
    for v in variations:
        for md in ['md5', 'sha256']:
            for tname, raw_ct in targets.items():
                res = decrypt_openssl(raw_ct, v, md=md)
                if res is not None:
                    pr = printable_ratio(res)
                    if pr > 0.6:
                        print(f"\n[★★★ HIT ABIERTO ★★★] Target: {tname} | KDF: {md}")
                        print(f"Password: {v}")
                        print(f"Plaintext: {res}")
                        hits += 1

print(f"Total hits: {hits}")

