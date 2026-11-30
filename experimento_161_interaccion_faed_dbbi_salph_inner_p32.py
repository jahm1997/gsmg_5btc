import os, sys, base64, hashlib, json
from Crypto.Cipher import AES

def load_oracle(fn):
    p = os.path.join("puzzles/gsmg_5btc", fn)
    raw = open(p, "rb").read().strip()
    data = base64.b64decode(raw)
    assert data[:8] == b"Salted__"
    return data[8:16], data[16:]

salph_salt, salph_ct = load_oracle("ct_salphaseion.txt")
p32_salt, p32_ct = load_oracle("ct_p32_trailing.txt")

bloques = json.load(open("puzzles/gsmg_5btc/bloques_salphaseion.json"))
dbbi = bloques["dbbi"] # 91 chars canónico
faed = bloques["faed"] # 570 chars canónico

def openssl_kdf(password_bytes, salt, md="md5", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    digest_mod = hashlib.md5 if md == "md5" else hashlib.sha256
    while len(d) < (key_len + iv_len):
        d_i = digest_mod(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Generate comprehensive candidate set linking dbbi, faed, thispassword, enter, anstoo
raw_candidates = set()

# Base elements
raw_candidates.add(dbbi)
raw_candidates.add(faed)
raw_candidates.add(dbbi.upper())
raw_candidates.add(faed.upper())

# Combinations of dbbi and faed
for sep in ["", " ", "_", "-", "\n", "\r\n", ":"]:
    raw_candidates.add(f"{dbbi}{sep}{faed}")
    raw_candidates.add(f"{faed}{sep}{dbbi}")

# With thispassword (cfob)
for tp in ["thispassword", "THISPASSWORD", "cfob", "cfobfdhgdobdgooiigdocdaoofidh"]:
    raw_candidates.add(tp)
    for sep in ["", " ", "_", "\n"]:
        raw_candidates.add(f"{tp}{sep}{dbbi}")
        raw_candidates.add(f"{dbbi}{sep}{tp}")
        raw_candidates.add(f"{tp}{sep}{faed}")
        raw_candidates.add(f"{faed}{sep}{tp}")
        raw_candidates.add(f"{tp}{sep}{dbbi}{sep}{faed}")
        raw_candidates.add(f"{tp}{sep}{faed}{sep}{dbbi}")

# With shabef, our first hint is your last command, anstoo
hint1 = "theseedisplanted"
cmd_last = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"

for prefix in ["shabef", "shabef ", "shabef_", ""]:
    for suffix in ["anstoo", " anstoo", "_anstoo", ""]:
        raw_candidates.add(f"{prefix}{dbbi}{suffix}")
        raw_candidates.add(f"{prefix}{faed}{suffix}")
        raw_candidates.add(f"{prefix}{hint1}{suffix}")
        raw_candidates.add(f"{prefix}{cmd_last}{suffix}")
        raw_candidates.add(f"{prefix}{hint1}_{cmd_last}{suffix}")
        raw_candidates.add(f"{prefix}{hint1}{cmd_last}{suffix}")

# With enter (abba2)
for ent in ["enter", "ENTER", "\n", "\r\n"]:
    raw_candidates.add(f"{dbbi}{ent}{faed}")
    raw_candidates.add(f"{faed}{ent}{dbbi}")
    raw_candidates.add(f"{hint1}{ent}{cmd_last}")

# Add SHA-256 of all candidates
all_passphrases = set()
for c in raw_candidates:
    c_bytes = c.encode("utf-8")
    all_passphrases.add(c_bytes)
    h_hex = hashlib.sha256(c_bytes).hexdigest()
    all_passphrases.add(h_hex.encode("ascii"))
    all_passphrases.add(h_hex.upper().encode("ascii"))
    all_passphrases.add(hashlib.sha256(c_bytes).digest()) # raw 32B

print(f"Total passphrases to test: {len(all_passphrases)}")

targets = [
    ("salph_inner", salph_salt, salph_ct),
    ("p32_trailing", p32_salt, p32_ct)
]

PRINTABLE = set(range(32, 127)) | {9, 10, 13}
hits = []
total_ops = 0

for tname, salt, ct in targets:
    print(f"\n--- Testing Target: {tname} (CT={len(ct)}B, Salt={salt.hex()}) ---")
    for pw in all_passphrases:
        for md in ["md5", "sha256"]:
            total_ops += 1
            key, iv = openssl_kdf(pw, salt, md=md)
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt_raw = cipher.decrypt(ct)
            
            pad = pt_raw[-1]
            if 1 <= pad <= 16:
                if pt_raw[-pad:] == bytes([pad]) * pad:
                    pt = pt_raw[:-pad]
                    pr = sum(1 for b in pt if b in PRINTABLE) / len(pt) if pt else 0
                    if pr >= 0.70:
                        hits.append((tname, md, pw, pt, pr))
                        print(f"!!! HIT [{tname}] [{md}] pr={pr:.3f} pw={pw[:40]}")
                        print(f"Plaintext: {pt}")

print(f"\nTotal operations executed: {total_ops}")
print(f"Total hits with pr >= 0.70: {len(hits)}")
if not hits:
    print("Ninguna combinación directa de faed/dbbi abrió salph_inner ni p32_trailing.")

