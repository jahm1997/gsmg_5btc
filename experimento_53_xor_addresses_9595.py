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

cands = [
    # 1. XOR, ADD, SUB of the two hash160s
    ("e2915a2d28cb813694f3ff37519595d804a1f432", "xor_hex"),
    (bytes.fromhex("e2915a2d28cb813694f3ff37519595d804a1f432"), "xor_raw"),
    ("f4199aadd60be1c6e6f3ff4765991518d8d908ba", "add_hex"),
    (bytes.fromhex("f4199aadd60be1c6e6f3ff4765991518d8d908ba"), "add_raw"),
    ("5e91ca25d84981368cedebe931756d2804616c0e", "sub_hex"),
    (bytes.fromhex("5e91ca25d84981368cedebe931756d2804616c0e"), "sub_raw"),
    
    # 2. Base58 ADD and SUB mod 58
    ("1NLxE1cLhQ3CEUkEeh2s4y7u2ry1HdUpTD", "b58_add"),
    ("1AYkJ1z4bUj4eQaegwLbzw7davMsdbAtu5", "b58_sub"),
    
    # 3. 9595 connection
    ("9595", "9595"),
    ("95101", "95101"),
    ("10195", "10195"),
    ("friends/family together", "msg_9595_txt"),
    ("friends and family together", "msg_9595_and"),
    ("friendsandfamilytogether", "msg_9595_concat"),
]

# Add to cosmic recipe as ingredient 4
msl = "3987575230296120218219225365529729172187312719234157379187150"
arch = "lastwordsbeforearchichoice"
ybp = "2347"

for val, lbl in [
    ("e2915a2d28cb813694f3ff37519595d804a1f432", "xor_hex"),
    ("1NLxE1cLhQ3CEUkEeh2s4y7u2ry1HdUpTD", "b58_add"),
    ("1AYkJ1z4bUj4eQaegwLbzw7davMsdbAtu5", "b58_sub"),
    ("9595", "9595"),
]:
    for sep in ["", ".", " "]:
        cands.append((sep.join([ybp, msl, arch, val]), f"cosmic:{lbl}:{sep}"))
        cands.append((sep.join([val, msl, arch, ybp]), f"cosmic_rev:{lbl}:{sep}"))

print(f"Total candidatos: {len(cands)}")
stats = {"total": 0, "hits": 0}

for val, lbl in cands:
    test_pw(val, lbl, stats)

print(f"Total decrypts: {stats['total']} | Hits: {stats['hits']}")

