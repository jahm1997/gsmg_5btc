# experimento_408_punto2_receta_cosmica_integrada.py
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

# 1. Ingrediente 1: yellowblueprimes
ing1_cands = [
    "1113", "1311", "11 13", "13 11", "11,13", "11", "13", "143",
    "yellowblueprimes", "2,3,5,7,11,13", "23571113", "11x13", "11*13"
]

# 2. Ingrediente 2: matrixsumlist
# El valor extraido directamente de abba1:
matrixsumlist_val = "6108766549978798108108736759668"
ing2_cands = [
    matrixsumlist_val,
    "matrixsumlist",
    "61 08 76 65 49 97 87 98 10 81 08 73 67 59 66 8"
]

# 3. Ingrediente 3: lastwordsbeforearchichoice
ing3_cands = [
    "ciaobellao",
    "ciaobella",
    "ciao bella",
    "worth hundred fourty of the investment",
    "worthhundredfourtyoftheinvestment",
    "hundred fourty of the investment",
    "the system is worth hundred fourty of the investment",
    "hundred fourty",
    "hundredfourty",
    "the problem is choice",
    "theproblemischoice",
    "choice",
    "One for one, four for one",
    "One for one, four for one.",
    "one for one four for one",
    "oneforonefourforone",
    "lastwordsbeforearchichoice",
    "there are two doors",
    "therearetwodoors",
    "two doors",
    "twodoors"
]

# 4. Ingrediente 4: yinyang
ing4_cands = [
    "8686", "86/86", "86 86", "86-86", "86", "172",
    "yinyang", "yin-yang", "yin yang",
    "yingyang", "ying-yang", "ying yang",
    "blackwhite", "black white", "blackandwhite"
]

# Formatos de combinacion:
# sep = "" (aa, connected enf)
# sep = " " (con espacios)
# sep = "-"

print(f"Total combinaciones base: {len(ing1_cands)} x {len(ing2_cands)} x {len(ing3_cands)} x {len(ing4_cands)} = {len(ing1_cands)*len(ing2_cands)*len(ing3_cands)*len(ing4_cands)}")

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

for i1 in ing1_cands:
    for i2 in ing2_cands:
        for i3 in ing3_cands:
            for i4 in ing4_cands:
                for sep in ["", " "]:
                    pw_str = f"{i1}{sep}{i2}{sep}{i3}{sep}{i4}"
                    
                    # Probar 3 formatos de clave:
                    # A) Texto plano directo
                    # B) hex(sha256(pw_str))
                    # C) sha256 binary
                    cands_pw = [
                        pw_str.encode('utf-8', errors='ignore'),
                        hashlib.sha256(pw_str.encode()).hexdigest().encode('ascii')
                    ]
                    
                    for b_cand in cands_pw:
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
                                print(f"[PAD!] KDF={kdf} Ratio={ratio:.2f} Len={len(pt_un)} PW={b_cand[:35]}")
                                if ratio > 0.60:
                                    print(f"*** APERTURA EXITOSA DE CT_COSMIC ***")
                                    print(f"Password: {b_cand}")
                                    print(f"Plaintext (primeros 200 bytes): {pt_un[:200]}")
                                    hits.append((b_cand, kdf, pt_un))
                                    sys.exit(0)

print(f"\nEvaluacion completada. Probadas {tested} combinaciones. Paddings estocasticos: {pads}. Hits legibles: {len(hits)}")

