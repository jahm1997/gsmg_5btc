import base64
import hashlib
import itertools
import sys
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.insert(0, str(BASE))
import gsmg_oracle

BLOBS = {
    "p32_trailing": base64.b64decode("".join((BASE / "ct_p32_trailing.txt").read_text().split())),
    "salph_inner":  base64.b64decode("".join((BASE / "ct_salphaseion.txt").read_text().split())),
    "cosmic":       base64.b64decode("".join((BASE / "ct_cosmic.txt").read_text().split())),
}

# Positive control
ct_p2 = base64.b64decode("".join((BASE / "ct_phase2.txt").read_text().split()))
assert gsmg_oracle.evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode(), "sha256")
print("[OK] Control positivo Fase 2 PASS")

GENESIS = [
    [0,0,1,1,0,1,0,0,1,0,1,1,0,0],
    [1,1,1,1,0,0,1,1,1,0,1,0,1,1],
    [1,1,0,1,1,1,0,1,0,0,1,0,0,1],
    [0,1,1,0,1,0,0,0,0,1,1,1,0,1],
    [0,1,1,0,0,0,1,1,0,0,0,1,1,0],
    [1,0,0,1,1,0,0,0,1,0,0,0,1,1],
    [1,0,0,1,1,1,0,0,0,1,0,0,0,0],
    [1,1,1,0,0,0,0,0,0,0,1,0,0,0],
    [0,0,0,1,1,1,0,1,1,1,1,1,0,1],
    [1,1,1,1,1,1,0,0,1,1,0,0,0,1],
    [1,1,0,1,0,0,0,0,0,1,1,0,1,1],
    [1,1,1,1,0,0,1,0,1,0,1,1,0,0],
    [0,1,0,1,1,1,0,1,0,0,0,1,1,0],
    [0,1,1,0,1,1,0,1,1,0,1,0,1,1],
]
BLUE = {(0,5),(1,2),(1,10),(2,7),(3,4),(4,1),(6,3),(7,0),(8,5),(8,13),(9,2),(11,8),(12,1),(13,2),(13,10)}
YELLOW = {(0,13),(4,9),(5,6),(5,10),(6,11),(7,12),(9,6),(10,7),(12,9)}

def is_prime(n):
    if n < 2: return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0: return False
    return True

cands = set()

# ==============================================================================
# 1. #8000 (PRIMES + ZEROED OUT) ON GENESIS 14x14 & O1 MATRIXSUMLIST AMBIGUITIES!
# ==============================================================================
def msl_variants(grid):
    rs = [sum(row) for row in grid]
    cs = [sum(grid[r][c] for r in range(14)) for c in range(14)]
    out = set()
    for arr in (rs + cs, cs + rs, rs, cs):
        out.add("".join(str(x) for x in arr))
        out.add(",".join(str(x) for x in arr))
        out.add(" ".join(str(x) for x in arr))
        # O1 ambiguities for '10': hex 'a'/'A', zeroed '0', digit-sum '1', mod 10, deleted
        out.add("".join(f"{x:x}" for x in arr))
        out.add("".join(f"{x:X}" for x in arr))
        out.add("".join("0" if x == 10 else str(x) for x in arr))
        out.add("".join("" if x == 10 else str(x) for x in arr))
        out.add("".join(str(x % 10) for x in arr))
        # Primes-only / zero-out non-primes / zero-out primes in sums!
        out.add("".join(str(x) if is_prime(x) else "0" for x in arr))
        out.add("".join("0" if is_prime(x) else str(x) for x in arr))
        out.add("".join(str(x) for x in arr if is_prime(x)))
        out.add("".join(str(x) for x in arr if not is_prime(x)))
        # Prime indices (1-based) zeroed out or kept!
        out.add("".join("0" if is_prime(i+1) else str(x) for i, x in enumerate(arr)))
        out.add("".join(str(x) if is_prime(i+1) else "0" for i, x in enumerate(arr)))
        out.add("".join(str(x) for i, x in enumerate(arr) if is_prime(i+1)))
        out.add("".join(str(x) for i, x in enumerate(arr) if not is_prime(i+1)))
    return out

# Original Genesis + zero-out variants on Genesis before computing matrixsumlist!
variants_G = {
    "orig": GENESIS,
    "zero_blue": [[0 if (r,c) in BLUE else GENESIS[r][c] for c in range(14)] for r in range(14)],
    "set_yellow": [[1 if (r,c) in YELLOW else GENESIS[r][c] for c in range(14)] for r in range(14)],
    "only_colored": [[1 if (r,c) in BLUE or (r,c) in YELLOW else 0 for c in range(14)] for r in range(14)],
    "zero_prime_idx1": [[0 if is_prime(r*14+c+1) else GENESIS[r][c] for c in range(14)] for r in range(14)],
    "keep_prime_idx1": [[GENESIS[r][c] if is_prime(r*14+c+1) else 0 for c in range(14)] for r in range(14)],
    "zero_fefefe_rc": [[0 if (r == 7 or c == 4) else GENESIS[r][c] for c in range(14)] for r in range(14)],
    "flip_fefefe": [[1 if (r,c) == (7,4) else GENESIS[r][c] for c in range(14)] for r in range(14)],
    "zero_center4": [[0 if (r in (6,7) and c in (6,7)) else GENESIS[r][c] for c in range(14)] for r in range(14)],
}
for vname, gr in variants_G.items():
    cands.update(msl_variants(gr))

# ==============================================================================
# 2. #8000 (PRIMES + ZEROED OUT / DEL) ON CANONICAL STRINGS OF THE PUZZLE!
# ==============================================================================
canon_strings = [
    "theseedisplanted", "gsmg.io/theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality", "matrixsumlist", "lastwordsbeforearchichoice",
    "thispassword", "enter", "ciaobellao", "THEMATRIXHASYOU", "thematrixhasyou",
    "ourfirsthintisyourlastcommand", "shabefourfirsthintisyourlastcommand",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "6108766549978798108108736759668",
    "479484",
    "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang",
]
prime_letters_a1z26 = set("bcegkmqsw")  # 2,3,5,7,11,13,17,19,23
prime_digits = set("2357")

for s in canon_strings:
    # Replace prime indices (1-based and 0-based) with '0' or delete ('')
    for base in (1, 0):
        cands.add("".join("0" if is_prime(i+base) else ch for i, ch in enumerate(s)))
        cands.add("".join(ch if is_prime(i+base) else "0" for i, ch in enumerate(s)))
        cands.add("".join(ch for i, ch in enumerate(s) if not is_prime(i+base)))
        cands.add("".join(ch for i, ch in enumerate(s) if is_prime(i+base)))
    # Replace prime-valued letters/digits with '0' or delete
    cands.add("".join("0" if ch.lower() in prime_letters_a1z26 or ch in prime_digits else ch for ch in s))
    cands.add("".join(ch for ch in s if ch.lower() not in prime_letters_a1z26 and ch not in prime_digits))
    cands.add("".join(ch for ch in s if ch.lower() in prime_letters_a1z26 or ch in prime_digits))

# ==============================================================================
# 3. ANSTOO / NEERLANDÉS / CYPHERPUNKS PRE-2019 / OPENSSL ASN.1 / HAL FINNEY
# ==============================================================================
cypher_nl = [
    # Dutch / anstoo linguistic & numeric readings
    "aanstoot", "aanstonds", "aanstootgeven", "aanstootgevend", "anstoo", "anst00", "1nst00",
    "ans2", "anstwo", "ans00", "ans", "too", "t00", "200", "2000", "shabefanstoo",
    "sha256anstoo", "sha256ans2", "sha256anstwo", "sha256anst00",
    # David Chaum / DigiCash (Amsterdam, Netherlands!)
    "davidchaum", "chaum", "digicash", "ecash", "blindsignature", "blindsignatures",
    "cwi", "amsterdam", "rotterdam", "vlaardingen", "netherlands", "holland", "dutch",
    # Andreas Antonopoulos
    "aantonop", "andreasantonopoulos", "antonopoulos", "masteringbitcoin", "internetofmoney",
    # OpenSSL / ASN.1 / Bitcoin internals
    "asn1", "asn.1", "d2i", "i2d", "d2i_ecprivatekey", "ecdsa", "secp256k1", "openssl",
    "der", "pem", "base58", "base58check", "ripemd160", "sha256d", "op_return",
    # Hal & Fran Finney / RPOW / ALS / Pre-Bitcoin currencies
    "halfinney", "hal", "finney", "franfinney", "fran", "halfandbetterhalf",
    "runningbitcoin", "rpow", "reusableproofofwork", "proofofwork", "pow",
    "als", "amyotrophiclateralsclerosis", "lougehrig", "alcor", "cryonics",
    "bmoney", "b-money", "weidai", "bitgold", "nickszabo", "szabo",
    "hashcash", "adamback", "cypherpunk", "cypherpunks", "cypherpunksmanifesto",
    "erichughes", "timothymay", "cryptoanarchist", "satoshi", "satoshinakamoto",
    "12cbQLTFMXRnSzktFkuoG3eHoMeFtpTu3S",  # Hal Finney's famous first-tx address!
    "f4184fc596403b9d638783cf57adfe4c75c605f6356fbc91338530e9831e9e16",  # First BTC txid (Satoshi -> Hal)!
    # Theory of everything / Matrix Reloaded Architect exact last lines before choice
    "theoryofeverything", "toe", "e8", "garrettlisi", "stringtheory", "mtheory", "quantumgravity",
    "theproblemischoice", "hopeisthequintessentialhumandelusion", "therearetwodoors",
    "thedoortoyourrightleadstothesource", "thedoortoyourleftleadstothematrix",
    "erasingyourexistence", "youhavealreadyhadthechoice", "choiceisanillusion",
]

for w in cypher_nl:
    cands.add(w)
    cands.add(w.upper())
    cands.add(w.title())

# Combine top anstoo/NL/Cypherpunk terms with SalPhaseIon wrapper anchors!
salph_anchors = [
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "thispassword", "enter", "causality", "ciaobellao",
    "6108766549978798108108736759668", "479484",
]
short_cypher = ["aanstoot", "aanstonds", "digicash", "davidchaum", "aantonop", "asn1", "rpow", "halfinney", "franfinney", "runningbitcoin", "als", "anst00", "ans2", "anstwo", "ecash", "bmoney", "bitgold", "hashcash", "cypherpunk"]
for a in salph_anchors:
    for sc in short_cypher:
        cands.add(a + sc)
        cands.add(sc + a)
        cands.add(a + "\n" + sc)

# Build passphrase set (raw + sha256 hex)
pws = set()
for s in cands:
    b = s.encode("utf-8")
    pws.add(b)
    pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

print(f"Candidatos únicos (#8000 primos/zero-out + O1 + anstoo/NL/Cypherpunk): {len(cands):,} -> {len(pws):,} passphrases")

MAGIC_PREFIXES = (b"\x89PNG", b"GIF8", b"\xff\xd8\xff", b"PK\x03\x04", b"\x1f\x8b", b"<svg", b"Salted__")
ops = 0
hits = []
for bname, ct_raw in BLOBS.items():
    salt = ct_raw[8:16]
    ct_enc = ct_raw[16:]
    for pw in pws:
        for md in ("sha256", "md5"):
            ops += 1
            k, iv = gsmg_oracle.openssl_kdf(pw, salt, md=md)
            pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_enc, k, iv)
            res = gsmg_oracle.evaluate_plaintext(pt_nopad)
            if res:
                hits.append((bname, md, pw[:60], res["tipo"], res.get("pt", b"")[:60]))
            else:
                pt_u = gsmg_oracle.unpad_pkcs7(pt_nopad)
                if pt_u and any(pt_u.startswith(mp) for mp in MAGIC_PREFIXES):
                    hits.append((bname, md, pw[:60], "MAGIC_IMG", pt_u[:40]))

print(f"Total ops AES: {ops:,} | HITS: {len(hits)}")
for h in hits:
    print("  >>> HIT:", h)
