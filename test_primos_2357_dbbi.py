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

dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'

primes_set = set('bceg') # 2, 3, 5, 7

# 1. Extraer los 61 primos
primes_letters = "".join(c for c in dbbi if c in primes_set)
primes_digits = "".join(str(ord(c) - ord('a') + 1) for c in primes_letters)

# 2. Extraer los 30 no-primos
nonprimes_letters = "".join(c for c in dbbi if c not in primes_set)
nonprimes_digits = "".join(str(ord(c) - ord('a') + 1) for c in nonprimes_letters)

print("=== EXTRACCIÓN DE PRIMOS (2,3,5,7) Y NO-PRIMOS EN DBBI ===")
print(f"Primos letras ({len(primes_letters)}): {primes_letters}")
print(f"Primos digitos ({len(primes_digits)}): {primes_digits}")
print(f"No-primos letras ({len(nonprimes_letters)}): {nonprimes_letters}")
print(f"No-primos digitos ({len(nonprimes_digits)}): {nonprimes_digits}")

candidates = set()

# Probar como clave directa de salph_inner y p32
for s, desc in [(primes_letters, "primes_letters"), (primes_digits, "primes_digits"), (nonprimes_letters, "nonprimes_letters"), (nonprimes_digits, "nonprimes_digits")]:
    candidates.add((s.encode(), desc))
    candidates.add((hashlib.sha256(s.encode()).hexdigest().encode(), f"sha({desc})"))
    candidates.add((hashlib.sha256(s.encode()).digest(), f"raw_sha({desc})"))

# Probar como yellowblueprimes en la Cosmic Recipe
# Formula: yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + yinyang
msl_vals = ["6108766549978798108108736759668", "matrixsumlist"]
ac_vals = ["yourselfselfgoodlucknever", "lastwordsbeforearchichoice"]
yy_vals = ["yinyang", "oracle-queen", "fubcd-king", "betterhalf", "halfandbetterhalf"]

for yb_test in [primes_letters, primes_digits, nonprimes_letters, nonprimes_digits]:
    for msl in msl_vals:
        for ac in ac_vals:
            for yy in yy_vals:
                # Naive concat
                comb = f"{yb_test}{msl}{ac}{yy}"
                candidates.add((comb.encode(), f"cosmic_yb({yb_test[:10]}_{yy})"))
                candidates.add((hashlib.sha256(comb.encode()).hexdigest().encode(), f"sha(cosmic_yb)"))
                # Spaced
                comb_s = f"{yb_test} {msl} {ac} {yy}"
                candidates.add((comb_s.encode(), f"cosmic_yb_space"))
                candidates.add((hashlib.sha256(comb_s.encode()).hexdigest().encode(), f"sha(cosmic_yb_space)"))

print(f"\nTotal candidatos en prueba de Primos 2,3,5,7: {len(candidates)}")

hits = 0
for cand, desc in candidates:
    if test_pw(cand, desc):
        hits += 1
        break

print(f"Prueba de Primos finalizada. Hits: {hits}")

