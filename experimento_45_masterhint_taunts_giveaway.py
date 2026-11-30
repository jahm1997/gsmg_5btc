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

# The 8 tokens of the 161-byte Master Hint:
t1 = "yellowblueprimes"
t2 = "matrixsumlist"
t3 = "lastwordsbeforearchichoice"
t4 = "yinyang"
t5 = "wewontgiveawaythepassword"
t6 = "itsinfrontofyoureyesbutyourenotseeingit"
t7 = "verylaststepisatruegiveaway"
t8 = "promised"

# Actual values of ingredients:
v_ybp_list = ["2347", "yellowblueprimes", "711192331477179103127151167191", "23571113171923293147"]
v_msl_list = ["3987575230296120218219225365529729172187312719234157379187150", "matrixsumlist"]
v_arch_list = ["lastwordsbeforearchichoice", "thispassword", "enter"]
v_yy_list = ["yinyang", "yingyang", "taijitu", "halfandbetterhalf", "salvation"]

cands = []

# 1. Full 161-byte string
full_161 = t1 + t2 + t3 + t4 + t5 + t6 + t7 + t8
cands.append((full_161, "full_161"))
cands.append((".".join([t1, t2, t3, t4, t5, t6, t7, t8]), "full_161_dot"))
cands.append((" ".join([t1, t2, t3, t4, t5, t6, t7, t8]), "full_161_sp"))

# 2. Taunts alone
cands.append((t5 + t6 + t7 + t8, "taunts_concat"))
cands.append((t6 + t7 + t8, "taunts_678"))
cands.append((t7 + t8, "taunts_78"))
cands.append((t7, "t7_verylaststepisatruegiveaway"))
cands.append((t8, "t8_promised"))
cands.append((t6, "t6_itsinfrontofyoureyes..."))

# 3. What if the giveaway is: "promised" or "promise" or "true giveaway"?
for g in ["true giveaway", "truegiveaway", "promised", "promise", "a true giveaway", "atruegiveaway"]:
    cands.append((g, f"giveaway:{g}"))

# 4. Combinations of 4 ingredients with actual values
for ybp in v_ybp_list:
    for msl in v_msl_list:
        for arch in v_arch_list:
            for yy in v_yy_list:
                for sep in ["", ".", " ", "_"]:
                    s = sep.join([ybp, msl, arch, yy])
                    cands.append((s, f"4part:{sep}:{ybp[:4]}:{msl[:4]}:{arch[:4]}:{yy[:4]}"))

print(f"Total candidatos: {len(cands)}")
stats = {"total": 0, "hits": 0}

for val, lbl in cands:
    test_pw(val, lbl, stats)

print(f"Total decrypts: {stats['total']} | Hits: {stats['hits']}")

