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

# Line 1 alone
b64_line1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
raw_line1 = base64.b64decode(b64_line1)
ORACLES["salph_line1"] = (raw_line1[8:16], raw_line1[16:])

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
                if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" in clean.lower() or (clean.startswith(b"5") and len(clean) >= 51) or (clean.startswith(b"K") and len(clean) >= 51) or (clean.startswith(b"L") and len(clean) >= 51):
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {oname} ({md})!!! 🎉🎉🎉")
                    print(f"Desc: {desc}")
                    print(f"Key ({len(pw_bytes)}B): {pw_bytes[:60]}")
                    print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                    return True
    return False

candidates = set()

# 1. Poema "Roses are White but often Red"
lines = [
    "Roses are White but often Red.",
    "Roses are White but often Red",
    "roses are white but often red",
    "Yellow has a number and so does Blue.",
    "Yellow has a number and so does Blue",
    "yellow has a number and so does blue",
    "Go back to the first puzzle piece without further ado.",
    "Go back to the first puzzle piece without further ado",
    "go back to the first puzzle piece without further ado",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more",
    "it might have shown you only one door beware that the rabbits nest may contain a whole lot more",
    "Roses are White but often Red.\nYellow has a number and so does Blue.\nGo back to the first puzzle piece without further ado.\n\nIt might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
]

for l in lines:
    candidates.add((l.encode(), f"poem_line: {l[:20]}"))
    candidates.add((hashlib.sha256(l.encode()).hexdigest().encode(), f"sha(poem_line): {l[:20]}"))
    candidates.add((hashlib.sha256(l.encode()).digest(), f"sha_bytes(poem_line): {l[:20]}"))

# 2. Yellow has a number and so does Blue: Yellow=24, Blue=76
yb_nums = [
    "2476", "7624", "24 76", "76 24", "24,76", "76,24",
    "yellow24blue76", "blue76yellow24", "Yellow 24 Blue 76",
    "yellow=24,blue=76", "yellow:24,blue:76",
    "24", "76", "100",
    "51923711131723",
]
for yb in yb_nums:
    candidates.add((yb.encode(), f"yb_num: {yb}"))
    candidates.add((hashlib.sha256(yb.encode()).hexdigest().encode(), f"sha(yb): {yb}"))

# 3. Last command hypotheses
cmds = [
    "follow the white rabbit",
    "Follow the white rabbit.",
    "Follow the white rabbit",
    "follow the rabbit",
    "the flower blossoms through what seems to be a concrete surface",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "HASHTHETEXT",
    "hashthetext",
    "hash the text",
    "hash the text on the image",
    "sha256(GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe)",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "curl -d \"password=theflowerblossomsthroughwhatseemstobeaconcretesurface\" https://gsmg.io/phase1verification",
    "curl https://gsmg.io/theseedisplanted",
    "enter",
    "thispassword",
    "anstoo",
]
for c in cmds:
    candidates.add((c.encode(), f"cmd: {c[:25]}"))
    candidates.add((hashlib.sha256(c.encode()).hexdigest().encode(), f"sha(cmd): {c[:25]}"))
    candidates.add((f"{c}\nthispassword".encode(), f"cmd+\\n+thispw"))
    candidates.add((f"thispassword\n{c}".encode(), f"thispw+\\n+cmd"))

# 4. Lucy, ycul, creator names & palindromes 2442, 1441
names_lucy = [
    "lucy", "ycul", "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "better half", "betterhalf", "half and better half", "halfandbetterhalf",
    "jeroen", "neorej", "bogers", "sregob", "jeroen bogers", "sregob neorej",
    "jrk bgrt", "trgb krj", "jrk", "krj", "sowut", "tuwos",
]
pals = ["", "2442", "1441", "4100", "24", "42", "14", "41"]

for n in names_lucy:
    for p in pals:
        comb = f"{n}{p}".strip()
        candidates.add((comb.encode(), f"lucy_pal: {comb}"))
        candidates.add((hashlib.sha256(comb.encode()).hexdigest().encode(), f"sha(lucy_pal): {comb}"))
        if p:
            comb2 = f"{n} {p}".strip()
            candidates.add((comb2.encode(), f"lucy_pal_space: {comb2}"))
            candidates.add((hashlib.sha256(comb2.encode()).hexdigest().encode(), f"sha(lucy_pal_space): {comb2}"))

print(f"Total candidates in Exp 216: {len(candidates)}")

hits = 0
for cand, desc in candidates:
    if test_pw(cand, desc):
        hits += 1
        break

print(f"Exp 216 finished. Total tested: {len(candidates)}, Hits: {hits}")

