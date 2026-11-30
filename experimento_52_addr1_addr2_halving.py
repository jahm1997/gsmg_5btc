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

cands = [
    # Variations of Title + Address 2
    f"GSMGIO5BTCPUZZLECHALLENGE{addr2}",
    f"GSMGIO5BTCPUZZLECHALLENGE1{addr2}",
    f"GSMGIO5BTCPUZZLECHALLENGE2{addr2}",
    f"GSMG.IO 5 BTC PUZZLE CHALLENGE {addr2}",
    f"GSMG.IO 5 BTC PUZZLE CHALLENGE{addr2}",
    
    # Concatenations of both addresses (Yin and Yang)
    f"{addr1}{addr2}",
    f"{addr2}{addr1}",
    f"{addr1} {addr2}",
    f"{addr2} {addr1}",
    f"{addr1}:{addr2}",
    f"{addr2}:{addr1}",
    f"{addr1}_{addr2}",
    f"{addr2}_{addr1}",
    
    # Hashes of Address 1 and Address 2
    hashlib.sha256(addr1.encode("utf-8")).hexdigest(),
    hashlib.sha256(addr2.encode("utf-8")).hexdigest(),
    hashlib.sha256((addr1 + addr2).encode("utf-8")).hexdigest(),
    hashlib.sha256((addr2 + addr1).encode("utf-8")).hexdigest(),
    
    # 1GSMG1 alone
    "1GSMG1", "1gsmg1", "1GSMG1JC", "1gsmg1jc",
    "17ucy1", "17ucy1k9",
    "1GSMG117ucy1", "17ucy11GSMG1",
]

# Add to cosmic combine
msl = "3987575230296120218219225365529729172187312719234157379187150"
arch = "lastwordsbeforearchichoice"
ybp = "2347"

for a in [addr1, addr2, "1GSMG1", "17ucy1", hashlib.sha256(addr1.encode("utf-8")).hexdigest()]:
    cands.append(f"{ybp}{msl}{arch}{a}")
    cands.append(f"{ybp}.{msl}.{arch}.{a}")

print(f"Total candidatos: {len(cands)}")
stats = {"total": 0, "hits": 0}

for val in cands:
    test_pw(val, val[:25], stats)

print(f"Total decrypts: {stats['total']} | Hits: {stats['hits']}")

