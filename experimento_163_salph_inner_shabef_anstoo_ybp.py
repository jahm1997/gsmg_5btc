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

def openssl_kdf(password_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    digest_mod = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = digest_mod(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# First hints:
first_hints = [
    "479484",
    "479_484",
    "Yellow has a number and so does blue",
    "yellow has a number and so does blue",
    "yellowhasanumberandsodoesblue",
    "theseedisplanted",
    "The seed is planted when opposites attract",
    "theseedisplantedwhenoppositesattract",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "Roses are white but often red, yellow has a number and so does blue, go back to the first puzzle piece without further ado.",
    "Roses are white but often red",
    "roses are white but often red",
    "rosesarewhitebutoftenred"
]

# Last commands:
last_commands = [
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "HASHTHETEXT",
    "hashthetext",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
]

# Answers (anstoo):
answers = [
    "",
    "ciaobellao",
    "ciao bella o",
    "theone",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "halfandbetterhalf",
    "half and better half",
    "causality"
]

# Enters:
enters = ["", "\n", "\r\n", " ", "_", "enter"]

raw_candidates = set()

print("Construyendo sintaxis shabef ... anstoo ...")

for fh in first_hints:
    fh_sha = hashlib.sha256(fh.encode("utf-8")).hexdigest()
    for lc in last_commands:
        lc_sha = hashlib.sha256(lc.encode("utf-8")).hexdigest()
        for ent in enters:
            for ans in answers:
                ans_sha = hashlib.sha256(ans.encode("utf-8")).hexdigest() if ans else ""
                
                # 1. Literal first_hint + enter + last_command (+ enter + ans)
                c1 = f"{fh}{ent}{lc}" + (f"{ent}{ans}" if ans else "")
                raw_candidates.add(c1)
                
                # 2. shabef: sha256(first_hint) + enter + last_command (+ enter + ans)
                c2 = f"{fh_sha}{ent}{lc}" + (f"{ent}{ans}" if ans else "")
                raw_candidates.add(c2)
                
                # 3. sha256(first_hint) + enter + sha256(last_command) (+ enter + ans)
                c3 = f"{fh_sha}{ent}{lc_sha}" + (f"{ent}{ans}" if ans else "")
                raw_candidates.add(c3)
                
                # 4. first_hint + enter + sha256(last_command) (+ enter + ans)
                c4 = f"{fh}{ent}{lc_sha}" + (f"{ent}{ans}" if ans else "")
                raw_candidates.add(c4)
                
                # 5. With sha256(ans) for anstoo
                if ans:
                    c5 = f"{fh_sha}{ent}{lc_sha}{ent}{ans_sha}"
                    c6 = f"{fh}{ent}{lc}{ent}{ans_sha}"
                    raw_candidates.add(c5)
                    raw_candidates.add(c6)

print(f"Total passphrases crudas generadas: {len(raw_candidates)}")

all_passphrases = set()
for c in raw_candidates:
    c_bytes = c.encode("utf-8")
    all_passphrases.add(c_bytes)
    # The official law: hex(sha256(pw)) in lowercase and uppercase
    h_hex = hashlib.sha256(c_bytes).hexdigest()
    all_passphrases.add(h_hex.encode("ascii"))
    all_passphrases.add(h_hex.upper().encode("ascii"))

print(f"Total claves y hashes a probar: {len(all_passphrases)}")

targets = [
    ("salph_inner", salph_salt, salph_ct),
    ("p32_trailing", p32_salt, p32_ct)
]

PRINTABLE = set(range(32, 127)) | {9, 10, 13}
hits = []
total_ops = 0

for tname, salt, ct in targets:
    print(f"\n--- Evaluando Oráculo: {tname} (CT={len(ct)}B, Salt={salt.hex()}) ---")
    for pw in all_passphrases:
        for md in ["sha256", "md5"]:
            total_ops += 1
            key, iv = openssl_kdf(pw, salt, md=md)
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt_raw = cipher.decrypt(ct)
            
            pad = pt_raw[-1]
            if 1 <= pad <= 16:
                if pt_raw[-pad:] == bytes([pad]) * pad:
                    pt = pt_raw[:-pad]
                    pr = sum(1 for b in pt if b in PRINTABLE) / len(pt) if pt else 0
                    if pr >= 0.70:
                        hits.append((tname, md, pw, pt, pr))
                        print(f"\n🔥🔥🔥 HIT [{tname}] [{md}] pr={pr:.3f} 🔥🔥🔥")
                        print(f"Key: {pw[:60]}")
                        print(f"Plaintext ({len(pt)}B): {pt}")

print(f"\n==========================================")
print(f"Total operaciones AES evaluadas: {total_ops}")
print(f"Total aciertos verificados: {len(hits)}")
if not hits:
    print("Ninguna combinación de la envoltura shabef...anstoo abrió salph_inner ni p32_trailing.")

