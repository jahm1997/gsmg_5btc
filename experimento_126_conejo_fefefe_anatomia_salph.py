# -*- coding: utf-8 -*-
"""
Experimento 126: Evaluación de la Posición Anatómica del Conejo, Celda #FEFEFE y Derivaciones
Fundamento:
1. La celda #FEFEFE está en Fila 7, Columna 4 (0-indexada) / Fila 8, Columna 5 (1-indexada).
2. Representaciones dimensionales:
   - Col-major 1-indexado: 4 * 14 + 7 + 1 = 64 (Coincide con los 64 bytes de plaintext de salph_inner).
   - Ojo del conejo en (7, 6): índice 104 (coincide con matrixsumlist y pi(570)).
   - Resta anatómica: 104 - 64 = 40 (los 40 bits de enter en abba2).
   - En la espiral Génesis: paso 163 (0-based) / casilla 164 (1-based).
   - En paso 163, alteró el bit 3 de la letra 'n' (ASCII 110 -> 102 = 'f').
3. Probamos exhaustivamente combinaciones de:
   - fefefe, #fefefe, 0xfefefe
   - 104, 64, 40, 164, 163, (7,4), (8,5)
   - 'n' -> 'f' en theseedisplanted (gsmg.io/theseedisplatfed / theseedisplated)
   - Modulaciones con thispassword y enter (\n)
   Contra salph_inner y p32_trailing (OpenSSL sha256 y md5).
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

tokens_fefefe = [
    "fefefe", "FEFEFE", "#fefefe", "#FEFEFE", "0xfefefe", "0xFEFEFE",
    "254", "254 254 254", "254,254,254",
    "101010", "101 010", "42",
]

tokens_coords = [
    "7 4", "7,4", "(7,4)", "(7, 4)", "74",
    "8 5", "8,5", "(8,5)", "(8, 5)", "85",
    "104", "64", "40", "164", "163", "102", "103",
    "104 64 40", "104-64=40", "104:64:40",
    "104 64", "64 104",
]

tokens_altered_seed = [
    "gsmg.io/theseedisplatfed", "theseedisplatfed",
    "gsmg.io/theseedisplated", "theseedisplated",
    "the seed is platfed", "the seed is plated",
    "bit here reverse", "BIT HERE REVERSE", "bitherereverse",
]

candidates = set()

# Atómicos
for group in [tokens_fefefe, tokens_coords, tokens_altered_seed]:
    for t in group:
        candidates.add(t)

# Parejas fefefe + coords
for f in ["fefefe", "#fefefe", "FEFEFE"]:
    for c in ["104", "64", "40", "164", "82", "42", "(7,4)", "(8,5)"]:
        candidates.add(f"{f} {c}")
        candidates.add(f"{c} {f}")
        candidates.add(f"{f}:{c}")
        candidates.add(f"{c}:{f}")
        candidates.add(f"{f}{c}")
        candidates.add(f"{c}{f}")
        candidates.add(f"{f}\n{c}")

# Cruce con thispassword y enter
for c in list(candidates):
    candidates.add(f"thispassword {c}")
    candidates.add(f"thispassword:{c}")
    candidates.add(f"thispassword{c}")
    candidates.add(f"thispassword\n{c}")
    candidates.add(f"{c}\n")

# Cruce con puntero 82
for f in ["fefefe", "#fefefe", "64", "104", "BIT HERE REVERSE"]:
    for p in ["82", "45", "POINT TO YIN", "point to yin"]:
        candidates.add(f"{p} {f}")
        candidates.add(f"{f} {p}")
        candidates.add(f"{p}:{f}")
        candidates.add(f"{p}\n{f}")

print(f"Total contraseñas generadas (Conejo / #FEFEFE): {len(candidates)}")

hits = []
tested = 0

for pwd_str in candidates:
    pwd_b = pwd_str.encode("utf-8", errors="ignore")
    h_hex = hashlib.sha256(pwd_b).hexdigest().encode("ascii")
    h_bin = hashlib.sha256(pwd_b).digest()
    h_double = hashlib.sha256(h_hex).hexdigest().encode("ascii")

    test_modes = [
        ("raw", pwd_b),
        ("sha256_hex", h_hex),
        ("sha256_bin", h_bin),
        ("double_hex", h_double),
    ]

    for mode_label, k_bytes in test_modes:
        for kdf_name, kdf_fn in [("sha256", evp_sha256), ("md5", evp_md5)]:
            # Probar salph_inner
            tested += 1
            k, iv = kdf_fn(k_bytes, salt_salph)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_salph)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                pr = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13)) / len(clean)
                if pr >= 0.60:
                    hits.append(("salph_inner", pwd_str, mode_label, kdf_name, pr, clean))
                    print(f"\n[!!! HIT SALPH_INNER !!!] pr={pr:.2f} | kdf={kdf_name} | mode={mode_label}")
                    print(f"  Clave: '{pwd_str}' -> Plaintext: {clean}")

            # Probar p32_trailing
            k, iv = kdf_fn(k_bytes, salt_p32)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_p32)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                pr = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13)) / len(clean)
                if pr >= 0.60:
                    hits.append(("p32_trailing", pwd_str, mode_label, kdf_name, pr, clean))
                    print(f"\n[!!! HIT P32_TRAILING !!!] pr={pr:.2f} | kdf={kdf_name} | mode={mode_label}")
                    print(f"  Clave: '{pwd_str}' -> Plaintext: {clean}")

print(f"\nTotal pruebas de descifrado ejecutadas: {tested * 2}")
print(f"Total hits legibles encontrados: {len(hits)}")

