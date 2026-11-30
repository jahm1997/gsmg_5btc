import hashlib, base64
from Crypto.Cipher import AES

def load_oracle(fn):
    raw = open(f"puzzles/gsmg_5btc/{fn}", "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
}

# Line 1 alone
b64_line1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
raw_line1 = base64.b64decode(b64_line1)
ORACLES["salph_line1"] = (raw_line1[8:16], raw_line1[16:])

def evp(pw: bytes, salt: bytes, md="md5"):
    out = b""; d_i = b""
    while len(out) < 48:
        d_i = hashlib.new(md, d_i + pw + salt).digest()
        out += d_i
    return out[:32], out[32:48]

def test_pw(pw_bytes, desc=""):
    for oname, (salt, ct) in ORACLES.items():
        for md in ("md5", "sha256"):
            k, iv = evp(pw_bytes, salt, md)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
                ratio = printable / max(1, len(clean))
                if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" in clean.lower() or (clean.startswith(b"5") and len(clean) >= 51) or (clean.startswith(b"K") and len(clean) >= 51) or (clean.startswith(b"L") and len(clean) >= 51):
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {oname} ({md})!!! 🎉🎉🎉")
                    print(f"Desc: {desc}")
                    print(f"Key ({len(pw_bytes)}B): {pw_bytes[:60]}")
                    print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                    return True
    return False

# encode_cfob
def encode_cfob(text):
    h = text.encode().hex()
    n = int(h, 16)
    digits = str(n)
    mapping = {str(i+1): chr(ord('a')+i) for i in range(9)}
    mapping['0'] = 'o'
    return ''.join(mapping[d] for d in digits)

def digits_to_cfob(digits_str):
    mapping = {str(i+1): chr(ord('a')+i) for i in range(9)}
    mapping['0'] = 'o'
    return ''.join(mapping[d] for d in digits_str)

candidates = set()

# Vector 1: Hashes SHA-256 converted to Base 10 and encode_cfob
core_seeds = [
    "theseedisplanted",
    "the seed is planted",
    "gsmg.io/theseedisplanted",
    "https://gsmg.io/theseedisplanted",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "thispassword",
    "this password",
    "ourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "yinyang",
    "salvation",
    "thematrixhasyou",
    "selfgoodlucknever",
    "yourselfselfgoodlucknever",
]

for s in core_seeds:
    h = hashlib.sha256(s.encode()).hexdigest()
    # 1. Decimal representation of the hash (str(int(h, 16)))
    n_dec = str(int(h, 16))
    candidates.add((n_dec.encode(), f"dec_sha({s[:20]})"))
    # 2. CFOB representation of the hash
    cfob_h = digits_to_cfob(n_dec)
    candidates.add((cfob_h.encode(), f"cfob_sha({s[:20]})"))
    # 3. Hash of the decimal and hash of the cfob
    candidates.add((hashlib.sha256(n_dec.encode()).hexdigest().encode(), f"sha(dec_sha)"))
    candidates.add((hashlib.sha256(cfob_h.encode()).hexdigest().encode(), f"sha(cfob_sha)"))

# Vector 2: /phase1verification and HTTP POST forms
phase1_cands = [
    "phase1verification",
    "/phase1verification",
    "https://gsmg.io/phase1verification",
    "password=thispassword",
    "password=theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "password=theseedisplanted",
    "password=GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "password=89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "<form method=\"post\" action=\"/phase1verification\"><input type=\"password\" name=\"password\"> <input type=\"submit\"></form>",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "the flower blossoms through what seems to be a concrete surface",
    # Telegram #225 hash:
    "5ac40783f98c8c7f078a6d4b584eb2f208c2a9a8be177b9666cf403cfb069d2a",
    "password=5ac40783f98c8c7f078a6d4b584eb2f208c2a9a8be177b9666cf403cfb069d2a",
]

for p in phase1_cands:
    candidates.add((p.encode(), f"phase1: {p[:25]}"))
    h_p = hashlib.sha256(p.encode()).hexdigest()
    candidates.add((h_p.encode(), f"sha(phase1): {p[:25]}"))
    # Combined with enter and thispassword
    candidates.add((f"{p}\nthispassword".encode(), f"phase1+\\n+thispw"))
    candidates.add((f"thispassword\n{p}".encode(), f"thispw+\\n+phase1"))
    candidates.add((hashlib.sha256(f"{p}\nthispassword".encode()).hexdigest().encode(), f"sha(p+\\n+thispw)"))

# Vector 3: Concatenation of SalPhaseIon tokens
tokens = ["matrixsumlist", "lastwordsbeforearchichoice", "thispassword"]
for sep in ["", " ", "\n", "z"]:
    c_tokens = sep.join(tokens)
    candidates.add((c_tokens.encode(), f"tokens_{sep}"))
    candidates.add((hashlib.sha256(c_tokens.encode()).hexdigest().encode(), f"sha(tokens_{sep})"))

# Vector 4: Base 9 decoding of dbbi and faed
dbbi_str = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed_str = "faedggeedfcfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehbahbaigceifgbfgefgaifabifagaegeacgbbeagfggeeggfabacgfcdbeiffaafcidahgdeefghhcggaegdebhhgegehcegadfbdiafgefcfcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegfaedggfiiciiiififhggcgfgdcdggef cbeeigefibgibggghhfbcgifdehedfdagicdbzicgaiedaehahghhcihdghfhbiicecbiichihhiiigiddgehhdfdchcbafgfbhaheagegecafehgcffggggcagfhhghbaihidieh hfdeggdgcihggggghadahgigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeifdgfdhieeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgig faaiggagbeiichiedifbehgbccahhbbiibibbibdcbahaidhfahiihi"

# Test Base 9: a=0..i=8
for name, s in [("dbbi", dbbi_str), ("faed", faed_str[:200])]:
    # Mode A: a=0..i=8
    n_base9 = 0
    for char in s:
        if 'a' <= char <= 'i':
            n_base9 = n_base9 * 9 + (ord(char) - ord('a'))
    h_b9 = hex(n_base9)[2:]
    if len(h_b9) % 2 != 0: h_b9 = "0" + h_b9
    try:
        raw_b9 = bytes.fromhex(h_b9)
        printable = sum(1 for b in raw_b9 if 32 <= b < 127) / max(1, len(raw_b9))
        print(f"Base 9 (a=0..8) {name}: len={len(raw_b9)}B, printable={printable:.2f}")
        if printable > 0.50:
            print(f"  Sample: {raw_b9[:60]}")
        candidates.add((raw_b9, f"b9_raw_{name}"))
        candidates.add((raw_b9.hex().encode(), f"b9_hex_{name}"))
    except: pass

    # Mode B: a=1..i=9 (Bijective base 9)
    n_base9_b = 0
    for char in s:
        if 'a' <= char <= 'i':
            n_base9_b = n_base9_b * 9 + (ord(char) - ord('a') + 1)
    h_b9_b = hex(n_base9_b)[2:]
    if len(h_b9_b) % 2 != 0: h_b9_b = "0" + h_b9_b
    try:
        raw_b9_b = bytes.fromhex(h_b9_b)
        printable_b = sum(1 for b in raw_b9_b if 32 <= b < 127) / max(1, len(raw_b9_b))
        print(f"Base 9 (a=1..9) {name}: len={len(raw_b9_b)}B, printable={printable_b:.2f}")
        candidates.add((raw_b9_b, f"b9b_raw_{name}"))
    except: pass

print(f"\nTotal candidates in Exp 215: {len(candidates)}")

hits = 0
for cand, desc in candidates:
    if test_pw(cand, desc):
        hits += 1
        break

print(f"Exp 215 finished. Total tested: {len(candidates)}, Hits: {hits}")

