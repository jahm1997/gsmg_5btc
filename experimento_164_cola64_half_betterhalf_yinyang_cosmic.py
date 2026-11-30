import os, sys, base64, hashlib
from Crypto.Cipher import AES

def load_oracle(fn):
    p = os.path.join("puzzles/gsmg_5btc", fn)
    raw = open(p, "rb").read().strip()
    data = base64.b64decode(raw)
    assert data[:8] == b"Salted__"
    return data[8:16], data[16:]

salph_salt, salph_ct = load_oracle("ct_salphaseion.txt")
p32_salt, p32_ct = load_oracle("ct_p32_trailing.txt")
cosmic_salt, cosmic_ct = load_oracle("ct_cosmic.txt")

def openssl_kdf(password_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    digest_mod = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = digest_mod(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Compute canonical tail_64
import json
dbbi = json.load(open("puzzles/gsmg_5btc/bloques_salphaseion.json"))["dbbi"]
m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

diff = []
for cd, cm in zip(dbbi, m91):
    vd = ord(cd) - ord('a')
    vm = ord(cm) - ord('A')
    diff.append(chr(ord('a') + ((vd - vm) % 26)))

res_can = "".join(diff)
tail_64 = res_can[27:]
half_1 = tail_64[:32]
half_2 = tail_64[32:]

print(f"Tail 64: {tail_64}")
print(f"Half 1:  {half_1}")
print(f"Half 2:  {half_2}")

# PART 1: Testing tail_64 and Half/BetterHalf against salph_inner and p32_trailing
phrases_for_80b = set()

# Raw tails
for t in [tail_64, tail_64.upper(), half_1, half_2, f"{half_1}{half_2}", f"{half_2}{half_1}"]:
    phrases_for_80b.add(t)

# Phrases from Phase 3.2 VIC
vic_phrases = [
    "half", "betterhalf", "halfandbetterhalf", "half and better half", "half_and_better_half",
    "theprivatekeysbelongtohalfandbetterhalf", "the private keys belong to half and better half",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "youwon", "YOUWON", "vicyouwon", "vic_youwon", "VIC YOU WON"
]

for vp in vic_phrases:
    phrases_for_80b.add(vp)
    phrases_for_80b.add(f"{vp}_{tail_64}")
    phrases_for_80b.add(f"{vp}{tail_64}")
    phrases_for_80b.add(f"{tail_64}_{vp}")
    phrases_for_80b.add(f"{tail_64}{vp}")

# With thispassword
for tp in ["thispassword", "THISPASSWORD", "cfob"]:
    phrases_for_80b.add(f"{tp}_{tail_64}")
    phrases_for_80b.add(f"{tp}{tail_64}")
    phrases_for_80b.add(f"{tail_64}_{tp}")

# Add hashes
all_keys_80b = set()
for p in phrases_for_80b:
    p_bytes = p.encode("utf-8")
    all_keys_80b.add(p_bytes)
    h_hex = hashlib.sha256(p_bytes).hexdigest()
    all_keys_80b.add(h_hex.encode("ascii"))
    all_keys_80b.add(h_hex.upper().encode("ascii"))

print(f"Total claves a probar para salph_inner y p32_trailing: {len(all_keys_80b)}")

PRINTABLE = set(range(32, 127)) | {9, 10, 13}
hits_80b = []
ops_80b = 0

for tname, salt, ct in [("salph_inner", salph_salt, salph_ct), ("p32_trailing", p32_salt, p32_ct)]:
    print(f"\n--- Probando Oráculo 80B: {tname} ---")
    for pw in all_keys_80b:
        for md in ["sha256", "md5"]:
            ops_80b += 1
            key, iv = openssl_kdf(pw, salt, md=md)
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt_raw = cipher.decrypt(ct)
            
            pad = pt_raw[-1]
            if 1 <= pad <= 16:
                if pt_raw[-pad:] == bytes([pad]) * pad:
                    pt = pt_raw[:-pad]
                    pr = sum(1 for b in pt if b in PRINTABLE) / len(pt) if pt else 0
                    if pr >= 0.70:
                        hits_80b.append((tname, md, pw, pt, pr))
                        print(f"!!! HIT [{tname}] [{md}] pr={pr:.3f} pw={pw[:50]}")
                        print(f"Plaintext ({len(pt)}B): {pt}")

print(f"Operaciones 80B: {ops_80b}, Hits: {len(hits_80b)}")

# PART 2: Testing tail_64 AS YINYANG in the Cosmic Recipe against ct_cosmic.txt!
print("\n--- Evaluando Hipótesis Crucial: ¿Es tail_64 el 4º ingrediente 'yinyang' en Cosmic? ---")

ybp_candidates = ["479484", "479_484", "479-484", "bhgfceebabbbbgaebhhffcci", "yellowblueprimes"]
msl_candidates = ["6108766549978798108108736759668", "matrixsumlist"]
lw_candidates = ["ciaobellao", "ciao bella o", "ciaobella", "theone", "lastwordsbeforearchichoice"]
yy_candidates = [tail_64, tail_64.upper(), half_1, half_2, f"{half_1}_{half_2}", f"{half_2}_{half_1}"]

cosmic_keys = set()
for ybp in ybp_candidates:
    for msl in msl_candidates:
        for lw in lw_candidates:
            for yy in yy_candidates:
                for sep in ["", "_", " ", "-"]:
                    pw = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}"
                    p_bytes = pw.encode("utf-8")
                    cosmic_keys.add(p_bytes)
                    h_hex = hashlib.sha256(p_bytes).hexdigest()
                    cosmic_keys.add(h_hex.encode("ascii"))
                    cosmic_keys.add(h_hex.upper().encode("ascii"))

print(f"Total combinaciones cósmicas con tail_64 como yinyang: {len(cosmic_keys)}")

B58_CHARS = set(b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")
hits_cosmic = []
ops_cosmic = 0

for pw in cosmic_keys:
    for md in ["sha256", "md5"]:
        ops_cosmic += 1
        key, iv = openssl_kdf(pw, cosmic_salt, md=md)
        cipher = AES.new(key, AES.MODE_CBC, iv)
        pt_raw = cipher.decrypt(cosmic_ct)
        
        pad = pt_raw[-1]
        if 1 <= pad <= 16:
            if pt_raw[-pad:] == bytes([pad]) * pad:
                pt = pt_raw[:-pad]
                pr = sum(1 for b in pt if b in PRINTABLE) / len(pt) if pt else 0
                if b"5" in pt or b"K" in pt or b"L" in pt:
                    b58_run = 0; max_b58 = 0
                    for b in pt:
                        if b in B58_CHARS:
                            b58_run += 1
                            if b58_run > max_b58: max_b58 = b58_run
                        else: b58_run = 0
                    if max_b58 >= 51:
                        hits_cosmic.append((md, pw, pt, pr, f"WIF_RUN_{max_b58}"))
                        print(f"\n🔥🔥🔥 JACKPOT BITCOIN WIF [ct_cosmic] [{md}] run={max_b58} 🔥🔥🔥")
                        print(f"Key: {pw[:60]}")
                        print(f"Plaintext: {pt}")
                if pr >= 0.70:
                    hits_cosmic.append((md, pw, pt, pr, "HIGH_PRINTABLE"))
                    print(f"\n!!! HIT ct_cosmic [{md}] pr={pr:.3f} pw={pw[:60]}")
                    print(f"Plaintext: {pt[:120]}")

print(f"\n==========================================")
print(f"Total operaciones Cósmicas evaluadas: {ops_cosmic}")
print(f"Total aciertos cósmicos: {len(hits_cosmic)}")
if not hits_cosmic and not hits_80b:
    print("Ninguna combinación de tail_64 abrió los oráculos.")

