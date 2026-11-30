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

# Vowel expansions of "Jrk"
jrk_names = ["jorik", "jurek", "jerke", "jurk", "jark", "jerek", "jerrik", "jorick", "jurian", "jeroen"]

# Vowel expansions of "Bgrt"
bgrt_names = [
    "bogaert", "bogaart", "bogaard", "bogart", "bogert", "boomgaert",
    "burgert", "borghart", "borgart", "boogaert", "boogaart"
]

cands = []

# Standalone names
for j in jrk_names:
    for b in bgrt_names:
        cands.append((f"{j} {b}", f"name:{j}_{b}"))
        cands.append((f"{j}{b}", f"name_cat:{j}_{b}"))
        cands.append((f"{j.title()} {b.title()}", f"name_title:{j}_{b}"))
        cands.append((f"{j.title()}{b.title()}", f"name_cat_title:{j}_{b}"))

# Also test "Jrk Bgrt" variations directly
for sep in [" ", "", "_", "-"]:
    cands.append((f"jrk{sep}bgrt", f"jrk_bgrt:{sep}"))
    cands.append((f"Jrk{sep}Bgrt", f"Jrk_Bgrt:{sep}"))
    cands.append((f"JRK{sep}BGRT", f"JRK_BGRT:{sep}"))

# Suffixes with "sowut" / "so what"
for sw in ["sowut", "so wut", "sowhat", "so what"]:
    cands.append((sw, f"sw:{sw}"))
    cands.append((sw.title(), f"sw_title:{sw}"))
    cands.append((sw.upper(), f"sw_upper:{sw}"))

# Combinations with "1GSMG1"
for prefix in ["1GSMG1", "1gsmg1", "GSMG", "gsmg"]:
    for term in ["jrk", "sowut", "yinyang", "yingyang", "half", "betterhalf"]:
        cands.append((f"{prefix}{term}", f"{prefix}+{term}"))
        cands.append((f"{prefix} {term}", f"{prefix}+{term}"))
        cands.append((f"{term}{prefix}", f"{term}+{prefix}"))

# Cosmic combinations with Jorik Bogaert / Jrk Bgrt
msl = "3987575230296120218219225365529729172187312719234157379187150"
arch = "lastwordsbeforearchichoice"
ybp = "2347"

for n in ["jrkbgrt", "JrkBgrt", "jorikbogaert", "jurekbogart", "sowut", "1GSMG1"]:
    for sep in ["", ".", " "]:
        cands.append((sep.join([ybp, msl, arch, n]), f"cosmic_name:{n}:{sep}"))

print(f"Total candidatos: {len(cands)}")
stats = {"total": 0, "hits": 0}

for val, lbl in cands:
    test_pw(val, lbl, stats)

print(f"Total decrypts: {stats['total']} | Hits: {stats['hits']}")

