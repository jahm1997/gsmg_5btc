import hashlib
from Crypto.Cipher import AES

# Load oracles
def load_blob(path):
    with open(path, "r") as f:
        b64 = f.read().strip()
    import base64
    raw = base64.b64decode(b64)
    assert raw[:8] == b"Salted__"
    return raw[8:16], raw[16:]

DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
oracles = {
    "salph_inner": load_blob(DIR + r"\ct_salphaseion.txt"),
    "p32_trailing": load_blob(DIR + r"\ct_p32_trailing.txt"),
    "urlblob": load_blob(DIR + r"\ct_urlblob.txt"),
    "cosmic": load_blob(DIR + r"\ct_cosmic.txt"),
}

def evp_bytes_to_key(password: bytes, salt: bytes, hash_fn=hashlib.sha256):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hash_fn(prev + password + salt).digest()
        d += prev
    return d[:32], d[32:48]

def test_passphrase(pw_str, label, stats):
    for pw_bytes in [
        pw_str.encode("utf-8"),
        hashlib.sha256(pw_str.encode("utf-8")).hexdigest().encode("ascii"),
        hashlib.sha256(pw_str.encode("utf-8")).digest(),
        hashlib.sha256(hashlib.sha256(pw_str.encode("utf-8")).hexdigest().encode("ascii")).hexdigest().encode("ascii"),
    ]:
        for hfn in [hashlib.sha256, hashlib.md5]:
            for oname, (salt, ct) in oracles.items():
                stats["total"] += 1
                key, iv = evp_bytes_to_key(pw_bytes, salt, hfn)
                pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
                # Check PKCS7 padding
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    body = pt[:-pad]
                    if len(body) > 0:
                        pr = sum(1 for b in body if 32 <= b <= 126 or b in (9, 10, 13)) / len(body)
                        if pr >= 0.75 or b"Salted__" in pt:
                            print(f"[HIT!] {oname} | {label} | pw={pw_str[:60]} | pr={pr:.2f} | {body[:80]}")
                            stats["hits"] += 1

dbbi_let = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed_let = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

dbbi = [ord(c) - ord('a') + 1 for c in dbbi_let]
faed = [ord(c) - ord('a') + 1 for c in faed_let]

# 1. Rank order of dbbi and faed
# dbbi: [2, 5, 6, 7, 8, 3, 9, 4, 1] -> in letters: b e f g h c i d a
# faed: [7, 9, 5, 8, 6, 1, 3, 4, 2] -> in letters: g i e h f a c d b
rank_dbbi_most = [2, 5, 6, 7, 8, 3, 9, 4, 1]
rank_dbbi_least = list(reversed(rank_dbbi_most))
rank_faed_most = [7, 9, 5, 8, 6, 1, 3, 4, 2]
rank_faed_least = list(reversed(rank_faed_most))

# Wait: what if rank_dbbi maps digit -> 0..8 or 1..9?
# Or what if the two permutations map to each other: sigma(d) = rank_faed[rank_dbbi.index(d)]?
cands = set()

for name, perm in [
    ("rank_dbbi_most", rank_dbbi_most),
    ("rank_dbbi_least", rank_dbbi_least),
    ("rank_faed_most", rank_faed_most),
    ("rank_faed_least", rank_faed_least),
]:
    # Direct strings of the permutation
    s_num = "".join(str(x) for x in perm)
    s_let = "".join(chr(ord('a') + x - 1) for x in perm)
    cands.add(s_num)
    cands.add(s_let)
    # Map dbbi and faed through perm (where perm[0] -> 0..8 or 1..9)
    map0 = {d: i for i, d in enumerate(perm)}
    map1 = {d: i+1 for i, d in enumerate(perm)}
    for block_name, blk in [("dbbi", dbbi), ("faed", faed)]:
        mapped0 = [map0[x] for x in blk]
        mapped1 = [map1[x] for x in blk]
        cands.add("".join(str(x) for x in mapped0))
        cands.add("".join(str(x) for x in mapped1))
        cands.add("".join(chr(ord('a') + x - 1) if x > 0 else 'o' for x in mapped0))
        # Base 9 conversion of mapped0
        val = 0
        for x in mapped0:
            val = val * 9 + x
        cands.add(str(val))
        hx = hex(val)[2:]
        cands.add(hx)
        if len(hx) % 2 == 0:
            try:
                raw_b = bytes.fromhex(hx)
                cands.add(raw_b.decode('latin-1'))
            except Exception:
                pass
        # Pairs (2 digits in base 9 -> 0..80 -> ASCII + 32)
        for offset in [0, 32, 48, 64, 65, 96, 97]:
            pairs = [mapped0[i]*9 + mapped0[i+1] + offset for i in range(0, len(mapped0)-1, 2)]
            if all(0 <= p < 256 for p in pairs):
                cands.add("".join(chr(p) for p in pairs))
        # Triplets (3 digits in base 9 -> 0..728 -> mod 256 or mod 128)
        for modv in [128, 256]:
            trips = [(mapped0[i]*81 + mapped0[i+1]*9 + mapped0[i+2]) % modv for i in range(0, len(mapped0)-2, 3)]
            cands.add("".join(chr(p) for p in trips if 32 <= p <= 126))

# Also test the exact count vectors of dbbi and faed!
# dbbi counts for a..i: [3, 25, 8, 4, 18, 10, 10, 8, 5]
# faed counts for a..i: [54, 49, 52, 49, 69, 57, 107, 58, 75]
cnt_dbbi = [3, 25, 8, 4, 18, 10, 10, 8, 5]
cnt_faed = [54, 49, 52, 49, 69, 57, 107, 58, 75]
cands.add("".join(str(x) for x in cnt_dbbi))
cands.add(",".join(str(x) for x in cnt_dbbi))
cands.add("".join(chr(ord('a') + x - 1) for x in cnt_dbbi if 1 <= x <= 26)) # wait: 3,25,8,4,18,10,10,8,5 ARE ALL BETWEEN 1 AND 26!!
print("Espera!! Mira las frecuencias de a..i en dbbi:", cnt_dbbi)
print("Convertidas a letras (1=a..26=z):", "".join(chr(ord('a') + x - 1) for x in cnt_dbbi))
print("Convertidas a letras (0=a..25=z):", "".join(chr(ord('a') + x) for x in cnt_dbbi))
print("Espera!! Y las frecuencias de faed mod 26 o ASCII?:", [chr(x) for x in cnt_faed])

cands.add("".join(chr(ord('a') + x - 1) for x in cnt_dbbi))
cands.add("".join(chr(ord('a') + x) for x in cnt_dbbi))
cands.add("".join(chr(x) for x in cnt_faed))
cands.add("".join(str(x) for x in cnt_faed))

# Also test in Cosmic 4-part recipe!
msl = "3987575230296120218219225365529729172187312719234157379187150"
arch = "lastwordsbeforearchichoice"
extra_cosmic = set()
for c in list(cands):
    if len(c) < 120:
        extra_cosmic.add(c + msl + arch)
        extra_cosmic.add("2347" + msl + arch + c)
cands.update(extra_cosmic)

stats = {"total": 0, "hits": 0}
for c in cands:
    test_passphrase(c, "exp41", stats)

print(f"Total candidatos en Experimento 41: {len(cands)}")
print(f"Total decrypts en Experimento 41: {stats['total']} | Hits: {stats['hits']}")

