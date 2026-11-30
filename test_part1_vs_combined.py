import base64
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Part 1 data:
part1_b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
part1_bytes = base64.b64decode(part1_b64)

salt1 = part1_bytes[8:16]
ct1 = part1_bytes[16:]
print("Salt 1:", salt1.hex())
print("CT 1 len:", len(ct1), "bytes (", len(ct1)//16, "blocks )")

# Part 2 data:
part2_b64 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
part2_bytes = base64.b64decode(part2_b64)
print("Part 2 bytes len:", len(part2_bytes), "bytes (", len(part2_bytes)//16, "blocks )")

# Combined data:
comb_bytes = base64.b64decode(part1_b64 + part2_b64)
salt_comb = comb_bytes[8:16]
ct_comb = comb_bytes[16:]
print("Comb salt:", salt_comb.hex())
print("Comb CT len:", len(ct_comb), "bytes (", len(ct_comb)//16, "blocks )")

def evp_bytes_to_key(password: bytes, salt: bytes, hash_func=hashlib.sha256, key_len=32, iv_len=16):
    d, d_i = b'', b''
    while len(d) < (key_len + iv_len):
        d_i = hash_func(d_i + password + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Candidate passwords
base_passwords = [
    "thispassword",
    "this password",
    "thispassword\n",
    "thispassword ",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "ciaobellao",
    "ciao bella o",
    "theone",
    "our first hint is your last command",
    "our first hint is your last command\n",
    "our first hint",
    "your last command",
    "four first hint is your last command",
    "first hint",
    "last command",
    "HASHTHETEXT",
    "hashthetext",
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "point to yin",
    "pointtoyin",
    "POINT TO YIN",
    "POINTTOYIN",
    "yin",
    "yang",
    "yinyang",
    "YIN",
    "YANG",
    "YINYANG",
    "yin yang",
    "YIN YANG",
    "note b",
    "NOTE B",
    "noteb",
    "NOTEB",
    "know hint",
    "KNOW HINT",
    "knowhint",
    "KNOWHINT",
    "soviet",
    "SOVIET",
    "for here even soviet",
    "FOR HERE EVEN SOVIET",
    "bit here reverse",
    "BIT HERE REVERSE",
    "bithereverse",
    "BITHEREVERSE",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "THEMATRIXHASYOU",
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "HALF AND BETTER HALF",
    "half and better half",
    "anstoo",
    "ans too",
    "shabef",
    "shabef anstoo",
    "shabef ans too",
    "enter",
    "ENTER"
]

# Add candidate yellowblueprimes
import json
with open('puzzles/gsmg_5btc/candidatos_yellowblueprimes.json', 'r', encoding='utf-8') as f:
    ybp_cand = json.load(f)
for c in ybp_cand:
    base_passwords.append(c['valor'])

print(f"Total base passwords: {len(base_passwords)}")

hits = []

# Test Part 1 alone AND Combined
targets = [
    ("Part 1 ALONE (32B CT)", salt1, ct1),
    ("Combined (80B CT)", salt_comb, ct_comb)
]

for tname, salt, ct in targets:
    for pwd_str in base_passwords:
        for pwd_bytes in [pwd_str.encode('utf-8'), hashlib.sha256(pwd_str.encode('utf-8')).digest(), hashlib.sha256(pwd_str.encode('utf-8')).hexdigest().encode('utf-8')]:
            for hfunc in [hashlib.sha256, hashlib.md5]:
                key, iv = evp_bytes_to_key(pwd_bytes, salt, hfunc)
                cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
                dec = cipher.decryptor()
                try:
                    pt = dec.update(ct) + dec.finalize()
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                        clean = pt[:-pad]
                        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                        ratio = printable / len(clean) if clean else 0
                        if ratio >= 0.60:
                            hits.append((tname, pwd_str, hfunc.__name__, clean, ratio))
                except Exception:
                    pass

print(f"Hits found: {len(hits)}")
for tname, pwd_str, hname, clean, ratio in hits:
    print(f"[{tname}] PWD: {pwd_str[:30]} | KDF: {hname} | Ratio: {ratio:.2f}")
    print(f"   PT: {clean}")

