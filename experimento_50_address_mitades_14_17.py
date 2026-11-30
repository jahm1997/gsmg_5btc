import hashlib, base64
from Crypto.Cipher import AES

DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
def load_blob(fn):
    with open(f"{DIR}\\{fn}", "r") as f:
        raw = base64.b64decode(f.read().strip())
    assert raw[:8] == b"Salted__"
    return raw[8:16], raw[16:]

oracles = {
    "salph_inner": load_blob("ct_salphaseion.txt"),
    "p32_trailing": load_blob("ct_p32_trailing.txt"),
    "urlblob": load_blob("ct_urlblob.txt"),
    "cosmic": load_blob("ct_cosmic.txt"),
}

def evp_bytes_to_key(password: bytes, salt: bytes, hash_fn=hashlib.sha256):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hash_fn(prev + password + salt).digest()
        d += prev
    return d[:32], d[32:48]

def test_pw(pw, label, stats):
    if isinstance(pw, str):
        pw_bytes_list = [
            pw.encode("utf-8"),
            hashlib.sha256(pw.encode("utf-8")).hexdigest().encode("ascii"),
            hashlib.sha256(pw.encode("utf-8")).digest(),
        ]
    elif isinstance(pw, bytes):
        pw_bytes_list = [
            pw,
            hashlib.sha256(pw).hexdigest().encode("ascii"),
            hashlib.sha256(pw).digest(),
        ]
    else:
        return

    for pb in pw_bytes_list:
        for hfn in [hashlib.sha256, hashlib.md5]:
            for oname, (salt, ct) in oracles.items():
                stats["total"] += 1
                key, iv = evp_bytes_to_key(pb, salt, hfn)
                pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    body = pt[:-pad]
                    if len(body) > 0:
                        pr = sum(1 for b in body if 32 <= b <= 126 or b in (9, 10, 13)) / len(body)
                        if pr >= 0.70 or b"Salted__" in pt or any(w in pt.lower() for w in [b"bitcoin", b"salvation", b"yinyang", b"5k", b"5h", b"5j", b"l1", b"l2"]):
                            print(f"\n[!!! HIT !!!] {oname} | {label} | pr={pr:.2f} | len={len(body)}")
                            print(f"Plaintext: {body[:150]}")
                            stats["hits"] += 1

addr1 = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
addr2 = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"

# Splittings of addr1 (34 chars):
# 17 / 17
h1_17 = addr1[:17]  # "1GSMG1JC9wtdSwfwA"
h2_17 = addr1[17:]  # "pgj2xcmJPAwx7prBe"

# 6 (vanity) + 14 + 14:
vanity = addr1[:6]   # "1GSMG1"
tail14_a = addr1[6:20] # "JC9wtdSwfwApgj"
tail14_b = addr1[20:]  # "2xcmJPAwx7prBe"

# Base58 decode of addr1
import base58
raw_addr1 = base58.b58decode(addr1)
hash160_addr1 = raw_addr1[1:21] # 20 bytes RIPEMD160
chk_addr1 = raw_addr1[21:]      # 4 bytes checksum

# Splittings of addr2 (34 chars):
h1_addr2 = addr2[:17]
h2_addr2 = addr2[17:]
raw_addr2 = base58.b58decode(addr2)
hash160_addr2 = raw_addr2[1:21]

cands = []

# 1. Direct address parts
for a in [addr1, addr2, vanity, h1_17, h2_17, tail14_a, tail14_b, h1_addr2, h2_addr2]:
    cands.append((a, f"addr_part:{a}"))
    cands.append((a.lower(), f"addr_part_lower:{a}"))
    cands.append((a.upper(), f"addr_part_upper:{a}"))

# 2. Hex of Hash160
cands.append((hash160_addr1.hex(), "hash160_addr1_hex"))
cands.append((hash160_addr2.hex(), "hash160_addr2_hex"))
cands.append((hash160_addr1, "hash160_addr1_raw"))
cands.append((hash160_addr2, "hash160_addr2_raw"))

# 3. Two halves combined (Yin-Yang)
cands.append((h1_17 + h2_17, "h1_17+h2_17"))
cands.append((h2_17 + h1_17, "h2_17+h1_17"))
cands.append((tail14_a + tail14_b, "tail14_a+tail14_b"))
cands.append((tail14_b + tail14_a, "tail14_b+tail14_a"))

# 4. Two addresses combined (Half and Better Half)
cands.append((addr1 + addr2, "addr1+addr2"))
cands.append((addr2 + addr1, "addr2+addr1"))
cands.append((addr1 + " " + addr2, "addr1 sp addr2"))
cands.append((addr1 + ":" + addr2, "addr1:addr2"))

# 5. Cosmic recipes with address halves as ingredient 4 (yinyang)
msl = "3987575230296120218219225365529729172187312719234157379187150"
arch = "lastwordsbeforearchichoice"
ybp = "2347"

for item in [h1_17, h2_17, tail14_a, tail14_b, vanity, addr1, addr2, hash160_addr1.hex()]:
    for sep in ["", ".", " "]:
        cands.append((sep.join([ybp, msl, arch, item]), f"cosmic_addr:{item[:6]}:{sep}"))
        cands.append((sep.join([item, msl, arch, ybp]), f"cosmic_rev_addr:{item[:6]}:{sep}"))

print(f"Total candidatos: {len(cands)}")
stats = {"total": 0, "hits": 0}

for val, lbl in cands:
    test_pw(val, lbl, stats)

print(f"Total decrypts: {stats['total']} | Hits: {stats['hits']}")

