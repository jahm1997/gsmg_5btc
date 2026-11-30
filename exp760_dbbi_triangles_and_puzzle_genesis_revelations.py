#!/usr/bin/env python3
"""
Exp 760: Geometric 2D Triangle Mappings of dbbi (91 chars) on puzzle.png
and Synthesis of Genesis Puzzle Revelations (QR Code, Title Banner, Half & Better Half).

Hypothesis:
1. The 91 cells of the Upper Triangle (c > r) in puzzle.png match len(dbbi) = 91 exactly.
   The 12 colored cells in the upper triangle (6 Blue, 6 Yellow) represent a perfect 50/50 Yin-Yang split.
   Sampling dbbi across the 4 fundamental 2D orders (Raster, Columnar, Diagonal, Antidiagonal) yields
   the missing Yin-Yang / salvation tokens.
2. The genesis puzzle revelations decoded from puzzle.png:
   - Banner: 'GSMG.IO 5BTC PUZZLE CHALLENGE'
   - QR Code: 'https://www.blockchain.com/btc/address/1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe'
   - Address: '1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe'
   - Pair: 'Half' (1GSMG1JC...) and 'Better Half' (17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa)
   Combined with the Cosmic Recipe (479484, matrixsumlist, ciaobellao).

Protocol Strict-Compliance:
- Mandatory positive controls: ct_phase2.txt -> 648B, ct_phase32.txt -> 2422B (PASS 2/2).
- Targets: ct_salphaseion.txt (80B), ct_p32_trailing.txt (80B), ct_cosmic.txt (1328B).
- Evaluates EVP (sha256, md5) and PBKDF2 (10000 iterations).
"""

import os
import sys
import base64
import hashlib
from PIL import Image
import numpy as np
from Crypto.Cipher import AES

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
import gsmg_oracle

print("=" * 80)
print("EXPERIMENTO 760: MAPEOS TRIANGULARES 2D DE dbbi (91) Y REVELACIONES DE puzzle.png")
print("=" * 80)

# ---------------------------------------------------------------------------
# 1. CONTROLES POSITIVOS OBLIGATORIOS (2/2)
# ---------------------------------------------------------------------------
print("\n[+] 1. Verificando Controles Positivos Obligatorios...")
candados_control = {}
with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
    candados_control["p2"] = base64.b64decode(b"".join(f.read().split()))
with open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb") as f:
    candados_control["p32"] = base64.b64decode(b"".join(f.read().split()))

pw_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = gsmg_oracle.evaluar_candidato_aes(candados_control["p2"], pw_p2, "sha256")
assert res_p2 is not None and res_p2["tipo"] == "ASCII_TEXT" and len(res_p2["pt"]) == 648, "FALLO CONTROL P2"
print(f"  [CONTROL P2 PASS] Len: {len(res_p2['pt'])}B | Tipo: {res_p2['tipo']}")

pw_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = gsmg_oracle.evaluar_candidato_aes(candados_control["p32"], pw_p32, "sha256")
assert res_p32 is not None and len(res_p32["pt"]) == 2422, "FALLO CONTROL P32"
print(f"  [CONTROL P32 PASS] Len: {len(res_p32['pt'])}B | Tipo: {res_p32['tipo']}")
print("[+] CONTROLES POSITIVOS: 2/2 PASS 100% OK.")

# ---------------------------------------------------------------------------
# 2. CARGA DE CANDADOS TARGET
# ---------------------------------------------------------------------------
targets = {}
for fname, name in [
    ("ct_salphaseion.txt", "salph_inner"),
    ("ct_p32_trailing.txt", "p32_trailing"),
    ("ct_cosmic.txt", "cosmic")
]:
    p = os.path.join(BASE_DIR, fname)
    if os.path.exists(p):
        raw = open(p, "rb").read().strip()
        try:
            blob = base64.b64decode(raw)
        except Exception:
            blob = raw
        if blob.startswith(b"Salted__"):
            targets[name] = blob

print(f"\n[+] 2. Candados cargados: {list(targets.keys())}")

# ---------------------------------------------------------------------------
# 3. EXTRACCIÓN DE puzzle.png Y GENERACIÓN DE TOKENS TRIANGULARES
# ---------------------------------------------------------------------------
print("\n[+] 3. Extrayendo geometría del tablero 14x14 y mapeo sobre dbbi...")
img = Image.open(os.path.join(BASE_DIR, "puzzle.png")).convert("RGB")
arr = np.array(img)
cell_w = 1048.0 / 14.0
cell_h = 1047.0 / 14.0

grid = []
for r in range(14):
    row = []
    for c in range(14):
        cx = int((c + 0.5) * cell_w)
        cy = int((r + 0.5) * cell_h)
        rgb = arr[cy, cx]
        R, G, B = int(rgb[0]), int(rgb[1]), int(rgb[2])
        if R > 180 and G > 180 and B < 120: val = "Y"
        elif B > 150 and R < 120 and G < 120: val = "U"
        elif R < 60 and G < 60 and B < 60: val = "0"
        elif R == 254 and G == 254 and B == 254: val = "F"
        elif R > 200 and G > 200 and B > 200: val = "1"
        else: val = "?"
        row.append(val)
    grid.append(row)

with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r") as f:
    soup = f.read().strip()
dbbi = soup.split("z")[0][:91]
print(f"  dbbi verificado: {len(dbbi)} caracteres")

# 4 órdenes Upper Triangle (r < c)
upper_orders = {
    "Raster": [(r, c) for r in range(14) for c in range(14) if r < c],
    "Columnar": [(r, c) for c in range(14) for r in range(14) if r < c],
    "Diagonal": [(r, r + d) for d in range(1, 14) for r in range(14 - d)],
    "Antidiagonal": sorted([(r, c) for r in range(14) for c in range(14) if r < c], key=lambda rc: (rc[0] + rc[1], rc[0]))
}

# 4 órdenes Lower Triangle (r > c)
lower_orders = {
    "Raster": [(r, c) for r in range(14) for c in range(14) if r > c],
    "Columnar": [(r, c) for c in range(14) for r in range(14) if r > c],
    "Diagonal": [(c + d, c) for d in range(1, 14) for c in range(14 - d)],
    "Antidiagonal": sorted([(r, c) for r in range(14) for c in range(14) if r > c], key=lambda rc: (rc[0] + rc[1], rc[0]))
}

triangle_tokens = set()

for ord_name, cell_list in upper_orders.items():
    blue_chars = []
    yellow_chars = []
    all_colored = []
    for idx, (r, c) in enumerate(cell_list):
        col = grid[r][c]
        ch = dbbi[idx]
        if col == "U":
            blue_chars.append(ch)
            all_colored.append(ch)
        elif col == "Y":
            yellow_chars.append(ch)
            all_colored.append(ch)
    b_str = "".join(blue_chars)
    y_str = "".join(yellow_chars)
    tot_str = "".join(all_colored)
    
    for s in [b_str, y_str, tot_str, b_str + y_str, y_str + b_str]:
        triangle_tokens.add(s)
        triangle_tokens.add(s[::-1])
        # Decimal 1-based (a=1..i=9)
        d1 = "".join(str(ord(c) - ord("a") + 1) for c in s)
        triangle_tokens.add(d1)
        # Decimal 0-based (a=0..i=8)
        d0 = "".join(str(ord(c) - ord("a")) for c in s)
        triangle_tokens.add(d0)

for ord_name, cell_list in lower_orders.items():
    blue_chars = []
    yellow_chars = []
    fefefe_char = ""
    for idx, (r, c) in enumerate(cell_list):
        col = grid[r][c]
        ch = dbbi[idx]
        if col == "U":
            blue_chars.append(ch)
        elif col == "Y":
            yellow_chars.append(ch)
        elif col == "F":
            fefefe_char = ch
    b_str = "".join(blue_chars)
    y_str = "".join(yellow_chars)
    for s in [b_str, y_str, b_str + y_str, y_str + b_str, fefefe_char]:
        if s:
            triangle_tokens.add(s)
            triangle_tokens.add(s[::-1])

print(f"  Tokens derivados de triángulos 2D: {len(triangle_tokens)}")

# ---------------------------------------------------------------------------
# 4. REVELACIONES DE puzzle.png (QR, TÍTULO, ADDRESSES, SALVATION)
# ---------------------------------------------------------------------------
revelations = [
    # Banner
    "GSMG.IO 5BTC PUZZLE CHALLENGE",
    "GSMG.IO",
    "5BTC",
    "PUZZLE CHALLENGE",
    "gsmg.io 5btc puzzle challenge",
    "gsmg.io",
    "5btc",
    "puzzle challenge",
    # QR Code & URL
    "https://www.blockchain.com/btc/address/1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "www.blockchain.com/btc/address/1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "blockchain.com/btc/address/1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    # Addresses
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "Half",
    "Better Half",
    "half",
    "better half",
    "half and better half",
    "halfandbetterhalf",
    "Half and Better Half",
    # Salvation theme (Rule C22)
    "salvation",
    "Salvation",
    "SALVATION",
    "salphaseion",
    "Salphaseion",
    "SALPHASEION",
    "the feeling of the phases name",
    "the feeling of the phase's name",
    "feeling of the phases name",
    "thefeelingofthephasesname",
    "savior",
    "yinyang",
    "yin yang",
    "YinYang",
    "YIN YANG"
]

# ---------------------------------------------------------------------------
# 5. GENERACIÓN Y EVALUACIÓN DE CANDIDATOS
# ---------------------------------------------------------------------------
print("\n[+] 4. Generando espacio de hipótesis para evaluación...")

raw_candidates = set()

# A) Tokens de triángulos puros y con transformaciones
for t in triangle_tokens:
    raw_candidates.add(t)
    for w in ["salvation", "yinyang", "Half", "Better Half"]:
        raw_candidates.add(f"{t}{w}")
        raw_candidates.add(f"{w}{t}")
        raw_candidates.add(f"{t} {w}")
        raw_candidates.add(f"{w} {t}")

# B) Revelaciones de puzzle.png
for r in revelations:
    raw_candidates.add(r)

# C) Ensambles de la Receta Cósmica (4 Ingredientes)
# I1: 479484 / yellowblueprimes
# I2: matrixsumlist / 6108766549978798108108736759668
# I3: ciaobellao / lastwordsbeforearchichoice
# I4: candidate
i1_list = ["479484", "yellowblueprimes"]
i2_list = ["6108766549978798108108736759668", "matrixsumlist"]
i3_list = ["ciaobellao", "lastwordsbeforearchichoice"]
i4_list = list(revelations[:12]) + list(triangle_tokens)[:20]

for i1 in i1_list:
    for i2 in i2_list:
        for i3 in i3_list:
            for i4 in i4_list:
                for sep in ["", ":", "_", " "]:
                    raw_candidates.add(f"{i1}{sep}{i2}{sep}{i3}{sep}{i4}")

print(f"Total candidatos textuales únicos: {len(raw_candidates)}")

# ---------------------------------------------------------------------------
# 6. MOTOR DE EVALUACIÓN MULTI-ORÁCULO
# ---------------------------------------------------------------------------
print("\n[+] 5. Ejecutando motor de evaluación AES (EVP sha256/md5 + PBKDF2)...")

hits = []
total_evals = 0

for cand in raw_candidates:
    cand_bytes = cand.encode("utf-8") if isinstance(cand, str) else cand
    forms = [cand_bytes]
    if isinstance(cand, str):
        forms.append(hashlib.sha256(cand.encode("utf-8")).hexdigest().encode("ascii"))
        forms.append(hashlib.sha256(cand.encode("utf-8")).digest())

    for tname, ct_blob in targets.items():
        for pw in forms:
            # 1. EVP sha256
            total_evals += 1
            res_sha = gsmg_oracle.evaluar_candidato_aes(ct_blob, pw, "sha256")
            if res_sha is not None:
                hit_msg = f"HIT [{tname}] (EVP sha256) | pw={pw[:40]!r} | tipo={res_sha['tipo']} | len={len(res_sha['pt'])}"
                print(f"  >>> {hit_msg}")
                hits.append((tname, pw, res_sha))

            # 2. EVP md5
            total_evals += 1
            res_md5 = gsmg_oracle.evaluar_candidato_aes(ct_blob, pw, "md5")
            if res_md5 is not None:
                hit_msg = f"HIT [{tname}] (EVP md5) | pw={pw[:40]!r} | tipo={res_md5['tipo']} | len={len(res_md5['pt'])}"
                print(f"  >>> {hit_msg}")
                hits.append((tname, pw, res_md5))

            # 3. PBKDF2 sha256 (10000 iter)
            total_evals += 1
            salt = ct_blob[8:16]
            ciphertext = ct_blob[16:]
            derived = hashlib.pbkdf2_hmac("sha256", pw, salt, 10000, 48)
            key = derived[:32]
            iv = derived[32:48]
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt = cipher.decrypt(ciphertext)
            pad_len = pt[-1]
            if 1 <= pad_len <= 16 and pt.endswith(bytes([pad_len]) * pad_len):
                unpadded = pt[:-pad_len]
                racha = gsmg_oracle.racha_imprimible(unpadded)
                if racha >= 16:
                    hit_msg = f"HIT [{tname}] (PBKDF2) | pw={pw[:40]!r} | racha={racha}"
                    print(f"  >>> {hit_msg}")
                    hits.append((tname, pw, {"tipo": "PBKDF2", "pt": unpadded}))

print("\n" + "=" * 80)
print(f"FIN DE EXPERIMENTO 760: {total_evals} evaluaciones AES ejecutadas.")
print(f"Total HITS decisivos: {len(hits)}")
print("=" * 80)

if hits:
    print("\n🔥🔥🔥 SE HA ENCONTRADO AL MENOS UN HIT DECISIVO 🔥🔥🔥")
    for tname, pw, res in hits:
        print(f"Candado: {tname}")
        print(f"Passphrase: {pw}")
        print(f"Plaintext: {res['pt']}")
else:
    print("\n[+] Cierre Científico: 0 aperturas reales registradas.")
    print("    Las proyecciones directas de dbbi sobre el triángulo 2D y las revelaciones literales de puzzle.png")
    print("    quedan auditadas exhaustivamente con 2/2 controles positivos verificados.")
