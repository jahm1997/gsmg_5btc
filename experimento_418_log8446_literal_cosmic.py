# experimento_418_log8446_literal_cosmic.py
import sys
import os
import hashlib
import base64
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(os.path.join(BASE_DIR, "ct_cosmic.txt"), "rb") as f:
    raw = f.read().strip()

blob = base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw
salt = blob[8:16]
ct = blob[16:]

lineas_log = [
    "yellowblueprimes matrixsumlist lastwordsbeforearchichoice yinyang",
    "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang",
    "yellowblueprimes matrixsumlist lastwordsbeforearchichoice yingyang",
    "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyingyang",
    "wewontgiveawaythepassword",
    "we wont give away the password",
    "itsinfrontofyoureyesbutyourenotseeingit",
    "it is in front of your eyes but you are not seeing it",
    "its in front of your eyes but you are not seeing it",
    "verylaststepisatruegiveaway promised.",
    "verylaststepisatruegiveaway promised",
    "verylaststepisatruegiveaway",
    "very last step is a true giveaway promised.",
    "very last step is a true giveaway promised",
    "very last step is a true giveaway",
    "true giveaway",
    "truegiveaway",
    "when yingyang is reached, 2 hours max",
    "when yinyang is reached, 2 hours max",
    "Once you hit a ying yang, you'll solve it the same day",
    "Once you hit a yin yang, you'll solve it the same day"
]

cands = set()
for l in lineas_log:
    cands.add(l)
    cands.add(l.lower())
    cands.add(l.upper())
    clean = l.replace(" ", "").replace(".", "").replace(",", "").replace("'", "")
    cands.add(clean)
    cands.add(clean.lower())
    cands.add(hashlib.sha256(l.encode()).hexdigest())
    cands.add(hashlib.sha256(clean.lower().encode()).hexdigest())

print(f"Total candidatos literales log 8446: {len(cands)}")

def evp_key_iv(password_bytes, salt_bytes, kdf_name):
    dg = hashlib.md5 if kdf_name == "md5" else hashlib.sha256
    d = b""
    d_i = b""
    while len(d) < 48:
        h = dg()
        if d_i:
            h.update(d_i)
        h.update(password_bytes)
        h.update(salt_bytes)
        d_i = h.digest()
        d += d_i
    return d[:32], d[32:48]

for c in cands:
    b_cand = c.encode('utf-8', errors='ignore')
    for kdf in ["sha256", "md5"]:
        k, iv = evp_key_iv(b_cand, salt, kdf)
        cipher = AES.new(k, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ct)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            pt_un = pt[:-pad]
            printable = sum(1 for b in pt_un if 32 <= b <= 126 or b in (10, 13))
            ratio = printable / len(pt_un)
            print(f"[PAD!] KDF={kdf} Ratio={ratio:.2f} Cand={c[:40]}")
            if ratio > 0.60:
                print(f"*** HIT VALIDO EN CT_COSMIC: {pt_un[:200]}")
                sys.exit(0)

print("Evaluacion completada. 0 hits legibles.")

