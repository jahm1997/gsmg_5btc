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
    "p32": load_oracle("ct_p32_trailing.txt"),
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
                    print(f"Key: {pw_bytes[:60]}")
                    print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                    return True
    return False

# Exact yellow/blue prime values:
# Yellow primes (indices 5, 19): 5, 19 (sum 24)
# Blue primes (indices 2, 3, 7, 11, 13, 17, 23): 2, 3, 7, 11, 13, 17, 23 (sum 76)
yp_nums = ["5,19", "519", "24", "19,5", "195"]
bp_nums = ["2,3,7,11,13,17,23", "23711131723", "76", "23571113171923"]

# Letters at those positions (1-indexed in 'gsmg.io/theseedisplanted'):
url = "gsmg.io/theseedisplanted"
# Yellow chars at 5, 19 (1-indexed: 4, 18): '.' and 'a'
# Blue chars at 2, 3, 7, 11, 13, 17, 23 (1-indexed: 1, 2, 6, 10, 12, 16, 22): 's', 'm', '/', 'e', 'd', 'p', 'e'
yp_chars = [".a", "a.", "24"]
bp_chars = ["sm/edpe", "smedpe"]

yb_primes_values = [
    "yellowblueprimes",
    "51923711131723",
    "23711131723519",
    "23571113171923",
    "2476",
    "7624",
    "100",
    "24",
    "76",
]

matrix_values = [
    "matrixsumlist",
    "6108766549978798108108736759668",
    "610876654997879",
    "8108108736759668",
    "101",
    "104",
    "42",
]

archi_values = [
    "lastwordsbeforearchichoice",
    "yourselfselfgoodlucknever",
    "selfgoodlucknever",
    "goodlucknever",
    "good luck never",
    "theone",
    "never",
]

yinyang_values = [
    "yinyang",
    "yingyang",
    "yin yang",
    "yin-yang",
    "lucy",
    "betterhalf",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "purple pill",
    "purplepill",
    "forces in the balance",
    "the primal division",
    "oeedsplanted",
    "gsmg.i/thsei",
]

candidates = set()

# Direct test on salph and p32
for v in yb_primes_values + matrix_values + archi_values + yinyang_values:
    candidates.add(v.encode())
    candidates.add(hashlib.sha256(v.encode()).hexdigest().encode())
    candidates.add(hashlib.sha256(v.encode()).digest())

# Recipe test for cosmic:
for yb in yb_primes_values:
    for ms in ["matrixsumlist", "6108766549978798108108736759668"]:
        for ac in ["lastwordsbeforearchichoice", "goodlucknever"]:
            for yy in yinyang_values:
                for sep in ["", " "]:
                    combo = f"{yb}{sep}{ms}{sep}{ac}{sep}{yy}"
                    candidates.add(combo.encode())
                    candidates.add(hashlib.sha256(combo.encode()).hexdigest().encode())
                    candidates.add(hashlib.sha256(combo.encode()).digest())

print(f"Total candidates: {len(candidates)}")
hits = 0
for idx, cand in enumerate(candidates):
    if test_pw(cand, f"Cand #{idx}"):
        hits += 1
        break

print(f"Tested {len(candidates)} candidates. Hits: {hits}")

