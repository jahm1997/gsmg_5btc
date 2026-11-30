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

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

# Inverted alphabet (a <-> i, b <-> h, c <-> g, d <-> f, e <-> e)
inv_dbbi = "".join(chr(ord('a') + (ord('i') - ord(c))) for c in dbbi)
inv_faed = "".join(chr(ord('a') + (ord('i') - ord(c))) for c in faed)

cands = []

# Variations of dbbi and faed as ingredients 1 and 4 in Cosmic
msl_options = ["3987575230296120218219225365529729172187312719234157379187150", "matrixsumlist"]
arch_options = ["lastwordsbeforearchichoice"]

dbbi_variants = [dbbi, inv_dbbi, dbbi[::-1], inv_dbbi[::-1], "2347", "yellowblueprimes"]
faed_variants = [faed, inv_faed, faed[::-1], inv_faed[::-1], "yinyang", "yingyang", "salvation"]

for d in dbbi_variants:
    for f in faed_variants:
        for msl in msl_options:
            for arch in arch_options:
                for sep in ["", ".", " "]:
                    # Forward recipe: 1 . 2 . 3 . 4
                    cands.append((sep.join([d, msl, arch, f]), f"cosmic_fwd:{sep}"))
                    # Inverted order: 4 . 3 . 2 . 1
                    cands.append((sep.join([f, arch, msl, d]), f"cosmic_rev:{sep}"))
                    # Swapped: 4 . 2 . 3 . 1
                    cands.append((sep.join([f, msl, arch, d]), f"cosmic_swap:{sep}"))

# Standalone combos of dbbi and faed
cands.append((dbbi + faed, "dbbi+faed"))
cands.append((faed + dbbi, "faed+dbbi"))
cands.append((inv_dbbi + inv_faed, "inv_dbbi+inv_faed"))
cands.append((inv_faed + inv_dbbi, "inv_faed+inv_dbbi"))
cands.append((dbbi + inv_faed, "dbbi+inv_faed"))
cands.append((inv_dbbi + faed, "inv_dbbi+faed"))

print(f"Total candidatos: {len(cands)}")
stats = {"total": 0, "hits": 0}

for val, lbl in cands:
    test_pw(val, lbl, stats)

print(f"Total decrypts: {stats['total']} | Hits: {stats['hits']}")

