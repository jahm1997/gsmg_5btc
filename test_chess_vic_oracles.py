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
        if len(ct) % 16 != 0: continue
        for md in ("md5", "sha256"):
            k, iv = evp(pw_bytes, salt, md)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
            except: continue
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

candidates = set()

terms = [
    # Plaintext VIC Fase 3.2
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "in case you manage to crack this the private keys belong to half and better half and they also need funds to live",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF",
    "the private keys belong to half and better half",
    "theprivatekeysbelongtohalfandbetterhalf",
    "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF",
    "HALF AND BETTER HALF",
    "HALFANDBETTERHALF",
    "half and better half",
    "halfandbetterhalf",
    "they also need funds to live",
    "theyalsoneedfundstolive",
    "THEY ALSO NEED FUNDS TO LIVE",
    "THEYALSONEEDFUNDSTOLIVE",
    "better half",
    "betterhalf",
    "BETTER HALF",
    "BETTERHALF",
    
    # Terminos de Ajedrez / Royal Fork
    "royalfork", "royal fork", "ROYAL FORK", "ROYALFORK",
    "familyfork", "family fork", "FAMILY FORK",
    "knightfork", "knight fork", "KNIGHT FORK",
    "checkmate", "CHECKMATE", "stalemate", "STALEMATE",
    "zugzwang", "ZUGZWANG", "endgame", "ENDGAME",
    "queenandking", "kingandqueen", "knights", "KNIGHTS",
    "knight", "KNIGHT", "fork", "FORK",
    "royal", "ROYAL", "beautiful strategic position",
    "a beautiful strategic position", "ABEAUTIFULSTRATEGICPOSITION",
    
    # Alfabetos y claves del tablero 28
    "FUBCDORA.LETHINGKYMVPS/JQZXW",
    "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "fubcdora.lethingkymvps/jqzxw",
    "fubcdora.lethingkymvps.jqzxw",
    "FUBCDORACLETHINGKYMVPS",
    "fubcdoraclethingkymvps",
    "FUBCD ORACLE THINGKY MVPS",
    "fubcd oracle thingky mvps",
    
    # Frases de cierre
    "Raising the stakes without extra chances of winning",
    "raising the stakes without extra chances of winning",
    "RAISING THE STAKES WITHOUT EXTRA CHANCES OF WINNING",
]

for t in terms:
    candidates.add((t.encode(), f"term: {t[:25]}"))
    candidates.add((hashlib.sha256(t.encode()).hexdigest().encode(), f"sha(term): {t[:25]}"))
    candidates.add((hashlib.sha256(t.encode()).digest(), f"raw_sha(term): {t[:25]}"))

print(f"Total candidates in Chess/VIC Attack: {len(candidates)}")

hits = 0
for cand, desc in candidates:
    if test_pw(cand, desc):
        hits += 1
        break

print(f"Chess/VIC test finished. Hits: {hits}")

