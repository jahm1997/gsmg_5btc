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

# Shard values
rot_vals = [-34, 39, -47, 26, 51, 42, -44]
rot_abs = [34, 39, 47, 26, 51, 42, 44]
dx_vals = [-72, 74, -84, 12, 86, -76, 72]
dy_vals = [-58, -62, -8, -92, 10, 78, 82]

candidates = set()

# String representations of shards
cands_raw = [
    "".join(str(x) for x in rot_abs),
    "".join(chr(x) for x in rot_abs if 32 <= x < 127),
    "".join(chr(ord('a') + (x % 26)) for x in rot_abs),
    "".join(chr(ord('A') + (x % 26)) for x in rot_abs),
    ",".join(str(x) for x in rot_vals),
    " ".join(str(x) for x in rot_vals),
    "".join(str(abs(x)) for x in dx_vals),
    "".join(str(abs(x)) for x in dy_vals),
    "shardBurst",
    "shardburst",
    "carrier anomaly",
    "carrieranomaly",
    "Trace program: running",
    "Trace program: running ",
    "Trace program running",
    "traceprogramrunning",
    "SYSTEM FAILURE",
    "system failure",
    "systemfailure",
    "The lights are off.",
    "The lights are off",
    "thelightsareoff",
    "Nine years of chaos ended. One mystery remains.",
    "nineyearsofchaosendedonemysteryremains",
    "Follow the white rabbit",
    "followthewhiterabbit",
]

for c in cands_raw:
    candidates.add(c.encode())
    candidates.add(hashlib.sha256(c.encode()).hexdigest().encode())
    candidates.add(hashlib.sha256(c.encode()).digest())

# Now: Receta Cósmica injecting shard keywords as yinyang:
yb = "yellowblueprimes"
ms = "matrixsumlist"
ac = "lastwordsbeforearchichoice"

for yy in ["shardburst", "systemfailure", "carrieranomaly", "thelightsareoff", "followthewhiterabbit"]:
    for sep in ["", " "]:
        combo = f"{yb}{sep}{ms}{sep}{ac}{sep}{yy}"
        candidates.add(combo.encode())
        candidates.add(hashlib.sha256(combo.encode()).hexdigest().encode())
        candidates.add(hashlib.sha256(combo.encode()).digest())

print(f"Total candidates to test: {len(candidates)}")
hits = 0
for idx, cand in enumerate(candidates):
    if test_pw(cand, f"Cand #{idx}"):
        hits += 1
        break

print(f"Done. Tested {len(candidates)}, Hits: {hits}")

