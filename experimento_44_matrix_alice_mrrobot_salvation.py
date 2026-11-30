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

matrix_rabbit = [
    # Matrix phrases
    "follow the white rabbit", "followthewhiterabbit", "Follow the white rabbit.",
    "knock knock", "knock knock, neo", "knock knock neo", "knockknockneo", "knockknock",
    "there is no spoon", "thereisnospoon", "free your mind", "freeyourmind",
    "wake up neo", "wakeupneo", "the matrix has you", "thematrixhasyou",
    "choice is an illusion", "choiceisanillusion", "causality",
    "cause and effect", "causeandeffect",
    "the red pill", "red pill", "blue pill", "redpill", "bluepill",
    "down the rabbit hole", "down the rabbit-hole", "downtherabbithole",
    "rabbithole", "rabbit hole", "rabbit's nest", "rabbits nest", "rabbitsnest",
    "the rabbit's nest", "therabbitsnest", "the rabbits nest",
    "white rabbit", "whiterabbit", "the white rabbit", "thewhiterabbit",
    "white rabbit's nest", "whiterabbitsnest",
    
    # Dutch translations (the creator is Dutch / Netherlands based)
    "volg het witte konijn", "volghettwittekonijn", "het witte konijn", "hetwittekonijn",
    "wit konijn", "witkonijn", "konijnenhol", "konijnen hol", "het konijnenhol",
    "konijnennest", "konijnen nest", "het konijnennest",
    "klop klop", "klop klop neo", "word wakker neo", "er is geen lepel",
    
    # Alice in Wonderland quotes (source of Follow the White Rabbit)
    "curiouser and curiouser", "curiouserandcuriouser",
    "i'm late, i'm late", "im late im late", "imlateimlate",
    "for a very important date", "foraveryimportantdate",
    "off with their heads", "offwiththeirheads",
    "cheshire cat", "cheshirecat", "mad hatter", "madhatter",
    "march hare", "marchhare", "queen of hearts", "queenofhearts",
    "jabberwocky", "through the looking-glass", "throughthelookingglass",
    "alice in wonderland", "aliceinwonderland", "alice", "lewis carroll", "lewiscarroll",
    
    # Mr Robot references (creator loved Mr Robot, featured in Phase 2)
    "hello friend", "hellofriend", "hello, friend", "hello friend.",
    "fsociety", "evil corp", "evilcorp", "elliot alderson", "elliotalderson",
    "white rose", "whiterose", "dark army", "darkarmy",
    "eps3.4_runtime-error.r00", "runtime-error", "runtime error",
    
    # Salvation theme (for salph_inner)
    "salvation", "salphaseion", "salphation", "salvation army",
    "born again", "redemption", "deliverance", "grace", "grace alone",
    "faith alone", "sola fide", "sola gratia", "soli deo gloria",
    "the truth will set you free", "thetruthwillsetyoufree",
    "veritas vos liberabit", "veritas liberabit vos",
]

# Variations: lower, upper, title
cands = set()
for p in matrix_rabbit:
    cands.add(p.lower())
    cands.add(p.upper())
    cands.add(p.title())
    cands.add(p.replace(" ", ""))
    cands.add(p.replace(" ", "_"))
    cands.add(p.replace(" ", "-"))

print(f"Total candidatos: {len(cands)}")
stats = {"total": 0, "hits": 0}

for c in cands:
    test_pw(c, c[:30], stats)

print(f"Total decrypts: {stats['total']} | Hits: {stats['hits']}")

