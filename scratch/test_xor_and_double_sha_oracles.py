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

# Core tokens (strings) whose SHA-256 digests we will XOR and concatenate!
tokens = {
    "P1": "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "P2": "causality",
    "P3": "causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1",
    "P32": "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "H1": "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "SALPH_URL": "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "M91": "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "M91_L": "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "CIAO": "ciaobellao",
    "BEAU": "THEMATRIXHASYOU",
    "BEAU_L": "thematrixhasyou",
    "SEED": "theseedisplanted",
    "SEED_URL": "gsmg.io/theseedisplanted",
    "MSL": "6108766549978798108108736759668",
    "MSL_NAME": "matrixsumlist",
    "LASTW_NAME": "lastwordsbeforearchichoice",
    "THISPW": "thispassword",
    "ENTER": "enter",
    "LF": "\n",
    "ANSTOO": "anstoo",
    "SHABEF": "shabef",
    "FIRSTHINT": "ourfirsthintisyourlastcommand",
    "YBP": "479484",
    "YBP_NAME": "yellowblueprimes",
    "YY_NAME": "yinyang",
    "HASHTEXT": "HASHTHETEXT",
    "HASHTEXT_L": "hashthetext",
    "WHY": "why",
    "WHY_AM_I": "whyamihere",
    "VIC149": "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112",
    "VIC_ALPHA": "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "BTC_ADDR": "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "ONE4ONE": "oneforonefourforone",
    "HALF": "halfandbetterhalf",
    "HAL": "halfinney",
    "FRAN": "franfinney",
    "DEL": "\x7f",
    "127": "127",
    "140": "140",
    "104": "104",
    "163": "163",
    "164": "164",
    "FEFEFE": "fefefe",
}

digests = {k: hashlib.sha256(v.encode("utf-8")).digest() for k, v in tokens.items()}
hexdigs = {k: d.hex() for k, d in digests.items()}
# Also include literal 32-byte digests for H1 and SALPH_URL!
digests["H1_RAW"] = bytes.fromhex(tokens["H1"])
digests["SALPH_RAW"] = bytes.fromhex(tokens["SALPH_URL"])
hexdigs["H1_RAW"] = tokens["H1"]
hexdigs["SALPH_RAW"] = tokens["SALPH_URL"]

pws = set()

# 1. ALL pairwise XORs of 32-byte SHA-256 digests! (Self-inverse involution!)
keys = list(digests.keys())
for i in range(len(keys)):
    d1 = digests[keys[i]]
    h1 = hexdigs[keys[i]]
    for j in range(i + 1, len(keys)):
        d2 = digests[keys[j]]
        h2 = hexdigs[keys[j]]
        x = bytes(a ^ b for a, b in zip(d1, d2))
        xh = x.hex().encode("ascii")
        pws.add(xh)
        pws.add(x)
        pws.add(hashlib.sha256(xh).hexdigest().encode("ascii"))
        pws.add(hashlib.sha256(x).hexdigest().encode("ascii"))
        # Also concat of two sha256 hexdigests ("shabef ... shabef ans too"!)
        c1 = (h1 + h2).encode("ascii")
        c2 = (h2 + h1).encode("ascii")
        pws.add(hashlib.sha256(c1).hexdigest().encode("ascii"))
        pws.add(hashlib.sha256(c2).hexdigest().encode("ascii"))
        pws.add(c1)
        pws.add(c2)

# 2. Cumulative XOR of all 4 solved phase hashes (H1^H2^H3^H32, etc.)
phase_d = [digests["P1"], digests["P2"], digests["P3"], digests["P32"]]
for r in (3, 4):
    for comb in itertools.combinations(phase_d, r):
        x = bytes([0]*32)
        for d in comb:
            x = bytes(a ^ b for a, b in zip(x, d))
        pws.add(x.hex().encode("ascii"))
        pws.add(x)
        pws.add(hashlib.sha256(x.hex().encode("ascii")).hexdigest().encode("ascii"))

# 3. Trailing newline variants (`echo ... | sha256sum` Linux quirk!) on all tokens
for k, v in tokens.items():
    for suf in ("\n", "\r\n"):
        b = (v + suf).encode("utf-8")
        pws.add(b)
        pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

print(f"Total passphrases XOR + doble-SHA256 + newline: {len(pws):,}")

ops = 0
hits = []
for bname in ("p32_trailing", "salph_inner"):
    ct = BLOBS[bname]
    for pw in pws:
        for md in ("sha256", "md5"):
            ops += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
            if res:
                hits.append((bname, md, pw[:64], res["tipo"], res.get("racha"), res.get("pt", b"")[:60]))

print(f"Total ops AES: {ops:,} | HITS: {len(hits)}")
for h in hits:
    print("  >>> HIT:", h)
