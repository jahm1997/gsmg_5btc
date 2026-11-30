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

# Line 1 of salph_inner alone (32 bytes CT)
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
        for md in ("md5", "sha256"):
            k, iv = evp(pw_bytes, salt, md)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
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

# Exact encoder function from puzzle:
def encode_cfob(text):
    h = text.encode().hex()
    n = int(h, 16)
    digits = str(n)
    mapping = {str(i+1): chr(ord('a')+i) for i in range(9)}
    mapping['0'] = 'o'
    return ''.join(mapping[d] for d in digits)

def space_str(s):
    return " ".join(list(s))

# 1. Raw tokens from SalPhaseIon
cfob_raw = "cfobfdhgdobdgooiigdocdaoofidh"
agda_raw = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
enter_raw = "abbaabababbabbbaabbbaabaaabbaabababbbaaba"
matrix_raw = "abbabbababbaaaababbbabaaabbbaabaabbabaababbbbaaaabbbaabbabbbabababbabbababbabbaaabbabaababbbaabbabbbabaa"
dbbi_raw = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

# Digits of cfob and agda
cfob_digits = "36026487402470099740341006948"
agda_digits = "174161018595377387932283725836301293648834223172419022725145445"

# Binary of enter and matrix
enter_bin = "0110010101101110011101000110010101110010"
matrix_bin = "01101101011000010111010001100100011010010111100001110011011101010110110101101100011010010111001101110100"

# Literal header strings
shabef_cmd_spaced = "s h a b e f o u r f i r s t h i n t i s y o u r l a s t c o m m a n d"
shabef_cmd_raw = "shabefourfirsthintisyourlastcommand"
cmd_spaced = "o u r f i r s t h i n t i s y o u r l a s t c o m m a n d"
cmd_raw = "ourfirsthintisyourlastcommand"

shabef_ans_spaced = "s h a b e f a n s t o o"
shabef_ans_raw = "shabefanstoo"
ans_spaced = "a n s t o o"
ans_raw = "anstoo"

candidates = set()

# Add all raw tokens and their spaced versions
raw_tokens = [
    cfob_raw, agda_raw, enter_raw, matrix_raw, dbbi_raw,
    cfob_digits, agda_digits, enter_bin, matrix_bin,
    shabef_cmd_spaced, shabef_cmd_raw, cmd_spaced, cmd_raw,
    shabef_ans_spaced, shabef_ans_raw, ans_spaced, ans_raw,
]

for t in raw_tokens:
    candidates.add(t.encode())
    candidates.add(space_str(t).encode())
    candidates.add(hashlib.sha256(t.encode()).hexdigest().encode())
    candidates.add(hashlib.sha256(space_str(t).encode()).hexdigest().encode())
    candidates.add(hashlib.sha256(t.encode()).digest())

# 2. Answers encoded with cfob cipher
core_answers = [
    "theseedisplanted",
    "the seed is planted",
    "gsmg.io/theseedisplanted",
    "selfgoodlucknever",
    "yourselfselfgoodlucknever",
    "goodlucknever",
    "yinyang",
    "yingyang",
    "salvation",
    "lucy",
    "betterhalf",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "thematrixhasyou",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
]

for ans in core_answers:
    # Standard text spaced
    ans_sp = space_str(ans)
    candidates.add(ans_sp.encode())
    candidates.add(hashlib.sha256(ans_sp.encode()).hexdigest().encode())
    candidates.add(hashlib.sha256(ans_sp.encode()).digest())

    # Cfob-encoded
    try:
        cfob_encoded = encode_cfob(ans)
        cfob_encoded_sp = space_str(cfob_encoded)
        candidates.add(cfob_encoded.encode())
        candidates.add(cfob_encoded_sp.encode())
        candidates.add(hashlib.sha256(cfob_encoded.encode()).hexdigest().encode())
        candidates.add(hashlib.sha256(cfob_encoded_sp.encode()).hexdigest().encode())
        candidates.add(hashlib.sha256(cfob_encoded.encode()).digest())
    except: pass

# 3. Combinations of command and answer with raw tokens
# sha256(cmd) + sha256(ans) using spaced strings
h_cmd_sp = hashlib.sha256(cmd_spaced.encode()).hexdigest()
h_cfob_raw = hashlib.sha256(cfob_raw.encode()).hexdigest()
h_cfob_sp = hashlib.sha256(space_str(cfob_raw).encode()).hexdigest()

for h_c in [h_cmd_sp, h_cfob_raw, h_cfob_sp]:
    for ans in core_answers:
        h_a = hashlib.sha256(ans.encode()).hexdigest()
        h_a_sp = hashlib.sha256(space_str(ans).encode()).hexdigest()
        for h_ans in [h_a, h_a_sp]:
            for sep in ["", " ", "\n", "enter"]:
                combo = h_c + sep + h_ans
                candidates.add(combo.encode())
                candidates.add(hashlib.sha256(combo.encode()).hexdigest().encode())

print(f"Total candidates in Exp 214: {len(candidates)}")

hits = 0
for cand in candidates:
    if test_pw(cand, "Cand"):
        hits += 1
        break

print(f"Exp 214 finished. Tested {len(candidates)}, Hits: {hits}")

