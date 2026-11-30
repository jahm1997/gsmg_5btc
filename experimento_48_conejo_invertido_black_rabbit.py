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

rabbits = [
    # Black rabbit / Inverse rabbit (Yin to White Rabbit Yang)
    "black rabbit", "the black rabbit", "blackrabbit", "theblackrabbit",
    "follow the black rabbit", "followtheblackrabbit",
    "black rabbit's nest", "black rabbits nest", "blackrabbitsnest",
    "zwart konijn", "het zwarte konijn", "zwartkonijn", "hetzwartekonijn",
    "volg het zwarte konijn", "volghetzwartekonijn",
    "konijn op zijn kop", "omgekeerd konijn", "omgekeerde konijn",
    "upside down rabbit", "upsidedownrabbit", "inverted rabbit", "invertedrabbit",
    "reverse rabbit", "reverserabbit",
    "white rabbit black rabbit", "whiterabbitblackrabbit",
    "white and black rabbit", "black and white rabbit",
    "wit en zwart konijn", "zwart en wit konijn",
    "rabbit yin yang", "rabbityinyang", "yinyangrabbit",
    "two rabbits", "tworabbits", "twee konijnen", "tweekonijnen",
]

# Variations with 'g' pattern in 11x11 grid:
# In 11x11 grid, 'g' positions (row, col):
# (0,5), (0,9), (2,2), (2,6), (2,9), (3,0), (3,5), (3,7), (3,9), (4,3), (4,4), (5,6), (5,8), (6,3), (9,0), (9,2), (9,3)
g_coords = "05,09,22,26,29,30,35,37,39,43,44,56,58,63,90,92,93"
rabbits.append(g_coords)
rabbits.append(g_coords.replace(",", ""))

# Also test combining dbbi and faed with an inverted rabbit or inverted letters:
# Reorganizar dbbi y faed como propuso el usuario:
# Interleave (interpolar una letra de dbbi y una de faed):
dbbi_str = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed_str = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

interleaved = "".join(dbbi_str[i] + faed_str[i] for i in range(len(dbbi_str)))
rabbits.append(interleaved)
rabbits.append(interleaved + faed_str[len(dbbi_str):])

# Reverse of dbbi + faed
rabbits.append((dbbi_str + faed_str)[::-1])
rabbits.append(dbbi_str[::-1] + faed_str[::-1])
rabbits.append(faed_str[::-1] + dbbi_str[::-1])

# Inverted alphabet (a->i, b->h, c->g, d->f, e->e, f->d, g->c, h->b, i->a)
inv_dbbi = "".join(chr(ord('a') + (ord('i') - ord(c))) for c in dbbi_str)
inv_faed = "".join(chr(ord('a') + (ord('i') - ord(c))) for c in faed_str)
rabbits.append(inv_dbbi)
rabbits.append(inv_faed)
rabbits.append(inv_dbbi + inv_faed)
rabbits.append(dbbi_str + inv_faed)
rabbits.append(inv_dbbi + faed_str)

cands = []
for r in rabbits:
    cands.append((r, f"rabbit:{r[:25]}"))
    cands.append((r.upper(), f"rabbit_upper:{r[:25]}"))
    cands.append((r.title(), f"rabbit_title:{r[:25]}"))

# Add to cosmic 4-part combine
msl = "3987575230296120218219225365529729172187312719234157379187150"
arch = "lastwordsbeforearchichoice"
ybp = "2347"

for w in ["blackrabbit", "theblackrabbit", "hetzwartekonijn", "zwartkonijn", "upsidedownrabbit", "invertedrabbit"]:
    for sep in ["", ".", " "]:
        cands.append((sep.join([ybp, msl, arch, w]), f"cosmic:{w}:{sep}"))

print(f"Total candidatos: {len(cands)}")
stats = {"total": 0, "hits": 0}

for val, lbl in cands:
    test_pw(val, lbl, stats)

print(f"Total decrypts: {stats['total']} | Hits: {stats['hits']}")

