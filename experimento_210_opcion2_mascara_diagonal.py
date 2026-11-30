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
                    print(f"Desc: {desc} | Key: {pw_bytes[:60]}")
                    print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                    return True
    return False

# 14 Diagonal bits
diag_14 = "01000000111111"
diag_inv = "10111111000000"

# Tile to 91 bits: 14 * 6 = 84 + 7 = 91
mask_91 = (diag_14 * 7)[:91]
mask_inv_91 = (diag_inv * 7)[:91]

# dbbi (91)
dbbi_str = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
mapping = {chr(ord('a')+i): str(i+1) for i in range(9)}
mapping['o'] = '0'
dbbi_digits = "".join(mapping[c] for c in dbbi_str)

# agda (63) + cfob (28) = 91 digits
agda_str = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
cfob_str = "cfobfdhgdobdgooiigdocdaoofidh"
lower_digits = "".join(mapping[c] for c in (agda_str + cfob_str)[:91])

candidates = set()

# Raw diagonal representations
for d in [diag_14, diag_inv, "01000000111111", "0x103f", "103f", "4159", "12224", "0x2fc0", "2fc0"]:
    candidates.add((d.encode(), f"diag: {d}"))
    candidates.add((hashlib.sha256(d.encode()).hexdigest().encode(), f"sha(diag): {d}"))
    candidates.add((hashlib.sha256(d.encode()).digest(), f"sha_raw(diag): {d}"))

# Masked dbbi (where mask=1 keep digit, where mask=0 zero out, or remove)
d_masked1 = "".join(d if m == "1" else "0" for d, m in zip(dbbi_digits, mask_91))
d_masked2 = "".join(d if m == "0" else "0" for d, m in zip(dbbi_digits, mask_91))
d_filtered1 = "".join(d for d, m in zip(dbbi_digits, mask_91) if m == "1")
d_filtered2 = "".join(d for d, m in zip(dbbi_digits, mask_91) if m == "0")

# Masked lower (agda + cfob)
l_masked1 = "".join(d if m == "1" else "0" for d, m in zip(lower_digits, mask_91))
l_masked2 = "".join(d if m == "0" else "0" for d, m in zip(lower_digits, mask_91))
l_filtered1 = "".join(d for d, m in zip(lower_digits, mask_91) if m == "1")
l_filtered2 = "".join(d for d, m in zip(lower_digits, mask_91) if m == "0")

for s, desc in [
    (d_masked1, "dbbi_masked_1"), (d_masked2, "dbbi_masked_0"),
    (d_filtered1, "dbbi_filtered_1"), (d_filtered2, "dbbi_filtered_0"),
    (l_masked1, "lower_masked_1"), (l_masked2, "lower_masked_0"),
    (l_filtered1, "lower_filtered_1"), (l_filtered2, "lower_filtered_0"),
]:
    candidates.add((s.encode(), desc))
    candidates.add((hashlib.sha256(s.encode()).hexdigest().encode(), f"sha({desc})"))
    # Also convert to base 16 and ascii like agda/cfob
    try:
        n = int(s)
        h = hex(n)[2:]
        if len(h) % 2 != 0: h = "0" + h
        candidates.add((bytes.fromhex(h), f"hex_bytes({desc})"))
        candidates.add((h.encode(), f"hex_str({desc})"))
    except: pass

# Modulo 10 operations between upper and lower using diagonal:
folded_add = "".join(str((int(u) + int(l)) % 10) for u, l in zip(dbbi_digits, lower_digits))
folded_sub = "".join(str((int(u) - int(l)) % 10) for u, l in zip(dbbi_digits, lower_digits))
folded_xor = "".join(str(int(u) ^ int(l)) for u, l in zip(dbbi_digits, lower_digits))

for f, desc in [(folded_add, "folded_add"), (folded_sub, "folded_sub"), (folded_xor, "folded_xor")]:
    candidates.add((f.encode(), desc))
    candidates.add((hashlib.sha256(f.encode()).hexdigest().encode(), f"sha({desc})"))
    try:
        n = int(f)
        h = hex(n)[2:]
        if len(h) % 2 != 0: h = "0" + h
        candidates.add((bytes.fromhex(h), f"hex_bytes({desc})"))
    except: pass

print(f"Total candidates in Opción 2: {len(candidates)}")
hits = 0
for cand, desc in candidates:
    if test_pw(cand, desc):
        hits += 1
        break

print(f"Opción 2 terminada. Total evaluados: {len(candidates)}, Hits: {hits}")

