# -*- coding: utf-8 -*-
"""
Experimento 125: Aplicación de la Involución H8 sobre Frases Terminales y Bloques Endgame
Fundamento:
1. La Fórmula 19 demostró que la involución H8 (reverse bits per byte, reverse byte order)
   es la transformación canónica del creador (convirtió los 24 bits de color de Génesis
   en 'C', DEL (127) y 'o').
2. Evaluamos la aplicación de H8 sobre:
   - Frases del Arquitecto: 'ciao bella o', 'ciaobellao', 'ciao bella', 'ciaobella', 'theone'
   - Frase VIC de Phase 3.2: 'IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE'
   - Subfrases clave: 'HALF AND BETTER HALF', 'half and better half', 'BETTER HALF', 'better half', 'Lucy'
   - Directriz faed: 'POINT TO YIN', 'point to yin', 'KNOW HINT', 'FOR HERE EVEN SOVIET'
   - Etiquetas SalPhaseIon: 'thispassword', 'matrixsumlist', 'enter', 'salvation'
   - Cadenas YIN/YANG de dbbi: 'bbaebhhffcci', 'bgfcea'
3. Modos de prueba:
   - H8 bytes directos
   - H8 hex string
   - SHA-256 de H8 (hex y raw)
   - Doble SHA-256 de H8
   Contra los 4 oráculos (salph_inner, p32_trailing, urlblob, cosmic) con KDFs OpenSSL sha256 y md5.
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

ORACLES = {
    "salph_inner": load_oracle("ct_salphaseion.txt"),
    "p32_trailing": load_oracle("ct_p32_trailing.txt"),
    "urlblob": load_oracle("ct_urlblob.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
}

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

# Función de Involución H8
def h8_transform(b: bytes) -> bytes:
    # 1. Reverse bits per byte
    rev_bits = [int(f"{byte:08b}"[::-1], 2) for byte in b]
    # 2. Reverse byte order
    return bytes(rev_bits[::-1])

# Función de bit-reversal simple (sin reverse de orden de bytes)
def bit_rev_only(b: bytes) -> bytes:
    return bytes(int(f"{byte:08b}"[::-1], 2) for byte in b)

base_strings = [
    # Arquitecto
    "ciao bella o", "ciaobellao", "ciao bella", "ciaobella",
    "theone", "the one", "youre the one", "I REALLY HOPE YOURE THE ONE CIAO BELLA O",
    # VIC Phase 3.2
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "HALF AND BETTER HALF", "half and better half", "halfandbetterhalf",
    "BETTER HALF", "better half", "betterhalf",
    "HALF", "half",
    "Lucy", "lucy", "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    # Faed directrices
    "POINT TO YIN", "point to yin", "pointtoyin",
    "KNOW HINT", "know hint", "knowhint",
    "NOTE B", "note b", "noteb",
    "FOR HERE EVEN SOVIET", "for here even soviet",
    "FOUR THEM", "four them", "fourthem",
    "WRITTEN, NOT HURRYING", "written not hurrying",
    # SalPhaseIon
    "thispassword", "this password",
    "matrixsumlist", "enter",
    "salvation", "Salvation", "SALVATION",
    "yinyang", "yin yang", "YinYang",
    # DBBI YIN / YANG
    "bbaebhhffcci", "bgfcea",
    "bbaebhhffccibgfcea", "bgfceabbaebhhffcci",
    # ToE
    "X 2 S H 4 Y 0 Q B 15", "-104", "104", "82 26", "82 -16",
    # Rickroll
    "never gonna give you up", "Never gonna give you up",
]

# Generar candidatos H8
h8_candidates = []

for s in base_strings:
    b_utf8 = s.encode("utf-8")
    h8_b = h8_transform(b_utf8)
    brev_b = bit_rev_only(b_utf8)
    
    # 1. H8 directo
    h8_candidates.append((s, "h8_direct", h8_b))
    # 2. Bit rev directo
    h8_candidates.append((s, "bit_rev_only", brev_b))
    # 3. H8 hex string
    h8_candidates.append((s, "h8_hex", h8_b.hex().encode("ascii")))
    # 4. SHA-256 de H8 (hex)
    h8_sha_hex = hashlib.sha256(h8_b).hexdigest().encode("ascii")
    h8_candidates.append((s, "h8_sha_hex", h8_sha_hex))
    # 5. SHA-256 de H8 (raw)
    h8_candidates.append((s, "h8_sha_raw", hashlib.sha256(h8_b).digest()))
    # 6. Doble SHA-256 de H8
    h8_candidates.append((s, "h8_double_sha_hex", hashlib.sha256(h8_sha_hex).hexdigest().encode("ascii")))
    
    # Si H8 resulta en texto imprimible ASCII:
    try:
        txt = h8_b.decode("ascii")
        if all(32 <= ord(c) <= 126 for c in txt):
            h8_candidates.append((s, "h8_ascii_str", h8_b))
    except Exception:
        pass

print(f"Total formas H8 generadas: {len(h8_candidates)}")

hits = []
tested_ops = 0

for orig_s, mode_label, key_bytes in h8_candidates:
    for kdf_name, kdf_fn in [("sha256", evp_sha256), ("md5", evp_md5)]:
        for oname, (salt, ct) in ORACLES.items():
            tested_ops += 1
            k, iv = kdf_fn(key_bytes, salt)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                pr = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13)) / len(clean)
                # Validar hit
                if pr >= 0.65 or (oname == "cosmic" and (clean.startswith(b"5") or clean.startswith(b"K") or clean.startswith(b"L")) and pr >= 0.50):
                    hits.append((oname, orig_s, mode_label, kdf_name, pr, clean))
                    print(f"\n[!!! HIT EN {oname.upper()} !!!] pr={pr:.2f} | kdf={kdf_name} | mode={mode_label}")
                    print(f"  String Original: '{orig_s[:60]}'")
                    print(f"  Clave bytes ({len(key_bytes)}B): {key_bytes[:40]}")
                    print(f"  Plaintext ({len(clean)}B): {clean[:80]}")

print(f"\nTotal operaciones AES evaluadas: {tested_ops}")
print(f"Total hits encontrados: {len(hits)}")

