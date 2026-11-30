# experimento_417_yinyang_zero_cosmic.py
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
print(f"ct_cosmic: Salt={salt.hex()}, CT={len(ct)} bytes")

# 1. yellowblueprimes:
ybp_list = ["1113", "1311", "143", "11 13", "11,13", "yellowblueprimes"]

# 2. matrixsumlist:
msl_list = ["6108766549978798108108736759668", "matrixsumlist"]

# 3. lastwordsbeforearchichoice:
lw_list = [
    "theproblemischoice",
    "the problem is choice",
    "choice",
    "One for one, four for one",
    "One for one, four for one.",
    "one for one four for one",
    "oneforonefourforone",
    "worthhundredfourtyoftheinvestment",
    "worth hundred fourty of the investment",
    "hundred fourty",
    "hundredfourty",
    "hundred forty",
    "hundredforty",
    "ciaobellao",
    "ciaobella",
    "ciao bella",
    "there are two doors",
    "therearetwodoors",
    "two doors",
    "twodoors",
    "moment of truth",
    "tothemomentoftruth",
    "you have no control",
    "youhavenocontrol"
]

# 4. yinyang = ZERO (y derivados de zeroed out / neutralidad):
yy_zero_list = [
    "zero",
    "0",
    "zeroed",
    "zeroedout",
    "zeroed out",
    "00",
    "zerozero",
    "zero zero",
    "neutral",
    "balance",
    "8686",
    "86 86",
    "86/86",
    "86-86",
    "f",
    "74",
    "7,4",
    "e8",
    "e7",
    "yinyang",
    "yin yang",
    "yin-yang",
    "yingyang",
    "ying yang"
]

print(f"Total combinaciones: {len(ybp_list)} x {len(msl_list)} x {len(lw_list)} x {len(yy_zero_list)} = {len(ybp_list)*len(msl_list)*len(lw_list)*len(yy_zero_list)}")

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

tested = 0
pads = 0
hits = []

for i1 in ybp_list:
    for i2 in msl_list:
        for i3 in lw_list:
            for yy in yy_zero_list:
                for sep in ["", " "]:
                    pw_str = f"{i1}{sep}{i2}{sep}{i3}{sep}{yy}"
                    
                    pw_variants = [
                        pw_str.encode('utf-8', errors='ignore'),
                        hashlib.sha256(pw_str.encode()).hexdigest().encode('ascii')
                    ]
                    
                    for b_cand in pw_variants:
                        for kdf in ["sha256", "md5"]:
                            tested += 1
                            k, iv = evp_key_iv(b_cand, salt, kdf)
                            cipher = AES.new(k, AES.MODE_CBC, iv)
                            pt = cipher.decrypt(ct)
                            pad = pt[-1]
                            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                                pads += 1
                                pt_un = pt[:-pad]
                                printable = sum(1 for b in pt_un if 32 <= b <= 126 or b in (10, 13))
                                ratio = printable / len(pt_un)
                                print(f"[PAD!] KDF={kdf} Ratio={ratio:.2f} Len={len(pt_un)} PW={b_cand[:40]}")
                                if ratio > 0.60:
                                    print(f"*** ¡¡¡APERTURA EXITOSA DE CT_COSMIC!!! ***")
                                    print(f"Password: {b_cand}")
                                    print(f"Plaintext: {pt_un[:300]}")
                                    hits.append((b_cand, kdf, pt_un))
                                    sys.exit(0)

print(f"\nEvaluacion completada. Probadas {tested} combinaciones. Paddings estocasticos: {pads}. Hits legibles: {len(hits)}")

