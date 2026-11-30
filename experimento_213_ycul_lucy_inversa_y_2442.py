import hashlib, base64
from Crypto.Cipher import AES
from ecdsa import SECP256k1
import base58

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

# ECC setup
n = SECP256k1.order
G = SECP256k1.generator
PX_GSMG = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
PY_GSMG = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559
lucy_addr_bytes = base58.b58decode_check("17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa")
lucy_hash160 = lucy_addr_bytes[1:]

def hash160(b):
    return hashlib.new('ripemd160', hashlib.sha256(b).digest()).digest()

def check_scalar(k, desc=""):
    if not (0 < k < n): return False
    P = k * G
    if P.x() == PX_GSMG and P.y() == PY_GSMG:
        print(f"\n🎉🎉🎉 ¡¡¡HIT ECC PREMIO GSMG!!! {desc} k={hex(k)}")
        return True
    pub_comp = (b'\x02' if P.y() % 2 == 0 else b'\x03') + P.x().to_bytes(32, 'big')
    if hash160(pub_comp) == lucy_hash160:
        print(f"\n🎉🎉🎉 ¡¡¡HIT ECC LUCY!!! {desc} k={hex(k)}")
        return True
    return False

def evp(pw: bytes, salt: bytes, md="md5"):
    out = b""; d_i = b""
    while len(out) < 48:
        d_i = hashlib.new(md, d_i + pw + salt).digest()
        out += d_i
    return out[:32], out[32:48]

def test_pw(pw_bytes, desc=""):
    # Check AES on all 3 oracles
    for oname, (salt, ct) in ORACLES.items():
        for md in ("md5", "sha256"):
            k, iv = evp(pw_bytes, salt, md)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
                ratio = printable / max(1, len(clean))
                if ratio >= 0.70 or (clean.startswith(b"5") and len(clean) >= 51) or (clean.startswith(b"K") and len(clean) >= 51) or (clean.startswith(b"L") and len(clean) >= 51):
                    print(f"\n🎉🎉🎉 ¡¡¡HIT AES EN {oname} ({md})!!! 🎉🎉🎉")
                    print(f"Desc: {desc} | Key: {pw_bytes[:60]}")
                    print(f"PT ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                    return True
    # Check ECC scalar
    h_bytes = hashlib.sha256(pw_bytes).digest()
    k_be = int.from_bytes(h_bytes, 'big')
    if check_scalar(k_be, desc): return True
    if check_scalar(n - k_be, f"Neg_{desc}"): return True
    return False

# Candidates based on lucy/ycul, reversals, and 2442/1441
lucy_variants = [
    "lucy", "Lucy", "LUCY",
    "ycul", "Ycul", "YCUL",
    "17ucy1", "7ucy", "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "ycul71", "ycul7",
    "betterhalf", "flahreitteb", "flahretteb",
    "better half", "half", "flah",
]

# Surnames and creator aliases reversed:
creator_reversals = [
    "sowut", "tuwos", "SoWut", "tuWoS",
    "jrkbgrt", "trgbkrj", "jrk bgrt", "trgb krj",
    "bogers", "sregob", "Bogers", "sregoB",
    "jeroen", "neorej", "Jeroen", "neoreJ",
    "jeroenbogers", "sregobneorej",
    "sabertooth", "htootrebas", "saber", "rebas",
]

magic_palindromes = ["2442", "1441", "3400", "4100", "42", "24"]

candidates = set()

# Direct reversals
for w in lucy_variants + creator_reversals:
    candidates.add(w.encode())
    candidates.add(hashlib.sha256(w.encode()).hexdigest().encode())
    candidates.add(hashlib.sha256(w.encode()).digest())
    for m in magic_palindromes:
        for sep in ["", " ", "_", "-", "."]:
            c1 = w + sep + m
            c2 = m + sep + w
            candidates.add(c1.encode())
            candidates.add(c2.encode())
            candidates.add(hashlib.sha256(c1.encode()).hexdigest().encode())
            candidates.add(hashlib.sha256(c2.encode()).hexdigest().encode())

# Injected into thispassword:
for w in lucy_variants + ["2442", "1441"]:
    for sep in ["", " ", "\n"]:
        candidates.add((f"thispassword{sep}{w}").encode())
        candidates.add((f"{w}{sep}thispassword").encode())
        candidates.add(hashlib.sha256((f"thispassword{sep}{w}").encode()).hexdigest().encode())

# Injected as 'yinyang' in the Cosmic Recipe:
# Passphrase = yellowblueprimes · matrixsumlist · lastwordsbeforearchichoice · yinyang
yb_list = ["yellowblueprimes", "2476", "100", "51923711131723"]
ms_list = ["matrixsumlist", "6108766549978798108108736759668"]
ac_list = ["lastwordsbeforearchichoice", "goodlucknever", "yourselfselfgoodlucknever"]

for yy in ["ycul", "lucy", "2442", "1441", "ycul 2442", "lucy 2442", "2442 ycul", "2442 lucy"]:
    for yb in yb_list:
        for ms in ms_list:
            for ac in ac_list:
                for sep in ["", " "]:
                    combo = f"{yb}{sep}{ms}{sep}{ac}{sep}{yy}"
                    candidates.add(combo.encode())
                    candidates.add(hashlib.sha256(combo.encode()).hexdigest().encode())
                    candidates.add(hashlib.sha256(combo.encode()).digest())

print(f"Total candidates in Exp 213: {len(candidates)}")
hits = 0
for cand in candidates:
    if test_pw(cand, f"Cand"):
        hits += 1
        break

print(f"Exp 213 finished. Tested {len(candidates)}, Hits: {hits}")

