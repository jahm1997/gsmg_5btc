import hashlib, base64
from Crypto.Cipher import AES

# Load oracles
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

KEYWORDS = [
    b"salvation", b"salve", b"save", b"yinyang", b"yingyang", b"yin", b"yang",
    b"lucy", b"friend", b"brother", b"generation", b"zion", b"matrix",
    b"bitcoin", b"privkey", b"congratulations", b"winner", b"secret"
]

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
            
            # Check keywords even without valid padding
            pt_lower = pt.lower()
            for kw in KEYWORDS:
                if kw in pt_lower:
                    print(f"\n🔔 PALABRA CLAVE '{kw.decode()}' ENCONTRADA EN {oname} ({md})!")
                    print(f"Desc: {desc} | Key: {pw_bytes[:50]}")
                    print(f"Snippet: {pt[:120]}")

            # Check strict padding
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
                ratio = printable / max(1, len(clean))
                if ratio >= 0.70 or (clean.startswith(b"5") and len(clean) >= 51) or (clean.startswith(b"K") and len(clean) >= 51) or (clean.startswith(b"L") and len(clean) >= 51):
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO REAL EN {oname} ({md})!!! 🎉🎉🎉")
                    print(f"Desc: {desc}")
                    print(f"Key ({len(pw_bytes)}B): {pw_bytes[:60]}")
                    print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                    return True
    return False

# Base human/developer phrases:
phrases = [
    # Comment in theseedisplanted.html:
    "Nice to see you around! Good luck little bunny hunter ;)",
    "Nice to see you around! Good luck little bunny hunter",
    "Nice to see you around!",
    "Good luck little bunny hunter ;)",
    "Good luck little bunny hunter",
    "little bunny hunter ;)",
    "little bunny hunter",
    "littlebunnyhunter",
    "bunny hunter",
    "bunnyhunter",

    # gsmg_home.html strings:
    "WARNING: carrier anomaly",
    "WARNING: carrier anomaly ",
    "carrier anomaly",
    "carrieranomaly",
    "carrier anomaly ",
    "Trace program: running",
    "Trace program: running ",
    "Trace program running",
    "traceprogramrunning",
    "Trace program",
    "traceprogram",
    "SYSTEM FAILURE",
    "system failure",
    "systemfailure",
    "The lights are off.",
    "The lights are off",
    "the lights are off",
    "thelightsareoff",
    "Nine years of chaos ended. One mystery remains.",
    "Nine years of chaos ended. One mystery remains",
    "Nine years of chaos ended",
    "nine years of chaos ended",
    "nineyearsofchaosended",
    "One mystery remains.",
    "One mystery remains",
    "one mystery remains",
    "onemysteryremains",
    "Follow the white rabbit",
    "follow the white rabbit",
    "followthewhiterabbit",
    "A fully automated crypto trading bot",
    "a fully automated crypto trading bot",
    "afullyautomatedcryptotradingbot",
    "2017 — 2026",
    "2017 - 2026",
    "2017-2026",
    "20172026",

    # Project and creator names:
    "Globally Supporting My Generation",
    "globally supporting my generation",
    "globallysupportingmygeneration",
    "SoWut", "sowut", "@SoWut",
    "Jrk Bgrt", "jrk bgrt", "jrkbgrt",
    "Jeroen Bogers", "jeroen bogers", "jeroenbogers",
    "Jeroen", "jeroen", "Bogers", "bogers",
    "Saber", "saber", "sabertooth", "Saberto_0th",

    # Music & references:
    "The Warning", "the warning", "thewarning",
    "Inner Mix", "innermix", "inner mix",
    "The Warning (Inner Mix)", "the warning inner mix",
    "Logic - The Warning", "Logic The Warning",

    # SalPhaseIon direct hints:
    "thispassword", "this password", "THISPASSWORD",
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "shabef our first hint is your last command",
    "anstoo", "ans too", "ans2", "ans two",
    "shabef anstoo",
    "shabef ans too",
    "enter", "ENTER",
    "matrixsumlist",
    "lastwordsbeforearchichoice",

    # URLs & files:
    "logo_GSMG.png", "logo_GSMG", "logo_gsmg",
    "logo_GSMG_restored.png", "logo_GSMG_restored", "logo_gsmg_restored",
    "phase1verification", "help-center", "helpcenter",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theseedisplanted", "the seed is planted",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
]

candidates = set()
for p in phrases:
    candidates.add(p.encode())
    candidates.add(p.lower().encode())
    candidates.add(hashlib.sha256(p.encode()).hexdigest().encode())
    candidates.add(hashlib.sha256(p.lower().encode()).hexdigest().encode())
    candidates.add(hashlib.sha256(p.encode()).digest())

print(f"Total candidate keys generated: {len(candidates)}")
hits = 0
for idx, cand in enumerate(candidates):
    if test_pw(cand, f"Cand #{idx}"):
        hits += 1
        break

print(f"Finished. Tested {len(candidates)} candidates. Real hits: {hits}")

