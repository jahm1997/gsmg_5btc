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
                        if pr >= 0.70 or b"Salted__" in pt or any(w in pt.lower() for w in [b"bitcoin", b"salvation", b"yinyang", b"5k", b"5h", b"5j", b"l1", b"l2", b"wederhelft"]):
                            print(f"\n[!!! HIT !!!] {oname} | {label} | pr={pr:.2f} | len={len(body)}")
                            print(f"Plaintext: {body[:150]}")
                            stats["hits"] += 1

terms = [
    # Dutch terms for better half / partner / couple / marriage
    "wederhelft", "mijn wederhelft", "de wederhelft", "mijnwederhelft", "dewederhelft",
    "echtpaar", "het echtpaar", "hetechtpaar", "huwelijk", "het huwelijk", "hethuwelijk",
    "echtgenoten", "man en vrouw", "manenvrouw", "twee mensen", "tweemensen",
    "twee personen", "tweepersonen", "levenspartner", "levensgezellen",
    "geliefden", "twee geliefden", "liefde", "partners", "samen",
    "vrienden en familie", "vriendenenfamilie", "vrienden en familie samen",
    
    # English terms
    "two people", "two persons", "twopeople", "twopersons",
    "two lovers", "twolovers", "husband and wife", "husbandandwife",
    "man and woman", "manandwoman", "soulmates", "soulmate", "twinflames", "twinflame",
    "good and evil", "goodandevil", "light and dark", "lightanddark",
    "light and darkness", "lightanddarkness", "order and chaos", "orderandchaos",
    
    # You won / victory
    "youwon", "you won", "you_won", "youhavewon", "you have won",
    "congratulations", "congratulationsyouwon", "you won the prize",
    "youwon5btc", "you won 5 btc", "you won 5btc",
    "youwonyinyang", "yinyangyouwon", "youwonyingyang", "yingyangyouwon",
    
    # Arithmetical remainders and gcd
    "5af66b768ee23e64df1f8bd4e311991d668e82b13ac8a296d2c1e1e9eecd67cc535f827f",
    "176710169193941859043603872618628093455342085543111435344107863664181843238363068334719",
    "170520071eb8b8607c53da7f38003d57deaf5611cea957561d8ffac91c229b7342130a0f7fc4",
    "2930788051597948813151005627605335523543223763213665159960275393687005187105147621758435268",
    "11",
]

cands = []
for t in terms:
    cands.append((t, f"term:{t}"))
    cands.append((t.upper(), f"term_upper:{t}"))
    cands.append((t.title(), f"term_title:{t}"))

# Cosmic recipes with Dutch terms
msl = "3987575230296120218219225365529729172187312719234157379187150"
arch = "lastwordsbeforearchichoice"
ybp = "2347"

for w in ["wederhelft", "mijnwederhelft", "dewederhelft", "echtpaar", "huwelijk", "youwon", "goodandevil", "twopeople"]:
    for y in [ybp, "yellowblueprimes"]:
        for m in [msl, "matrixsumlist"]:
            for a in [arch]:
                for sep in ["", ".", " "]:
                    cands.append((sep.join([y, m, a, w]), f"cosmic:{w}:{sep}"))

print(f"Total candidatos: {len(cands)}")
stats = {"total": 0, "hits": 0}

for val, lbl in cands:
    test_pw(val, lbl, stats)

print(f"Total decrypts: {stats['total']} | Hits: {stats['hits']}")

