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
}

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
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
                ratio = printable / max(1, len(clean))
                if ratio >= 0.70 or (clean.startswith(b"5") and len(clean) >= 51) or (clean.startswith(b"K") and len(clean) >= 51) or (clean.startswith(b"L") and len(clean) >= 51):
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {oname} ({md})!!! 🎉🎉🎉")
                    print(f"Desc: {desc}")
                    print(f"Key: {pw_bytes[:60]}")
                    print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                    return True
    return False

# Mapping from 24 URL order to Upper/Lower index:
# Upper indices: [0, 1, 2, 3, 4, 5, 7, 8, 9, 11, 13, 15] (12 cells)
# Lower indices: [6, 10, 12, 14, 16, 17, 18, 19, 20, 21, 22, 23] (12 cells)

# For each permutation of upper/lower reading (row vs col):
u_row = "bbgiehebcgcf"
u_col = "bbbfbcheegde"
l_row = "aibbhbbcfggf"
l_col = "choaoooiccco"

candidates = set()

# Also include the magic numbers from script1_gsmg_home.js!
magic_numbers = [
    "2442", "1441", "3400", "4100", "13950", "235", "1034", "2351034",
    "24421441", "14412442", "4224", "4114",
]

for m in magic_numbers:
    candidates.add(m.encode())
    candidates.add(hashlib.sha256(m.encode()).hexdigest().encode())
    candidates.add(hashlib.sha256(m.encode()).digest())

mapping = {chr(ord('a')+i): str(i+1) for i in range(9)}
mapping['o'] = '0'

for u_str in [u_row, u_col]:
    for l_str in [l_row, l_col]:
        # Interleave in exact 24-url sequence
        interleaved_chars = []
        u_i = 0
        l_i = 0
        for idx in range(24):
            if idx in [0, 1, 2, 3, 4, 5, 7, 8, 9, 11, 13, 15]:
                interleaved_chars.append(u_str[u_i])
                u_i += 1
            else:
                interleaved_chars.append(l_str[l_i])
                l_i += 1
        
        s_chars = "".join(interleaved_chars)
        digits = "".join(mapping[c] for c in s_chars)
        
        candidates.add(s_chars.encode())
        candidates.add(digits.encode())
        candidates.add(hashlib.sha256(s_chars.encode()).hexdigest().encode())
        candidates.add(hashlib.sha256(digits.encode()).hexdigest().encode())
        
        # Base 16 conversion like CyberChef
        try:
            n = int(digits)
            h = hex(n)[2:]
            if len(h) % 2 != 0: h = "0" + h
            candidates.add(h.encode())
            candidates.add(bytes.fromhex(h))
            candidates.add(hashlib.sha256(bytes.fromhex(h)).hexdigest().encode())
        except: pass

        # Combine with 2442 / 1441
        for m in ["2442", "1441"]:
            candidates.add((s_chars + m).encode())
            candidates.add((digits + m).encode())
            candidates.add(hashlib.sha256((digits + m).encode()).hexdigest().encode())

print(f"Total candidates in Exp 212: {len(candidates)}")
hits = 0
for cand in candidates:
    if test_pw(cand, f"Cand"):
        hits += 1
        break

print(f"Exp 212 finished. Tested {len(candidates)}, Hits: {hits}")

