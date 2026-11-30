# -*- coding: utf-8 -*-
"""
Experimento 124: Evaluación Criptográfica de la NOTA B, Ecuación ToE y Vínculo Humano (#66573)
Fundamento:
1. En faed, tokens 179..233: 'KNOW HINT ... NOTE B ... FOR HERE EVEN SOVIET'.
2. La Nota B proviene de Phase 2:
   # X 2 S H 4 Y 0 Q B 15 #
   Q = 82 (Swordless fish / Puntero Yin)
   B = ((BV80605001911AP) - sqrt(-1))^2 -> 26, -16, 16, 25
   H = (Answer to everything) * -1 = -42 (o 42)
   S = 32 (Klingon)
   Lado izquierdo: 2*S + 4*H = 64 - 168 = -104 (Invariante sagrado del puzzle: matrixsumlist, pi(570), #FEFEFE)
3. Vínculo Humano (#66573 / #66574):
   'My close friends have the best chance... NOTE: that is a hint'
   Lucy ('Better Half'), 17ucy..., Jeroen Bogers, Rotterdam, Salvation.
"""

import base64
import hashlib
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc")

def load_oracle(fname):
    txt = (BASE_DIR / fname).read_text().strip()
    raw = base64.b64decode(txt)
    return raw[8:16], raw[16:]

salt_salph, ct_salph = load_oracle("ct_salphaseion.txt")
salt_p32, ct_p32 = load_oracle("ct_p32_trailing.txt")
salt_cosmic, ct_cosmic = load_oracle("ct_cosmic.txt")

def evp_md5(pwd_bytes: bytes, salt: bytes):
    d = b""; prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + pwd_bytes + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(pwd_bytes: bytes, salt: bytes):
    d1 = hashlib.sha256(pwd_bytes + salt).digest()
    d2 = hashlib.sha256(d1 + pwd_bytes + salt).digest()
    return d1, d2[:16]

# 1. Candidatos basados en la NOTA B y ToE
toe_tokens = [
    # Valores de B
    "26", "-16", "16", "25", "24-10i", "4i", "-16i",
    "B=26", "B=-16", "b=26", "b=-16", "B26", "B-16",
    "NOTE B", "note b", "NOTEB", "noteb", "Note B", "NoteB",
    "NOTE B 26", "NOTE B -16", "note b 26", "note b -16",
    # Ecuación completa y lados
    "X 2 S H 4 Y 0 Q B 15", "# X 2 S H 4 Y 0 Q B 15 #",
    "X2SH4Y0QB15", "#X2SH4Y0QB15#",
    "-104", "104", "-104 472", "104 472", "-104:472", "104:472",
    "64 -168", "64 168", "64-168", "64:168",
    # Cruce ToE con Q=82
    "82 26", "82 -16", "26 82", "-16 82",
    "82:26", "82:-16", "26:82", "-16:82",
    "82,26", "82,-16", "26,82", "-16,82",
    "Q82B26", "Q82B-16", "q82b26", "q82b-16",
    "Q=82, B=26", "Q=82,B=26",
    "42", "-42", "H=42", "H=-42",
    "theory of everything", "Theory of Everything", "Theory of everything",
    "theoryofeverything", "THEORY OF EVERYTHING",
]

# 2. Candidatos del Vínculo Humano (#66573 / Lucy / Better Half)
human_tokens = [
    "Lucy", "lucy", "LUCY",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "Better Half", "better half", "BETTER HALF", "betterhalf", "BetterHalf",
    "Half and Better Half", "half and better half", "HALF AND BETTER HALF",
    "halfandbetterhalf", "HalfandBetterHalf",
    "Jeroen", "jeroen", "Bogers", "bogers", "Jeroen Bogers", "jeroen bogers",
    "Jeroen & Lucy", "jeroen & lucy", "Lucy & Jeroen", "lucy & jeroen",
    "Jeroen and Lucy", "jeroen and lucy", "Lucy and Jeroen", "lucy and jeroen",
    "salvation", "Salvation", "SALVATION",
    "rickroll", "Rickroll", "RICKROLL",
    "never gonna give you up", "Never gonna give you up", "nevergonnagiveyouup",
    "dQw4w9WgXcQ",
    "Globally Supporting My Generation", "globally supporting my generation",
    "globallysupportingmygeneration", "GSMG", "gsmg",
]

# 3. Mandatos y anclas de faed
faed_tokens = [
    "KNOW HINT", "know hint", "KNOWHINT", "knowhint",
    "POINT TO YIN", "point to yin", "POINTTOYIN", "pointtoyin",
    "FOR HERE EVEN SOVIET", "for here even soviet", "FORHEREEVENSOVIET",
    "FOUR THEM", "four them", "FOURTHEM",
    "WRITTEN, NOT HURRYING", "written not hurrying",
]

# Construir combinaciones
all_candidates = set()

for t in toe_tokens + human_tokens + faed_tokens:
    all_candidates.add(t)

# Cruces de Nota B con Human / Faed / thispassword / enter
for b_val in ["26", "-16", "NOTE B", "note b", "82 26", "82 -16", "-104", "104"]:
    for hum in ["Lucy", "lucy", "better half", "Better Half", "salvation"]:
        all_candidates.add(f"{hum} {b_val}")
        all_candidates.add(f"{b_val} {hum}")
        all_candidates.add(f"{hum}:{b_val}")
        all_candidates.add(f"{b_val}:{hum}")
        all_candidates.add(f"{hum}{b_val}")
        all_candidates.add(f"{b_val}{hum}")
        all_candidates.add(f"{hum}\n{b_val}")

for b_val in ["26", "-16", "NOTE B", "note b", "82 26", "82 -16", "-104", "104"]:
    all_candidates.add(f"thispassword {b_val}")
    all_candidates.add(f"thispassword:{b_val}")
    all_candidates.add(f"thispassword{b_val}")
    all_candidates.add(f"{b_val} thispassword")
    all_candidates.add(f"thispassword\n{b_val}")
    all_candidates.add(f"{b_val}\n")

for f_val in ["POINT TO YIN", "point to yin", "KNOW HINT", "know hint"]:
    for b_val in ["NOTE B", "note b", "26", "-16", "82"]:
        all_candidates.add(f"{f_val} {b_val}")
        all_candidates.add(f"{f_val}:{b_val}")
        all_candidates.add(f"{f_val}\n{b_val}")

print(f"Total contraseñas generadas para el Asalto Nota B: {len(all_candidates)}")

hits = []
tested_ops = 0

for pwd_str in all_candidates:
    pwd_bytes = pwd_str.encode("utf-8", errors="ignore")
    h_hex = hashlib.sha256(pwd_bytes).hexdigest().encode("ascii")
    h_bin = hashlib.sha256(pwd_bytes).digest()
    h_double = hashlib.sha256(h_hex).hexdigest().encode("ascii")

    test_modes = [
        ("raw", pwd_bytes),
        ("sha256_hex", h_hex),
        ("sha256_bin", h_bin),
        ("double_hex", h_double),
    ]

    for mode_name, k_bytes in test_modes:
        for kdf_name, kdf_fn in [("sha256", evp_sha256), ("md5", evp_md5)]:
            # 1. Probar salph_inner
            tested_ops += 1
            k, iv = kdf_fn(k_bytes, salt_salph)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_salph)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                pr = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13)) / len(clean)
                if pr >= 0.60:
                    hits.append(("salph_inner", pwd_str, mode_name, kdf_name, pr, clean))
                    print(f"\n[!!! HIT SALPH_INNER !!!] pr={pr:.2f} | kdf={kdf_name} | mode={mode_name}")
                    print(f"  Clave: '{pwd_str}' -> Plaintext: {clean}")

            # 2. Probar p32_trailing
            k, iv = kdf_fn(k_bytes, salt_p32)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_p32)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                pr = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13)) / len(clean)
                if pr >= 0.60:
                    hits.append(("p32_trailing", pwd_str, mode_name, kdf_name, pr, clean))
                    print(f"\n[!!! HIT P32_TRAILING !!!] pr={pr:.2f} | kdf={kdf_name} | mode={mode_name}")
                    print(f"  Clave: '{pwd_str}' -> Plaintext: {clean}")

print(f"\nTotal pruebas ejecutadas sobre candados de 80B: {tested_ops * 2}")
print(f"Total hits encontrados: {len(hits)}")

