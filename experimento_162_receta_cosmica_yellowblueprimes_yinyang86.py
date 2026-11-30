import os, sys, base64, hashlib, itertools
from Crypto.Cipher import AES

def load_oracle(fn):
    p = os.path.join("puzzles/gsmg_5btc", fn)
    raw = open(p, "rb").read().strip()
    data = base64.b64decode(raw)
    assert data[:8] == b"Salted__"
    return data[8:16], data[16:]

cosmic_salt, cosmic_ct = load_oracle("ct_cosmic.txt")
salph_salt, salph_ct = load_oracle("ct_salphaseion.txt")
p32_salt, p32_ct = load_oracle("ct_p32_trailing.txt")

def openssl_kdf(password_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    digest_mod = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = digest_mod(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Ingredients:
# 1. yellowblueprimes
ybp_candidates = [
    "479484",
    "479_484",
    "479-484",
    "479 484",
    "484479",
    "484_479",
    "963",
    "bhgfceebabbbbgaebhhffcci",
    "bbbbgaebhhffccibhgfceeba",
    "11232947616773798923571317193137414353597183",
    "23571317193137414353597183112329476167737989",
    "yellowblueprimes"
]

# 2. matrixsumlist
msl_candidates = [
    "6108766549978798108108736759668",
    "matrixsumlist"
]

# 3. lastwordsbeforearchichoice
lw_candidates = [
    "ciaobellao",
    "ciao bella o",
    "ciaobella",
    "theone",
    "lastwordsbeforearchichoice"
]

# 4. yinyang
yy_candidates = [
    "8686",
    "86_86",
    "86/86",
    "86 86",
    "86",
    "8685",
    "86_85",
    "86/85",
    "86851",
    "yin86yang86",
    "black86white86",
    "yinyang",
    "yin yang"
]

separators = ["", "_", " ", "-", "\n"]

print("Generando combinaciones de la Receta Cósmica...")
raw_passphrases = set()

for ybp in ybp_candidates:
    for msl in msl_candidates:
        for lw in lw_candidates:
            for yy in yy_candidates:
                for sep in separators:
                    # Canonical order: YBP + MSL + LW + YY
                    pw1 = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}"
                    raw_passphrases.add(pw1)
                    # Also try without the label substitutions
                    # Also try reverse duality: MSL + YBP + LW + YY
                    pw2 = f"{msl}{sep}{ybp}{sep}{lw}{sep}{yy}"
                    raw_passphrases.add(pw2)

print(f"Total passphrases crudas generadas: {len(raw_passphrases)}")

# For each passphrase, generate variations:
# 1. raw string utf-8
# 2. hex(sha256(pw)) in lowercase (The official law of opening!)
# 3. hex(sha256(pw)) in uppercase
all_keys_to_test = set()

for p in raw_passphrases:
    p_bytes = p.encode("utf-8")
    all_keys_to_test.add(p_bytes)
    h_hex = hashlib.sha256(p_bytes).hexdigest()
    all_keys_to_test.add(h_hex.encode("ascii"))
    all_keys_to_test.add(h_hex.upper().encode("ascii"))

print(f"Total claves y hashes a probar: {len(all_keys_to_test)}")

targets = [
    ("ct_cosmic", cosmic_salt, cosmic_ct),
    ("salph_inner", salph_salt, salph_ct),
    ("p32_trailing", p32_salt, p32_ct)
]

B58_CHARS = set(b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")
PRINTABLE = set(range(32, 127)) | {9, 10, 13}

hits = []
total_ops = 0

for tname, salt, ct in targets:
    print(f"\n--- Evaluando Oráculo: {tname} (CT={len(ct)}B, Salt={salt.hex()}) ---")
    cand_count = 0
    for pw in all_keys_to_test:
        for md in ["sha256", "md5"]:
            total_ops += 1
            cand_count += 1
            key, iv = openssl_kdf(pw, salt, md=md)
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt_raw = cipher.decrypt(ct)
            
            pad = pt_raw[-1]
            if 1 <= pad <= 16:
                if pt_raw[-pad:] == bytes([pad]) * pad:
                    pt = pt_raw[:-pad]
                    pr = sum(1 for b in pt if b in PRINTABLE) / len(pt) if pt else 0
                    # Bitcoin WIF check
                    if b"5" in pt or b"K" in pt or b"L" in pt:
                        b58_run = 0
                        max_b58 = 0
                        for b in pt:
                            if b in B58_CHARS:
                                b58_run += 1
                                if b58_run > max_b58: max_b58 = b58_run
                            else:
                                b58_run = 0
                        if max_b58 >= 51:
                            hits.append((tname, md, pw, pt, pr, f"WIF_RUN_{max_b58}"))
                            print(f"\n🔥🔥🔥 JACKPOT BITCOIN WIF [{tname}] [{md}] run={max_b58} 🔥🔥🔥")
                            print(f"Key: {pw[:50]}")
                            print(f"Plaintext: {pt}")
                    if pr >= 0.70:
                        hits.append((tname, md, pw, pt, pr, "HIGH_PRINTABLE"))
                        print(f"\n!!! HIT [{tname}] [{md}] pr={pr:.3f} pw={pw[:50]}")
                        print(f"Plaintext: {pt[:120]}")

print(f"\n==========================================")
print(f"Total operaciones AES evaluadas: {total_ops}")
print(f"Total aciertos verificados: {len(hits)}")
if not hits:
    print("Ninguna de las combinaciones abrió los oráculos.")

