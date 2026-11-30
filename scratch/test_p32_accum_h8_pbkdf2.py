import base64
import hashlib
import itertools
import sys
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.insert(0, str(BASE))
import gsmg_oracle

# Load real 3 active blobs
BLOBS = {
    "p32_trailing": base64.b64decode("".join((BASE / "ct_p32_trailing.txt").read_text().split())),
    "salph_inner":  base64.b64decode("".join((BASE / "ct_salphaseion.txt").read_text().split())),
    "cosmic":       base64.b64decode("".join((BASE / "ct_cosmic.txt").read_text().split())),
}

# Positive controls
ct_p2 = base64.b64decode("".join((BASE / "ct_phase2.txt").read_text().split()))
ct_p32 = base64.b64decode("".join((BASE / "ct_phase32.txt").read_text().split()))
assert gsmg_oracle.evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode(), "sha256")
assert gsmg_oracle.evaluar_candidato_aes(ct_p32, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode(), "sha256")
print("[OK] Controles positivos Fase 2 y Fase 3.2 VERIFICADOS")

# Verified canonical answers of all 4 solved phases
P1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
P2 = "causality"
P3 = "causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
P3_NO_CAUS = P3[len("causality"):]
P32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

H1 = hashlib.sha256(P1.encode()).hexdigest()
H2 = hashlib.sha256(P2.encode()).hexdigest()
H3 = hashlib.sha256(P3.encode()).hexdigest()
H32 = hashlib.sha256(P32.encode()).hexdigest()
SALPH_URL = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
M91_L = M91.lower()
VIC149 = "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112"
BEAU_KEY = "THEMATRIXHASYOU"
CIAO = "ciaobellao"
MSL = "6108766549978798108108736759668"
SEED = "theseedisplanted"
SEED_URL = "gsmg.io/theseedisplanted"
VERSE = "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen."
VIC_ALPHA = "FUBCDORA.LETHINGKYMVPS.JQZXW"

def h8_involution(data: bytes) -> bytes:
    """Exact H8 (#8446) creator transform: reverse bits of each byte, then reverse byte order."""
    def rev8(b):
        return int(f"{b:08b}"[::-1], 2)
    return bytes(rev8(b) for b in data)[::-1]

def bitrev_only(data: bytes) -> bytes:
    return bytes(int(f"{b:08b}"[::-1], 2) for b in data)

# Positive control for H8 involution (self-inverse!)
assert h8_involution(h8_involution(b"yellowblueprimes")) == b"yellowblueprimes"
print("[OK] Control positivo involución H8 VERIFICADO")

# Build candidate pool focusing on UNEXPLORED avenues:
# 1. Full accumulated chain (P1, P2, P3, P32) + all subsets/orders + hashes + Phase 3.2 pieces
# 2. H8 involution (bitrev + byterev), byterev, bitrev of every major token and chain!
# 3. Exact Phase 3.2 multi-part concatenations (following Phase 2's 7-part rule)
cands = set()

# A. Accumulated phase answers (all subsets of size 1..4 in forward & reverse)
core_ans = [P1, P2, P3, P32]
core_ans_nocaus = [P1, P2, P3_NO_CAUS, P32]
core_hashes = [H1, H2, H3, H32]
for seq in (core_ans, core_ans_nocaus, core_hashes):
    for r in range(1, 5):
        for comb in itertools.combinations(seq, r):
            for sep in ("", "\n", " "):
                s = sep.join(comb)
                cands.add(s)
                cands.add(s[::-1])
    # All 24 permutations of all 4
    for perm in itertools.permutations(seq):
        cands.add("".join(perm))

# B. Chain + Phase 3.2 pieces (M91, CIAO, BEAU_KEY, VIC149, SALPH_URL, SEED, MSL, 479484)
p32_pieces = [M91, M91_L, CIAO, BEAU_KEY, BEAU_KEY.lower(), VIC149, SALPH_URL, SEED, SEED_URL, MSL, "479484", "14", VIC_ALPHA, VIC_ALPHA.lower(), "thispassword", "enter", "lastwordsbeforearchichoice"]
anchors = [
    P1 + P2 + P3 + P32,
    P1 + P3 + P32,
    P3 + P32,
    P3,
    P32,
    H1 + H2 + H3 + H32,
    H3 + H32,
    H32,
    BEAU_KEY + CIAO + M91,
    BEAU_KEY.lower() + CIAO + M91_L,
    CIAO + M91_L,
    CIAO + M91,
    M91 + CIAO,
    M91_L + CIAO,
    BEAU_KEY + M91,
    BEAU_KEY.lower() + M91_L,
    P32 + M91_L,
    P32 + M91,
    P32 + CIAO,
    P32 + BEAU_KEY.lower() + CIAO + M91_L,
]
for a in anchors:
    cands.add(a)
    for p in p32_pieces:
        cands.add(a + p)
        cands.add(p + a)
        cands.add(a + "\n" + p)

# C. Phase 3.2 "7 intertwined passwords" / 4-part combinations
# Specifically: (BEAU_KEY, CIAO, VIC149/14, M91, VIC_ALPHA, VERSE)
p32_core = [BEAU_KEY.lower(), CIAO, "14", M91_L, VIC_ALPHA.lower(), "halfandbetterhalf", "fundstolive"]
for r in (2, 3):
    for perm in itertools.permutations(p32_core, r):
        cands.add("".join(perm))
        cands.add("".join(perm).upper())

# D. H8 involution (bit-reverse + byte-reverse) and byte-reverse on ALL key tokens & chains!
raw_byte_cands = set()
for s in list(cands):
    b = s.encode("utf-8")
    raw_byte_cands.add(b)
    raw_byte_cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))
    raw_byte_cands.add(hashlib.sha256(b).digest())

# Add H8 involution of key bases (both before and after sha256!)
h8_bases = [P1, P2, P3, P32, H1, H2, H3, H32, M91, M91_L, CIAO, BEAU_KEY, BEAU_KEY.lower(), VIC149, SALPH_URL, SEED, MSL, "479484", "thispassword", "enter", "lastwordsbeforearchichoice", "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang", P1+P2+P3+P32, P3+P32]
for s in h8_bases:
    b = s.encode("utf-8")
    for tb in (h8_involution(b), bitrev_only(b), b[::-1]):
        raw_byte_cands.add(tb)
        raw_byte_cands.add(hashlib.sha256(tb).hexdigest().encode("ascii"))
        raw_byte_cands.add(hashlib.sha256(tb).digest())
        raw_byte_cands.add(tb.hex().encode("ascii"))
        raw_byte_cands.add(hashlib.sha256(tb.hex().encode("ascii")).hexdigest().encode("ascii"))

print(f"Candidatos string: {len(cands)} | Passphrases únicas (bytes): {len(raw_byte_cands)}")

# Sweep EVP sha256 & md5 on p32_trailing and salph_inner
ops = 0
hits = []
for bname in ("p32_trailing", "salph_inner"):
    ct = BLOBS[bname]
    for pw in raw_byte_cands:
        for md in ("sha256", "md5"):
            ops += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
            if res:
                hits.append((bname, md, pw[:60], res["tipo"], res.get("racha"), res.get("pt", b"")[:60]))

# Sweep PBKDF2-10000 (OpenSSL 1.1.1 default!) on the top ~150 high-priority chains/accumulations!
pbkdf2_targets = set()
for s in h8_bases + anchors[:20]:
    b = s.encode("utf-8")
    pbkdf2_targets.add(b)
    pbkdf2_targets.add(hashlib.sha256(b).hexdigest().encode("ascii"))
    pbkdf2_targets.add(h8_involution(b))

pbkdf2_ops = 0
for bname in ("p32_trailing", "salph_inner"):
    ct_raw = BLOBS[bname]
    salt = ct_raw[8:16]
    ct_enc = ct_raw[16:]
    for pw in pbkdf2_targets:
        dk = hashlib.pbkdf2_hmac("sha256", pw, salt, 10000, 48)
        pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_enc, dk[:32], dk[32:48])
        pbkdf2_ops += 1
        res = gsmg_oracle.evaluate_plaintext(pt_nopad)
        if res:
            hits.append((bname, "pbkdf2-10000", pw[:60], res["tipo"], res.get("racha"), res.get("pt", b"")[:60]))

print(f"Total ops EVP: {ops:,} | Total ops PBKDF2-10000: {pbkdf2_ops:,} | HITS: {len(hits)}")
for h in hits:
    print("  >>> HIT:", h)
