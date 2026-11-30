import hashlib, base64
from Crypto.Cipher import AES

def load_oracle(fn):
    raw = open(f"puzzles/gsmg_5btc/{fn}", "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
}

def evp(pw: bytes, salt: bytes, md="md5"):
    out = b""; d_i = b""
    while len(out) < 48:
        d_i = hashlib.new(md, d_i + pw + salt).digest()
        out += d_i
    return out[:32], out[32:48]

def test_pw(pw_bytes, desc=""):
    for oname, (salt, ct) in ORACLES.items():
        for md in ("md5", "sha256"):
            k, iv = evp(pw_bytes, salt, md)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
                ratio = printable / max(1, len(clean))
                if ratio >= 0.70 or (clean.startswith(b"5") and len(clean) >= 51) or (clean.startswith(b"K") and len(clean) >= 51) or (clean.startswith(b"L") and len(clean) >= 51):
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {oname} ({md})!!! 🎉🎉🎉")
                    print(f"Desc: {desc}")
                    print(f"Key ({len(pw_bytes)}B): {pw_bytes[:60]}")
                    print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                    return True
    return False

# Words derived from 12/12 split:
w_up = "gsmg.i/thsei"
w_low = "oeedsplanted"

candidates = set()

# Basic words and combinations
for w in [w_up, w_low, "seedsplanted", "oeedsplanted", "gsmg.io/theseedisplanted", "seeds planted"]:
    candidates.add(w.encode())
    candidates.add(hashlib.sha256(w.encode()).hexdigest().encode())
    candidates.add(hashlib.sha256(w.encode()).digest())

# Upper and Lower combined in various ways:
for sep in ["", " ", "/", "\n", "-", "_", "+"]:
    for a, b in [(w_up, w_low), (w_low, w_up)]:
        combo = a + sep + b
        candidates.add(combo.encode())
        candidates.add(hashlib.sha256(combo.encode()).hexdigest().encode())
        candidates.add(hashlib.sha256(combo.encode()).digest())

# YinYang as the combination of Upper and Lower hashes:
h_up = hashlib.sha256(w_up.encode()).hexdigest()
h_low = hashlib.sha256(w_low.encode()).hexdigest()
for sep in ["", " ", "\n"]:
    candidates.add((h_up + sep + h_low).encode())
    candidates.add((h_low + sep + h_up).encode())
    candidates.add(hashlib.sha256((h_up + sep + h_low).encode()).hexdigest().encode())
    candidates.add(hashlib.sha256((h_low + sep + h_up).encode()).hexdigest().encode())

# XOR of hashes
xor_hash = bytes(x ^ y for x, y in zip(hashlib.sha256(w_up.encode()).digest(), hashlib.sha256(w_low.encode()).digest()))
candidates.add(xor_hash)
candidates.add(xor_hash.hex().encode())
candidates.add(hashlib.sha256(xor_hash).hexdigest().encode())

# Now: Cosmic Recipe using w_up, w_low, xor_hash as 'yinyang'
# Passphrase = yellowblueprimes · matrixsumlist · lastwordsbeforearchichoice · yinyang
yinyang_options = [
    w_up, w_low, "oeedsplanted", "seedsplanted",
    xor_hash.hex(),
    "yinyang", "yingyang", "forces in the balance", "the primal division",
    "lucy", "betterhalf", "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
]

yb = "yellowblueprimes"
ms = "matrixsumlist"
ac = "lastwordsbeforearchichoice"

for yy in yinyang_options:
    for sep in ["", " ", "."]:
        recipe = f"{yb}{sep}{ms}{sep}{ac}{sep}{yy}"
        candidates.add(recipe.encode())
        candidates.add(hashlib.sha256(recipe.encode()).hexdigest().encode())
        candidates.add(hashlib.sha256(recipe.encode()).digest())

print(f"Total candidate passphrases generated: {len(candidates)}")

hits = 0
for idx, cand in enumerate(candidates):
    if test_pw(cand, f"Cand #{idx}"):
        hits += 1
        break

print(f"Testing finished. Total tested: {len(candidates)}, Hits: {hits}")

