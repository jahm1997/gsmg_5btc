import hashlib, base64
from Crypto.Cipher import AES

# Load oracles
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
                        if pr >= 0.70 or b"Salted__" in pt or any(w in pt.lower() for w in [b"bitcoin", b"salvation", b"yinyang", b"5k", b"5h", b"5j", b"l1", b"l2", b"k"]):
                            print(f"\n[!!! HIT !!!] {oname} | {label} | pr={pr:.2f} | len={len(body)}")
                            print(f"Plaintext: {body[:150]}")
                            stats["hits"] += 1

dbbi_str = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed_str = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

dbbi_bytes = dbbi_str.encode("ascii")
faed_bytes = faed_str.encode("ascii")

cands = []

# ==========================================
# CONJETURA 1 & VARIANTES DE YING-YANG
# ==========================================
yy_words = [
    "yinyang", "yin-yang", "yin_yang", "yin yang", "yingyang", "ying-yang", "ying_yang", "ying yang",
    "taijitu", "taiji", "yinandyang", "yin-and-yang", "yinandying", "yinyangyang",
    "halfandbetterhalf", "half and better half", "half_and_better_half",
    "half&betterhalf", "half & better half", "betterhalf", "thebetterhalf",
    "twohalves", "two halves", "twohemispheres", "two better hemispheres",
    "twobetterhemispheres", "eachhathoneandisone", "each hath one, and is one",
    "eachhathone", "andisone", "thegoodmorrow", "goodmorrow", "johndonne",
    "plato", "aristophanes", "symposium", "elbanquete", "banquete",
    "androgynous", "androgino", "androgyne", "mythofaristophanes",
    "chymicalwedding", "chymischehochzeit", "chemicalwedding", "christianrosenkreutz",
    "rosenkreutz", "salphaseion", "cosmicduality", "cosmic duality", "cosmic_duality",
    "solandluna", "sunandmoon", "sulfurandmercury", "saltandphase",
    "bipolarity", "polarity", "twoopposites", "coincidentiaoppositorum",
    "oppositesattract", "unionofopposites", "sacredmarriage", "hierosgamos",
]

for w in yy_words:
    cands.append((w, f"word:{w}"))
    cands.append((w.upper(), f"word_upper:{w}"))
    cands.append((w.capitalize(), f"word_cap:{w}"))

# ==========================================
# CONJETURA 2: COMBINACIONES Y XOR ENTRE DBBI Y FAED
# ==========================================
# (A) Concatenaciones
cands.append((dbbi_str + faed_str, "dbbi+faed"))
cands.append((faed_str + dbbi_str, "faed+dbbi"))

# (B) XOR de bytes entre dbbi y faed (repetir dbbi hasta longitud de faed)
xor_full = bytes([dbbi_bytes[i % len(dbbi_bytes)] ^ faed_bytes[i] for i in range(len(faed_bytes))])
cands.append((xor_full, "xor(dbbi_rep, faed)"))
xor_91 = bytes([dbbi_bytes[i] ^ faed_bytes[i] for i in range(len(dbbi_bytes))])
cands.append((xor_91, "xor(dbbi, faed[:91])"))

# (C) Suma / resta modular entre a..i (1..9 o 0..8)
dbbi_nums = [ord(c) - ord('a') for c in dbbi_str]
faed_nums = [ord(c) - ord('a') for c in faed_str]

# Sum mod 9 / mod 26
mod9_add = "".join(chr(ord('a') + (dbbi_nums[i % 91] + faed_nums[i]) % 9) for i in range(570))
mod9_sub = "".join(chr(ord('a') + (faed_nums[i] - dbbi_nums[i % 91]) % 9) for i in range(570))
mod26_add = "".join(chr(ord('a') + (dbbi_nums[i % 91] + faed_nums[i]) % 26) for i in range(570))
mod26_sub = "".join(chr(ord('a') + (faed_nums[i] - dbbi_nums[i % 91]) % 26) for i in range(570))

cands.append((mod9_add, "mod9_add(dbbi,faed)"))
cands.append((mod9_sub, "mod9_sub(faed,dbbi)"))
cands.append((mod26_add, "mod26_add(dbbi,faed)"))
cands.append((mod26_sub, "mod26_sub(faed,dbbi)"))

# Invertido / complemento (a <-> i, b <-> h, c <-> g, d <-> f, e <-> e)
comp_dbbi = "".join(chr(ord('a') + (8 - (ord(c) - ord('a')))) for c in dbbi_str)
comp_faed = "".join(chr(ord('a') + (8 - (ord(c) - ord('a')))) for c in faed_str)
cands.append((comp_dbbi, "comp_dbbi"))
cands.append((comp_faed, "comp_faed"))
cands.append((dbbi_str + comp_faed, "dbbi+comp_faed"))
cands.append((comp_dbbi + faed_str, "comp_dbbi+faed"))
cands.append((comp_dbbi + comp_faed, "comp_dbbi+comp_faed"))

# Reverse (espejo)
cands.append((dbbi_str[::-1], "rev_dbbi"))
cands.append((faed_str[::-1], "rev_faed"))
cands.append((dbbi_str[::-1] + faed_str[::-1], "rev_dbbi+rev_faed"))
cands.append((faed_str[::-1] + dbbi_str[::-1], "rev_faed+rev_dbbi"))

# ==========================================
# CONJETURA 1: CAMINO PRINCIPAL + SALPHASEION (LAS DOS MITADES)
# ==========================================
# Las claves confirmadas de cada fase:
k_p1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
k_p2 = "causality"
k_p3 = "matrixsumlist"
k_p32 = "THEMATRIXHASYOU"
k_vic = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
k_sal = "HASHTHETEXT"
k_897 = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
k_words = "lastwordsbeforearchichoice"
k_pass = "thispassword"

halves = [
    (k_p1, k_sal),
    (k_p2, k_sal),
    (k_p3, k_sal),
    (k_p32, k_sal),
    (k_vic, k_sal),
    (k_p3, k_words),
    (k_p32, k_words),
    ("half", "betterhalf"),
    ("half", "better half"),
    ("yin", "yang"),
    ("yang", "yin"),
    ("sol", "luna"),
    ("sun", "moon"),
    ("matrixsumlist", "yinyang"),
    ("matrixsumlist", "salvation"),
    ("yellowblueprimes", "yinyang"),
    ("yellowblueprimes", "salvation"),
]

for h1, h2 in halves:
    for sep in ["", " ", "_", "-", "+", "&", ":"]:
        cands.append((h1 + sep + h2, f"dual:{h1}+{sep}+{h2}"))
        cands.append((h2 + sep + h1, f"dual:{h2}+{sep}+{h1}"))
        cands.append((h1.upper() + sep + h2.upper(), f"dual_upper:{h1}+{sep}+{h2}"))

# ==========================================
# COSMIC 4-PART COMBINE CON CADA CANDIDATO
# ==========================================
msl = "3987575230296120218219225365529729172187312719234157379187150"
arch = "lastwordsbeforearchichoice"
ybp = "2347"

cosmic_extras = []
for c_val, c_lbl in cands[:60]:
    if isinstance(c_val, str) and len(c_val) < 80:
        cosmic_extras.append((ybp + msl + arch + c_val, f"cosmic:{c_lbl}"))
        cosmic_extras.append((c_val + msl + arch + ybp, f"cosmic_rev:{c_lbl}"))
        cosmic_extras.append((ybp + " " + msl + " " + arch + " " + c_val, f"cosmic_sp:{c_lbl}"))

cands.extend(cosmic_extras)

print(f"Total candidatos generados: {len(cands)}")

stats = {"total": 0, "hits": 0}
for val, lbl in cands:
    test_pw(val, lbl, stats)

print(f"\nFinalizado Experimento 42.")
print(f"Total decrypts: {stats['total']} | Hits: {stats['hits']}")

