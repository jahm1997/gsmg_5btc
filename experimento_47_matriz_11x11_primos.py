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

prime_121 = "bbbbbgaehgbhhfffccecebiagfbhgdageghhcfgigagefaaggaeehaccfibacgagiidbighfahehcbehhdfheaffhadchhcfcfhgeggfabfieefaiccbibhhc"

# Linearizations
grid = [prime_121[i*11:(i+1)*11] for i in range(11)]
rows = ["".join(r) for r in grid]
cols = ["".join(grid[r][c] for r in range(11)) for c in range(11)]
diag1 = "".join(grid[i][i] for i in range(11))
diag2 = "".join(grid[i][10-i] for i in range(11))

# Row sums and Col sums (a=1..i=9)
r_sums = [sum(ord(c) - ord('a') + 1 for c in r) for r in rows]
c_sums = [sum(ord(grid[r][c]) - ord('a') + 1 for r in range(11)) for c in range(11)]

cands = []
cands.append((prime_121, "prime_121_flat"))
cands.append((prime_121[::-1], "prime_121_rev"))
cands.append(("".join(cols), "prime_121_cols"))
cands.append((diag1, "diag1"))
cands.append((diag2, "diag2"))
cands.append((diag1 + diag2, "diags"))

# Sum strings
s_rsums = "".join(str(s) for s in r_sums)
s_csums = "".join(str(s) for s in c_sums)
cands.append((s_rsums, "row_sums"))
cands.append((s_csums, "col_sums"))
cands.append((s_rsums + s_csums, "row_col_sums"))
cands.append((s_csums + s_rsums, "col_row_sums"))

# Base 9 / Base 10 of prime_121
num9 = 0
for c in prime_121:
    num9 = num9 * 9 + (ord(c) - ord('a'))
cands.append((str(num9), "num9_str"))
cands.append((hex(num9)[2:], "num9_hex"))

num10 = 0
for c in prime_121:
    num10 = num10 * 10 + (ord(c) - ord('a') + 1)
cands.append((str(num10), "num10_str"))
cands.append((hex(num10)[2:], "num10_hex"))

# Cosmic recipes
msl = "3987575230296120218219225365529729172187312719234157379187150"
arch = "lastwordsbeforearchichoice"
ybp = "2347"

for item, ilbl in [
    (s_rsums, "rsums"),
    (s_csums, "csums"),
    (diag1, "diag1"),
    (diag2, "diag2"),
    (prime_121[:32], "p121_32"),
]:
    cands.append((ybp + msl + arch + item, f"cosmic_ybp_yy:{ilbl}"))
    cands.append((item + msl + arch + "yinyang", f"cosmic_item_ybp:{ilbl}"))

print(f"Total candidatos: {len(cands)}")
stats = {"total": 0, "hits": 0}

for val, lbl in cands:
    test_pw(val, lbl, stats)

print(f"Total decrypts: {stats['total']} | Hits: {stats['hits']}")

