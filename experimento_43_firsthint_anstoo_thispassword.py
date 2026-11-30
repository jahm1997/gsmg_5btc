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
            hashlib.sha256(hashlib.sha256(pw.encode("utf-8")).hexdigest().encode("ascii")).hexdigest().encode("ascii"),
            hashlib.sha256(hashlib.sha256(pw.encode("utf-8")).digest()).digest(),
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
                        if pr >= 0.70 or b"Salted__" in pt or any(w in pt.lower() for w in [b"bitcoin", b"salvation", b"yinyang", b"5k", b"5h", b"5j", b"l1", b"l2", b"http"]):
                            print(f"\n[!!! HIT !!!] {oname} | {label} | pr={pr:.2f} | len={len(body)}")
                            print(f"Plaintext: {body[:150]}")
                            stats["hits"] += 1

# List of candidates for "our first hint is your last command" and "ans too"
cands = [
    # 1. "our first hint"
    "our first hint is your last command",
    "our first hint",
    "ourfirsthint",
    "ourfirsthintisyourlastcommand",
    "first hint",
    "firsthint",
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "https://gsmg.io/theseedisplanted",
    "the flower blossoms through what seems to be a concrete surface",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "Roses are White but often Red",
    "Roses are White but often Red. Yellow has a number and so does Blue.",
    "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado.",
    "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "rosesarewhitebutoftenred",
    "rosesarewhitebutoftenredyellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "rabbitsnest",
    "therabbitsnest",
    "hushhush",
    "hush hush",
    "Hush hush",
    "Hush hush.",
    
    # 2. "thispassword"
    "thispassword",
    "THISPASSWORD",
    "ThisPassword",
    "this password",
    "this_password",
    "lastwordsbeforearchichoice thispassword",
    "lastwordsbeforearchichoicethispassword",
    "thispasswordlastwordsbeforearchichoice",
    
    # 3. "ans", "ans too", "anstoo"
    "anstoo",
    "ans too",
    "ans_too",
    "ans",
    "answer",
    "answertoo",
    "answer too",
    
    # 4. Combinations of "thispassword" + answers
    "thispassword89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32thispassword",
    "thispassword IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "privatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "halfandbetterhalfandtheyalsoneedfundstolive",
    "HALF AND BETTER HALF",
    "half and better half",
    "halfandbetterhalf",
    "HALF",
    "BETTER HALF",
    "better half",
    "betterhalf",
    
    # 5. OpenSSL command syntax
    "openssl",
    "openssl enc -aes-256-cbc",
    "openssl enc -aes-256-cbc -d",
    "openssl enc -aes-256-cbc -d -a",
    "enc -aes-256-cbc -d -a",
    "-aes-256-cbc",
    "aes-256-cbc",
    "aes256cbc",
    "sha256",
    "shabef",
    
    # 6. SalPhaseIon title & URLs
    "SalPhaseIon",
    "salphaseion",
    "SALPHASEION",
    "SalPhaseIonCosmicDuality",
    "salphaseioncosmicduality",
    "SalPhaseIon and Cosmic Duality",
    "salphaseion and cosmic duality",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "GSMGIO5BTCPUZZLECHALLENGE",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
]

# Variations with newlines (enter)
extra = []
for c in cands:
    extra.append(c + "\n")
    extra.append(c + "\r\n")
cands.extend(extra)

print(f"Total candidatos: {len(cands)}")
stats = {"total": 0, "hits": 0}

for c in cands:
    test_pw(c, c[:30], stats)

print(f"Total decrypts: {stats['total']} | Hits: {stats['hits']}")

